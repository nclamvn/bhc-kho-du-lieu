"""J1 lượt 2 (18/12/2026, chạy tay): mở miền ra_soat_vbqppl và thue. Nối vào claims.jsonl, không sửa dòng cũ.
Nguồn là bản quét; bản chữ là OCR tiếng Việt (snapshots/nguon.jsonl). Đoạn dẫn chứng chép nguyên văn từ bản OCR, kể cả lỗi OCR."""
import json
C = [json.loads(l) for l in open('claims.jsonl', encoding='utf-8')]
moi = []
def add(mien, chieu, gia_tri, span, snap, ex='normalized', tier='A', **kw):
    n = len([c for c in C + moi if c['chieu'] == chieu]) + 1
    moi.append(dict(id=f'{chieu}:{n:02d}', mien=mien, chieu=chieu, gia_tri=gia_tri, evidence_span=span, snapshot=snap, extraction=ex, tier=tier, **kw))
L = 'luat_64_2025_qh15.ocr.txt'
for gt, sp in [('Hiến pháp', '1. Hiến pháp.'), ('Luật, nghị quyết của Quốc hội', '2. Bộ luật, luật (sau đây gọi chung là luật), nghị quyết của Quốc hội.'),
               ('Pháp lệnh, nghị quyết của UBTVQH; nghị quyết liên tịch', '3. Pháp lệnh, nghị quyết của Ủy ban Thường vụ Quốc hội; nghị quyết liên tịch'),
               ('Lệnh, quyết định của Chủ tịch nước', '4. Lệnh, quyết định của Chủ tịch nước.'),
               ('Nghị định, nghị quyết của Chính phủ', '5. Nghị định, nghị quyết của Chính phủ; nghị quyết liên tịch giữa Chính'),
               ('Quyết định của Thủ tướng Chính phủ', '6. Quyết định của Thủ tướng Chính phủ.'),
               ('Nghị quyết của Hội đồng Thẩm phán TANDTC', '7. Nghị quyết của Hội đồng Thẩm phán Tòa án nhân dân tối cao.'),
               ('Thông tư (Chánh án, Viện trưởng, Bộ trưởng, Tổng Kiểm toán)', '8. Thông tư của Chánh án Tòa án nhân dân tối cao; thông tư của Viện'),
               ('Thông tư liên tịch', '9. Thông tư liên tịch giữa Chánh án Tòa án nhân dân tối cao, Viện trưởng'),
               ('Nghị quyết của HĐND cấp tỉnh', '10. Nghị quyết của Hội đồng nhân dân tỉnh, thành phố trực thuộc trung'),
               ('Quyết định của UBND cấp tỉnh', '11. Quyết định của Ủy ban nhân dân cấp tỉnh.'),
               ('VBQPPL của chính quyền đơn vị hành chính - kinh tế đặc biệt', '12. Văn bản quy phạm pháp luật của chính quyền địa phương ở đơn vị'),
               ('Nghị quyết của HĐND cấp huyện', '13. Nghị quyết của Hội đồng nhân dân huyện, quận, thị xã, thành phố'),
               ('Quyết định của UBND cấp huyện', '14. Quyết định của Ủy ban nhân dân cấp huyện.')]:
    kw = {'ghi_chu': 'bản Luật 64/2025 gốc; cấp huyện không còn từ 01/7/2025, J1 phải đối chiếu luật sửa đổi năm 2025 về chính quyền hai cấp và loại văn bản cấp xã'} if 'huyện' in gt else {}
    add('ra_soat_vbqppl', 'rs.loai_vbqppl', gt, sp, L, **kw)
N = 'nd_254_2026.ocr.txt'
for gt, sp in [('Hóa đơn giá trị gia tăng', '1. Hóa đơn giá trị gia tăng là hóa đơn dành cho các tổ chức kinh tế khai'),
               ('Hóa đơn bán hàng', '2. Hóa đơn bán hàng là hóa đơn dành cho các tổ chức kinh tế, hộ kinh'),
               ('Hóa đơn thương mại điện tử', '3. Hóa đơn thương mại điện tử là hóa đơn áp dụng đối với các tổ chức'),
               ('Hóa đơn điện tử bán tài sản công', '4. Hóa đơn điện tử bán tài sản công được sử dụng khi bán, chuyển nhượng'),
               ('Hóa đơn điện tử bán hàng dự trữ quốc gia', '5. Hóa đơn điện tử bán hàng dự trữ quốc gia được sử dụng khi các cơ quan,'),
               ('Tem, vé, thẻ', 'a) Tem, vé, thẻ theo định dạng chuẩn dữ liệu và nội dung theo quy định'),
               ('Phiếu xuất kho kiêm vận chuyển nội bộ, phiếu xuất kho hàng gửi bán đại lý', 'xuất kho kiêm vận chuyến nội bộ, phiếu xuất kho hàng gửi bán đại lý.')]:
    add('thue', 'thue.loai_hoa_don', gt, sp, N, ghi_chu='Nghị định 254/2026/NĐ-CP Điều 8')
for gt, sp in [('tên, ký hiệu, ký hiệu mẫu số hóa đơn', 'a) Tên hóa đơn, ký hiệu hóa đơn, ký hiệu mẫu số hóa đơn;'), ('số hóa đơn', 'b) Số hóa đơn;'),
               ('tên, địa chỉ, mã số thuế người bán', 'c) Tên, địa chỉ, mã số thuế của người bán;'),
               ('tên, địa chỉ, mã số thuế (hoặc mã ĐVQHNS, số định danh) người mua', 'd) Tên, địa chỉ, mã số thuế hoặc mã số đơn vị có quan hệ với ngân sách'),
               ('hàng hóa, dịch vụ; tiền chưa thuế, thuế suất, tiền thuế, tổng thanh toán', 'đ) Tên, đơn vị tính, số lượng, đơn giá hàng hóa, dịch vụ; thành tiền chưa'),
               ('chữ ký người bán (chữ ký người mua không bắt buộc trên hóa đơn điện tử)', 'e) Chữ ký của người bán, chữ ký của người mua: Trên hóa đơn điện tử'),
               ('thời điểm lập hóa đơn', 'ø) Thời điểm lập hóa đơn thực hiện theo hướng dẫn tại Điều 9 Nghị định'),
               ('thời điểm ký số', 'h) Thời điểm ký số trên hóa đơn điện tử;'),
               ('mã của cơ quan thuế (hóa đơn có mã)', '1) Mã của cơ quan thuế đối với hóa đơn điện tử có mã của cơ quan thuế;'),
               ('phí, lệ phí, chiết khấu, khuyến mại (nếu có)', 'k) Phí, lệ phí thuộc ngân sách nhà nước, chiết khấu thương mại, khuyến')]:
    add('thue', 'thue.noi_dung_bat_buoc', gt, sp, N, ghi_chu='Nghị định 254/2026/NĐ-CP Điều 10 khoản 1; "ø)" và "1)" là lỗi OCR của "g)" và "i)"')
with open('claims.jsonl', 'a', encoding='utf-8') as f:
    for c in moi: f.write(json.dumps(c, ensure_ascii=False) + '\n')
print(len(moi), 'claim mới')
