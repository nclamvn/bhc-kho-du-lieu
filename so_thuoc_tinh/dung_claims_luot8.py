"""J1 lượt 8 (21/12/2026, lượt 2 trong ngày, chạy tay theo lịch): nhóm (d) Luật Ban hành VBQPPL 2025 và
Nghị định 78/2025, 187/2025: loại văn bản quy phạm, thẩm quyền, thể thức; và xem lại phản hồi luật C0180.

Nguồn (bản quét, OCR pdftoppm -r 200 + tesseract vie; đoạn dẫn chứng chép đúng bản OCR, kể cả lỗi OCR):
  Luật 64/2025/QH15 (đã có: luat_64_2025_qh15.ocr.txt)              bản gốc; Luật 87/2025/QH15 sửa đổi để nhóm (f)
  NĐ 78/2025/NĐ-CP  (vanban.chinhphu.vn docid 213310) → nd_78_2025.ocr.txt      thân nghị định, 63 trang
                                                   → nd_78_2025_pl1.ocr.txt  Phụ lục I (thể thức), 15 trang; bị thay từ 01/7/2025
  NĐ 187/2025/NĐ-CP (docid 214570)                  → nd_187_2025.ocr.txt     thân + Phụ lục I–IV mới, 152 trang

Đoạn dẫn chứng lấy bằng doan(): cắt nguyên văn từ bản chữ đã gộp khoảng trắng (cùng phép chuẩn hoá của kiem_so.py),
nên không có chữ nào do người gõ lại. Chạy:  python3 dung_claims_luot8.py --thu   (in, không ghi)
                                             python3 dung_claims_luot8.py         (nối vào claims.jsonl)
Không sửa dòng cũ (luật 10)."""
import json, sys, re, unicodedata, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def chuan(s): return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip()
_T = {}
def txt(sn):
    if sn not in _T: _T[sn] = chuan(open('snapshots/' + sn, encoding='utf-8').read())
    return _T[sn]
def doan(sn, dau, cuoi=None, sau=None, so_tu=None):
    """Nguyên văn từ chỗ 'dau' (tìm sau mốc 'sau') đến hết 'cuoi', hoặc 'so_tu' từ kể từ 'dau'."""
    t = txt(sn); i0 = t.index(chuan(sau)) if sau else 0
    i = t.index(chuan(dau), i0)
    if cuoi: j = t.index(chuan(cuoi), i) + len(chuan(cuoi))
    elif so_tu: j = i + len(' '.join(t[i:].split(' ')[:so_tu]))
    else: j = i + len(chuan(dau))
    s = t[i:j]; assert len(s) < 700, (dau, len(s)); return s

C = [json.loads(l) for l in open('claims.jsonl', encoding='utf-8')]; moi = []
def add(ch, gia_tri, sn, span, ex='normalized', **kw):
    n = len([c for c in C + moi if c['chieu'] == ch]) + 1
    moi.append(dict(id=f'{ch}:{n:02d}', chieu=ch, gia_tri=gia_tri, evidence_span=span, snapshot=sn, extraction=ex, tier='A', **kw))

L64, N78, P78, N187 = 'luat_64_2025_qh15.ocr.txt', 'nd_78_2025.ocr.txt', 'nd_78_2025_pl1.ocr.txt', 'nd_187_2025.ocr.txt'
GOC = 'bản gốc Luật 64/2025; Luật 87/2025/QH15 sửa đổi chưa đối chiếu (nhóm f)'

# ---- 1. Thẩm quyền ban hành theo loại VBQPPL: Luật 64/2025 Điều 10–22 ----
T = 'vbqppl.tham_quyen'
THQ = [  # (giá trị, đầu đoạn, cuối đoạn hoặc None, mốc 'sau', ghi chú điều khoản)
    ('Luật: Quốc hội ban hành', '1. Quốc hội ban hành luật để quy định:', None, 'Điều 10. Luật, nghị quyết của Quốc hội', 'Điều 10 khoản 1'),
    ('Nghị quyết của Quốc hội: Quốc hội ban hành (thí điểm chính sách mới; tạm ngưng, điều chỉnh hiệu lực luật; vấn đề khác do Quốc hội quyết định)', '2. Quốc hội ban hành nghị quyết để quy định:', 'c) Vấn đề khác do Quốc hội quyết định.', 'Điều 10. Luật, nghị quyết của Quốc hội', 'Điều 10 khoản 2; OCR "thâm" cho "thẩm"'),
    ('Pháp lệnh: Ủy ban Thường vụ Quốc hội ban hành khi được Quốc hội giao', '1. Ủy ban Thường vụ Quốc hội ban hành pháp lệnh trong trường hợp được Quốc hội giao.', None, None, 'Điều 11 khoản 1'),
    ('Nghị quyết của Ủy ban Thường vụ Quốc hội: giải thích Hiến pháp, luật, pháp lệnh; hướng dẫn hoạt động của HĐND; nội dung được Quốc hội giao', '2. Ủy ban Thường vụ Quốc hội ban hành nghị quyết để quy định:', 'Giải thích Hiến pháp, luật, nghị quyết của Quốc hội và pháp lệnh, nghị quyết của Ủy ban Thường vụ Quốc hội;', None, 'Điều 11 khoản 2; OCR "_8)" cho "a)"'),
    ('Lệnh, quyết định của Chủ tịch nước: Chủ tịch nước ban hành', 'Chủ tịch nước ban hành lệnh, quyết định để quy định:', None, None, 'Điều 12'),
    ('Nghị quyết liên tịch: Ủy ban Thường vụ Quốc hội, Chính phủ, Đoàn Chủ tịch UBTƯ MTTQ Việt Nam ban hành, về công tác bầu cử', 'Ủy ban Thường vụ Quốc hội, Chính phủ, Đoàn Chủ tịch Ủy ban Trung ương Mặt trận Tô quốc Việt Nam ban hành nghị quyết liên tịch', 'công tác bầu cử đại biêu Quốc hội, đại biêu Hội đồng nhân dân.', 'Điều 13. Nghị quyết liên tịch', 'Điều 13; OCR "Tô quốc" cho "Tổ quốc", "biêu" cho "biểu"'),
    ('Nghị định: Chính phủ ban hành', '1. Chính phủ ban hành nghị định để quy định:', None, None, 'Điều 14 khoản 1'),
    ('Nghị định quy định vấn đề thuộc thẩm quyền Quốc hội, UBTVQH chưa đủ điều kiện làm luật, pháp lệnh: phải được UBTVQH đồng ý trước khi ban hành', 'Trước khi ban hành nghị định này phải được sự đồng ý của Ủy ban Thường vụ Quốc hội.', None, None, 'Điều 14 khoản 1 điểm c'),
    ('Nghị quyết của Chính phủ: Chính phủ ban hành (vấn đề cấp bách áp dụng có thời hạn; tạm ngưng, điều chỉnh hiệu lực nghị định; thí điểm chính sách)', '2. Chính phủ ban hành nghị quyết để quy định:', None, None, 'Điều 14 khoản 2'),
    ('Quyết định (QPPL) của Thủ tướng Chính phủ: Thủ tướng ban hành', 'Thủ tướng Chính phủ ban hành quyết định để quy định:', None, None, 'Điều 15'),
    ('Nghị quyết của Hội đồng Thẩm phán TANDTC: hướng dẫn áp dụng thống nhất pháp luật trong xét xử', '1. Hội đồng Thâm phán Tòa án nhân dân tối cao ban hành nghị quyết hướng dẫn áp dụng thống nhất pháp luật trong xét xử.', None, None, 'Điều 16 khoản 1; OCR "Thâm" cho "Thẩm"'),
    ('Thông tư của Chánh án TANDTC: quản lý các Tòa án nhân dân, Tòa án quân sự', '2. Chánh án Tòa án nhân dân tối cao ban hành thông tư để quy định việc quản lý các Tòa án nhân dân, Tòa án quân sự', None, None, 'Điều 16 khoản 2'),
    ('Thông tư của Viện trưởng VKSNDTC: Viện trưởng ban hành', 'Viện trưởng Viện kiểm sát nhân dân tối cao ban hành thông tư để quy định', None, 'Điều 17. Thông tư của Viện trưởng', 'Điều 17'),
    ('Thông tư của Bộ trưởng, Thủ trưởng cơ quan ngang Bộ: quy định chi tiết nội dung được giao; biện pháp quản lý nhà nước của mình', 'Bộ trưởng, Thủ trưởng cơ quan ngang Bộ ban hành thông tư để quy định:', None, None, 'Điều 18'),
    ('Thông tư của Tổng Kiểm toán nhà nước: chuẩn mực, quy trình, hồ sơ kiểm toán nhà nước', 'Tổng Kiểm toán nhà nước ban hành thông tư để quy định chuẩn mực kiểm', 'toán nhà nước, quy trình kiêm toán, hồ sơ kiêm toán', None, 'Điều 19; OCR "kiêm" cho "kiểm"'),
    ('Thông tư liên tịch: giữa Chánh án TANDTC, Viện trưởng VKSNDTC, Tổng KTNN, Bộ trưởng (phối hợp tố tụng, thi hành án, tạm giữ, tạm giam; phòng, chống tham nhũng; bồi thường nhà nước)', 'ban hành thông tư liên tịch để quy định việc phôi hợp trong việc thực hiện trình', 'tự, thủ tục tố tụng, thi hành án, thi hành tạm giữ, tạm giam;', None, 'Điều 20 khoản 1; OCR "phôi" cho "phối"'),
    ('Không ban hành thông tư liên tịch giữa Bộ trưởng, Thủ trưởng cơ quan ngang Bộ với nhau', '2. Không ban hành thông tư liên tịch giữa Bộ trưởng, Thủ trưởng cơ quan ngang Bộ.', None, None, 'Điều 20 khoản 2'),
    ('Nghị quyết (QPPL) của HĐND cấp tỉnh: HĐND cấp tỉnh ban hành', '1. Hội đồng nhân dân cắp tỉnh ban hành nghị quyết để quy định:', None, None, 'Điều 21 khoản 1; OCR "cắp" cho "cấp"'),
    ('Quyết định (QPPL) của UBND cấp tỉnh: UBND cấp tỉnh ban hành', '2. Ủy ban nhân dân cấp tỉnh ban hành quyết định để quy định:', None, None, 'Điều 21 khoản 2'),
    ('VBQPPL của chính quyền địa phương ở đơn vị hành chính - kinh tế đặc biệt: theo Luật này và văn bản khác của Quốc hội', '1. Chính quyền địa phương ở đơn vị hành chính - kinh tế đặc biệt ban', 'phạm pháp luật khác có liên quan của Quốc hội.', None, 'Điều 22 khoản 1'),
    ('Nghị quyết của HĐND cấp huyện (bản gốc Luật 64/2025): chỉ vấn đề được luật, nghị quyết Quốc hội giao; được phân cấp', '2. Hội đồng nhân dân cấp huyện ban hành nghị quyết để quy định những', 'được phân câp.', None, 'Điều 22 khoản 2; ' + GOC + '; cấp huyện không còn từ 01/7/2025'),
    ('Quyết định của UBND cấp huyện (bản gốc Luật 64/2025): chỉ vấn đề được luật, nghị quyết Quốc hội giao; phân cấp', '3. Ủy ban nhân dân cấp huyện ban hành quyết định để quy định những vấn', 'quyền hạn được phân cập.', None, 'Điều 22 khoản 3; ' + GOC + '; cấp huyện không còn từ 01/7/2025'),
]
for g, dau, cuoi, sau, gc in THQ:
    gc = gc if 'bản gốc' in gc else gc + '; ' + GOC
    add(T, g, L64, doan(L64, dau, cuoi=cuoi, sau=sau), ghi_chu='Luật 64/2025 ' + gc)

# ---- 2. Nguyên tắc: định nghĩa, sửa đổi, thay thế, bãi bỏ, căn cứ ban hành ----
N = 'vbqppl.nguyen_tac'
add(N, 'VBQPPL là văn bản chứa quy phạm pháp luật, ban hành đúng thẩm quyền, hình thức, trình tự, thủ tục theo Luật', L64,
    doan(L64, 'Văn bản quy phạm pháp luật là văn bản có chứa quy phạm pháp luật,', cuoi='Luật này.', sau='Điều 2. Văn bản quy phạm pháp luật'), ghi_chu='Luật 64/2025 Điều 2; OCR "thâm quyên" cho "thẩm quyền"')
add(N, 'VBQPPL chỉ được sửa đổi, bổ sung, thay thế bằng VBQPPL của chính cơ quan, người đã ban hành văn bản đó (trừ ngoại lệ luật định)', L64,
    doan(L64, '1. Văn bản quy phạm pháp luật chỉ được sửa đổi, bổ sung, thay thế bằng', cuoi='hành văn bản đó'), ghi_chu='Luật 64/2025 Điều 8 khoản 1; ' + GOC)
add(N, 'VBQPPL bị bãi bỏ bằng văn bản của chính cơ quan, người đã ban hành hoặc của cơ quan, người có thẩm quyền', L64,
    doan(L64, '2. Văn bản quy phạm pháp luật bị bãi bỏ bằng văn bản của chính cơ quan,', cuoi='người có thâm quyên đã ban hành văn bản đó hoặc băng văn bản của cơ quan,'), ghi_chu='Luật 64/2025 Điều 8 khoản 2; OCR "băng" cho "bằng"')
add(N, 'Văn bản sửa đổi, thay thế, bãi bỏ phải nêu rõ tên văn bản và phần, chương, mục, điều, khoản, điểm bị sửa', L64,
    doan(L64, '3. Văn bản sửa đôi, bổ sung, thay thế, bãi bỏ hoặc đình chỉ việc thi hành văn', cuoi='khoản, điêm của văn bản bị sửa đôi, bô sung, thay thế, bãi bỏ'), ghi_chu='Luật 64/2025 Điều 8 khoản 3; lỗi OCR giữ nguyên')
add(N, 'Ban hành văn bản thay thế khi thay đổi cơ bản chính sách, phạm vi, đối tượng hoặc sửa quá một phần hai tổng số điều', L64,
    doan(L64, '4. Ban hành văn bản quy phạm pháp luật thay thế văn bản quy phạm pháp', cuoi='b) Sửa đổi, bỗ sung về nội dung quá một phần hai tổng số điều.'), ghi_chu='Luật 64/2025 Điều 8 khoản 4')
add(N, 'Một VBQPPL có thể đồng thời sửa đổi, thay thế, bãi bỏ nhiều VBQPPL do cùng một cơ quan ban hành', L64,
    doan(L64, '6. Văn bản quy phạm pháp luật có thể được ban hành để đồng thời sửa đổi,', cuoi='cùng một cơ quan, người có thâm quyền ban hành.'), ghi_chu='Luật 64/2025 Điều 8 khoản 6')
add(N, 'Căn cứ ban hành là VBQPPL có hiệu lực pháp lý cao hơn đang có hiệu lực, hoặc đã ban hành và có hiệu lực trước hoặc cùng lúc với văn bản được ban hành', N78,
    doan(N78, 'Căn cứ ban hành văn bản là văn bản quy phạm pháp luật có hiệu lực pháp', cuoi='hiệu lực nhưng phải có hiệu lực trước hoặc cùng thời điểm với văn bản được ban hành.'), ghi_chu='NĐ 78/2025 Điều 62 (NĐ 187/2025 không sửa Điều 62: suy luận từ danh mục 39 khoản sửa ở Điều 1 NĐ 187)')
add(N, 'Căn cứ ban hành gồm văn bản quy định thẩm quyền, chức năng của cơ quan ban hành và văn bản cao hơn quy định nội dung, cơ sở ban hành', N78,
    doan(N78, 'Căn cứ ban hành văn bản bao gồm văn bản quy phạm pháp luật quy định', cuoi='bản.', sau='Điều 62. Căn cứ ban hành'), ghi_chu='NĐ 78/2025 Điều 62; OCR "thấm quyền" cho "thẩm quyền"')

# ---- 3. Thể thức VBQPPL: Luật 64/2025 Điều 7, NĐ 78/2025 Điều 61, 71 ----
F = 'vbqppl.the_thuc'
add(F, 'ngôn ngữ: tiếng Việt, chính xác, phổ thông, thống nhất, rõ ràng, dễ hiểu', L64,
    doan(L64, '1. Ngôn ngữ được sử dụng trong văn bản quy phạm pháp luật là tiếng Việt,', cuoi='diễn đạt rõ ràng, dê hiều.'), ghi_chu='Luật 64/2025 Điều 7 khoản 1; OCR "phô thông", "dê hiều"')
add(F, 'bố cục: phần, chương, mục, tiểu mục, điều, khoản, điểm; phần, chương, mục, tiểu mục, điều phải có tên', L64,
    doan(L64, '2. Văn bản quy phạm pháp luật có thể được bố cục theo phân, chương, mục,', cuoi='điêu phải có tên.'), ghi_chu='Luật 64/2025 Điều 7 khoản 2; OCR "phân" cho "phần"')
add(F, 'số, ký hiệu thể hiện số thứ tự, năm ban hành, loại văn bản, cơ quan hoặc người ban hành', L64,
    doan(L64, '3. Văn bản quy phạm pháp luật phải đánh số, ký hiệu bảo đảm thể hiện', cuoi='ban hành văn bản.', sau='Điều 7. Ngôn ngữ'), ghi_chu='Luật 64/2025 Điều 7 khoản 3; OCR "TỐ" cho "rõ"')
add(F, 'tên văn bản = tên loại văn bản + tên gọi (câu ngắn gọn phản ánh nội dung chủ yếu)', N78,
    doan(N78, '1. Tên văn bản gồm tên loại văn bản và tên gọi của văn bản.', cuoi='nội dung chủ yếu của văn bản.', sau='Điều 61. Tên văn bản quy phạm pháp luật'), ghi_chu='NĐ 78/2025 Điều 61')
A71 = 'Điều 71. Thể thức, kỹ thuật trình bày văn bản quy phạm pháp luật'
G71 = 'NĐ 78/2025 Điều 71 khoản 2 (NĐ 187/2025 không sửa Điều 71: suy luận từ danh mục khoản sửa ở Điều 1 NĐ 187)'
for g, dau, gc in [('chính: Quốc hiệu và Tiêu ngữ', '2. Các thành phần chính của văn bản quy phạm pháp luật gồm: a) Quốc hiệu và Tiêu ngữ;', ''),
                   ('chính: Tên cơ quan, tổ chức ban hành', 'b) Tên cơ quan, tổ chức ban hành văn bản;', ''),
                   ('chính: Số, ký hiệu', 'c) Số, ký hiệu của văn bản;', ''),
                   ('chính: Địa danh ban hành (nếu có)', 'đ) Địa đanh ban hành văn bản (nếu có);', '; OCR "đ)" cho "d)", "đanh" cho "danh"'),
                   ('chính: Thời gian thông qua hoặc ban hành', 'đ) Thời gian thông qua hoặc ban hành văn bản;', ''),
                   ('chính: Tên loại và trích yếu nội dung', 'e) Tên loại và trích yếu nội dung văn bản;', ''),
                   ('chính: Nội dung', '8Ø) Nội dung văn bản;', '; OCR "8Ø)" cho "g)"'),
                   ('chính: Chức vụ, họ tên, chữ ký người có thẩm quyền', 'h) Chức vụ, họ tên và chữ ký của người có thẩm quyền ký văn bản;', ''),
                   ('chính: Dấu, chữ ký của cơ quan, người có thẩm quyền ban hành', '1) Dấu, chữ ký của cơ quan, người có thâm quyền ban hành văn bản;', '; OCR "1)" cho "i)"'),
                   ('chính: Nơi nhận (nếu có)', 'k) Nơi nhận (nếu có).', '')]:
    add(F, g, N78, doan(N78, dau, sau=A71), ghi_chu=G71 + gc)
G71b = G71.replace('khoản 2', 'khoản 3')
for g, dau, gc in [('bổ sung: Phụ lục', '3. Ngoài các thành phần quy định tại khoản 2 Điều này, văn bản có thể bổ sung các thành phân sau đây: a) Phụ lục;', ''),
                   ('bổ sung: Dấu chỉ độ mật, mức độ khẩn', 'b) Dấu chỉ độ mật, mức độ khẩn;', ''),
                   ('bổ sung: Ký hiệu người soạn thảo, số lượng bản phát hành', 'c) Ký hiệu của người soạn thảo văn bản và số lượng bản phát hành;', ''),
                   ('bổ sung: Địa chỉ, thư điện tử, cổng hoặc trang TTĐT', '__ đ) Địa chỉ cơ quan, tổ chức; thư điện tử; cổng hoặc trang thông tin điện tử.', '; OCR "__ đ)" cho "d)"')]:
    add(F, g, N78, doan(N78, dau, sau=A71), ghi_chu=G71b + gc)
add(F, 'VBQPPL đánh số riêng cho từng loại văn bản của cơ quan, người ban hành', N78,
    doan(N78, '5. Văn bản quy phạm pháp luật được đánh số riêng cho từng loại văn bản', cuoi='ban hành.', sau=A71), ghi_chu='NĐ 78/2025 Điều 71 khoản 5')
add(F, 'kỹ thuật trình bày (khổ giấy, lề, phông, cỡ chữ, viết hoa, vị trí thành phần, số trang) theo Phụ lục I nghị định', N78,
    doan(N78, '4. Kỹ thuật trình bày văn bản bao gồm: khô giấy, kiểu trình bày, định lề', cuoi='hành kèm theo Nghị định này.', sau=A71),
    ghi_chu='NĐ 78/2025 Điều 71 khoản 4; Phụ lục I áp dụng là Phụ lục I NĐ 187/2025 từ 01/7/2025 (xem vbqppl.van_ban)')

# ---- 4. Kỹ thuật trình bày: Phụ lục I NĐ 187/2025 (áp dụng từ 01/7/2025) ----
K = 'vbqppl.ky_thuat_trinh_bay'
PL = '(Kèm theo Nghị định số 187/2025/NĐ-CP'
G187 = 'NĐ 187/2025 Phụ lục I (thay Phụ lục I NĐ 78/2025 từ 01/7/2025)'
KT = [  # (giá trị, đầu, cuối, mục)
    ('khổ giấy A4 (210 mm x 297 mm)', '1. Văn bản được trình bày trên trang giấy khổ A4', 'mi-li-mét (mm)).', 'Phần I mục 1'),
    ('trình bày theo chiều dài khổ A4; phụ lục có bảng, biểu có thể theo chiều rộng', '2. Kiểu trình bày: Theo chiều dài của khổ A4.', 'có thể được trình bảy theo chiều rộng.', 'Phần I mục 2; OCR "bảy" cho "bày"'),
    ('lề trên, dưới, phải 15–20 mm; lề trái 30–35 mm', '3. Định lề trang: Cách mép trên và mép dưới, mép phải 15 - 20 mi-li-mét', 'cách mép trái 30 - 35 mi-li-mét (mm).', 'Phần I mục 3'),
    ('phông Times New Roman, Unicode TCVN 6909:2001, màu đen', '4. Phông chữ: Phông chữ tiếng Việt, kiểu chữ Times New Roman,', 'TCVN 6909:2001, màu đen.', 'Phần I mục 4'),
    ('số trang: số Ả Rập, cỡ 13, không hiện ở trang đầu, canh giữa lề trên', '7. Trang của văn bản được đánh số thứ tự bằng số Ả Rập, cỡ chữ 13,', 'phần lề trên của văn bản.', 'Phần I mục 7'),
    ('Quốc hiệu: in hoa, cỡ 12–13, đứng, đậm, trên cùng bên phải trang đầu', 'c) Quốc hiệu: “CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM? được trình.', 'bền phải trang đầu tiên của văn bản.', 'Phần II mục 1 điểm c; OCR "?" cho dấu ngoặc kép đóng, "bền" cho "bên"'),
    ('Tiêu ngữ: in thường, cỡ 13–14, đứng, đậm, canh giữa dưới Quốc hiệu, gạch nối có cách chữ, đường kẻ dưới bằng độ dài dòng chữ', 'd) Tiêu ngữ: “Độc lập - Tự do - Hạnh phúc” được trình bày bằng chữ m', 'của dòng chữ.', 'Phần II mục 1 điểm d; OCR "m" cho "in"'),
    ('tên cơ quan hoặc chức danh ban hành: một dòng, in hoa, cỡ 12–13, đậm, trên cùng bên trái; đường kẻ dưới 1/3–1/2 dòng chữ', 'b) Tên cơ quan hoặc chức danh nhà nước của người có thẩm quyền ban hành', 'và đặt ở giữa, cân đối với dòng chữ.', 'Phần II mục 2 điểm b'),
    ('lệnh, quyết định của Chủ tịch nước: hình Quốc huy phía trên chức danh Chủ tịch nước', 'Đối với lệnh, quyết định của Chủ tịch nước, phía trên chức danh Chủ tịch', 'nước trình bày hình Quốc huy.', 'Phần II mục 2'),
    ('số, ký hiệu luật, nghị quyết Quốc hội, pháp lệnh, nghị quyết UBTVQH: loại văn bản, số thứ tự, năm, tên viết tắt cơ quan, số khóa Quốc hội', 'a) Số, ký hiệu của luật, nghị quyết của Quốc hội, pháp lệnh, nghị quyết của', 'tên viết tắt của cơ quan ban hành văn bản và số khóa Quốc hội.', 'Phần II mục 3 điểm a'),
    ('số, ký hiệu nghị quyết liên tịch, thông tư liên tịch: số thứ tự, năm, viết tắt loại, viết tắt các cơ quan cùng ban hành', 'b) Số, ký hiệu của nghị quyết liên tịch, thông tư liên tịch gồm số thứ tự của', 'quan cùng ban hành văn bản.', 'Phần II mục 3 điểm b'),
    ('số, ký hiệu lệnh, quyết định Chủ tịch nước: số thứ tự, năm, viết tắt loại, chữ viết tắt chức danh Chủ tịch nước', 'c) Số, ký hiệu của lệnh, quyết định của Chủ tịch nước gồm có số thứ tự của', 'danh nhà nước của người có thâm quyền ban hành văn bản.', 'Phần II mục 3 điểm c'),
    ('số, ký hiệu VBQPPL khác: số thứ tự, năm ban hành, viết tắt tên loại, viết tắt cơ quan hoặc chức danh ban hành', 'd) Số, ký hiệu của các văn bản quy phạm pháp luật khác gồm số thứ tự của', 'hành văn bản.', 'Phần II mục 3 điểm d'),
    ('ký hiệu: in hoa, cỡ 13, đứng; giữa số và ký hiệu có "/", giữa các nhóm chữ viết tắt có "-", không cách chữ', 'của văn bản được trình bày bằng chữ in hoa, cỡ chữ 13, kiểu chữ đứng. Giữa số', 'văn bản có dấu gạch nối (-), không cách chữ.', 'Phần II mục 3 điểm đ'),
    ('số thứ tự đánh theo từng loại văn bản trong năm, từ 01 (01/01–31/12); cơ quan hình thành do sắp xếp bộ máy: số 01 tính từ ngày chính thức hoạt động; năm ghi đủ các số', '- Số của văn bản được ghi bằng chữ số Ả Rập, gồm số thứ tự đăng ký được', 'năm ban hành phải ghi đầy đủ các số.', 'Phần II mục 3 điểm đ; vế "cơ quan hình thành do sắp xếp" mới so với Phụ lục I NĐ 78/2025'),
    ('từ "Số" in thường, cỡ 13, sau có dấu hai chấm; số nhỏ hơn 10 thêm 0 phía trước', '“Số” được trình bày bằng chữ in thường, cỡ chữ 13, kiểu chữ đứng; sau từ “Số”', 'với những số nhỏ hơn 10 phải ghỉ thêm số 0 phía trước.', 'Phần II mục 3 điểm đ; OCR "ghỉ" cho "ghi"'),
    ('số khóa Quốc hội trong số, ký hiệu: số Ả Rập (vd. QH15)', '- Số khóa Quốc hội được thể hiện bằng số Ả Rập.', None, 'Phần II mục 3 điểm đ; Phụ lục I NĐ 78/2025 ghi "số La Mã" (xem vbqppl.ky_thuat_trinh_bay bản NĐ 78)'),
    ('tên luật, pháp lệnh: in hoa, cỡ 14, đứng, đậm, canh giữa; tên loại và tên gọi trên các dòng riêng', 'a) Tên luật, pháp lệnh được trình bày bằng chữ in hoa, cỡ chữ 14, kiểu chữ', 'của văn bản được trình bảy trên các dòng riêng.', 'Phần II mục 4 điểm a; OCR "đúng" cho "đứng"'),
    ('văn bản khác: tên loại in hoa, cỡ 14, đứng, đậm, canh giữa; tên gọi in thường, cỡ 13–14, đứng, đậm, dưới tên loại', '- Tên loại văn bản được trình bày bằng chữ in hoa, cỡ chữ 14, kiểu chữ đứng,', 'văn bản.', 'Phần II mục 4 điểm b'),
    ('địa danh văn bản trung ương: tên tỉnh, thành phố nơi cơ quan đóng trụ sở; địa phương: tên chính thức của đơn vị hành chính', '- Địa danh trong văn bản do cơ quan nhà nước ở trung ương ban hành (nếu', 'là tên gọi chính thức của đơn vị hành chính của cơ quan ban hành văn bản.', 'Phần II mục 6 điểm a; OCR "thành phế" cho "thành phố"'),
    ('ngày, tháng, năm: ngày thông qua hoặc ký ban hành, viết đủ, số Ả Rập; số nhỏ hơn 10 và tháng 1, 2 thêm 0', 'Ngày, tháng, năm ban hành văn bản là ngày, tháng, năm văn bản được thông', 'tháng 1, 2 thì thêm sô 0 phía trước.', 'Phần II mục 6 điểm b'),
    ('địa danh, ngày tháng năm cùng dòng với số, ký hiệu (trừ văn bản Quốc hội, UBTVQH, HĐND); in thường, cỡ 13–14, nghiêng', 'Địa danh, ngày, tháng, năm ban hành văn bản quy phạm pháp luật, trừ văn', 'đối với Quốc hiệu và Tiêu ngữ.', 'Phần II mục 6 điểm b'),
    ('nghị định, nghị quyết Chính phủ: TM. Chính phủ, Thủ tướng ký; nghị quyết HĐTP: Chánh án ký TM.; quyết định UBND các cấp: TM. UBND, Chủ tịch ký', '- Đối với nghị định, nghị quyết ‹ của Chính phủ thì Thủ tướng Chính phủ thay', 'trước từ “Chính phủ”, “Hội đồng Thắm phán”, “Ủy ban nhân dân”.', 'Phần II mục 7 điểm a; OCR "‹", "Thâm", "Thắm"'),
    ('quyết định Thủ tướng, thông tư (Bộ trưởng, Chánh án, Viện trưởng, Tổng KTNN), quyết định Chủ tịch UBND cấp tỉnh: ghi chức vụ người ký (không TM.)', '- Đối với quyết định của Thủ tướng Chính phủ, thông tư của Bộ trưởng, Thủ', 'ban nhân dân cấp tỉnh thì ghi chức vụ của người ký văn bản.', 'Phần II mục 7 điểm a; vế "không TM." là suy luận từ việc không ghi chữ TM. như các văn bản tập thể; "Chủ tịch UBND cấp tỉnh" mới so với NĐ 78 (Luật 87/2025, nhóm f)'),
    ('nghị quyết liên tịch: Chủ tịch Quốc hội, Thủ tướng, Chủ tịch UBTƯ MTTQ ký TM. từng cơ quan', '- Đối với nghị quyết liên tịch thì phải ghi rõ tên cơ quan và chức vụ của người', 'Tổ quốc Việt Nam”.', 'Phần II mục 7 điểm a'),
    ('thông tư liên tịch: người đứng đầu các cơ quan cùng ký; cơ quan chủ trì bên phải, cơ quan cùng ký bên trái', '- Đối với thông tư liên tịch thì Chánh án Tòa án nhân dân tối cao, Viện', 'văn bản được trình bày phía bên trái.', 'Phần II mục 7 điểm a'),
    ('nghị quyết HĐND các cấp: Chủ tịch HĐND ký', '- Đối với nghị quyết của Hội đồng nhân dân các cấp thì Chủ tịch Hội đồng nhân dân ký.', None, 'Phần II mục 7 điểm a; Phụ lục I NĐ 78/2025 ghi "ký chứng thực"'),
    ('cấp phó được giao ký thay: ghi "KT." trước chức vụ người có thẩm quyền', 'Trường hợp cơ quan, người có thẩm quyền ký văn bản quy phạm pháp luật', 'chữ “KT.” vào trước chức vụ của người có thâm quyền ký văn bản.', 'Phần II mục 7 điểm b'),
    ('chức vụ người ký: in hoa, cỡ 13, đứng, đậm; họ tên: in thường, cỡ 13–14, đứng, đậm', 'b) Chức vụ của người có thẩm quyền ký văn bản được trình bày bằng chữ in', 'hoa, cỡ chữ 13, kiểu chữ đứng, đậm.', 'Phần II mục 7 điểm b (họ tên ở điểm c)'),
    ('dấu đóng sau khi người có thẩm quyền ký, theo pháp luật về công tác văn thư', 'Dấu được đóng trên văn bán quy phạm pháp luật sau khi người có thẩm', 'pháp luật về công tác văn thư.', 'Phần II mục 8 điểm a; OCR "bán" cho "bản"'),
    ('nơi nhận có thể gồm: cơ quan giám sát, kiểm tra; cơ quan công báo; cơ quan thi hành; cơ quan, tổ chức, cá nhân liên quan; đơn vị lưu và đơn vị soạn thảo', 'b) Tùy theo nội dung của văn bản, nơi nhận văn bản có thể gồm:', '- Cơ quan công báo;', 'Phần II mục 8 điểm b (đoạn dẫn chứng đến "Cơ quan công báo"; các dòng sau nằm sang trang)'),
    ('"Nơi nhận" in thường, cỡ 12, nghiêng, đậm; danh sách cỡ 11, mỗi nơi một dòng, gạch đầu dòng, cuối dòng chấm phẩy', '- Phần liệt kê các cơ quan, tổ chức, đơn vị và cá nhân nhận văn bản được trình', 'chấm phây (;).', 'Phần II mục 8 điểm c; OCR "phây" cho "phẩy"'),
    ('dòng cuối nơi nhận: "Lưu: VT, <viết tắt đơn vị soạn thảo> (số bản)."', '- Dòng cuối cùng bao gồm chữ “Lưu” sau có dấu hai chấm (:), tiếp theo là chữ', 'và số lượng bản lưu, cuỗi cùng là đấu chấm ().', 'Phần II mục 8 điểm c; OCR mất dấu trong ngoặc'),
    ('căn cứ ban hành: in thường, cỡ 14, nghiêng, dưới tên văn bản; mỗi căn cứ một dòng, cuối dòng chấm phẩy', 'Căn cứ ban hành văn bản được trình bày bằng chữ In thường, cỡ chữ 14, kiểu', 'cuối dòng có dấu chấm phây (;).', 'Phần III mục 1'),
    ('nghị quyết Quốc hội, UBTVQH: sau căn cứ là "QUYẾT NGHỊ:" in hoa, cỡ 14, đứng, đậm, canh giữa', 'b) Đối với nghị quyết của Quốc hội, nghị quyết của Ủy ban Thường vụ Quốc', 'đặt canh giữa theo chiều ngang của văn bản.', 'Phần III mục 1 điểm b; OCR "?" cho dấu ngoặc kép đóng'),
    ('nội dung: in thường, cỡ 13–14, đứng, căn đều hai lề; lùi đầu dòng 1–1,27 cm; cách đoạn tối thiểu 6 pt; cách dòng từ đơn đến 1,5 lines', 'a) Nội dung văn bản được trình bày bằng chữ in thường, cỡ chữ 13 - 14, kiểu', 'tối đa là 1,5 lines.', 'Phần III mục 2 điểm a'),
    ('"Phần", "Chương": số thứ tự số La Mã; tên phần, chương in hoa, cỡ 14, đứng, đậm, canh giữa', '- Từ “Phần”, “Chương” và số thứ tự của phần, chương được trình bày bằng', 'chữ đứng, đậm, đặt canh giữa theo chiêu ngang của văn bản.', 'Phần III mục 2 điểm b'),
]
for g, dau, cuoi, gc in KT:
    add(K, g, N187, doan(N187, dau, cuoi=cuoi, sau=PL), ex='inferred' if 'suy luận' in gc else 'normalized', ghi_chu=G187 + ', ' + gc)
# hai điểm khác giữa Phụ lục I NĐ 78/2025 (01/4–30/6/2025) và bản NĐ 187/2025
add(K, 'bản NĐ 78/2025 (01/4–30/6/2025): số khóa Quốc hội trong số, ký hiệu ghi bằng số La Mã', P78,
    doan(P78, '- Số khóa Quốc hội được thể hiện bằng số La Mã.'), ghi_chu='NĐ 78/2025 Phụ lục I Phần II mục 3 điểm đ; đã bị thay bằng Phụ lục I NĐ 187/2025 (số Ả Rập)')
add(K, 'bản NĐ 78/2025 (01/4–30/6/2025): nghị quyết HĐND các cấp do Chủ tịch HĐND ký chứng thực', P78,
    doan(P78, '- Đối với nghị quyết của Hội đồng nhân dân các cấp thì Chủ tịch Hội đồng', cuoi='nhân dân ký chứng thực.'), ghi_chu='NĐ 78/2025 Phụ lục I Phần II mục 7 điểm a; NĐ 187/2025 đổi thành "Chủ tịch Hội đồng nhân dân ký"')

# ---- 5. Hiệu lực các văn bản ----
H = 'vbqppl.van_ban'
add(H, 'Luật 64/2025/QH15 có hiệu lực từ 01/4/2025', L64,
    doan(L64, '1. Luật này có hiệu lực thi hành từ ngày 01 tháng 4 năm 2025,', sau='Điều 71. Hiệu lực thi hành'), ghi_chu='Luật 64/2025 Điều 71 khoản 1')
add(H, 'Luật 80/2015/QH13 (sửa đổi bởi Luật 63/2020/QH14) hết hiệu lực khi Luật 64/2025 có hiệu lực, trừ các khoản chuyển tiếp', L64,
    doan(L64, 'Luật Ban hành văn bản quy phạm pháp luật số 80/2015/QH13 đã được', cuoi='từ ngày Luật này có hiệu lực thi hành,', sau='Điều 71. Hiệu lực thi hành'), ghi_chu='Luật 64/2025 Điều 71 khoản 3; OCR "3u" cho "3."')
add(H, 'NĐ 78/2025/NĐ-CP có hiệu lực từ 01/4/2025', N78,
    doan(N78, '1. Nghị định này có hiệu lực thi hành từ ngày 01 tháng 4 năm 2025.', sau='Điều 78. Hiệu lực thi hành'), ghi_chu='NĐ 78/2025 Điều 78 khoản 1')
add(H, 'NĐ 34/2016/NĐ-CP và NĐ 154/2020/NĐ-CP hết hiệu lực từ 01/4/2025 (khi NĐ 78/2025 có hiệu lực)', N78,
    doan(N78, '2. Các nghị định sau hết hiệu lực kế từ ngày nghị định này có hiệu lực thi hành:', cuoi='Nghị định số 154/2020/NĐ-CP ngày 31 tháng 12 năm 2020 của Chính', sau='Điều 78. Hiệu lực thi hành'),
    ghi_chu='NĐ 78/2025 Điều 78 khoản 2 điểm a, b; điểm c (nghị định sửa đổi ngày 25/5/2024) OCR ra số "29/2024" khác chỉ mục (59/2024/NĐ-CP) nên không dùng')
add(H, 'NĐ 187/2025/NĐ-CP có hiệu lực từ 01/7/2025, sửa đổi NĐ 78/2025 và NĐ 79/2025', N187,
    doan(N187, 'Nghị định này có hiệu lực thi hành từ ngày 01 tháng 7 năm 2025.', sau='Điều 4. Hiệu lực thi hành'), ghi_chu='NĐ 187/2025 Điều 4')
add(H, 'NĐ 187/2025 thay Phụ lục I (thể thức, kỹ thuật trình bày) và Phụ lục II, III, IV của NĐ 78/2025', N187,
    doan(N187, 'a) Thay thế Phụ lục I ban hành kèm theo Nghị định số 78/2025/NĐ-CP', cuoi='bằng Phụ lục I ban hành kèm theo Nghị định này;'), ghi_chu='NĐ 187/2025 Điều 3 khoản 3 điểm a (điểm b, c, d thay Phụ lục II, III, IV)')
add(H, 'NĐ 187/2025 căn cứ Luật 64/2025 được sửa đổi, bổ sung bởi Luật 87/2025/QH15', N187,
    doan(N187, 'Căn cứ Luật Ban hành văn bản quy phạm pháp luật số 64/2025/QH15', cuoi='được sửa đối, bổ sung bởi Luật số 87/2025/QH15'), ghi_chu='NĐ 187/2025 phần căn cứ; Luật 87/2025 chưa có bản chụp (nhóm f)')

# ---- 6. Xem lại phản hồi C0180 (Tờ trình × Chính phủ, Thủ tướng) ----
TQ = 'tham_quyen_ban_hanh'
add(TQ, 'Chính phủ có tờ trình gửi UBTVQH: Bộ trưởng Bộ Tư pháp thừa ủy quyền Thủ tướng, thay mặt Chính phủ ký tờ trình đề xuất Định hướng lập pháp', N187,
    doan(N187, 'Bộ trưởng Bộ Tư pháp thừa ủy quyền Thủ tướng Chính phủ, thay mặt', cuoi='Chính phủ ký tờ trình, báo cáo Ủy ban Thường vụ Quốc hội'), ex='normalized',
    ghi_chu='NĐ 187/2025 Điều 1 khoản 5 (viết lại Điều 10 khoản 3 NĐ 78/2025). Căn cứ ngược với phản hồi C0180: tờ trình đứng tên Chính phủ có thật, nên không thêm luật loại tổ hợp. Đây cũng là một trường hợp TUQ. với Chính phủ mà luật v2 đang chặn (C0136, C0080), báo anh Lâm')
add(TQ, 'tờ trình dự án, dự thảo VBQPPL trình Chính phủ, Thủ tướng là văn bản trong quy trình ban hành (nội dung theo NĐ 78/2025 Điều 6)', N78,
    doan(N78, '1. Tờ trình dự án, dự thảo văn bản trình Chính phú, Thủ tướng Chính phủ', cuoi='bao gồm các nội dung sau:'), ghi_chu='NĐ 78/2025 Điều 6 khoản 1; OCR "Chính phú"')

if __name__ == '__main__':
    for c in moi: print(c['id'], '|', c['gia_tri'][:70], '|', c['evidence_span'][:110])
    print(len(moi), 'claim mới')
    if '--thu' not in sys.argv:
        with open('claims.jsonl', 'a', encoding='utf-8') as f:
            for c in moi: f.write(json.dumps(c, ensure_ascii=False) + '\n')
        rel = [('64/2025/QH15', '80/2015/QH13', '2025-02-19', '2025-04-01', L64, 'Luật Ban hành văn bản quy phạm pháp luật số 80/2015/QH13 đã được', 'Điều 71 khoản 3: hết hiệu lực khi Luật 64/2025 có hiệu lực, trừ khoản 4 Điều 71 và Điều 72 (chuyển tiếp)'),
               ('78/2025/NĐ-CP', '34/2016/NĐ-CP', '2025-04-01', '2025-04-01', N78, 'a) Nghị định số 34/2016/NĐ-CP ngày 14 tháng 5 năm 2016 của Chính phủ', 'Điều 78 khoản 2 điểm a: hết hiệu lực khi NĐ 78/2025 có hiệu lực (nguyên văn "hết hiệu lực", không dùng chữ "thay thế")'),
               ('78/2025/NĐ-CP', '154/2020/NĐ-CP', '2025-04-01', '2025-04-01', N78, 'b) Nghị định số 154/2020/NĐ-CP ngày 31 tháng 12 năm 2020 của Chính', 'Điều 78 khoản 2 điểm b: hết hiệu lực khi NĐ 78/2025 có hiệu lực (nguyên văn "hết hiệu lực", không dùng chữ "thay thế")')]
        with open('../kho_mau/so_thay_the_toan_van.jsonl', 'a', encoding='utf-8') as f:
            for a, b, na, nh, sn, sp, gc in rel:
                assert chuan(sp) in txt(sn), sp
                f.write(json.dumps({'a': a, 'b': b, 'quan_he': 'thay_the', 'ngay_a': na, 'ngay_hieu_luc': nh, 'evidence_span': sp,
                                    'snapshot': 'so_thuoc_tinh/snapshots/' + sn, 'tu': 'toan_van', 'nhan': 'that', 'ghi_chu': gc}, ensure_ascii=False) + '\n')
        print(len(rel), 'quan hệ thay thế từ toàn văn')
