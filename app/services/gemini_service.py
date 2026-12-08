import json
import socket
import time
from datetime import date, timedelta

from sqlalchemy.orm import Session

from ..config import settings
from .ai_settings_service import resolve_ai_credentials
from .nutrition_service import calculate_item, find_reference

DEMO_ITEMS = [
    {"food_name": "Grilled Chicken Breast", "display_name_vi": "Ức gà nướng", "suggested_grams": 180, "unit_label": "1 fillet", "unit_label_vi": "1 miếng", "confidence": .96, "fallback": {"kcal": 165, "protein": 31, "carbs": 0, "fat": 3.6}},
    {"food_name": "Steamed White Rice", "display_name_vi": "Cơm trắng", "suggested_grams": 150, "unit_label": "1 bowl", "unit_label_vi": "1 bát", "confidence": .94, "fallback": {"kcal": 130, "protein": 2.7, "carbs": 28, "fat": .3}},
    {"food_name": "Steamed Broccoli", "display_name_vi": "Bông cải xanh hấp", "suggested_grams": 100, "unit_label": "1 cup", "unit_label_vi": "1 cốc", "confidence": .89, "fallback": {"kcal": 35, "protein": 2.4, "carbs": 7.2, "fat": .4}},
]

# Gemini keeps an English canonical name for nutrition-database matching.  When
# it omits (or simply repeats) the translated display name, use this local map
# so the Vietnamese UI never falls back to an English food label.
VIETNAMESE_FOOD_NAMES = {
    "Grilled Chicken Breast": "Ức gà nướng",
    "Steamed White Rice": "Cơm trắng",
    "Steamed Broccoli": "Bông cải xanh hấp",
    "Beef Pho": "Phở bò",
    "Rolled Oats": "Yến mạch cán",
    "Boiled Egg": "Trứng luộc",
    "Greek Yogurt": "Sữa chua Hy Lạp",
    "Banana": "Chuối",
    "Blueberries": "Việt quất",
    "Salmon": "Cá hồi",
    "Tofu Vegetable Curry": "Cà ri đậu phụ rau củ",
    "Avocado Toast": "Bánh mì nướng bơ",
    "Brown Rice": "Cơm gạo lứt",
    "Quinoa": "Hạt quinoa",
    "Tuna": "Cá ngừ",
}

AI_REQUEST_TIMEOUT_MS = 45_000


def _friendly_ai_error(exc: Exception) -> str:
    message = str(exc)
    upper = message.upper()
    if "API_KEY_INVALID" in upper or "API KEY NOT VALID" in upper or "INVALID_ARGUMENT" in upper:
        return "The Gemini API key is invalid. Open AI Settings and enter a valid key."
    if "PERMISSION_DENIED" in upper or "403" in message:
        return "The API key does not have permission to use this Gemini model."
    if "RESOURCE_EXHAUSTED" in upper or "429" in message:
        return "Gemini quota is exhausted or rate-limited. Please try again later."
    if "UNAVAILABLE" in upper or "503" in message:
        return "Gemini is temporarily overloaded. Please try again later."
    if "TIMEOUT" in upper or "TIMED OUT" in upper or isinstance(exc, (TimeoutError, socket.timeout)):
        return "Gemini did not respond before the timeout. Check the Internet connection or choose a faster model."
    return f"Gemini request failed ({type(exc).__name__}). Check the API key, model, and Internet connection."


def _generate_with_retry(client, model, contents, config):
    """Retry short-lived capacity/rate failures, then let the caller use offline fallback."""
    last_error = None
    for attempt in range(3):
        try:
            return client.models.generate_content(model=model, contents=contents, config=config)
        except Exception as exc:
            last_error = exc
            message = str(exc)
            if not any(code in message for code in ("429", "503", "RESOURCE_EXHAUSTED", "UNAVAILABLE")) or attempt == 2:
                raise
            time.sleep(1.5 * (attempt + 1))
    if last_error is not None:
        raise last_error
    raise RuntimeError("Gemini request failed without an exception")


def _demo_detection(hint: str):
    if any(word in hint.lower() for word in ("pho", "phở")):
        return [{"food_name": "Beef Pho", "display_name_vi": "Phở bò", "suggested_grams": 520,
            "unit_label": "1 bowl", "unit_label_vi": "1 bát", "confidence": .91,
            "fallback": {"kcal": 117, "protein": 6.5, "carbs": 12.7, "fat": 3.7}}]
    return DEMO_ITEMS


def test_ai_connection(db: Session, user_id: int) -> tuple[bool, str]:
    api_key, model = resolve_ai_credentials(db, user_id)
    if not api_key:
        return False, "No Gemini API key is configured."
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=15_000))
        client.models.generate_content(
            model=model,
            contents="Reply with OK.",
            config=types.GenerateContentConfig(max_output_tokens=8),
        )
        return True, f"Connected to {model}."
    except Exception as exc:
        return False, _friendly_ai_error(exc)


def analyze_image(db: Session, user_id: int, image_bytes: bytes, mime_type: str, hint: str, force_demo: bool, language: str = "en"):
    detected = None
    fallback_reason = None
    api_key, model = resolve_ai_credentials(db, user_id)
    used_demo = force_demo or not api_key
    if not force_demo and not api_key:
        fallback_reason = "No Gemini API key is configured."
    if not used_demo:
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=AI_REQUEST_TIMEOUT_MS))
            output_instruction = (
                "Keep food_name as a concise canonical ENGLISH name for database matching, and write display_name and unit_label naturally in VIETNAMESE."
                if language == "vi" else
                "Write food_name, display_name, and unit_label in ENGLISH."
            )
            prompt = f"""Identify every visible food and estimate portions. {output_instruction}
Return JSON only as {{"items":[{{"food_name":str,"display_name":str,"suggested_grams":number,"unit_label":str,"confidence":number,"fallback_kcal_per_100g":number,"fallback_protein_100g":number,"fallback_carbs_100g":number,"fallback_fat_100g":number}}]}}.
Portion hint: {hint or 'none'}"""
            response = _generate_with_retry(client, model,
                [types.Part.from_bytes(data=image_bytes, mime_type=mime_type), prompt],
                types.GenerateContentConfig(response_mime_type="application/json"))
            detected = json.loads(response.text).get("items", [])
        except Exception as exc:
            fallback_reason = _friendly_ai_error(exc)
            print(f"[NutriVision Gemini] {fallback_reason} Raw error: {type(exc).__name__}: {exc}", flush=True)
            used_demo = True
    if used_demo or not detected:
        detected = _demo_detection(hint)

    result = []
    for item in detected:
        name = item["food_name"]
        grams = float(item.get("suggested_grams", 100))
        ref = find_reference(db, name)
        fallback = item.get("fallback") or {
            "kcal": float(item.get("fallback_kcal_per_100g", 100)),
            "protein": float(item.get("fallback_protein_100g", 5)),
            "carbs": float(item.get("fallback_carbs_100g", 10)),
            "fat": float(item.get("fallback_fat_100g", 4)),
        }
        nutrition = calculate_item(ref, grams, fallback)
        display_name = item.get("display_name")
        if language == "vi":
            display_name = display_name or item.get("display_name_vi") or (ref.food_name if ref else name)
            canonical_name = ref.food_name if ref else name
            if display_name.strip().casefold() == canonical_name.strip().casefold():
                display_name = VIETNAMESE_FOOD_NAMES.get(canonical_name, display_name)
            unit_label = item.get("unit_label_vi") or item.get("unit_label", "khẩu phần")
        else:
            display_name = display_name or (ref.food_name if ref else name)
            unit_label = item.get("unit_label", "serving")
        result.append({
            "food_name": display_name, "canonical_name": ref.food_name if ref else name,
            "ref_id": ref.id if ref else None, "portion_grams": grams, "unit_label": unit_label,
            "confidence": float(item.get("confidence", .85)), "source_type": "DB_MATCH" if ref else "AI_FALLBACK",
            "per_100g": {"kcal": ref.kcal_per_100g, "protein": ref.protein_100g, "carbs": ref.carbs_100g, "fat": ref.fat_100g} if ref else fallback,
            "estimated_kcal": nutrition["kcal"], "protein_g": nutrition["protein"], "carbs_g": nutrition["carbs"], "fat_g": nutrition["fat"],
        })
    return result, used_demo, fallback_reason


def suggest_meal_plan(db: Session, user_id: int, daily_target: float, start_date: date, force_demo: bool, language: str = "en"):
    """Return seven balanced days; live Gemini gracefully falls back to deterministic planning."""
    api_key, model = resolve_ai_credentials(db, user_id)
    used_demo = force_demo or not api_key
    items = None
    if not used_demo:
        try:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=AI_REQUEST_TIMEOUT_MS))
            language_instruction = "Write every food_name naturally in VIETNAMESE." if language == "vi" else "Write every food_name in ENGLISH."
            prompt = f"""Create a balanced 7-day meal plan starting {start_date.isoformat()} for {daily_target:.0f} kcal/day. {language_instruction}
Return JSON only as {{"items":[{{"day_offset":0,"meal_type":"breakfast|lunch|dinner|snack","food_name":str,"planned_grams":number,"planned_kcal":number,"protein_g":number,"carbs_g":number,"fat_g":number}}]}}.
Use four meals daily and target allocations 25%, 35%, 30%, 10%. Prefer common Vietnamese and international foods."""
            response = _generate_with_retry(client, model, prompt,
                types.GenerateContentConfig(response_mime_type="application/json"))
            items = json.loads(response.text).get("items", [])
        except Exception:
            used_demo = True
    if used_demo or not items:
        menu = ([
            ("breakfast", ["Yến mạch giàu đạm và quả mọng", "Bánh mì bơ trứng", "Sữa chua Hy Lạp, chuối và yến mạch"], .25),
            ("lunch", ["Cơm quinoa ức gà nướng", "Cơm gạo lứt cá hồi", "Cơm gà Việt Nam"], .35),
            ("dinner", ["Cá hồi, cơm và rau xanh", "Bò xào rau củ", "Cà ri đậu phụ rau củ"], .30),
            ("snack", ["Sữa chua Hy Lạp và chuối", "Trái cây và hạt hỗn hợp", "Sữa chua quả mọng"], .10),
        ] if language == "vi" else [
            ("breakfast", ["Protein oatmeal & berries", "Avocado egg toast", "Greek yogurt, banana & oats"], .25),
            ("lunch", ["Grilled chicken quinoa bowl", "Salmon brown rice bowl", "Vietnamese chicken rice"], .35),
            ("dinner", ["Salmon, rice & greens", "Beef vegetable stir fry", "Tofu vegetable curry"], .30),
            ("snack", ["Greek yogurt & banana", "Fruit and mixed nuts", "Yogurt berry cup"], .10),
        ])
        items = []
        for day_offset in range(7):
            for meal_type, names, share in menu:
                kcal = round(daily_target * share)
                items.append({"day_offset": day_offset, "meal_type": meal_type,
                    "food_name": names[day_offset % len(names)], "planned_grams": 120 if meal_type == "snack" else 350,
                    "planned_kcal": kcal, "protein_g": round(kcal * .30 / 4, 1),
                    "carbs_g": round(kcal * .45 / 4, 1), "fat_g": round(kcal * .25 / 9, 1)})
    return items, used_demo
