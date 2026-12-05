import io
import os
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TEST_DB = ROOT / "data" / "test_nutrivision.db"
if TEST_DB.exists():
    TEST_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["DEMO_MODE"] = "true"

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from app.services.nutrition_service import calculate_targets


def image_bytes():
    stream = io.BytesIO(); Image.new("RGB", (32, 32), "green").save(stream, "PNG"); return stream.getvalue()


def test_tdee_math_and_boundaries():
    result = calculate_targets(21, "male", 172, 71, "moderate", "lose")
    assert result["bmr"] == 1685
    assert result["daily_kcal_target"] == 2212
    assert calculate_targets(80, "female", 150, 25, "sedentary", "lose")["daily_kcal_target"] == 1200


def test_pages_and_meal_workflow():
    with TestClient(app) as client:
        for path in ["/", "/scan", "/planner", "/history", "/evaluation"]:
            assert client.get(path).status_code == 200
        shell = client.get("/").text
        assert 'id="language-select"' in shell and '/static/js/i18n.js' in shell
        analyzed = client.post("/api/meals/analyze", files={"file": ("meal.png", image_bytes(), "image/png")}, data={"portion_hint": "chicken and rice", "meal_type": "lunch", "meal_date": "2026-11-26", "demo_mode": "true"})
        assert analyzed.status_code == 200
        body = analyzed.json(); assert len(body["items"]) >= 1 and body["meal_date"] == "2026-11-26"
        analyzed_vi = client.post("/api/meals/analyze", files={"file": ("meal.png", image_bytes(), "image/png")}, data={"portion_hint": "gà và cơm", "meal_type": "lunch", "meal_date": "2026-11-26", "demo_mode": "true", "language": "vi"})
        assert analyzed_vi.status_code == 200
        vi_body = analyzed_vi.json()
        assert vi_body["language"] == "vi" and vi_body["items"][0]["food_name"] == "Ức gà nướng"
        assert vi_body["items"][0]["canonical_name"] == "Grilled Chicken Breast"
        saved_vi = client.post("/api/meals", json={"meal_date": "2026-11-26", "meal_type": "lunch", "items": [{"food_name": vi_body["items"][0]["food_name"], "ref_id": vi_body["items"][0]["ref_id"], "portion_grams": vi_body["items"][0]["portion_grams"], "unit_label": vi_body["items"][0]["unit_label"]}]})
        assert saved_vi.status_code == 200 and saved_vi.json()["items"][0]["food_name"] == "Ức gà nướng"
        client.delete(f"/api/meals/{saved_vi.json()['id']}")
        payload = {"meal_date": "2026-11-26", "meal_type": "lunch", "items": [{"food_name": "Steamed White Rice", "portion_grams": 150, "unit_label": "bowl", "confidence": .95, "source_type": "DB_MATCH"}]}
        saved = client.post("/api/meals", json=payload)
        assert saved.status_code == 200 and saved.json()["total_kcal"] == 195
        assert client.get("/api/meals").json()["count"] >= 1
        assert "Calories (kcal)" in client.get("/api/meals/export").text
        assert client.delete(f"/api/meals/{saved.json()['id']}").status_code == 200


def test_input_validation_and_evaluation():
    with TestClient(app) as client:
        assert client.post("/api/meals/analyze", files={"file": ("bad.txt", b"nope", "text/plain")}).status_code == 400
        invalid = {"meal_date": "2026-11-26", "meal_type": "lunch", "items": [{"food_name": "Rice", "portion_grams": -50}]}
        assert client.post("/api/meals", json=invalid).status_code == 422
        assert client.post("/api/meals", json={"meal_date": "2026-11-26", "meal_type": "lunch", "items": []}).status_code == 422
        profile = client.get("/api/profile").json()["profile"]
        profile["age"] = 200
        assert client.put("/api/profile", json={k: profile[k] for k in ["name","age","gender","height_cm","weight_kg","target_weight_kg","activity_level","goal_type"]}).status_code == 422
        result = client.post("/api/evaluation/run")
        assert result.status_code == 200 and result.json()["count"] == 10


def test_portion_boundaries_exact_target_and_reference_catalog():
    with TestClient(app) as client:
        assert len(client.get("/api/meals/references").json()) >= 100
        one_gram = {"meal_date": "2026-11-20", "meal_type": "snack", "items": [{"food_name": "Steamed White Rice", "portion_grams": 1, "unit_label": "gram"}]}
        small = client.post("/api/meals", json=one_gram)
        assert small.status_code == 200 and small.json()["total_kcal"] == 1.3
        large_payload = {**one_gram, "items": [{"food_name": "Steamed White Rice", "portion_grams": 5000, "unit_label": "gram"}]}
        large = client.post("/api/meals", json=large_payload)
        assert large.status_code == 200 and large.json()["total_kcal"] == 6500
        for meal_id in (small.json()["id"], large.json()["id"]):
            client.delete(f"/api/meals/{meal_id}")

        before = client.get("/api/meals/dashboard?period=day").json()["today"]
        gap = before["target"] - before["consumed"]
        exact = {"meal_date": date.today().isoformat(), "meal_type": "dinner", "items": [{"food_name": "Exact Target Test Food", "portion_grams": 100, "unit_label": "serving", "source_type": "AI_FALLBACK", "per_100g": {"kcal": gap, "protein": 0, "carbs": 0, "fat": 0}}]}
        saved = client.post("/api/meals", json=exact)
        assert saved.status_code == 200
        assert client.get("/api/meals/dashboard?period=day").json()["today"]["remaining"] == 0
        client.delete(f"/api/meals/{saved.json()['id']}")


def test_planner_suggest_copy_and_mark_eaten():
    with TestClient(app) as client:
        monday = date.today() - timedelta(days=date.today().weekday())
        suggested = client.post("/api/planner/suggest", json={"start_date": monday.isoformat()})
        assert suggested.status_code == 200 and len(suggested.json()["plans"]) == 28
        copied = client.post("/api/planner/copy-day", json={"source_date": monday.isoformat(), "target_date": (monday + timedelta(days=1)).isoformat()})
        assert copied.status_code == 200 and copied.json()["copied"] == 4
        plans = client.get(f"/api/planner?start_date={monday.isoformat()}").json()["plans"]
        plan_id = next(p["id"] for p in plans if not p["is_completed"])
        eaten = client.post(f"/api/planner/{plan_id}/eat")
        assert eaten.status_code == 200 and eaten.json()["ok"] is True


def test_vietnamese_ai_planner_fallback():
    with TestClient(app) as client:
        monday = date.today() - timedelta(days=date.today().weekday())
        suggested = client.post("/api/planner/suggest", json={"start_date": monday.isoformat(), "language": "vi"})
        assert suggested.status_code == 200
        body = suggested.json()
        assert body["language"] == "vi" and len(body["plans"]) == 28
        assert any("Cơm" in plan["food_name"] or "Sữa chua" in plan["food_name"] for plan in body["plans"])
