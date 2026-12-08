# NutriVision AI

NutriVision AI is a FastAPI/Jinja2 application for estimating meal calories from images, adjusting portions, planning meals, tracking progress, and evaluating nutrition-estimation accuracy. The interface uses semantic HTML, CSS, and Vanilla JavaScript with no frontend compilation step. Source mode runs in a browser; the submitted desktop edition uses Electron as a native Windows shell around the local Python backend.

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

Open `/register` to create an account with a unique email address and a password of at least eight characters. Returning users sign in at `/login`, and the sidebar provides a **Log out** action. Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes; signed HttpOnly session cookies identify the current account. Profiles, meals, meal plans, weight logs, dashboards, history, and CSV exports are isolated by account. When an existing pre-authentication database is upgraded, the first registered account claims its legacy demo data.

For deployment, set a long random `SESSION_SECRET` in `.env`; when the site is served over HTTPS, also set `SESSION_HTTPS_ONLY=true`.

## Gemini and Demo Mode

Set `GEMINI_API_KEY` in `.env` to use Gemini. `GEMINI_MODEL` defaults to `gemini-3.5-flash-lite` for reliable low-latency image analysis and can be changed without editing Python. With `DEMO_MODE=true`, or whenever the API key/model is unavailable, image analysis uses deterministic sample detection and never fails solely because Gemini is unavailable. The sidebar toggle persists this mode in SQLite.

## Tests

```powershell
pytest -q
```

## Build Windows portable EXE

Install the build tool once and run the packaging script:

```powershell
.venv\Scripts\python.exe -m pip install pyinstaller==6.11.1
powershell -ExecutionPolicy Bypass -File scripts\build_portable.ps1
```

The result is `dist\NutriVision_Portable.exe`. It requires no Python installation. On first launch it creates a `NutriVision_Data` folder next to the EXE for the SQLite database and uploaded images, starts a local web server, and opens the default browser. Keep the console window open while using the application.

## Build the Electron desktop portable

Install Node.js 24.x and ensure PyInstaller is available in `.venv`, then run:

```powershell
.venv\Scripts\python.exe -m pip install pyinstaller==6.11.1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build_electron.ps1
```

The script first builds the self-contained Python backend, then runs the pinned Electron/electron-builder toolchain from `electron/package.json`. The output is:

```text
dist-electron\NutriVision_Electron_Portable_1.0.0.exe
```

The target Windows 10/11 x64 computer does not need Python, Node.js, or a separate browser. Writable runtime data is stored under `%APPDATA%\nutrivision-electron\NutriVision_Data`; only live Gemini requests require Internet access.

After signing in, open **AI Settings** in the sidebar to add a Gemini API key and choose the model. The key is encrypted locally for the current Windows user and is never returned in full by the API. Demo Mode cannot be disabled until a key is configured. Interface icons and charts are bundled locally, so only live Gemini analysis requires Internet access.

The suite covers TDEE calculation, boundary validation, image validation, DB-matched calorie calculation, meal persistence, CSV export, profile validation, and benchmark evaluation.

## Architecture

- `app/routers/`: HTML and JSON routes for meals, planner, profile, and evaluation
- `app/routers/auth.py`: registration, sign-in, sign-out, and legacy-data ownership
- `app/auth.py`: password hashing and authenticated-user dependencies
- `app/services/`: Gemini fallback, deterministic nutrition math, benchmark, and CSV export
- `app/templates/`: shared sidebar shell plus five Jinja pages
- `app/static/`: pure CSS/JS, Figma assets, and compressed uploaded images
- `electron/`: secure desktop shell and pinned Electron packaging metadata
- `scripts/init_db.py`: idempotent schema creation and demo seed data
- `scripts/build_portable.ps1`: self-contained Python backend build
- `scripts/build_electron.ps1`: final one-file Electron portable build
- `portable_launcher.py`: loopback Uvicorn launcher used by packaged builds

All nutrition calculations are performed server-side from per-100g reference values. Client-side calculations provide immediate portion feedback and are revalidated when saved.

## Luồng chức năng chi tiết

### 0. Đăng ký, đăng nhập và phân quyền dữ liệu

- Người dùng tạo tài khoản bằng tên, email duy nhất và mật khẩu tối thiểu 8 ký tự, sau đó đăng nhập bằng session cookie đã ký.
- Mật khẩu không được lưu trực tiếp mà được băm bằng PBKDF2-HMAC-SHA256 với salt ngẫu nhiên và 310.000 vòng lặp.
- Các trang cá nhân yêu cầu đăng nhập; API trả HTTP 401 nếu chưa xác thực.
- Hồ sơ, bữa ăn, kế hoạch, cân nặng, dashboard, lịch sử và file CSV đều được lọc theo tài khoản hiện tại.
- Khi nâng cấp database cũ, tài khoản đăng ký đầu tiên nhận các bản ghi demo/legacy chưa có chủ sở hữu.

### 1. Quét và ước tính bữa ăn

1. Người dùng kéo/thả ảnh JPG, PNG hoặc WEBP tối đa 5 MB.
2. Trình duyệt hiển thị ảnh ngay và gửi ảnh đã chọn, loại bữa, ngày ăn, gợi ý khẩu phần và trạng thái Demo Mode tới `/api/meals/analyze`.
3. Pillow kiểm tra ảnh, chuyển RGB, thu nhỏ tối đa 1600 px và nén JPEG trước khi lưu/gửi Gemini.
4. Gemini trả Structured JSON. Python đối chiếu tên và bí danh với hơn 100 món USDA/Vietnam NIN.
5. Món khớp database dùng công thức xác định theo 100 g; món không khớp dùng thông số fallback từ AI và được gắn nhãn rõ ràng.
6. Người dùng có thể tìm món bằng autocomplete, đổi tên, chọn đơn vị, nhập số gram, dùng nút +/- hoặc xóa/thêm món. Tổng kcal và macro cập nhật tức thì.
7. Khi xác nhận, backend kiểm tra lại toàn bộ khẩu phần rồi lưu `meals` và `meal_items` vào SQLite.

Ngôn ngữ giao diện cũng được gửi vào luồng AI. Khi chọn **Tiếng Việt**, Gemini trả tên món, đơn vị khẩu phần và kế hoạch bằng tiếng Việt; backend đồng thời giữ tên chuẩn tiếng Anh riêng để đối chiếu chính xác với cơ sở dữ liệu dinh dưỡng. Demo Mode tuân theo cùng quy tắc này.

### 2. Lập kế hoạch ngày, tuần và tháng

- **Ngày:** chia ngân sách Breakfast 25%, Lunch 35%, Dinner 30%, Snack 10%; hiển thị planned/target cho từng nhóm.
- **Tuần:** lưới thứ Hai–Chủ nhật, tổng kcal/ngày, thanh tiến độ, trạng thái đã ăn và tiện ích sao chép toàn bộ kế hoạch sang ngày khác.
- **Tháng:** lịch màu theo lượng kcal thực tế: xanh trong ±10%, vàng thiếu, đỏ vượt, xám chưa ghi nhận.
- **Gợi ý AI:** Gemini tạo 7 ngày × 4 bữa theo mục tiêu cá nhân. Nếu thiếu khóa hoặc API lỗi, thuật toán Demo Mode tạo kế hoạch cân bằng tương ứng.
- **Mark as eaten:** tạo bản ghi bữa ăn thật và đánh dấu kế hoạch hoàn thành trong cùng transaction database.

### 3. Theo dõi tiến trình

- Vòng tròn kcal hôm nay, macro protein/carbs/fat, lượng kcal còn lại và chuỗi ngày bám sát mục tiêu.
- Chart.js chuyển giữa Day (theo loại bữa), Week (7 ngày) và Month (30 ngày).
- Biểu đồ cân nặng bốn tuần và chức năng ghi cân nặng hôm nay.
- Mọi chỉ số được lấy lại từ SQLite, không dùng dữ liệu cứng trên giao diện.

### 4. Lịch sử và xuất dữ liệu

- Tìm theo tên món; lọc khoảng ngày, loại bữa và nguồn dinh dưỡng.
- Xem chi tiết, sửa khẩu phần và tính lại dinh dưỡng trên server.
- Xóa qua HTML `<dialog>` thay vì `alert()`/`confirm()`.
- Xuất CSV UTF-8 với đơn vị ghi rõ trong từng cột.

### 5. Hồ sơ và đánh giá độ chính xác

- Tính BMR/TDEE theo Mifflin–St Jeor, hệ số vận động và mục tiêu tăng/giảm/duy trì cân nặng.
- Tự động suy ra mục tiêu kcal ngày/tuần/tháng và macro 30%/45%/25%.
- Chạy 10 ca tham chiếu, lưu estimated kcal, absolute error, percentage error, MAE và MPE.
- Giao diện nêu rõ giới hạn của ảnh: góc chụp, món bị che, dầu và nước sốt ẩn.

## API chính

| Nhóm | Endpoint tiêu biểu | Mục đích |
| --- | --- | --- |
| Meals | `POST /api/meals/analyze`, `POST /api/meals`, `PUT/DELETE /api/meals/{id}` | Phân tích, lưu và chỉnh sửa bữa ăn |
| Dashboard | `GET /api/meals/dashboard?period=day|week|month` | Tổng hợp kcal, macro, cân nặng |
| Planner | `GET /api/planner`, `POST /api/planner/suggest`, `POST /api/planner/copy-day` | Kế hoạch và gợi ý AI |
| Profile | `GET/PUT /api/profile`, `POST /api/profile/weight` | TDEE, mục tiêu và cân nặng |
| Evaluation | `GET /api/evaluation`, `POST /api/evaluation/run` | Đánh giá sai số |

## Kịch bản trình bày bài tập lớn

1. Bật Demo Mode để bảo đảm demo không phụ thuộc Internet, tải một ảnh và trình bày ba bước phân tích.
2. Điều chỉnh gram/đơn vị để chứng minh kcal thay đổi theo khẩu phần, sau đó lưu bữa ăn.
3. Mở Dashboard và History để chứng minh dữ liệu được ghi vào SQLite.
4. Tạo kế hoạch tuần, sao chép một ngày và dùng “Mark as eaten”.
5. Chỉnh hồ sơ để quan sát TDEE/macro thay đổi.
6. Chạy benchmark và giải thích MAE, MPE cùng các giới hạn của nhận dạng ảnh.
