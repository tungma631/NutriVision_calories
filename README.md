# NutriVision AI

NutriVision AI is a FastAPI/Jinja2 application for estimating meal calories from images, adjusting portions, planning meals, tracking progress, and evaluating nutrition-estimation accuracy. The interface uses semantic HTML, CSS, and vanilla JavaScript with no frontend compilation step. Source mode runs in a browser, while the desktop edition uses Electron as a native Windows shell around the local Python backend.

## Quick start (Python 3.11+)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python scripts/init_db.py
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000`. SQLite data is stored in `data/nutrivision.db` and persists across restarts.

## Accounts and data privacy

Open `/register` to create an account with a unique email address and a password of at least eight characters. Returning users sign in at `/login`, and the sidebar provides a **Log out** action. Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes; signed HttpOnly session cookies identify the current account.

Profiles, meals, meal plans, weight logs, dashboards, history, and CSV exports are isolated by account. When an existing pre-authentication database is upgraded, the first registered account claims its legacy demo data.

For deployment, set a long random `SESSION_SECRET` in `.env`. When the site is served over HTTPS, also set `SESSION_HTTPS_ONLY=true`.

## Gemini API and Demo Mode

There are two ways to configure Gemini:

- In the application, sign in and open **AI Settings** in the sidebar. Add a Gemini API key, select a model, and use **Test Connection** to verify it.
- In source mode, you may alternatively set `GEMINI_API_KEY` and `GEMINI_MODEL` in `.env`.

The default model is `gemini-3.5-flash-lite`. A key entered through **AI Settings** is encrypted locally for the current user and is never returned in full by the API. Demo Mode cannot be disabled until a valid key is configured.

When Demo Mode is enabled, image analysis and meal-plan suggestions use deterministic sample data without contacting Gemini. Live AI analysis requires an Internet connection.

## Tests

```powershell
pytest -q
```

## Build the Python portable EXE

Install the build tool once and run the packaging script:

```powershell
.venv\Scripts\python.exe -m pip install pyinstaller==6.11.1
powershell -ExecutionPolicy Bypass -File scripts\build_portable.ps1
```

The output is `dist\NutriVision_Portable.exe`. It requires no Python installation. On first launch, it creates a `NutriVision_Data` folder next to the EXE for the SQLite database and uploaded images, starts a local web server, and opens the default browser. Keep the console window open while using the application.

## Build the Electron portable app

Install Node.js 24.x and ensure PyInstaller is available in `.venv`, then run:

```powershell
.venv\Scripts\python.exe -m pip install pyinstaller==6.11.1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build_electron.ps1
```

The script first builds the self-contained Python backend and then runs the pinned Electron/electron-builder toolchain from `electron/package.json`. The output is:

```text
dist-electron\NutriVision_Electron_Portable_1.0.0.exe
```

The target Windows 10/11 x64 computer does not need Python, Node.js, or a separate browser. Writable runtime data is stored under `%APPDATA%\nutrivision-electron\NutriVision_Data`. Interface icons and charts are bundled locally; only live Gemini requests require Internet access.

## Architecture

- `app/routers/`: HTML and JSON routes for authentication, meals, planning, profiles, settings, and evaluation
- `app/auth.py`: password hashing and authenticated-user dependencies
- `app/services/`: Gemini integration, deterministic fallback logic, nutrition calculations, benchmarks, and CSV export
- `app/templates/`: shared application shell and Jinja pages
- `app/static/`: CSS, JavaScript, local libraries, assets, and uploaded images
- `electron/`: secure desktop shell and pinned Electron packaging metadata
- `scripts/init_db.py`: idempotent schema creation and demo seed data
- `scripts/build_portable.ps1`: self-contained Python backend build
- `scripts/build_electron.ps1`: one-file Electron portable build
- `portable_launcher.py`: loopback Uvicorn launcher used by packaged builds

All nutrition calculations are performed server-side from per-100-gram reference values. Client-side calculations provide immediate portion feedback and are revalidated when saved.

## Feature workflow

### 1. Registration, sign-in, and account isolation

- Users create an account with a name, a unique email address, and a password of at least eight characters.
- Password fields on the registration and sign-in pages include an eye icon for showing or hiding the password.
- Passwords are never stored as plain text. They are hashed with PBKDF2-HMAC-SHA256, a random salt, and 310,000 iterations.
- Personal pages require authentication, and protected API endpoints return HTTP 401 for unauthenticated requests.
- Profiles, meals, plans, weight entries, dashboard results, history, and CSV exports are filtered by the current account.

### 2. Meal image analysis

1. The user uploads a JPG, PNG, or WEBP image of up to 5 MB.
2. The browser previews the image and sends the meal type, date, optional portion hint, language, and Demo Mode state to `/api/meals/analyze`.
3. Pillow validates the image, converts it to RGB, resizes it to a maximum dimension of 1,600 pixels, and compresses it before storage or Gemini analysis.
4. Gemini returns structured JSON. The backend matches detected names and aliases against more than 100 USDA and Vietnam NIN food entries.
5. Database matches use deterministic per-100-gram nutrition values. Unmatched items use clearly identified AI estimates.
6. The user can search for foods, rename an item, choose a serving unit, change its weight, use the plus/minus controls, or add and remove items. Calories and macronutrients update immediately.
7. On confirmation, the backend validates every portion again and saves the meal and its items to SQLite.

The selected interface language is included in the AI request. Vietnamese mode returns Vietnamese food names, serving units, and meal plans while retaining normalized English names internally for nutrition-database matching.

### 3. Daily, weekly, and monthly meal planning

- **Daily view:** distributes the calorie budget across breakfast (25%), lunch (35%), dinner (30%), and snacks (10%).
- **Weekly view:** shows Monday through Sunday, daily calorie totals, progress, eaten status, and a command for copying an entire day.
- **Monthly view:** uses colors to show whether actual calories are within target, below target, above target, or not recorded.
- **AI suggestions:** Gemini can generate seven days with four meals per day from the user's profile and goals. Demo Mode provides an offline deterministic plan.
- **Mark as eaten:** creates an actual meal record and marks the planned meal as complete in one database transaction.

### 4. Progress tracking

- Today's calorie ring, protein/carbohydrate/fat totals, remaining calories, and target streak
- Day, week, and month charts powered by a locally bundled Chart.js build
- Four-week weight chart and same-day weight logging
- Metrics loaded from SQLite rather than hard-coded interface data

### 5. History and data export

- Search by food name and filter by date range, meal type, or nutrition source.
- View meal details, edit portions, and recalculate nutrition on the server.
- Delete records through an HTML dialog.
- Export UTF-8 CSV files with units identified in every relevant column.

### 6. Profile and accuracy evaluation

- Calculate BMR and TDEE with the Mifflin-St Jeor equation, activity level, and weight goal.
- Derive daily, weekly, and monthly calorie targets plus a 30%/45%/25% macronutrient split.
- Run ten reference cases and store estimated calories, absolute error, percentage error, MAE, and MPE.
- Explain image-estimation limitations, including camera angle, occluded ingredients, cooking oil, and hidden sauces.

## Main API endpoints

| Group | Representative endpoints | Purpose |
| --- | --- | --- |
| Authentication | `POST /register`, `POST /login`, `POST /logout` | Account creation and sessions |
| Meals | `POST /api/meals/analyze`, `POST /api/meals`, `PUT/DELETE /api/meals/{id}` | Analyze, save, and edit meals |
| Dashboard | `GET /api/meals/dashboard?period=day|week|month` | Aggregate calories, macros, and weight |
| Planner | `GET /api/planner`, `POST /api/planner/suggest`, `POST /api/planner/copy-day` | Meal planning and AI suggestions |
| Profile | `GET/PUT /api/profile`, `POST /api/profile/weight` | TDEE, goals, and body weight |
| AI settings | `GET/PUT/DELETE /api/profile/ai-settings`, `POST /api/profile/ai-settings/test` | Configure and test Gemini access |
| Evaluation | `GET /api/evaluation`, `POST /api/evaluation/run` | Measure estimation error |

## Suggested presentation flow

1. Register a new account and show the password visibility control.
2. Open **AI Settings**, enter a Gemini key, test the connection, and disable Demo Mode for live analysis.
3. Upload a meal image and explain the three analysis stages.
4. Change serving weights to demonstrate real-time calorie recalculation, then save the meal.
5. Open the dashboard and history to demonstrate SQLite persistence and account isolation.
6. Generate a weekly plan, copy a day, and use **Mark as eaten**.
7. Edit the profile to show how TDEE and macronutrient targets change.
8. Run the benchmark and explain MAE, MPE, and the limitations of image-based food estimation.
