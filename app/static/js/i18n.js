(() => {
  const app = window.NutriVision = window.NutriVision || {};
  const STORAGE_KEY = 'nutrivision-language';
  const vi = {
    'Workspace':'Không gian làm việc','Dashboard':'Tổng quan','Scan Meal':'Quét bữa ăn','Meal Planner':'Kế hoạch bữa ăn','Meal History':'Lịch sử bữa ăn','Evaluation & Profile':'Đánh giá & Hồ sơ',
    'Demo fallback ready':'Chế độ dự phòng sẵn sàng','Gemini API: Connected':'Gemini API: Đã kết nối','Gemini API: Configured':'Gemini API: Đã cấu hình','Gemini API key required':'Cần thêm Gemini API key','Demo Mode Active':'Đang bật chế độ Demo','Demo Mode':'Chế độ Demo','AI Settings':'Cấu hình AI','Configured':'Đã cấu hình','Add key':'Thêm key','Language':'Ngôn ngữ','Interface language':'Ngôn ngữ giao diện','Daily Target':'Mục tiêu hằng ngày','Log out':'Đăng xuất',
    'Gemini AI Settings':'Cấu hình Gemini AI','Add your own Gemini API key. It is encrypted locally for this Windows user and never displayed again.':'Thêm Gemini API key của bạn. Key được mã hóa cục bộ cho người dùng Windows này và không bao giờ hiển thị lại.','Gemini API Key':'Gemini API Key','Model':'Model','No API key configured.':'Chưa cấu hình API key.','Remove Key':'Xóa Key','Test Connection':'Kiểm tra kết nối','Save API Key':'Lưu API Key','Paste your API key':'Dán API key của bạn','Enter a new key to replace the saved key':'Nhập key mới để thay thế key đã lưu','Show API key':'Hiện API key','Hide API key':'Ẩn API key','Add a Gemini API key before disabling Demo Mode.':'Hãy thêm Gemini API key trước khi tắt Demo Mode.','Gemini API key saved securely.':'Đã lưu Gemini API key an toàn.','Remove Gemini API Key?':'Xóa Gemini API Key?','Live AI will be unavailable until you add another key.':'AI trực tiếp sẽ không hoạt động cho đến khi bạn thêm key khác.','Gemini API key removed.':'Đã xóa Gemini API key.',
    'Nutrition Overview':'Tổng quan dinh dưỡng','Scan New Meal':'Quét bữa ăn mới',"Today's Intake":'Năng lượng hôm nay','Macros Breakdown':'Phân bổ dinh dưỡng','Remaining Budget':'Năng lượng còn lại','On Track':'Đúng mục tiêu','Over Target':'Vượt mục tiêu','Recommended for dinner':'Khuyến nghị cho bữa tối','Adherence Streak':'Chuỗi ngày đạt mục tiêu','Days':'Ngày','Within ±10% of daily goal':'Trong khoảng ±10% mục tiêu ngày',
    'Calorie Progress':'Tiến trình calo','Your intake compared to target':'Lượng nạp so với mục tiêu','Day':'Ngày','Week':'Tuần','Month':'Tháng',"Today's Logged Meals":'Bữa ăn đã ghi hôm nay','Loading meals…':'Đang tải bữa ăn…','View history':'Xem lịch sử','Weight Trend':'Xu hướng cân nặng','Last 4 weeks':'4 tuần gần nhất','Log Weight':'Ghi cân nặng',"Log Today's Weight":'Ghi cân nặng hôm nay','Weight (kg)':'Cân nặng (kg)','Save Weight':'Lưu cân nặng',
    'AI Food Calorie Estimator':'Ước tính calo món ăn bằng AI','Upload a meal photo and adjust portions for accurate nutrition tracking':'Tải ảnh bữa ăn và điều chỉnh khẩu phần để theo dõi dinh dưỡng chính xác','Drop your meal photo here':'Thả ảnh bữa ăn vào đây','JPG, PNG or WEBP · max 5 MB':'JPG, PNG hoặc WEBP · tối đa 5 MB','Choose Photo':'Chọn ảnh','Replace Photo':'Đổi ảnh','Image ready':'Ảnh đã sẵn sàng','Meal Type':'Loại bữa','Breakfast':'Bữa sáng','Lunch':'Bữa trưa','Dinner':'Bữa tối','Snack':'Bữa phụ','Date':'Ngày','Portion Hint':'Gợi ý khẩu phần','Optional':'Không bắt buộc','Analyze with Gemini AI':'Phân tích bằng Gemini AI','Image Uploaded':'Đã tải ảnh','AI Detected Foods':'AI nhận diện món ăn','Matched Nutrition DB':'Đối chiếu dữ liệu dinh dưỡng','WAITING':'ĐANG CHỜ','IN PROGRESS':'ĐANG XỬ LÝ','COMPLETED':'HOÀN THÀNH','Detected Food Items':'Các món ăn nhận diện được','Review portions before saving your meal':'Kiểm tra khẩu phần trước khi lưu bữa ăn','Add Item':'Thêm món','Analyze a meal photo to see detected food items.':'Hãy phân tích ảnh để xem các món ăn nhận diện được.','Total Estimated':'Tổng ước tính','Confirm & Save Meal':'Xác nhận & Lưu bữa ăn','Nutrition DB':'CSDL dinh dưỡng','AI Fallback':'AI dự phòng',
    'Daily':'Hằng ngày','Weekly':'Hằng tuần','Monthly':'Hằng tháng','Suggest Plan with Gemini AI':'Gợi ý kế hoạch bằng Gemini AI','Weekly Plan Budget':'Ngân sách calo tuần','Planned so far':'Đã lên kế hoạch','Loading…':'Đang tải…','Monthly Adherence Preview':'Xem trước mức tuân thủ tháng','Current month':'Tháng hiện tại','On target':'Đạt mục tiêu','Near limit':'Gần giới hạn','Over limit':'Vượt giới hạn','Today':'Hôm nay','Copy day':'Sao chép ngày','Add Meal':'Thêm bữa','Logged':'Đã ghi','Mark as eaten':'Đánh dấu đã ăn',"Today's Meal Plan":'Kế hoạch hôm nay','daily budget':'ngân sách ngày','No meal planned':'Chưa có kế hoạch','No logs':'Chưa ghi nhận','Copy Day Plan':'Sao chép kế hoạch ngày','Copy all planned meals to another date. Existing plans on the target date will be replaced.':'Sao chép toàn bộ bữa ăn sang ngày khác. Kế hoạch hiện có ở ngày đích sẽ bị thay thế.','Source date':'Ngày nguồn','Target date':'Ngày đích','Copy Plan':'Sao chép kế hoạch',
    'Review, edit, or export your nutrition records':'Xem, chỉnh sửa hoặc xuất dữ liệu dinh dưỡng','Export CSV':'Xuất CSV','From':'Từ ngày','To':'Đến ngày','All Meal Types':'Tất cả loại bữa','All Sources':'Tất cả nguồn','DB Match':'Khớp CSDL','Reset':'Đặt lại','Meal':'Bữa ăn','Food Items':'Món ăn','Nutrition Source':'Nguồn dinh dưỡng','Macros':'Dinh dưỡng','Calories':'Calo','Showing 0 records':'Hiển thị 0 bản ghi','Meal details':'Chi tiết bữa ăn','Close':'Đóng','Save Changes':'Lưu thay đổi','No meals match these filters.':'Không có bữa ăn phù hợp bộ lọc.','Meal date':'Ngày ăn','Meal type':'Loại bữa','View and edit':'Xem và chỉnh sửa','Delete':'Xóa',
    'Accuracy Evaluation & Profile':'Đánh giá độ chính xác & Hồ sơ','Reference Evaluation':'Đánh giá tham chiếu','Profile & Calorie Goals':'Hồ sơ & Mục tiêu calo','Test Cases Evaluated':'Số ca đã đánh giá','Mean Absolute Error (MAE)':'Sai số tuyệt đối trung bình (MAE)','Mean Percentage Error':'Sai số phần trăm trung bình','Awaiting benchmark':'Chờ chạy đánh giá','Within acceptable margin (<10%)':'Trong giới hạn chấp nhận (<10%)','Review required':'Cần xem lại','Estimated vs. Reference Calorie Benchmark':'So sánh calo ước tính và tham chiếu','Validated against USDA FoodData Central and nutrition labels':'Đối chiếu USDA FoodData Central và nhãn dinh dưỡng','Run All Benchmarks':'Chạy toàn bộ đánh giá','Case ID & Meal Name':'Mã ca & Tên món','Portion':'Khẩu phần','Ground Truth':'Giá trị chuẩn','Software Est.':'Phần mềm ước tính','Abs. Error':'Sai số tuyệt đối','Error':'Sai số','Documented Limitations:':'Giới hạn đã ghi nhận:','Profile & TDEE Targets':'Hồ sơ & Mục tiêu TDEE','Personalized calorie goals based on your body profile':'Mục tiêu calo cá nhân hóa theo thông tin cơ thể','Edit profile':'Chỉnh hồ sơ','Basal Metabolic Rate':'Chuyển hóa cơ bản','Total Daily Energy':'Tổng năng lượng hằng ngày','Recommended Daily Target':'Mục tiêu ngày đề xuất','Macro Targets':'Mục tiêu dinh dưỡng','30% protein · 45% carbohydrates · 25% fat':'30% đạm · 45% tinh bột · 25% chất béo','Edit Profile':'Chỉnh sửa hồ sơ','Name':'Tên','Age':'Tuổi','Gender':'Giới tính','Male':'Nam','Female':'Nữ','Height (cm)':'Chiều cao (cm)','Target weight (kg)':'Cân nặng mục tiêu (kg)','Activity':'Mức vận động','Sedentary':'Ít vận động','Light':'Nhẹ','Moderate':'Vừa','Active':'Nhiều','Goal':'Mục tiêu','Lose Weight':'Giảm cân','Maintain':'Duy trì','Gain Weight':'Tăng cân','Save Profile':'Lưu hồ sơ','Protein':'Đạm','Carbs':'Tinh bột','Carbohydrates':'Tinh bột','Fat':'Chất béo','Weekly Target':'Mục tiêu tuần','Monthly Target':'Mục tiêu tháng','years':'tuổi',
    'Delete Meal Record?':'Xóa bản ghi bữa ăn?','This action cannot be undone.':'Không thể hoàn tác thao tác này.','Cancel':'Hủy','Delete Meal':'Xóa bữa ăn','Are you sure?':'Bạn có chắc không?','Confirm':'Xác nhận','Working…':'Đang xử lý…','Workingâ€¦':'Đang xử lý…','Open navigation':'Mở điều hướng','Toggle demo mode':'Bật/tắt chế độ Demo',
    'Demo Mode enabled':'Đã bật chế độ Demo','Live Gemini mode enabled':'Đã bật Gemini trực tiếp','Meal record deleted.':'Đã xóa bản ghi bữa ăn.','Meal portions updated.':'Đã cập nhật khẩu phần.','Weight saved.':'Đã lưu cân nặng.','Profile and calorie targets updated.':'Đã cập nhật hồ sơ và mục tiêu calo.','Planned meal logged to history.':'Đã ghi bữa ăn kế hoạch vào lịch sử.','A balanced weekly plan was generated.':'Đã tạo kế hoạch tuần cân bằng.','Plan generated with smart Demo Mode.':'Đã tạo kế hoạch bằng Demo Mode thông minh.','Plan generated with Gemini AI.':'Đã tạo kế hoạch bằng Gemini AI.','All 10 reference cases evaluated.':'Đã đánh giá đủ 10 ca tham chiếu.','Meal analyzed with deterministic Demo Mode.':'Đã phân tích bữa ăn bằng Demo Mode.','Meal analyzed with Gemini AI.':'Đã phân tích bữa ăn bằng Gemini AI.','Choose a JPG, PNG, or WEBP image under 5 MB.':'Chọn ảnh JPG, PNG hoặc WEBP dưới 5 MB.','No meals logged today. Scan your first meal to begin.':'Chưa ghi bữa ăn hôm nay. Hãy quét bữa ăn đầu tiên.','No plan items today.':'Hôm nay chưa có kế hoạch.',
    'Primary navigation':'Điều hướng chính','Previous period':'Kỳ trước','Next period':'Kỳ sau','Meal preview':'Xem trước bữa ăn','Search by food name (e.g., Pho, Chicken)…':'Tìm theo tên món (ví dụ: Phở, Gà)…','e.g., 1 bowl of rice, 150g chicken breast':'ví dụ: 1 bát cơm, 150g ức gà','Nutrition source':'Nguồn dinh dưỡng','meal type':'loại bữa','breakfast':'bữa sáng','lunch':'bữa trưa','dinner':'bữa tối','snack':'bữa phụ','serving':'khẩu phần','bowl':'bát','cup':'cốc','piece':'miếng','slice':'lát','fillet':'phi lê','gram':'gram','AI FALLBACK':'AI DỰ PHÒNG','DB MATCH':'KHỚP CSDL','USDA / Label':'USDA / Nhãn','kcal / day':'kcal / ngày','Calorie estimates depend on visual portion estimation accuracy; hidden cooking oils, sauces, camera perspective, and occluded ingredients may introduce a ±10–15% variance.':'Ước tính calo phụ thuộc vào độ chính xác của khẩu phần qua ảnh; dầu ăn, nước sốt, góc chụp và nguyên liệu bị che có thể tạo sai lệch ±10–15%.'
  };

  const dictionaries = {vi};
  const queryLanguage = new URLSearchParams(location.search).get('lang');
  let language = queryLanguage || localStorage.getItem(STORAGE_KEY) || 'en';
  if (!['en', 'vi'].includes(language)) language = 'en';
  if (queryLanguage) history.replaceState(null, '', location.pathname + location.hash);
  const textState = new WeakMap();
  const attrState = new WeakMap();
  const originalTitle = document.title;

  const patterns = [
    [/^(\d+) meals? · ([\d.,]+) kcal total$/, '$1 bữa · $2 kcal tổng'],
    [/^(\d+) meal records?$/, '$1 bản ghi bữa ăn'],
    [/^Showing (\d+) records?$/, 'Hiển thị $1 bản ghi'],
    [/^(\d+) planned meals copied\.$/, 'Đã sao chép $1 bữa ăn.'],
    [/^Meal saved: ([\d.,]+) kcal$/, 'Đã lưu bữa ăn: $1 kcal'],
    [/^P (.+)g · C (.+)g · F (.+)g$/, 'Đạm $1g · Tinh bột $2g · Béo $3g'],
    [/^(\d+) Days$/, '$1 ngày'],
    [/^(\d+) meals$/, '$1 bữa ăn'],
    [/^(.+) · portion \(g\)$/, '$1 · khẩu phần (g)'],
    [/^Request failed \((\d+)\)$/, 'Yêu cầu thất bại ($1)']
  ];

  function translate(value) {
    if (language === 'en') return value;
    const table = dictionaries[language] || {};
    if (table[value]) return table[value];
    for (const [pattern, replacement] of patterns) if (pattern.test(value)) return value.replace(pattern, replacement);
    return value;
  }

  function renderText(node) {
    if (!node.nodeValue || !node.nodeValue.trim()) return;
    const parent = node.parentElement;
    if (!parent || ['SCRIPT', 'STYLE', 'NOSCRIPT'].includes(parent.tagName)) return;
    let state = textState.get(node);
    if (!state || node.nodeValue !== state.last) {
      const match = node.nodeValue.match(/^(\s*)(.*?)(\s*)$/s);
      state = {original: match[2], prefix: match[1], suffix: match[3], last: node.nodeValue};
      textState.set(node, state);
    }
    const rendered = state.prefix + (language === 'en' ? state.original : translate(state.original)) + state.suffix;
    state.last = rendered;
    if (node.nodeValue !== rendered) node.nodeValue = rendered;
  }

  function renderAttributes(element) {
    if (!(element instanceof Element)) return;
    let states = attrState.get(element);
    if (!states) { states = {}; attrState.set(element, states); }
    for (const attr of ['placeholder', 'aria-label', 'title']) {
      if (!element.hasAttribute(attr)) continue;
      const current = element.getAttribute(attr);
      const state = states[attr];
      if (!state || current !== state.last) states[attr] = {original: current, last: current};
      const next = language === 'en' ? states[attr].original : translate(states[attr].original);
      states[attr].last = next;
      if (current !== next) element.setAttribute(attr, next);
    }
  }

  function renderRoot(root = document.body) {
    if (!root) return;
    if (root.nodeType === Node.TEXT_NODE) return renderText(root);
    if (root.nodeType !== Node.ELEMENT_NODE) return;
    renderAttributes(root);
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) node.nodeType === Node.TEXT_NODE ? renderText(node) : renderAttributes(node);
  }

  function applyLanguage(nextLanguage) {
    language = ['en', 'vi'].includes(nextLanguage) ? nextLanguage : 'en';
    localStorage.setItem(STORAGE_KEY, language);
    document.documentElement.lang = language;
    const selector = document.querySelector('#language-select');
    if (selector) selector.value = language;
    renderRoot();
    const titleParts = originalTitle.split(' · ');
    document.title = titleParts.length > 1 && language === 'vi' ? `${translate(titleParts[0])} · ${titleParts.slice(1).join(' · ')}` : originalTitle;
    document.dispatchEvent(new CustomEvent('nutrivision:languagechange', {detail: {language}}));
  }

  app.t = value => language === 'en' ? value : translate(value);
  app.locale = () => language === 'vi' ? 'vi-VN' : 'en-US';
  app.language = () => language;
  app.number = (value, digits = 0) => Number(value || 0).toLocaleString(app.locale(), {maximumFractionDigits: digits});

  const observer = new MutationObserver(mutations => {
    for (const mutation of mutations) {
      if (mutation.type === 'characterData') renderText(mutation.target);
      mutation.addedNodes?.forEach(renderRoot);
    }
  });
  if (document.body) observer.observe(document.body, {subtree: true, childList: true, characterData: true});
  document.querySelector('#language-select')?.addEventListener('change', event => {
    localStorage.setItem(STORAGE_KEY, event.target.value);
    location.reload();
  });
  applyLanguage(language);
})();
