# Miền ra_soat_vbqppl · Rà soát văn bản quy phạm pháp luật (mở 18/12/2026)

**Ai cần:** pháp chế bộ, sở, UBND tỉnh và xã; được yêu cầu rà soát hệ thống văn bản nhưng không được đưa tài liệu nội bộ lên AI công cộng (Công văn 2766/BKHCN-TTCNTT ngày 29/4/2026).

**Việc mô hình phải làm (đầu ra kiểm được):**
1. Đọc một văn bản (hoặc dự thảo), liệt kê từng căn cứ và tình trạng hiệu lực của căn cứ đó tại ngày ban hành.
2. Phát hiện căn cứ đã hết hiệu lực, đã bị thay thế, hoặc viện dẫn sai số hiệu, ngày.
3. Soạn báo cáo kết quả rà soát theo mẫu (khi J1 có claim mẫu báo cáo từ Nghị định 79/2025).

**Nguồn thuộc tính (J1):** Luật Ban hành VBQPPL số 64/2025/QH15 (hệ thống văn bản, hiệu lực, ngưng và hết hiệu lực); Nghị định 78/2025/NĐ-CP, 187/2025/NĐ-CP; Nghị định 79/2025/NĐ-CP (kiểm tra, rà soát, hệ thống hóa, xử lý văn bản). Tệp ở datafiles.chinhphu.vn là bản quét: bóc chữ bằng OCR tiếng Việt, ghi `extraction: normalized` khi phải sửa lỗi OCR, và giữ bản chữ OCR làm snapshot.

**Sổ thật cần dựng (J2, J1):** `kho_mau/so_thay_the.jsonl` — quan hệ "A sửa đổi / thay thế / bãi bỏ B" rút từ trích yếu và phần cuối (Điều khoản thi hành) của văn bản thật. Mỗi quan hệ có đoạn nguyên văn và docid nguồn. Văn bản hợp nhất (VBHN) trong chỉ mục là tín hiệu có văn bản sửa đổi.

**Cách sinh dữ liệu (tiêm lỗi có nhãn, không cần mô hình viết nội dung):** lấy văn bản thật, thay một căn cứ bằng văn bản đã bị thay thế trước ngày ban hành (theo sổ thay thế), hoặc đổi số hiệu, ngày. Nhãn đúng biết trước, nên đây là dữ liệu tổng hợp có đáp án tất định. Ma trận ca: loại văn bản × loại lỗi tiêm × vị trí căn cứ × cấp ban hành.

**Cổng riêng:** mọi quan hệ thay thế dùng để tiêm lỗi phải có trong sổ thay thế; văn bản gốc dùng để tiêm phải là văn bản thật có toàn văn; bản tiêm lỗi luôn mang nhãn `tong_hop` và nhãn đáp án.
