AI Auto-Engineer
1. Kiến trúc Hệ thống (System Architecture)
Để hệ thống hoạt động mượt mà, chúng ta sẽ chia làm 3 tầng chính:

Tầng Giao diện (Frontend/Client): Nơi người dùng nhập lệnh (Prompt) và xem kết quả.

Tầng Trí tuệ (AI Brain): LLM chịu trách nhiệm hiểu ý định và viết code.

Tầng Thực thi (Execution Layer - MCP): Cầu nối để chạy code trên máy thực tế và điều khiển trình duyệt.

2. Chi tiết Quy trình hoạt động (Workflow)
Đây là kịch bản bạn sẽ demo trước ban giám khảo:

Bước 1: Input (User Intent)
Người dùng nhập: "Vào trang https://www.google.com/search?q=saucedemo.com, đăng nhập bằng user 'standard_user', sau đó thêm cái áo thun đầu tiên vào giỏ hàng."

Hệ thống: Gửi prompt này kèm theo context về các công cụ MCP đang có tới LLM.

Bước 2: Code Generation (AI Automation)
LLM (Claude 3.5 Sonnet hoặc GPT-4o): Phân tích yêu cầu và tự động sinh ra đoạn mã Playwright (Python hoặc Node.js).

Điểm đặc biệt: LLM không chỉ sinh code, nó gọi MCP Tool (ví dụ: execute_playwright_script).

Bước 3: MCP Execution (Trái tim của dự án)
Bạn cần xây dựng một MCP Server với các công cụ (Tools) sau:

run_script(code): Nhận code Playwright từ LLM và chạy nó trong môi trường an toàn.

analyze_page(): Lấy cấu trúc HTML hiện tại (DOM snapshot) để AI hiểu màn hình đang hiển thị gì nếu test fail.

capture_screenshot(): Chụp màn hình để làm bằng chứng (evidence).

Bước 4: Feedback Loop (Giải thích & Tinh chỉnh)
Sau khi chạy, MCP trả về: Logs (thành công/lỗi) + Screenshot + Video (tùy chọn).

AI Explain: LLM đọc log và giải thích: "Đã đăng nhập thành công và thêm item vào giỏ. Tuy nhiên, nút Checkout bị che khuất, bạn có muốn tôi scroll xuống không?"

Refinement: Người dùng trả lời: "Ok, scroll xuống và click Checkout". AI tiếp tục sinh code tiếp theo dựa trên context cũ.

3. Stack Công nghệ đề xuất (Tech Stack)
Để xây dựng nhanh (MVP) cho cuộc thi:
Thành phần | Công nghệ | Lý do
Frontend | Streamlit (Python) hoặc Next.js | Streamlit cực nhanh để demo, hỗ trợ hiển thị chat và ảnh tốt.
LLM | Claude 3.5 Sonnet | Hiện tại là model tốt nhất cho việc viết code và điều khiển MCP.
Automation | Playwright |Ổn định hơn Selenium, hỗ trợ tự động chờ (auto-wait) và headless mode.
Communication | Model Context Protocol (MCP) | Chuẩn giao tiếp để LLM gọi tool an toàn.
Backend | Python (FastAPI) | Dễ dàng tích hợp với MCP SDK.

4. Kịch bản Demo "Ăn điểm" (Winning Demo Script)
Trong cuộc thi, bạn chỉ có vài phút. Hãy làm theo kịch bản này để tối đa hóa tác động:

Giới thiệu vấn đề (30s): "Viết test automation rất tốn thời gian. Tìm selector, debug lỗi... làm nản lòng QA."

Live Demo (2-3 phút):

Mở app, bật chế độ Headless = False (để Giám khảo thấy trình duyệt tự bật lên và tự di chuột).

Thử thách 1: Nhập lệnh đơn giản: "Tìm giá Bitcoin trên Google và chụp ảnh lại." -> Browser tự chạy -> Hiện ảnh kết quả.

Thử thách 2 (Nâng cao): "Vào trang thương mại điện tử X, tìm iPhone 15, thêm vào giỏ." -> Browser chạy -> AI báo cáo thành công.

Thử thách 3 (Self-healing - "Wow" moment): Cố tình đưa một yêu cầu hơi sai (ví dụ sai tên nút). AI chạy -> Báo lỗi -> AI tự đề xuất: "Không thấy nút 'Buy', tôi thấy nút 'Add to Cart', bạn có muốn click không?" -> Người dùng: "Yes" -> AI tự sửa và click đúng.

Tổng kết: "Đây không chỉ là tool test, đây là đồng nghiệp ảo của mọi lập trình viên."