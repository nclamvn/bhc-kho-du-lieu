# Miền thue · Thuế, hóa đơn, chứng từ (mở 18/12/2026)

**Ai cần:** công chức thuế (Quy chế kèm Quyết định 1225/QĐ-CT yêu cầu bảo vệ dữ liệu người nộp thuế khi dùng AI); kế toán doanh nghiệp nhà nước, liên doanh không được đưa số liệu ra công cụ ngoài.

**Việc mô hình phải làm:**
1. Trả lời vướng mắc về thủ tục, hóa đơn, khai thuế, viện dẫn đúng điều khoản còn hiệu lực tại ngày hỏi.
2. Soạn công văn hỏi hoặc giải trình gửi cơ quan thuế đúng thể thức.
3. Kiểm một bản ghi hóa đơn có đủ thành phần bắt buộc chưa (không phán hóa đơn thật hay giả).

**Nguồn thuộc tính (J1), theo thứ tự:** Luật Quản lý thuế số 108/2025/QH15; Nghị định 254/2026/NĐ-CP (hóa đơn, chứng từ điện tử, thi hành Luật 108); Thông tư 91/2026/TT-BTC; quy định thành phần dữ liệu hóa đơn điện tử của cơ quan thuế (QĐ 1450/QĐ-TCT và văn bản thay thế nếu có). Chú ý hiệu lực: Nghị định 123/2020 và 70/2025 có thể đã bị thay bởi 254/2026; J1 phải xác minh trước khi dùng làm căn cứ.

**Sổ thật cần dựng:** chỉ mục văn bản thuế còn hiệu lực (từ chỉ mục chung, lọc theo cơ quan BTC, Cục Thuế, và trích yếu); công văn hướng dẫn của Cục Thuế khi có nguồn được phép.

**Cách sinh dữ liệu:**
- Câu hỏi vướng mắc: ma trận loại thủ tục × đối tượng (doanh nghiệp, hộ kinh doanh, cá nhân) × tình huống (lập sai, điều chỉnh, thay thế, hủy, chậm nộp…) × thời điểm (trước, sau ngày hiệu lực của văn bản mới). Mô hình viết câu hỏi và câu trả lời; câu trả lời chỉ được viện dẫn điều khoản có trong sổ, cổng kiểm từng viện dẫn.
- Bản ghi hóa đơn ảo: chỉ dạng JSON có nhãn, theo danh sách thành phần lấy từ quy định; dùng để dạy kiểm thiếu thành phần.

**Luật riêng của miền (thêm vào LUAT.md, luật 11):** hóa đơn ảo không bao giờ xuất ra dạng hiển thị (PDF, ảnh, XML ký số); mã số thuế trong dữ liệu ảo phải SAI chữ số kiểm tra theo thuật toán của cơ quan thuế, để không trùng một người nộp thuế thật; không tên doanh nghiệp thật, không số tiền gắn với tên thật.
