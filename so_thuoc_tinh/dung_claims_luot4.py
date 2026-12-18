"""J1 lượt 4 (18/12/2026, chạy ngoài lịch): nhóm (b) thẩm quyền ban hành văn bản cá biệt theo cấp (nghị quyết, quyết định, chỉ thị, công điện).
Nối vào claims.jsonl, không sửa dòng cũ. Nguồn: Luật Tổ chức Chính phủ 63/2025/QH15 (OCR), Luật Tổ chức chính quyền địa phương 72/2025/QH15
(bản Công báo có lớp chữ), Quy chế làm việc của Chính phủ (NĐ 191/2026, OCR), Quy chế làm việc mẫu UBND cấp tỉnh (NĐ 314/2025, OCR)
và cấp xã (NĐ 315/2025, OCR), Phụ lục III NĐ 30/2020. Đoạn dẫn chứng chép nguyên văn bản chữ, kể cả lỗi OCR.
Chiều mới: tham_quyen_ban_hanh (giá trị dạng "<chủ thể>: <loại văn bản / cách ký>")."""
import json
C = [json.loads(l) for l in open('claims.jsonl', encoding='utf-8')]
moi = []
def add(gia_tri, span, snap, ghi_chu, ex='normalized', tier='A'):
    chieu = 'tham_quyen_ban_hanh'
    n = len([c for c in C + moi if c['chieu'] == chieu]) + 1
    moi.append(dict(id=f'{chieu}:{n:02d}', chieu=chieu, gia_tri=gia_tri, evidence_span=span, snapshot=snap, extraction=ex, tier=tier, ghi_chu=ghi_chu))
L63, L72 = 'luat_63_2025_qh15.ocr.txt', 'luat_72_2025_qh15.layout.txt'
Q191, Q314, Q315 = 'nd_191_2026.ocr.txt', 'nd_314_2025.ocr.txt', 'nd_315_2025.ocr.txt'
PL = 'nd30_phu_luc.layout.txt'

# Trung ương
add('Chính phủ: nghị quyết phiên họp (quyết nghị của Chính phủ)', '2. Nghị quyết phiên họp phải thể hiện đầy đủ, rõ ràng các quyết nghị của Chính phủ tại phiên họp;', Q191, 'NĐ 191/2026 Quy chế làm việc của Chính phủ Điều 28 khoản 2')
add('Chính phủ: quyết định tập thể, quá nửa thành viên biểu quyết', '3. Quyết định của Chính phủ phải được quá nửa tổng số thành viên Chính phủ biểu quyết tán thành.', L63, 'Luật 63/2025/QH15 Điều 28 khoản 3')
add('Thủ tướng Chính phủ: quyết định, chỉ thị', '6. Ban hành quyết định, chỉ thị và hướng dẫn, kiểm tra việc thi hành các', L63, 'Luật 63/2025/QH15 Điều 13 khoản 6')
add('Thủ tướng Chính phủ: thay mặt Chính phủ (hoặc ủy quyền thành viên Chính phủ) ký văn bản của Chính phủ', '4. Thủ tướng Chính phủ thay mặt Chính phủ hoặc ủy quyền cho thành viên Chính phủ thay mặt Chính phủ ký các văn bản của Chính phủ.', L63, 'Luật 63/2025/QH15 Điều 14 khoản 4')
add('Phó Thủ tướng: ký thay Thủ tướng văn bản của Chính phủ, Thủ tướng trong lĩnh vực được giao', '1) Ban hành văn bản theo thẩm quyền; thay mặt Chính phủ ký văn bản của Chính phủ; phân công Phó Thủ tướng Chính phủ ký thay Thủ tướng Chính phủ', Q191, 'NĐ 191/2026 Quy chế làm việc của Chính phủ Điều 5 (Thủ tướng), điểm i; OCR in "1)" cho "i)"')
add('Bộ trưởng, Thủ trưởng cơ quan ngang bộ: ký một số văn bản hành chính của Thủ tướng, Chính phủ khi được ủy quyền', 'ngang bộ ký một số văn bản hành chính của Thủ tướng, Chính phủ, thay mặt Chính phủ ký một số văn bản hành chính của Chính phủ đối với từng trường hợp cụ thể;', Q191, 'NĐ 191/2026 Quy chế làm việc của Chính phủ Điều 5, cùng điểm i')
add('Bộ trưởng, Thủ trưởng cơ quan ngang bộ: quyết định theo thẩm quyền', '4. Quyết định theo thâm quyền vấn đề thuộc chức năng, nhiệm vụ, quyền', L63, 'Luật 63/2025/QH15 Điều 19 khoản 4; OCR "thâm" cho "thẩm"; tên loại "quyết định" suy từ động từ', ex='inferred')

# Địa phương (Luật 72/2025, chính quyền hai cấp)
add('Hội đồng nhân dân: nghị quyết, quá nửa đại biểu biểu quyết', '2. Nghị quyết của Hội đồng nhân dân được thông qua khi có quá nửa tổng số đại biểu Hội đồng nhân dân biểu quyết tán thành;', L72, 'Luật 72/2025/QH15 Điều 35 khoản 2')
add('Thường trực Hội đồng nhân dân: nghị quyết và văn bản hành chính khác', '13. Ban hành nghị quyết và các văn bản hành chính khác về những vấn đề thuộc nhiệm vụ, quyền hạn của mình;', L72, 'Luật 72/2025/QH15 Điều 31 khoản 13')
add('UBND tỉnh: quyết định và văn bản hành chính khác', '10. Ban hành quyết định và các văn bản hành chính khác về những vấn đề thuộc nhiệm vụ, quyền hạn của mình;', L72, 'Luật 72/2025/QH15 Điều 16 khoản 10')
add('Chủ tịch UBND tỉnh: quyết định, chỉ thị và văn bản hành chính khác', '18. Ban hành quyết định, chỉ thị và các văn bản hành chính khác về những vấn đề thuộc nhiệm vụ, quyền hạn của mình;', L72, 'Luật 72/2025/QH15 Điều 17 khoản 18')
add('UBND xã: quyết định và văn bản hành chính khác', '9. Ban hành quyết định và các văn bản hành chính khác về những vấn đề thuộc nhiệm vụ, quyền hạn của mình;', L72, 'Luật 72/2025/QH15 Điều 22 khoản 9')
add('Chủ tịch UBND xã: quyết định và văn bản hành chính khác', '15. Ban hành quyết định và các văn bản hành chính khác về những vấn đề thuộc nhiệm vụ, quyền hạn của mình;', L72, 'Luật 72/2025/QH15 Điều 23 khoản 15 (luật không nêu "chỉ thị" ở cấp xã như ở Điều 17 cấp tỉnh)')
add('UBND (các cấp): quyết định tập thể, quá nửa thành viên biểu quyết', '3. Quyết định của Ủy ban nhân dân phải được quá nửa tổng số thành viên của Ủy ban nhân dân biểu quyết tán thành.', L72, 'Luật 72/2025/QH15 Điều 40 khoản 3')
add('Chủ tịch UBND tỉnh: ký văn bản thuộc thẩm quyền UBND tỉnh, giao Phó Chủ tịch ký theo lĩnh vực', 'e) Ký các văn bản thuộc thẩm quyền của Ủy ban nhân dân cấp tỉnh hoặc giao Phó Chủ tịch Ủy ban nhân dân câp mình ký các văn bản của Ủy ban nhân dân cấp tỉnh, Chủ tịch Ủy ban nhân dân cấp tỉnh', Q314, 'NĐ 314/2025 Quy chế làm việc mẫu UBND cấp tỉnh Điều 4 khoản 3 điểm e; OCR "câp"')
add('Chủ tịch UBND xã: ký quyết định của UBND cấp xã; tờ trình, báo cáo gửi cấp trên', 'a) Quyết định của Ủy ban nhân dân cấp xã; tờ trình, báo cáo, văn bản hành chính của Ủy ban nhân dân cập xã gửi cơ quan nhà nước cấp trên', Q315, 'NĐ 315/2025 Quy chế làm việc mẫu UBND cấp xã Điều 15 khoản 1; OCR "cập"')
add('Phó Chủ tịch UBND xã: ký thay Chủ tịch văn bản thuộc lĩnh vực được phân công', '2. Phó Chủ tịch Ủy ban nhân dân ký thay Chủ tịch Ủy ban nhân dân cấp xã những văn bản thuộc lĩnh vực được phân công phụ trách.', Q315, 'NĐ 315/2025 Điều 15 khoản 2')
add('Chánh Văn phòng UBND xã: ký thừa lệnh Chủ tịch thông báo kết luận', '3. Chánh Văn phòng ký thừa lệnh Chủ tịch Ủy ban nhân dân cấp xã văn bản thông báo kết luận', Q315, 'NĐ 315/2025 Điều 15 khoản 3')

# Công điện: Phụ lục III chỉ nêu chung chủ thể ban hành
add('Công điện: cơ quan, tổ chức hoặc chức danh nhà nước ban hành (không nêu cấp cụ thể)', 'Tên cơ quan, tổ chức hoặc chức danh nhà nước ban hành công điện.', PL,
    'NĐ 30/2020 Phụ lục III Mẫu 1.6 ghi chú 2. Không nguồn nào trong lượt này nêu cấp nào được ban hành công điện: luật cũ trong RANG_BUOC về công điện (không do sở, tạm loại cấp xã) vẫn là luật thực tế, chưa có claim')

with open('claims.jsonl', 'a', encoding='utf-8') as f:
    for c in moi: f.write(json.dumps(c, ensure_ascii=False) + '\n')
print(len(moi), 'claim mới')
