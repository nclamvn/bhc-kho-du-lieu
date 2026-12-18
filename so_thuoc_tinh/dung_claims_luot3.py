"""J1 lượt 3 (18/12/2026, theo lịch): nhóm (a) thân Nghị định 30/2020/NĐ-CP Điều 7–8 (loại "thư công") và Điều 13 (nguyên tắc ký).
Nối vào claims.jsonl, không sửa dòng cũ. Nguồn là bản quét datafiles.chinhphu.vn; bản chữ là OCR tiếng Việt (snapshots/nguon.jsonl).
Đoạn dẫn chứng chép nguyên văn từ bản OCR, kể cả lỗi OCR ("tô chức", "ủy quyên", "cập phó", "thắm quyền", "phiên l báo"...).
Claim cho giá trị đã có (TM., KT., TL., TUQ., ký trực tiếp) là dẫn chứng thứ hai từ thân nghị định, gom chung giá trị trong chieu.json."""
import json
C = [json.loads(l) for l in open('claims.jsonl', encoding='utf-8')]
moi = []
N = 'nd30_2020.ocr.txt'
def add(chieu, gia_tri, span, ex='normalized', tier='A', **kw):
    n = len([c for c in C + moi if c['chieu'] == chieu]) + 1
    moi.append(dict(id=f'{chieu}:{n:02d}', chieu=chieu, gia_tri=gia_tri, evidence_span=span, snapshot=N, extraction=ex, tier=tier, **kw))

# Điều 7: loại văn bản hành chính thứ 29 "thư công" (Phụ lục không có chữ viết tắt, không có mẫu)
add('loai_van_ban', 'Thư công', 'phiên l báo, thư công.', ex='normalized',
    ghi_chu='NĐ 30/2020 Điều 7; "phiên l báo" là lỗi OCR của "phiếu báo". Phụ lục II và III không có chữ viết tắt, không có mẫu cho thư công: viet_tat để trống (honest-null)')

# Điều 8: thành phần thể thức văn bản hành chính
D8 = 'NĐ 30/2020 Điều 8 khoản 2'
for gt, sp in [('chính: Quốc hiệu và Tiêu ngữ', 'a) Quốc hiệu và Tiêu ngữ.'),
               ('chính: Tên cơ quan, tổ chức ban hành', 'b) Tên cơ quan, tổ chức ban hành văn bản.'),
               ('chính: Số, ký hiệu', 'c) Số, ký hiệu của văn bản.'),
               ('chính: Địa danh và thời gian ban hành', 'đ) Địa danh và thời gian ban hành văn bản.'),
               ('chính: Tên loại và trích yếu nội dung', 'đ) Tên loại và trích yếu nội dung văn bản.'),
               ('chính: Nội dung', 'e) Nội dung văn bản.'),
               ('chính: Chức vụ, họ tên, chữ ký người có thẩm quyền', 'ø) Chức vụ, họ tên và chữ ký của người có thâm quyền.'),
               ('chính: Dấu, chữ ký số của cơ quan, tổ chức', 'h) Dấu, chữ ký số của cơ quan, tổ chức.'),
               ('chính: Nơi nhận', 'h) Dấu, chữ ký số của cơ quan, tổ chức. Nơi nhận.')]:
    g = D8 + '; OCR in "đ)" cho "d)", "ø)" cho "g)", "thâm" cho "thẩm"' if sp.startswith(('đ) Địa', 'ø)')) else D8
    if gt.endswith('Nơi nhận'): g = D8 + ' điểm i; OCR mất ký hiệu "i)"'
    add('thanh_phan_the_thuc', gt, sp, ghi_chu=g)
D8 = 'NĐ 30/2020 Điều 8 khoản 3'
for gt, sp in [('bổ sung: Phụ lục', 'bổ sung các thành phần khác a) Phụ lục.'),
               ('bổ sung: Dấu chỉ độ mật, mức độ khẩn, chỉ dẫn phạm vi lưu hành', 'b) Dấu chỉ độ mật, mức độ khẩn, các chỉ dẫn về phạm vi lưu hành.'),
               ('bổ sung: Ký hiệu người soạn thảo, số lượng bản phát hành', 'c) Ký hiệu người soạn thảo văn bản và số lượng bản phát hành.'),
               ('bổ sung: Địa chỉ, thư điện tử, trang TTĐT, điện thoại, Fax', 'd) Địa chỉ cơ quan, tổ chức; thư điện tử; trang thông tin điện tử; số điện thoại; sô Fax.')]:
    add('thanh_phan_the_thuc', gt, sp, ghi_chu=D8 + ('; OCR "sô" cho "số"' if 'sô' in sp else ''))

# Điều 13: chế độ làm việc của cơ quan ban hành
add('che_do_lam_viec', 'chế độ thủ trưởng', '1. Cơ quan, tổ chức làm việc theo chế độ thủ trưởng', ex='normalized', ghi_chu='NĐ 30/2020 Điều 13 khoản 1')
add('che_do_lam_viec', 'chế độ tập thể', '2. Cơ quan, tô chức làm việc theo chế độ tập thể', ex='normalized', ghi_chu='NĐ 30/2020 Điều 13 khoản 2; OCR "tô" cho "tổ"')

# Điều 13: dẫn chứng thân nghị định cho các giá trị thẩm quyền ký đã có
for gt, sp, ex, g in [
    ('ký trực tiếp (không ghi quyền hạn)', 'Người đứng đầu cơ quan, tổ chức có thẩm quyền ký tất cả văn bản do cơ', 'inferred', 'khoản 1: người đứng đầu ký'),
    ('KT.', 'quan, tổ chức ban hành; có thể giao cấp phó ký thay các văn bản thuộc lĩnh', 'inferred', 'khoản 1: cấp phó ký thay'),
    ('TM.', 'Người đứng đầu cơ quan, tổ chức thay mặt tập. thể lãnh đạo ký các văn', 'inferred', 'khoản 2: chế độ tập thể; OCR "tập." cho "tập"'),
    ('KT.', 'thay mặt tập thể, ký thay người đứng đầu cơ quan, tổ chức những văn bản', 'inferred', 'khoản 2: cấp phó cơ quan làm việc tập thể ký thay'),
    ('TUQ.', 'mình ký thừa ủy quyên một sô văn bản mà mình phải ký.', 'inferred', 'khoản 3: ký thừa ủy quyền; OCR "quyên", "sô"'),
    ('TL.', 'thuộc cơ quan, tổ chức ký thừa lệnh một số loại văn bản.', 'inferred', 'khoản 4: ký thừa lệnh')]:
    add('tham_quyen_ky', gt, sp, ex=ex, ghi_chu='NĐ 30/2020 Điều 13 ' + g)

# Điều 13: nguyên tắc ký
for gt, sp, g in [
    ('cấp phó được giao phụ trách, điều hành ký như cấp phó ký thay', 'Trường hợp cấp phó được giao phụ trách, điều hành thì thực hiện ký như cấp phó ký thay cấp trưởng.', 'khoản 1'),
    ('cơ quan tập thể: cấp phó ký thay theo ủy quyền và lĩnh vực được phân công', 'thay mặt tập thể, ký thay người đứng đầu cơ quan, tổ chức những văn bản theo ủy quyên của người đứng đầu và những văn bản thuộc lĩnh vực được phân công phụ trách.', 'khoản 2'),
    ('thừa ủy quyền chỉ trong trường hợp đặc biệt, cho người đứng đầu đơn vị thuộc cơ cấu', '3. Trong trường hợp đặc biệt, người đứng đầu cơ quan, tổ chức có thê ủy quyền cho người đứng đầu cơ quan, tổ chức, đơn vị thuộc cơ cầu tô chức của', 'khoản 3'),
    ('giao ký thừa ủy quyền phải bằng văn bản, giới hạn thời gian và nội dung', 'ủy quyên phải được thực hiện bằng văn bản, giới hạn thời gian và nội dung', 'khoản 3'),
    ('người ký thừa ủy quyền không được ủy quyền lại', 'Người được ký thừa ủy quyên không được ủy quyền lại cho người khác ký.', 'khoản 3'),
    ('văn bản thừa ủy quyền theo thể thức, dấu hoặc chữ ký số của cơ quan ủy quyền', 'Văn bản ký thừa ủy quyền được thực hiện theo thể thức và đóng dấu hoặc ký số của cơ quan, tổ chức ủy quyền.', 'khoản 3'),
    ('người ký thừa lệnh được giao lại cho cấp phó ký thay', 'lệnh được giao lại cho cập phó ký thay.', 'khoản 4; OCR "cập" cho "cấp"'),
    ('giao ký thừa lệnh phải quy định trong quy chế làm việc hoặc quy chế văn thư', 'lệnh phải được quy định cụ thể trong quy chế làm việc hoặc quy chế công tác văn thư của cơ quan, tổ chức.', 'khoản 4'),
    ('người ký chịu trách nhiệm trước pháp luật về văn bản mình ký', '5. Người ký văn bản phải chịu trách nhiệm trước pháp luật về văn bản do mình ký ban hành.', 'khoản 5'),
    ('văn bản giấy: ký bằng bút mực màu xanh, không dùng mực dễ phai', '6. Đối với văn bản giấy, khi ký văn bản dùng bút có mực màu xanh, không dùng các loại mực dê phai.', 'khoản 6; OCR "dê" cho "dễ"'),
    ('văn bản điện tử: người có thẩm quyền ký số', '7. Đối với văn bản điện tử, người có thắm quyền thực hiện ký số.', 'khoản 7; OCR "thắm" cho "thẩm"'),
    ('bản thảo phải do người có thẩm quyền ký văn bản duyệt', '1. Bản thảo văn bản phải do người có thẩm quyền ký văn bản duyệt.', 'Điều 11 khoản 1')]:
    add('nguyen_tac_ky', gt, sp, ghi_chu='NĐ 30/2020 ' + (g if g.startswith('Điều') else 'Điều 13 ' + g))

with open('claims.jsonl', 'a', encoding='utf-8') as f:
    for c in moi: f.write(json.dumps(c, ensure_ascii=False) + '\n')
print(len(moi), 'claim mới')
