import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from google import genai
from google.genai import types


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import settings


SOURCE = ROOT / "docs" / "NutriVision_Final_Report_From_TOC.docx"
OUTPUT = ROOT / "docs" / "NutriVision_Bao_Cao_Tieng_Viet_Tu_Muc_Luc.docx"
CACHE_FILE = ROOT / "docs" / "report_vi_translations.json"


def iter_paragraphs(document):
    for paragraph in document.paragraphs:
        yield paragraph
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    yield paragraph


def is_code_paragraph(paragraph):
    return any((run.font.name or "").lower() == "consolas" for run in paragraph.runs)


def should_translate(paragraph):
    text = paragraph.text.strip()
    if not text:
        return False
    if paragraph.style and paragraph.style.name.startswith("TOC"):
        return False
    if is_code_paragraph(paragraph):
        return False
    if re.match(r"^\[\d+\]", text):
        return False
    if text.startswith("http://") or text.startswith("https://"):
        return False
    if text == "Vportion = V100 × (m / 100)":
        return False
    return bool(re.search(r"[A-Za-z]", text))


def load_cache():
    if CACHE_FILE.exists():
        return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    return {}


def save_cache(cache):
    CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")


def translate_batch(client, texts):
    payload = [{"id": index, "text": text} for index, text in enumerate(texts)]
    prompt = """You are translating a university final-project software engineering report from English to Vietnamese.
Translate every supplied text naturally, formally, and accurately.
Rules:
- Preserve all item IDs and return exactly one translation for every item.
- Preserve API routes, code identifiers, filenames, paths, commands, URLs, version numbers, formulas, abbreviations, and numeric values.
- Keep established technical terms in English in parentheses when useful, for example: sai số tuyệt đối trung bình (MAE).
- Do not add explanations, markdown, or new facts.
- Return JSON only in this schema: {"translations":[{"id":0,"text":"..."}]}.

Input:
""" + json.dumps(payload, ensure_ascii=False)
    last_error = None
    for attempt in range(4):
        try:
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=prompt,
                config=types.GenerateContentConfig(response_mime_type="application/json"),
            )
            parsed = json.loads(response.text)
            translated = {int(item["id"]): item["text"] for item in parsed["translations"]}
            if len(translated) != len(texts):
                raise ValueError(f"Expected {len(texts)} translations, received {len(translated)}")
            return [translated[index] for index in range(len(texts))]
        except Exception as exc:
            last_error = exc
            if attempt < 3:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Translation batch failed: {last_error}")


def replace_text(paragraph, translated, original):
    paragraph.text = translated
    if not paragraph.runs:
        return
    run = paragraph.runs[0]
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if original.startswith(("Figure ", "Table ")):
        run.italic = True
        run.font.size = Pt(10)


if not settings.gemini_api_key:
    raise RuntimeError("GEMINI_API_KEY is required to translate the report")
if not SOURCE.exists():
    raise FileNotFoundError(SOURCE)

doc = Document(SOURCE)
paragraphs = [p for p in iter_paragraphs(doc) if should_translate(p)]
unique_texts = list(dict.fromkeys(p.text.strip() for p in paragraphs))
cache = load_cache()
pending = [text for text in unique_texts if text not in cache]
print(f"Translatable unique blocks: {len(unique_texts)}")
print(f"Pending blocks: {len(pending)}")

# Character-aware batches keep structured responses comfortably below model limits.
batches = []
batch = []
batch_chars = 0
for text in pending:
    if batch and (len(batch) >= 48 or batch_chars + len(text) > 22000):
        batches.append(batch)
        batch = []
        batch_chars = 0
    batch.append(text)
    batch_chars += len(text)
if batch:
    batches.append(batch)


def run_batch(items):
    return items, translate_batch(genai.Client(api_key=settings.gemini_api_key), items)


completed = 0
with ThreadPoolExecutor(max_workers=3) as executor:
    futures = [executor.submit(run_batch, items) for items in batches]
    for future in as_completed(futures):
        items, translations = future.result()
        cache.update(dict(zip(items, translations)))
        save_cache(cache)
        completed += len(items)
        print(f"Translated {completed}/{len(pending)} pending blocks")

for paragraph in paragraphs:
    original = paragraph.text.strip()
    replace_text(paragraph, cache[original], original)

# Restore table-header contrast after replacing text runs.
for table in doc.tables:
    if not table.rows:
        continue
    for cell in table.rows[0].cells:
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                run.font.size = Pt(10)
                run.font.name = "Times New Roman"

# Mark Vietnamese as the proofing language for the primary styles.
for style_name in ("Normal", "Title", "Heading 1", "Heading 2", "Heading 3", "List Bullet", "List Bullet 2", "List Number"):
    style = doc.styles[style_name]
    rpr = style.element.get_or_add_rPr()
    lang = rpr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        rpr.append(lang)
    lang.set(qn("w:val"), "vi-VN")
    lang.set(qn("w:eastAsia"), "vi-VN")

doc.core_properties.title = "Báo cáo đồ án NutriVision AI"
doc.core_properties.subject = "Phát triển phần mềm ước tính calo thực phẩm sử dụng hình ảnh và thông tin khẩu phần"
doc.save(OUTPUT)
print(f"Created: {OUTPUT}")
