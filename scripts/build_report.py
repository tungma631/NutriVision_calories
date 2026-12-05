from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
OUTPUT = ROOT / "docs" / "NutriVision_Final_Report_From_TOC.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=90, start=90, bottom=90, end=90):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def add_field(paragraph, instruction, placeholder=""):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = placeholder
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    for node in (fld_begin, instr, fld_sep, text, fld_end):
        run._r.append(node)


def add_toc(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("TABLE OF CONTENTS")
    r.bold = True
    r.font.size = Pt(16)
    r.font.name = "Times New Roman"
    p.space_after = Pt(18)
    field_p = doc.add_paragraph()
    add_field(field_p, 'TOC \\o "1-3" \\h \\z \\u', "Right-click and select Update Field to generate the table of contents.")
    doc.add_paragraph("Note: Microsoft Word is configured to update all fields when this document is opened.").italic = True


def add_page_number(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(p, "PAGE", "1")


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.keep_with_next = True
    return p


def add_para(doc, text="", bold_prefix=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Cm(1)
    if bold_prefix and text.startswith(bold_prefix):
        p.add_run(bold_prefix).bold = True
        p.add_run(text[len(bold_prefix):])
    else:
        p.add_run(text)
    return p


def add_bullets(doc, items, level=0):
    for item in items:
        p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
        p.paragraph_format.left_indent = Cm(0.75 + level * 0.5)
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run(item)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run(item)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = True
    hdr = table.rows[0].cells
    for idx, heading in enumerate(headers):
        hdr[idx].text = str(heading)
        set_cell_shading(hdr[idx], "14A878")
        for run in hdr[idx].paragraphs[0].runs:
            run.font.color.rgb = RGBColor(255, 255, 255)
            run.bold = True
            run.font.size = Pt(10)
        hdr[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(hdr[idx])
    for row_idx, values in enumerate(rows):
        cells = table.add_row().cells
        for idx, value in enumerate(values):
            cells[idx].text = str(value)
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cells[idx])
            if row_idx % 2:
                set_cell_shading(cells[idx], "F2F7F5")
            for paragraph in cells[idx].paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                for run in paragraph.runs:
                    run.font.size = Pt(9.5)
                    run.font.name = "Times New Roman"
        if widths:
            for idx, width in enumerate(widths):
                cells[idx].width = Cm(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_caption(doc, text):
    p = doc.add_paragraph(text)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(9)
    for run in p.runs:
        run.italic = True
        run.font.size = Pt(10)
    return p


def add_figure(doc, filename, caption, width=6.4):
    path = ASSETS / filename
    if path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(path), width=Inches(width))
        add_caption(doc, caption)


def add_code(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.right_indent = Cm(0.8)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    set_cell = None
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(9)
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F2F4F7")
    pPr.append(shd)
    return p


def page_break(doc):
    doc.add_page_break()


doc = Document()
section = doc.sections[0]
section.top_margin = Cm(2.2)
section.bottom_margin = Cm(2.0)
section.left_margin = Cm(2.8)
section.right_margin = Cm(2.0)
add_page_number(section)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Times New Roman"
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.font.size = Pt(13)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)

for name, size, color in (("Title", 18, "0A6F50"), ("Heading 1", 16, "0A6F50"), ("Heading 2", 14, "10213D"), ("Heading 3", 13, "10213D")):
    style = styles[name]
    style.font.name = "Times New Roman"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.font.size = Pt(size)
    style.font.bold = True
    style.font.color.rgb = RGBColor.from_string(color)

for list_name in ("List Bullet", "List Bullet 2", "List Number"):
    styles[list_name].font.name = "Times New Roman"
    styles[list_name].font.size = Pt(13)

settings = doc.settings._element
update = OxmlElement("w:updateFields")
update.set(qn("w:val"), "true")
settings.append(update)

# Front matter starts at the requested table of contents; the cover page is intentionally omitted.
add_toc(doc)
page_break(doc)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("LIST OF FIGURES")
r.bold = True
r.font.size = Pt(16)
add_bullets(doc, [
    "Figure 3.1. NutriVision AI three-layer architecture.",
    "Figure 3.2. Meal analysis and persistence workflow.",
    "Figure 4.1. Entity–relationship overview.",
    "Figure 5.1. Nutrition overview dashboard.",
    "Figure 5.2. AI food calorie estimator interface.",
    "Figure 5.3. Day, week and month meal planner.",
    "Figure 5.4. Searchable meal history.",
    "Figure 6.1. Accuracy evaluation and profile interface.",
])

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("LIST OF TABLES")
r.bold = True
r.font.size = Pt(16)
add_bullets(doc, [
    "Table 2.1. Functional requirements.",
    "Table 2.2. Non-functional requirements.",
    "Table 2.3. Principal use cases.",
    "Table 3.1. Technology stack.",
    "Table 3.2. Main API groups.",
    "Table 4.1. Database entities.",
    "Table 6.1. Functional and validation test cases.",
    "Table 6.2. Reference calorie benchmark.",
    "Table A.1. API endpoint catalogue.",
])

add_heading(doc, "ABBREVIATIONS", 1)
add_table(doc, ["Abbreviation", "Meaning"], [
    ("AI", "Artificial Intelligence"),
    ("API", "Application Programming Interface"),
    ("BMR", "Basal Metabolic Rate"),
    ("CSV", "Comma-Separated Values"),
    ("DB", "Database"),
    ("ERD", "Entity–Relationship Diagram"),
    ("JSON", "JavaScript Object Notation"),
    ("MAE", "Mean Absolute Error"),
    ("MPE", "Mean Percentage Error"),
    ("NIN", "National Institute of Nutrition, Vietnam"),
    ("ORM", "Object–Relational Mapping"),
    ("TDEE", "Total Daily Energy Expenditure"),
    ("UI", "User Interface"),
    ("USDA", "United States Department of Agriculture"),
])
page_break(doc)

# Chapter 1
add_heading(doc, "1. INTRODUCTION", 1)
add_heading(doc, "1.1 Background", 2)
add_para(doc, "Daily energy intake is a major component of weight management and general nutritional awareness. Conventional calorie tracking requires users to search for every food, choose an appropriate database entry, estimate the consumed mass, and manually calculate the meal total. This multi-step process is time-consuming and can discourage consistent recording. Images provide a more natural input method because a user normally has a mobile phone available at mealtime; however, an image alone does not reliably reveal ingredient mass, cooking oil, sauces, or food hidden below visible components.")
add_para(doc, "This project develops NutriVision AI, a Python-backed web application that combines food images with editable portion information. Google Gemini is used to propose food names and portions, while deterministic Python services match recognized foods against a local nutrition database and calculate energy and macronutrients. Users remain in control: every detected item can be confirmed, renamed, resized, added, or removed before saving. The application also supports meal planning, progress tracking, history retrieval, reference evaluation, and Vietnamese/English interfaces.")

add_heading(doc, "1.2 Problem Statement", 2)
add_para(doc, "Many existing calorie tools depend on manual text entry, while purely image-based estimates can appear precise without explaining uncertainty. The target problem is therefore not only food recognition, but the creation of a complete and reproducible workflow that transforms a meal photograph and portion information into an understandable, editable, and persistent nutritional record. The solution must remain usable during an external AI outage and must calculate saved values on the server instead of trusting browser-generated totals.")

add_heading(doc, "1.3 Project Objectives", 2)
add_bullets(doc, [
    "Accept common food-image formats and optional portion descriptions through a responsive web interface.",
    "Identify visible foods using Gemini structured output and provide an offline demonstration fallback.",
    "Allow the user to confirm and correct each detected food and portion before persistence.",
    "Calculate kcal, protein, carbohydrate, and fat from documented per-100-gram reference values.",
    "Store meal records reliably in SQLite and support retrieval, filtering, editing, deletion, and CSV export.",
    "Generate meal plans and convert completed plan items into actual meal records.",
    "Display daily, weekly, and monthly progress against personalized calorie and macro targets.",
    "Provide a repeatable reference benchmark and automated tests for normal, boundary, and error cases.",
    "Run locally without Node.js, a frontend compiler, or a permanent Internet connection for Demo Mode.",
])

add_heading(doc, "1.4 Target Users", 2)
add_para(doc, "The primary users are university students and adults who want a lightweight personal nutrition tracker without performing manual calorie arithmetic. A secondary user is the examiner or developer who needs a deterministic demonstration environment, traceable calculation rules, and a reproducible installation process. NutriVision is an educational decision-support application; it is not a medical device and does not replace advice from a registered dietitian or physician.")

add_heading(doc, "1.5 Project Scope and Boundaries", 2)
add_para(doc, "The implemented scope includes a single local profile, image upload, AI-assisted food detection, portion adjustment, nutrition calculation, meal history, planning, body-weight logging, progress charts, CSV export, accuracy benchmarking, and English/Vietnamese language switching. Data is stored locally in one SQLite file. Authentication, multi-user cloud synchronization, medical diagnosis, barcode scanning, and automatic ingredient separation for complex mixed dishes are outside the approved scope. Deployment to a public server is optional because the assessment requires a reproducible local installation rather than Internet hosting.")

add_heading(doc, "1.6 Inputs and Expected Outputs", 2)
add_para(doc, "The main inputs are a JPG, PNG, or WEBP meal photograph; meal type; date; optional portion hint; confirmed food names; portion grams; profile measurements; weight logs; and planner dates. The main outputs are detected food candidates, confidence values, nutrition-source labels, kcal and macronutrient estimates, saved meal history, charts, meal plans, TDEE-based goals, CSV exports, and benchmark error measures. All numerical nutrition outputs state their units as kcal or grams.")

# Chapter 2
add_heading(doc, "2. REQUIREMENTS ANALYSIS", 1)
add_heading(doc, "2.1 Functional Requirements", 2)
functional_rows = [
    ("FR-01", "Upload image", "The system shall accept JPG, JPEG, PNG, and WEBP images up to 5 MB."),
    ("FR-02", "Preprocess image", "The server shall verify, convert to RGB, resize to at most 1600 × 1600, and save a compressed JPEG."),
    ("FR-03", "Detect foods", "The system shall request structured food and portion estimates from Gemini."),
    ("FR-04", "Offline fallback", "Demo Mode shall return deterministic results when enabled or when Gemini is unavailable."),
    ("FR-05", "Confirm foods", "Users shall edit names, portions, units, add items, or remove items before saving."),
    ("FR-06", "Calculate nutrition", "The server shall calculate kcal and macros using per-100-gram values and portion mass."),
    ("FR-07", "Persist meal", "A confirmed meal and its items shall be saved to SQLite and remain after restart."),
    ("FR-08", "Manage history", "Users shall search, filter, view, edit, and delete saved meals."),
    ("FR-09", "Export records", "The system shall export meal history as UTF-8 CSV with explicit units."),
    ("FR-10", "Display progress", "The dashboard shall show consumed/remaining kcal, macros, streak, and weight trend."),
    ("FR-11", "Switch period", "Charts shall support day, week, and month periods."),
    ("FR-12", "Plan meals", "The system shall display daily, weekly, and monthly plans and create a seven-day suggestion."),
    ("FR-13", "Complete plan", "Mark as Eaten shall create a persisted meal and mark the plan item complete."),
    ("FR-14", "Personalize targets", "The profile shall calculate BMR, TDEE, calorie target, and macro targets."),
    ("FR-15", "Evaluate", "The application shall calculate absolute error, percentage error, MAE, and MPE for reference cases."),
    ("FR-16", "Language", "The interface and AI-generated food names shall support English and Vietnamese."),
    ("FR-17", "Feedback", "Asynchronous actions shall show loading states, toasts, and understandable error messages."),
    ("FR-18", "Safe deletion", "The application shall require explicit confirmation before deleting a meal."),
]
add_table(doc, ["ID", "Requirement", "Acceptance statement"], functional_rows, [2, 3.4, 11.5])
add_caption(doc, "Table 2.1. Functional requirements")

add_heading(doc, "2.2 Non-Functional Requirements", 2)
nfr_rows = [
    ("NFR-01", "Usability", "Consistent navigation, clear labels, readable results, responsive layout, and feedback for processing."),
    ("NFR-02", "Reliability", "AI failures shall not prevent demonstration; deterministic fallback remains available."),
    ("NFR-03", "Data integrity", "Foreign keys, server-side recalculation, validation, and transaction-based persistence shall be used."),
    ("NFR-04", "Security", "Secrets shall be loaded from .env, never committed or included in the submission ZIP."),
    ("NFR-05", "Maintainability", "Routers, services, models, templates, static assets, and tests shall be separated."),
    ("NFR-06", "Portability", "The project shall run with Python 3.11+ on a local machine without Node.js."),
    ("NFR-07", "Performance", "Images shall be resized before AI transmission; browser requests shall be asynchronous."),
    ("NFR-08", "Compatibility", "The interface shall work in current Chromium, Firefox, and Edge browsers."),
    ("NFR-09", "Auditability", "Nutrition source type and AI confidence shall be preserved with meal items."),
    ("NFR-10", "Privacy", "Uploaded images and health-profile values remain on the local installation except image bytes sent to Gemini when live mode is used."),
]
add_table(doc, ["ID", "Quality", "Requirement"], nfr_rows, [2, 3, 12])
add_caption(doc, "Table 2.2. Non-functional requirements")

add_heading(doc, "2.3 Principal Use Cases", 2)
use_rows = [
    ("UC-01", "Analyze a meal", "User", "Select image and details", "Detected editable food list and nutrition totals"),
    ("UC-02", "Save confirmed meal", "User", "At least one valid food item", "Meal and items stored in SQLite"),
    ("UC-03", "Retrieve history", "User", "Saved meals exist", "Filtered records and detailed nutrition"),
    ("UC-04", "Edit or delete meal", "User", "Meal selected", "Updated totals or confirmed removal"),
    ("UC-05", "Generate plan", "User", "Profile target available", "Seven days × four meals saved"),
    ("UC-06", "Mark plan as eaten", "User", "Incomplete plan item", "Meal record created and plan completed"),
    ("UC-07", "Update profile", "User", "Valid body data", "Recalculated BMR, TDEE, kcal and macro goals"),
    ("UC-08", "Run benchmark", "Examiner", "Reference cases initialized", "Per-case error, MAE and MPE"),
]
add_table(doc, ["ID", "Use case", "Actor", "Precondition", "Result"], use_rows, [1.5, 3.3, 2.2, 5, 6])
add_caption(doc, "Table 2.3. Principal use cases")

add_heading(doc, "2.4 Assumptions and Constraints", 2)
add_bullets(doc, [
    "A portion hint or user correction is more reliable than image-only mass estimation.",
    "Nutrition references describe representative cooked or ready-to-eat foods and cannot model every recipe.",
    "A single-device, single-profile workflow is sufficient for the approved university-project scope.",
    "Live Gemini analysis requires a valid API key and Internet connectivity; Demo Mode does not.",
    "The local database is not encrypted, so the project should not store sensitive clinical information.",
    "The interface reports estimates, not laboratory measurements or medical prescriptions.",
])

# Chapter 3
add_heading(doc, "3. SYSTEM DESIGN", 1)
add_heading(doc, "3.1 Overall Architecture", 2)
add_para(doc, "NutriVision follows a three-layer web architecture. The presentation layer is rendered by Jinja2 and enhanced by Vanilla JavaScript. The application layer contains FastAPI endpoints, Pydantic request validation, and domain services. The data layer uses SQLAlchemy to persist entities in SQLite and stores compressed upload files under the static directory. This separation allows interface changes, calculation rules, and storage logic to evolve independently.")
add_figure(doc, "architecture.png", "Figure 3.1. NutriVision AI three-layer architecture", 6.5)

add_heading(doc, "3.2 Technology Stack", 2)
tech_rows = [
    ("Python 3.11+", "Primary application and business logic"),
    ("FastAPI 0.115.6", "HTML routes, JSON APIs, validation integration, and OpenAPI support"),
    ("SQLAlchemy 2.0.36", "ORM models, relationships, queries, and transaction handling"),
    ("SQLite", "Single-file persistent local database"),
    ("Pydantic 2.10.4", "Typed request validation and boundary enforcement"),
    ("Jinja2 3.1.5", "Server-rendered templates and shared layout"),
    ("Pillow 11.1.0", "Image validation, conversion, resizing, and compression"),
    ("google-genai 1.0.0", "Gemini multimodal requests with structured JSON output"),
    ("HTML5/CSS3/JavaScript", "Build-free responsive client interface"),
    ("Chart.js", "Day, week, month, and weight visualizations"),
    ("pytest/httpx", "Automated service and API tests"),
]
add_table(doc, ["Technology", "Role"], tech_rows, [5, 12])
add_caption(doc, "Table 3.1. Technology stack")

add_heading(doc, "3.3 Module Design", 2)
add_bullets(doc, [
    "app/routers/pages.py renders the five Jinja2 pages.",
    "app/routers/api_meals.py handles image analysis, meal CRUD, search, dashboard data, references, and export.",
    "app/routers/api_planner.py manages weekly plans, AI suggestions, day copying, and Mark as Eaten.",
    "app/routers/api_profile.py manages profile fields, TDEE targets, weight logs, and Demo Mode.",
    "app/routers/api_evaluation.py exposes the reference benchmark.",
    "app/services/gemini_service.py owns AI prompts, retry logic, bilingual output, and deterministic fallback.",
    "app/services/nutrition_service.py owns reference matching and nutrition/TDEE calculations.",
    "app/models.py defines database entities; app/seed.py provides representative initialization data.",
    "app/templates and app/static implement the build-free presentation layer.",
])

add_heading(doc, "3.4 Main Processing Workflow", 2)
add_para(doc, "The meal workflow treats AI output as a proposal rather than final truth. The image is validated and normalized first. Gemini or Demo Mode returns candidate foods, which are matched to canonical nutrition references. The browser presents the result for confirmation. On save, the server repeats all nutritional arithmetic and commits the meal with its items. This design prevents modified client totals from corrupting stored data.")
add_figure(doc, "workflow.png", "Figure 3.2. Meal analysis and persistence workflow", 6.5)

add_heading(doc, "3.5 API Design", 2)
api_groups = [
    ("/api/meals", "Analyze images; create, list, retrieve, update, and delete meals; dashboard; CSV export"),
    ("/api/planner", "Retrieve plans, create seven-day suggestions, copy a day, mark a plan item as eaten"),
    ("/api/profile", "Read/update profile, log weight, and persist Demo Mode"),
    ("/api/evaluation", "Read or run the reference calorie benchmark"),
]
add_table(doc, ["Route group", "Responsibility"], api_groups, [5, 12])
add_caption(doc, "Table 3.2. Main API groups")
add_para(doc, "Multipart form data is used for image upload. JSON is used for structured application commands, and CSV is used for portable history export. FastAPI automatically returns validation status 422 for structurally invalid JSON requests, while domain-specific image errors return status 400 with a readable explanation.")

# Chapter 4
add_heading(doc, "4. DATA DESIGN AND STORAGE", 1)
add_heading(doc, "4.1 Database Overview", 2)
add_para(doc, "The database is stored in data/nutrivision.db. Schema creation and idempotent seed initialization occur during application startup and can also be executed through scripts/init_db.py. SQLite foreign-key checking is enabled for every connection. The current reference catalogue contains more than one hundred common foods and Vietnamese dishes.")
add_figure(doc, "erd.png", "Figure 4.1. Entity–relationship overview", 6.5)

add_heading(doc, "4.2 Entity Dictionary", 2)
entity_rows = [
    ("user_profile", "One local profile", "id", "Body data, activity, goal, calorie and macro targets"),
    ("nutrition_reference", "Per-100-g reference catalogue", "id", "Unique food name, aliases, values, unit, source"),
    ("meals", "Meal header and totals", "id", "Date, type, image, note, kcal and macro totals"),
    ("meal_items", "Detected/confirmed meal foods", "id", "meal_id, optional ref_id, portion, nutrients, source, confidence"),
    ("meal_plans", "Planned food entries", "id", "Date, meal type, nutrition, completion status"),
    ("weight_logs", "Daily body-weight record", "id", "Unique date and weight in kg"),
    ("reference_cases", "Benchmark cases", "id", "Reference kcal, estimate, absolute and percentage error"),
    ("app_settings", "Small persistent preferences", "key", "String value, currently Demo Mode"),
]
add_table(doc, ["Table", "Purpose", "Primary key", "Important fields"], entity_rows, [3.4, 4, 2, 8])
add_caption(doc, "Table 4.1. Database entities")

add_heading(doc, "4.3 Relationships and Integrity Rules", 2)
add_bullets(doc, [
    "One Meal owns one or more MealItem rows. Deleting a meal cascades to its items.",
    "MealItem.ref_id and MealPlan.ref_id optionally reference NutritionReference.",
    "NutritionReference.food_name and WeightLog.log_date are unique.",
    "Meal type is restricted to breakfast, lunch, dinner, or snack at the API boundary.",
    "Portion mass must be greater than 0 g and no greater than 5000 g.",
    "Confidence is restricted to the inclusive range 0–1.",
    "Profile age, height, body weight, target weight, activity, and goal are validated before calculation.",
    "Stored meal totals are derived from stored items, not submitted total fields.",
])

add_heading(doc, "4.4 Nutrition Data and Initialization", 2)
add_para(doc, "Seed records identify their source as USDA FoodData Central or Vietnam NIN. Each reference includes kcal, protein, carbohydrate, and fat per 100 g, a default unit, and grams per unit. These values are sufficient for deterministic calculation and offline demonstration. For the final academic submission, the bibliography should preserve the exact source URL, access date, and—where available—the FoodData Central record identifier for every evaluated item. The database file may be initialized by running the supplied script; representative meals, plans, weight logs, and reference cases are inserted only when their corresponding tables are empty.")

add_heading(doc, "4.5 Persistence and Recovery", 2)
add_para(doc, "SQLite commits occur after create, update, delete, profile, planner, and benchmark operations. Because the database resides outside the Python process, records remain after Uvicorn restarts. The examiner can reproduce a clean environment by removing only the generated database file and running the initialization script again. Uploaded meal images are stored separately from relational records, and their relative paths are saved in Meal.image_path.")

# Chapter 5
add_heading(doc, "5. IMPLEMENTATION", 1)
add_heading(doc, "5.1 Image Validation and Preprocessing", 2)
add_para(doc, "The analyze endpoint checks the filename extension against JPG, JPEG, PNG, and WEBP, reads the body once, rejects an empty file, and rejects content above 5 MB. Pillow verifies the file structure before the image is reopened, converted to RGB, resized with aspect ratio preserved to a maximum dimension of 1600 pixels, and encoded as an optimized JPEG at quality 86. A UUID-derived filename prevents ordinary collisions.")

add_heading(doc, "5.2 Gemini Analysis and Demo Mode", 2)
add_para(doc, "In live mode, the google-genai SDK sends the processed image with a prompt requiring JSON output. Each candidate contains a canonical food name, a localized display name, suggested grams, unit label, confidence, and fallback per-100-gram nutrition. Temporary 429 and 503 failures are retried with increasing delays. If no API key is configured, Demo Mode is enabled, or the live request fails, deterministic sample candidates are returned. This gives the examiner a reproducible demonstration without depending on network availability or external quota.")
add_para(doc, "The interface language is included in analysis and planner requests. Vietnamese mode requests Vietnamese display names while retaining an English canonical name for reference matching. A local mapping prevents common recognized foods from reverting to English when Gemini omits or repeats the display-name field.")

add_heading(doc, "5.3 Food Matching and Nutrition Calculation", 2)
add_para(doc, "The matcher first searches for a case-insensitive exact food-name or alias match. If none is found, it compares meaningful words against the reference name and alias text. Matched foods use database values and are labelled DB_MATCH; unmatched foods use the AI-provided fallback and are labelled AI_FALLBACK. This label is visible to the user and can be used as a history filter.")
add_para(doc, "For a nutrient value V100 expressed per 100 g and a confirmed mass m in grams, the estimate is:")
eq = doc.add_paragraph()
eq.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = eq.add_run("Vportion = V100 × (m / 100)")
run.bold = True
run.font.size = Pt(14)
add_para(doc, "The formula is applied independently to kcal, protein, carbohydrate, and fat. Results are rounded to one decimal place. For example, 150 g of cooked white rice at 130 kcal/100 g gives 130 × 1.5 = 195 kcal. Portion buttons provide immediate browser feedback, but the same calculation is repeated by Python before database commit.")

add_heading(doc, "5.4 Personal Energy and Macro Targets", 2)
add_para(doc, "BMR is calculated using the Mifflin–St Jeor equations. For males, BMR = 10W + 6.25H − 5A + 5; for females, the final constant is −161. W is body weight in kilograms, H is height in centimetres, and A is age in years. TDEE equals BMR multiplied by the activity factor: 1.2 sedentary, 1.375 light, 1.55 moderate, or 1.725 active. The selected goal then adjusts the target by −400 kcal for weight loss, 0 for maintenance, or +350 kcal for gain, with a minimum target of 1200 kcal/day. Macro targets allocate 30% of energy to protein, 45% to carbohydrate, and 25% to fat using 4, 4, and 9 kcal per gram respectively.")

add_heading(doc, "5.5 Meal Planning and Progress Tracking", 2)
add_para(doc, "The planner supports three views. The daily view allocates 25% of the target to breakfast, 35% to lunch, 30% to dinner, and 10% to snacks. The weekly view displays Monday through Sunday with per-day planned totals. The monthly view compares logged kcal with the personal target and assigns status colors. Gemini can generate twenty-eight plan items for seven days and four meal types; Demo Mode produces deterministic balanced names and macro estimates. Mark as Eaten creates a Meal and MealItem and marks the corresponding plan row complete within one database commit.")

add_heading(doc, "5.6 User Interface", 2)
add_para(doc, "The base template contains the fixed sidebar, active navigation, API/Demo status card, language selector, daily target widget, toast container, and reusable confirmation dialog. Five child templates render the dashboard, meal scanner, planner, history, and evaluation/profile screens. Styling is pure CSS using variables, grid, flexbox, responsive media queries, rounded cards, and consistent status colors. Lucide icons and Chart.js are loaded from CDNs; no frontend build step is required.")
add_figure(doc, "dashboard.png", "Figure 5.1. Nutrition overview dashboard", 6.5)
add_figure(doc, "scan.png", "Figure 5.2. AI food calorie estimator interface", 6.5)
add_figure(doc, "planner.png", "Figure 5.3. Day, week and month meal planner", 6.5)
add_figure(doc, "history.png", "Figure 5.4. Searchable meal history", 6.5)

add_heading(doc, "5.7 Feedback, Errors, and Destructive Actions", 2)
add_para(doc, "Fetch requests pass through a shared helper that parses JSON errors and raises readable messages. Buttons display busy labels during analysis, save, planner generation, copy, benchmark, and profile operations. Success and error toasts provide non-blocking feedback. Meal deletion uses an HTML dialog that explains the permanent effect and requires a separate confirmation action. These mechanisms allow the main workflow to be completed without editing source code or reading server logs.")

# Chapter 6
add_heading(doc, "6. TESTING AND EVALUATION", 1)
add_heading(doc, "6.1 Test Strategy", 2)
add_para(doc, "Testing combines automated API tests, calculation tests, reference benchmarking, and manual interface inspection. Automated tests use FastAPI TestClient and an isolated SQLite database so that production records are not modified. The suite covers all HTML pages, image analysis in Demo Mode, Vietnamese output, meal persistence, CSV export, validation errors, TDEE boundaries, portion boundaries, the reference catalogue, planner generation, day copying, and Mark as Eaten.")
add_code(doc, "Command: pytest -q\nObserved result: 6 passed, 1 deprecation warning\nExecution date: 05 December 2026")

add_heading(doc, "6.2 Functional and Validation Test Cases", 2)
test_rows = [
    ("TC-01", "Open five main pages", "GET /, /scan, /planner, /history, /evaluation", "HTTP 200", "HTTP 200", "PASS"),
    ("TC-02", "Analyze valid PNG", "32 × 32 PNG, Demo Mode", "Detected item list", "Items and date returned", "PASS"),
    ("TC-03", "Reject invalid image type", "Text file named bad.txt", "HTTP 400", "HTTP 400", "PASS"),
    ("TC-04", "Reject negative portion", "portion_grams = -50", "HTTP 422", "HTTP 422", "PASS"),
    ("TC-05", "Reject empty meal", "items = []", "HTTP 422", "HTTP 422", "PASS"),
    ("TC-06", "Minimum portion", "1 g white rice", "1.3 kcal", "1.3 kcal", "PASS"),
    ("TC-07", "Maximum portion", "5000 g white rice", "6500 kcal", "6500 kcal", "PASS"),
    ("TC-08", "Reject invalid profile", "age = 200", "HTTP 422", "HTTP 422", "PASS"),
    ("TC-09", "Save database-matched meal", "150 g white rice", "195 kcal and persisted", "195 kcal and retrieved", "PASS"),
    ("TC-10", "Export history", "GET /api/meals/export", "CSV with kcal column", "UTF-8 CSV returned", "PASS"),
    ("TC-11", "Vietnamese analysis", "language = vi", "Vietnamese food name", "Ức gà nướng", "PASS"),
    ("TC-12", "Generate weekly plan", "Start date Monday", "28 plan items", "28 plan items", "PASS"),
    ("TC-13", "Copy plan day", "Monday to Tuesday", "4 copied entries", "4 copied entries", "PASS"),
    ("TC-14", "Mark planned meal eaten", "Incomplete plan ID", "Meal created; complete", "ok = true", "PASS"),
    ("TC-15", "Exact daily target", "Fallback item fills calorie gap", "Remaining = 0", "Remaining = 0", "PASS"),
]
add_table(doc, ["ID", "Scenario", "Input", "Expected", "Actual", "Status"], test_rows, [1.4, 3.2, 4.2, 3.4, 3.4, 1.6])
add_caption(doc, "Table 6.1. Functional and validation test cases")

add_heading(doc, "6.3 Reference Calorie Benchmark", 2)
add_para(doc, "Ten reference cases compare deterministic software calculations with prepared kcal values. Absolute error for case i is |Ei − Ri|, where Ei is the software estimate and Ri is the reference. Percentage error is the absolute error divided by Ri and multiplied by 100. MAE is the arithmetic mean of absolute errors, and the reported mean percentage error is the arithmetic mean of case percentage errors.")
benchmark_rows = [
    ("REF-01", "Steamed White Rice", "150 g", "195.0", "195.0", "0.0", "0.0%"),
    ("REF-02", "Boiled Eggs (2 pcs)", "100 g", "155.0", "155.0", "0.0", "0.0%"),
    ("REF-03", "Beef Pho Bowl", "520 g", "610.0", "608.4", "1.6", "0.3%"),
    ("REF-04", "Grilled Chicken Breast", "180 g", "297.0", "297.0", "0.0", "0.0%"),
    ("REF-05", "Avocado Toast", "210 g", "385.0", "384.3", "0.7", "0.2%"),
    ("REF-06", "Rolled Oats", "60 g", "233.0", "233.4", "0.4", "0.2%"),
    ("REF-07", "Salmon Fillet", "170 g", "354.0", "353.6", "0.4", "0.1%"),
    ("REF-08", "Greek Yogurt", "170 g", "165.0", "164.9", "0.1", "0.1%"),
    ("REF-09", "Banana", "118 g", "105.0", "105.0", "0.0", "0.0%"),
    ("REF-10", "Steamed Broccoli", "100 g", "35.0", "35.0", "0.0", "0.0%"),
]
add_table(doc, ["Case", "Food", "Portion", "Reference kcal", "Estimated kcal", "Abs. error", "Error"], benchmark_rows, [1.5, 4.1, 2, 2.5, 2.5, 2.2, 1.8])
add_caption(doc, "Table 6.2. Reference calorie benchmark")
add_para(doc, "The benchmark result is MAE = 0.3 kcal and mean percentage error = 0.1%. These very small values demonstrate calculation consistency and rounding behavior for known food names and known masses. They must not be interpreted as the accuracy of image recognition. The current benchmark bypasses the vision stage by supplying the expected food name and portion to the nutrition calculator. A complete future evaluation should use a labelled image set and separately report recognition accuracy, portion error, and end-to-end kcal error.")
add_figure(doc, "evaluation.png", "Figure 6.1. Accuracy evaluation and profile interface", 6.5)

add_heading(doc, "6.4 Manual Interface Verification", 2)
add_para(doc, "Each page was loaded through a running Uvicorn instance at 127.0.0.1:8000 using a Chromium browser. The navigation shell, responsive cards, forms, charts, dialogs, and static assets rendered without a frontend build process. Search and filter controls issue asynchronous requests, and the browser console showed no project JavaScript exceptions during the verified page loads. Screenshot evidence is included in Chapter 5 and Figure 6.1.")

add_heading(doc, "6.5 Known Defects and Test Limitations", 2)
add_bullets(doc, [
    "Automated tests intentionally use Demo Mode and therefore do not consume Gemini quota or measure live-model variability.",
    "The current benchmark validates the deterministic nutrition formula, not food-recognition accuracy.",
    "Complex mixed dishes may map to one representative database entry instead of a full recipe decomposition.",
    "CDN-provided icons and charts require Internet access unless their scripts are downloaded for a fully offline package.",
    "There is one non-blocking TestClient deprecation warning from the current Starlette/AnyIO combination.",
    "Browser automation covers rendering but does not yet provide a complete accessibility or cross-browser certification.",
])

# Chapter 7
add_heading(doc, "7. INSTALLATION AND USER GUIDE", 1)
add_heading(doc, "7.1 Prerequisites", 2)
add_bullets(doc, [
    "Windows, macOS, or Linux with Python 3.11 or later.",
    "A current web browser.",
    "Internet access and a Gemini API key only for live AI analysis; Demo Mode works without them.",
    "Approximately 200 MB of free space for the virtual environment, database, and uploaded images.",
])

add_heading(doc, "7.2 Installation", 2)
add_para(doc, "Open a terminal in the NutriVision project directory and execute the following commands. On systems where Python is invoked as python3, replace python accordingly.")
add_code(doc, "python -m venv .venv\n.venv\\Scripts\\Activate.ps1\npip install -r requirements.txt\nCopy-Item .env.example .env\npython scripts/init_db.py")
add_para(doc, "For macOS or Linux, activate the environment with source .venv/bin/activate and copy the configuration with cp .env.example .env. To enable Gemini, edit .env and assign GEMINI_API_KEY. The key must never be committed or included in the submission archive.")

add_heading(doc, "7.3 Launch", 2)
add_code(doc, "uvicorn app.main:app --reload")
add_para(doc, "Open http://127.0.0.1:8000 in a browser. Stop the development server with Ctrl+C. SQLite data remains in data/nutrivision.db and is available the next time the application starts.")

add_heading(doc, "7.4 Analyze and Save a Meal", 2)
add_numbered(doc, [
    "Select Scan Meal in the sidebar.",
    "Choose or drag a JPG, PNG, or WEBP image into the upload panel.",
    "Select the meal type and date, and optionally describe the portion.",
    "Select Analyze with Gemini AI. Wait for the three progress stages to complete.",
    "Review every detected food. Correct names, adjust grams with the input or plus/minus buttons, change a unit, add an omitted food, or remove an incorrect food.",
    "Check the displayed kcal and macro total, then select Confirm & Save Meal.",
    "Open Dashboard or Meal History to verify that the persisted record is included.",
])

add_heading(doc, "7.5 Manage Meal History", 2)
add_numbered(doc, [
    "Open Meal History.",
    "Search by food name or filter by date, meal type, and nutrition source.",
    "Use the eye button to open a record, edit portions, and save recalculated values.",
    "Use the trash button to request deletion, review the warning, and explicitly confirm.",
    "Select Export CSV when an external copy of all meal items is required.",
])

add_heading(doc, "7.6 Plan Meals", 2)
add_numbered(doc, [
    "Open Meal Planner and select the Daily, Weekly, or Monthly view.",
    "Select Generate Plan to create seven days of suggestions from the personal target.",
    "Use Copy Day to copy all planned meals to another date; existing target-date entries are replaced after submission.",
    "Select Mark as Eaten on a completed meal. The plan changes status and a real meal record is added to history.",
])

add_heading(doc, "7.7 Update Profile and Evaluate", 2)
add_numbered(doc, [
    "Open Evaluation & Profile.",
    "Edit age, gender, height, current weight, target weight, activity, and goal. Save to recalculate BMR, TDEE, and targets.",
    "Select Run All Benchmarks to populate the ten reference cases and summary errors.",
    "Return to Dashboard and use Log Weight to add or update the current day's weight.",
])

add_heading(doc, "7.8 Language and Demo Mode", 2)
add_para(doc, "Use the Language selector in the sidebar to switch between English and Vietnamese. The chosen language is saved in browser storage and is also sent to AI analysis and planner requests. Demo Mode is persisted in SQLite. Turn it on before an offline examination demonstration to guarantee deterministic output; turn it off to request live Gemini analysis. If live analysis fails, the server automatically returns fallback results and the response identifies Demo Mode.")

add_heading(doc, "7.9 Troubleshooting", 2)
trouble_rows = [
    ("Port 8000 is already in use", "Stop the previous Uvicorn process or launch with --port 8001."),
    ("Gemini unavailable or quota exceeded", "Enable Demo Mode or verify the API key, model name, Internet connection, and quota."),
    ("Image rejected", "Use JPG/PNG/WEBP below 5 MB and confirm that the file opens in an image viewer."),
    ("Database needs a clean reset", "Back up required data, remove data/nutrivision.db, then run python scripts/init_db.py."),
    ("Old JavaScript still visible", "Reload the page; versioned script URLs are used to avoid stale browser cache."),
    ("Charts or icons unavailable offline", "Reconnect to the Internet or package local Chart.js and Lucide files before the examination."),
]
add_table(doc, ["Problem", "Resolution"], trouble_rows, [6, 11])

# Chapter 8
add_heading(doc, "8. LIMITATIONS AND FUTURE DEVELOPMENT", 1)
add_heading(doc, "8.1 Current Limitations", 2)
add_bullets(doc, [
    "A two-dimensional image cannot directly reveal food mass, oil, sugar, sauces, recipe ratios, or occluded ingredients.",
    "Gemini output can vary with camera angle, lighting, prompt interpretation, service version, and quota conditions.",
    "The nutrition catalogue contains representative values rather than every brand, recipe, and cooking method.",
    "Food matching uses names and aliases, so ambiguous or very short names can select an imperfect reference.",
    "The benchmark currently measures calculation consistency and is not an end-to-end vision evaluation.",
    "The project provides one local profile and does not implement authentication, authorization, or cloud backup.",
    "SQLite and uploaded files are not encrypted at rest.",
    "Some dynamically generated English labels may require additional localization entries when new features are added.",
])

add_heading(doc, "8.2 Proposed Improvements", 2)
add_bullets(doc, [
    "Create a consented image dataset with measured portions and independently verified calories.",
    "Report recognition precision/recall, portion MAE in grams, calorie MAE, and percentage error separately.",
    "Add scale-reference support, such as a standard plate diameter or fiducial marker, to improve portion estimation.",
    "Store exact USDA FoodData Central identifiers and source-version metadata for every reference record.",
    "Add recipe decomposition for common mixed dishes and editable ingredient-level estimates.",
    "Package Chart.js and Lucide locally for a completely offline examination build.",
    "Add user accounts only if future scope requires multi-user deployment, with password hashing and authorization.",
    "Add database migration tooling, backup/restore, accessibility testing, and browser end-to-end tests.",
    "Consider a Progressive Web App or mobile client while preserving the Python API and deterministic calculations.",
])

# Chapter 9
add_heading(doc, "9. CONCLUSION", 1)
add_para(doc, "NutriVision AI satisfies the core functional scope of the selected topic: it accepts food images and portion information, proposes recognizable foods, allows user confirmation, calculates kcal from a documented local nutrition catalogue, and saves a searchable meal history. The implementation extends the core scope with personal energy targets, day/week/month planning, progress charts, CSV export, bilingual interaction, and a deterministic examination mode.")
add_para(doc, "The project demonstrates a clear separation between probabilistic recognition and deterministic nutritional arithmetic. Gemini helps identify and describe foods, but Python validates inputs, matches reference data, performs calculations, and persists the final record. Automated tests currently pass for the main workflows, boundary values, validation failures, planning, and Vietnamese output. The reference benchmark confirms calculation consistency, while the report explicitly distinguishes this result from image-recognition accuracy.")
add_para(doc, "The principal remaining academic improvement is an end-to-end evaluation dataset containing real meal images, measured portions, and independent ground truth. With that limitation acknowledged, the delivered application is reproducible, usable without frontend compilation, persistent across restarts, and suitable for the final-project demonstration.")

# References
add_heading(doc, "REFERENCES", 1)
references = [
    "[1] Python Software Foundation, Python 3 Documentation. https://docs.python.org/3/",
    "[2] FastAPI, FastAPI Documentation. https://fastapi.tiangolo.com/",
    "[3] SQLAlchemy, SQLAlchemy 2.0 Documentation. https://docs.sqlalchemy.org/en/20/",
    "[4] Pydantic, Pydantic Documentation. https://docs.pydantic.dev/",
    "[5] Pallets, Jinja Documentation. https://jinja.palletsprojects.com/",
    "[6] Google, Gemini API Documentation. https://ai.google.dev/gemini-api/docs",
    "[7] U.S. Department of Agriculture, FoodData Central. https://fdc.nal.usda.gov/",
    "[8] National Institute of Nutrition, Vietnam. https://viendinhduong.vn/",
    "[9] M. D. Mifflin et al., “A new predictive equation for resting energy expenditure in healthy individuals,” American Journal of Clinical Nutrition, vol. 51, no. 2, pp. 241–247, 1990. doi:10.1093/ajcn/51.2.241.",
    "[10] Pillow Contributors, Pillow Documentation. https://pillow.readthedocs.io/",
    "[11] Chart.js Contributors, Chart.js Documentation. https://www.chartjs.org/docs/",
    "[12] SQLite Consortium, SQLite Documentation. https://www.sqlite.org/docs.html",
]
for ref in references:
    p = doc.add_paragraph(ref)
    p.paragraph_format.first_line_indent = Cm(-0.7)
    p.paragraph_format.left_indent = Cm(0.7)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# Appendices
add_heading(doc, "APPENDIX A. API ENDPOINT CATALOGUE", 1)
endpoint_rows = [
    ("POST", "/api/meals/analyze", "Validate image and return detected editable food candidates"),
    ("POST", "/api/meals", "Recalculate and save a meal"),
    ("GET", "/api/meals", "List meals with search and filters"),
    ("GET", "/api/meals/references", "Search nutrition references"),
    ("GET", "/api/meals/dashboard", "Return daily/weekly/monthly summary data"),
    ("GET", "/api/meals/export", "Download UTF-8 CSV"),
    ("GET", "/api/meals/{id}", "Retrieve one meal"),
    ("PUT", "/api/meals/{id}", "Update and recalculate one meal"),
    ("DELETE", "/api/meals/{id}", "Delete one meal"),
    ("GET", "/api/planner", "Read plan and month totals"),
    ("POST", "/api/planner/suggest", "Generate and persist seven-day plan"),
    ("POST", "/api/planner/copy-day", "Replace target-day plan with copied entries"),
    ("POST", "/api/planner/{id}/eat", "Create meal from plan and mark complete"),
    ("GET/PUT", "/api/profile", "Read or update profile and targets"),
    ("POST", "/api/profile/weight", "Create or update today's weight"),
    ("GET/PUT", "/api/profile/mode", "Read or persist Demo Mode"),
    ("GET/POST", "/api/evaluation", "Read or run benchmark"),
]
add_table(doc, ["Method", "Endpoint", "Purpose"], endpoint_rows, [2.5, 6, 9])
add_caption(doc, "Table A.1. API endpoint catalogue")

add_heading(doc, "APPENDIX B. PROJECT STRUCTURE", 1)
add_code(doc, "NutriVision/\n├── app/\n│   ├── routers/          # Page and API endpoints\n│   ├── services/         # Gemini, nutrition, evaluation, export\n│   ├── templates/        # base.html and five child pages\n│   ├── static/           # CSS, JavaScript, images, uploads\n│   ├── models.py         # SQLAlchemy entities\n│   ├── database.py       # Engine and sessions\n│   ├── seed.py           # Nutrition and demonstration data\n│   └── main.py           # FastAPI entry point\n├── data/                 # SQLite and nutrition seed JSON\n├── scripts/init_db.py    # Reproducible initialization\n├── tests/test_app.py     # Automated tests\n├── requirements.txt      # Pinned dependencies\n├── .env.example          # Safe configuration template\n└── README.md             # Quick-start documentation")

add_heading(doc, "APPENDIX C. DEMONSTRATION AND ORAL-DEFENCE GUIDE", 1)
add_numbered(doc, [
    "Start the server and explain the three-layer architecture and SQLite persistence.",
    "Enable Demo Mode, upload an image, and describe the validation and three analysis stages.",
    "Adjust a food from 100 g to 150 g and explain the per-100-gram formula.",
    "Save the meal, open History, search for the food, edit the portion, and export CSV.",
    "Generate a weekly plan, copy one day, and mark an item as eaten.",
    "Edit the profile and trace age/height/weight through BMR, TDEE, calorie, and macro calculations.",
    "Run the benchmark, explain MAE and MPE, and state clearly that it tests calculation consistency rather than image recognition.",
    "Demonstrate an invalid text upload and explain the 400 error without database corruption.",
    "Close and restart Uvicorn, then show that the saved meal is still available.",
])

add_heading(doc, "APPENDIX D. FUNCTION TRACE EXAMPLE", 1)
add_para(doc, "A useful oral-examination trace begins at POST /api/meals. FastAPI parses the JSON body into MealInput. Pydantic enforces the date, meal-type enumeration, non-empty item list, food-name length, portion range, confidence range, and source-type enumeration. save_meal calls build_meal. For each ItemInput, build_meal loads a reference by ref_id or searches by name. calculate_item selects database values or the provided fallback, multiplies each per-100-gram value by portion_grams / 100, and rounds to one decimal. A MealItem is appended, totals are accumulated, and the Meal is added to the session. The transaction commits, the ORM object refreshes, and serialize returns the persisted identifiers and recalculated totals to the browser. This trace demonstrates validation, service logic, relationship persistence, and output transformation in one workflow.")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUTPUT)
print(f"Created: {OUTPUT}")
