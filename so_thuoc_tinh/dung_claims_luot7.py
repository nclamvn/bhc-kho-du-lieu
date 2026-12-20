"""J1 lượt 7 (21/12/2026, theo lịch): nhóm (c) tên các sở sau sắp xếp 2025, đối chiếu bảng LV trong cong_viec/j3.py;
và căn cứ cho 4 phản hồi luật lô 2026-12-20 (C0090, C0132, C0137, C0238).

Nguồn (bản quét, OCR pdftoppm -r 200 + tesseract vie; đoạn dẫn chứng chép đúng bản OCR, kể cả lỗi OCR):
  NĐ 24/2014/NĐ-CP  (vanban.chinhphu.vn docid 173130)  → nd_24_2014.ocr.txt   tên sở thời trước sắp xếp
  NĐ 45/2025/NĐ-CP  (docid 212973)                     → nd_45_2025.ocr.txt   hiệu lực 01/3/2025, thay NĐ 24/2014, 107/2020
  NĐ 150/2025/NĐ-CP (docid 213923)                     → nd_150_2025.ocr.txt  tên sở, phòng cấp xã sau sắp xếp (hai cấp)
  NĐ 370/2025/NĐ-CP (docid 216396)                     → nd_370_2025.ocr.txt  sửa đổi NĐ 150/2025, hiệu lực 01/01/2026
  NĐ 191/2026, NĐ 314/2025 (đã có trong snapshots)     → căn cứ phản hồi luật

Đoạn dẫn chứng lấy bằng doan(): cắt nguyên văn từ bản chữ đã gộp khoảng trắng (cùng phép chuẩn hoá của kiem_so.py),
nên không có chữ nào do người gõ lại. Chạy:  python3 dung_claims_luot7.py --thu   (in, không ghi)
                                             python3 dung_claims_luot7.py         (nối vào claims.jsonl)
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

# ---- 1. Tên sở trước sắp xếp: NĐ 24/2014 Điều 8 (áp dụng đến 28/02/2025) ----
N24, A24 = 'nd_24_2014.ocr.txt', 'Điều 8. Các sở được tổ chức thống nhất ở các địa phương'
TRUOC = [('1. Sở Nội vụ:', 'Sở Nội vụ', ''), ('2. Sở Tư pháp:', 'Sở Tư pháp', ''), ('3. Sở Kế hoạch và Đâu tư:', 'Sở Kế hoạch và Đầu tư', 'OCR "Đâu" cho "Đầu"'),
         ('4. Sở Tài chính:', 'Sở Tài chính', ''), ('5. Sở Công Thương:', 'Sở Công Thương', ''),
         ('6. Sở Nông nghiệp và Phát triển nông thôn:', 'Sở Nông nghiệp và Phát triển nông thôn', ''), ('7. Sở Giao thông vận tải:', 'Sở Giao thông vận tải', ''),
         ('8. Sở Xây dựng:', 'Sở Xây dựng', ''), ('9. Sở Tài nguyên và Môi trường:', 'Sở Tài nguyên và Môi trường', ''),
         ('10. Sở Thông tin và Truyền thông:', 'Sở Thông tin và Truyền thông', ''), ('11. Sở Lao động - Thương binh và Xã hội:', 'Sở Lao động - Thương binh và Xã hội', ''),
         ('12. Sở Văn hóa, Thể thao và Du lịch:', 'Sở Văn hóa, Thể thao và Du lịch', ''), ('13. Sở Khoa học và Công nghệ:', 'Sở Khoa học và Công nghệ', ''),
         ('14. Sở Giáo dục và Đào tạo:', 'Sở Giáo dục và Đào tạo', ''), ('15. Sở Y tế:', 'Sở Y tế', ''), ('16. Thanh tra tỉnh:', 'Thanh tra tỉnh', ''),
         ('17. Văn phòng Ủy ban nhân dân:', 'Văn phòng Ủy ban nhân dân', '')]
for k, (dau, ten, oc) in enumerate(TRUOC, 1):
    add('so_ubnd_tinh.truoc_sap_xep', ten, N24, doan(N24, dau, sau=A24, so_tu=12), ex='verbatim' if not oc else 'normalized',
        ghi_chu=f'NĐ 24/2014/NĐ-CP Điều 8 khoản {k}; áp dụng từ 20/5/2014 đến 28/02/2025 (NĐ 45/2025 thay từ 01/3/2025)' + (f'; {oc}' if oc else ''))

# ---- 2. Tên sở sau sắp xếp: NĐ 150/2025 Điều 8 (thống nhất) và Điều 9 (đặc thù); NĐ 370/2025 không sửa hai điều này ----
N150, A8, A9 = 'nd_150_2025.ocr.txt', 'Điều 8. Các sở được tổ chức thống nhất ở các địa phương', 'Điều 9. Các sở đặc thù được tô chức ở một số địa phương'
SAU = [('1. Sở Nội vụ', 'Sở Nội vụ', ''), ('2. Sở Tư pháp', 'Sở Tư pháp', ''), ('3. Sở Tài chính', 'Sở Tài chính', ''), ('4. Sở Công Thương', 'Sở Công Thương', ''),
       ('3. Sở Nông nghiệp và Môi trường', 'Sở Nông nghiệp và Môi trường', 'OCR "3." cho "5."'), ('6. Sở Xây dựng', 'Sở Xây dựng', ''),
       ('7. Sở Khoa học và Công nghệ', 'Sở Khoa học và Công nghệ', ''), ('§. Sở Văn hóa, Thể thao và Du lịch', 'Sở Văn hóa, Thể thao và Du lịch', 'OCR "§." cho "8."'),
       ('9. Sở Giáo dục và Đào tạo', 'Sở Giáo dục và Đào tạo', ''), ('10. Sở Y tế', 'Sở Y tế', ''), ('11. Thanh tra tỉnh', 'Thanh tra tỉnh', ''),
       ('12. Văn phòng Ủy ban nhân dân', 'Văn phòng Ủy ban nhân dân', '')]
for k, (dau, ten, oc) in enumerate(SAU, 1):
    add('so_ubnd_tinh.sau_sap_xep', ten, N150, doan(N150, dau, sau=A8, so_tu=14), ex='normalized',
        ghi_chu=f'NĐ 150/2025/NĐ-CP Điều 8 khoản {k} (sở tổ chức thống nhất); hiệu lực 16/6/2025, NĐ 370/2025 không sửa Điều 8' + (f'; {oc}' if oc else ''))
DT = [('1. Sở Ngoại vụ', 'Sở Ngoại vụ (đặc thù; không lập thì chức năng về Văn phòng UBND)', 'Đối với các địa phương không tổ chức riêng Sở Ngoại vụ thì sáp nhập,'),
      ('2. Sở Dân tộc và Tôn giáo', 'Sở Dân tộc và Tôn giáo (đặc thù; không lập thì chức năng về Sở Nội vụ)', 'chuyển chức năng, nhiệm vụ về Sở Nội vụ.'),
      ('3. Sở Du lịch', 'Sở Du lịch (đặc thù; có Sở Du lịch thì Sở Văn hóa, Thể thao và Du lịch đổi tên thành Sở Văn hóa và Thể thao)', 'Sở Du lịch được thành lập khi đáp ứng đủ các tiêu chí sau:'),
      ('4. Sở Quy hoạch - Kiến trúc', 'Sở Quy hoạch - Kiến trúc (chỉ Hà Nội và Thành phố Hồ Chí Minh)', 'phó Hồ Chí Minh')]
for k, (dau, ten, cuoi) in enumerate(DT, 1):
    add('so_ubnd_tinh.sau_sap_xep', ten, N150, doan(N150, dau, cuoi=cuoi if k == 4 else None, sau=A9, so_tu=None if k == 4 else 12), ex='normalized',
        ghi_chu=f'NĐ 150/2025/NĐ-CP Điều 9 khoản {k} (sở đặc thù ở một số địa phương)')
add('so_ubnd_tinh.sau_sap_xep', 'Văn phòng UBND kiêm đối ngoại khi không lập Sở Ngoại vụ', N150,
    doan(N150, 'nước về công tác đối ngoại địa phương trong trường hợp không thành lập Sở', cuoi='Ngoại vụ.'), ghi_chu='NĐ 150/2025 Điều 8 khoản 12 đoạn 2')
add('so_ubnd_tinh.sau_sap_xep', 'Sở Văn hóa, Thể thao và Du lịch đổi tên thành Sở Văn hóa và Thể thao ở địa phương có Sở Du lịch', N150,
    doan(N150, 'Đối với các địa phương có Sở Du lịch thì chức năng tham mưu', cuoi='Sở Văn hóa, Thê thao và Du lịch thành Sở Văn hóa và Thẻ thao.'), ghi_chu='NĐ 150/2025 Điều 8 khoản 8 đoạn 2; OCR "Thê", "Thẻ" cho "Thể"')

# ---- 3. Phạm vi: cái gì không phải sở; khung số lượng ----
add('so_ubnd_tinh.pham_vi', 'cơ quan chuyên môn thuộc UBND cấp tỉnh gồm sở và cơ quan tương đương sở', N150,
    doan(N150, '2. Nghị định này áp dụng đối với các cơ quan chuyên môn thuộc Ủy', cuoi='sở);'), ghi_chu='NĐ 150/2025 Điều 1 khoản 2 (NĐ 370/2025 Điều 1 viết lại khoản này, giữ câu này); OCR "gỗm"')
add('so_ubnd_tinh.pham_vi', 'không phải sở: Ban Quản lý khu công nghiệp, khu kinh tế; Văn phòng Đoàn ĐBQH và HĐND tỉnh; đơn vị sự nghiệp; tổ chức ngành dọc của trung ương đặt tại địa phương', N150,
    doan(N150, '3. Các cơ quan sau đây không thuộc đối tượng áp dụng', cuoi='quan trung ương được tô chức theo ngành dọc đặt tại địa phương.'), ghi_chu='NĐ 150/2025 Điều 1 khoản 3; OCR "nây", "cập", "tô"')
add('so_ubnd_tinh.pham_vi', 'Công an tỉnh không phải sở, ban, ngành thuộc UBND tỉnh', N150,
    doan(N150, 'nghiệp công lập trực thuộc Ủy ban nhân dân cấp xã và các tổ chức thuộc cơ', cuoi='quan trung ương được tô chức theo ngành dọc đặt tại địa phương.'), ex='inferred',
    ghi_chu='SUY LUẬN: Công an tỉnh không có trong danh sách sở ở Điều 8, Điều 9 NĐ 150/2025 (và NĐ 24/2014), và thuộc nhóm tổ chức theo ngành dọc của cơ quan trung ương bị loại ở Điều 1 khoản 3 điểm b; nghị định không nêu tên Công an. Phản hồi C0137 lô 2026-12-20')
add('so_ubnd_tinh.pham_vi', 'khung số lượng: không quá 14 sở; Hà Nội, Thành phố Hồ Chí Minh không quá 15 sở', N150,
    doan(N150, '1. Căn cứ quy định tại Điều 8, Điều 9 Nghị định này, các tỉnh, thành phố', cuoi='Minh có không quá 15 sở.'), ghi_chu='NĐ 150/2025 Điều 10 khoản 1')
add('so_ubnd_tinh.pham_vi', 'sở làm việc theo chế độ thủ trưởng', N150,
    doan(N150, '1. Sở thuộc Ủy ban nhân dân cấp tỉnh làm việc theo chế độ thủ trưởng'), ex='verbatim', ghi_chu='NĐ 150/2025 Điều 7 khoản 1')
add('so_ubnd_tinh.pham_vi', 'người đứng đầu sở gọi chung là Giám đốc sở, cấp phó là Phó Giám đốc sở', N150,
    doan(N150, 'a) Người đứng đầu sở thuộc Ủy ban nhân dân cấp tỉnh (sau đây gọi chung', cuoi='là Giám đốc sở)'), ghi_chu='NĐ 150/2025 Điều 6 khoản 1 điểm a (NĐ 370/2025 viết lại Điều 6, giữ cách gọi)')

# ---- 4. Lĩnh vực → sở tham mưu (để đối chiếu bảng LV của j3.py) ----
L = 'so_ubnd_tinh.linh_vuc'
def lv(gia_tri, sn, dau, cuoi, sau, ghi):
    add(L, gia_tri, sn, doan(sn, dau, cuoi=cuoi, sau=sau), ghi_chu=ghi)
# sau sắp xếp (NĐ 150/2025)
lv('hai cấp · tổ chức bộ máy, cán bộ → Sở Nội vụ', N150, '1. Sở Nội vụ', 'cán bộ, công chức, viên chức và công vụ;', A8, 'NĐ 150/2025 Điều 8 khoản 1')
lv('hai cấp · việc làm, người có công, lao động, bảo hiểm xã hội → Sở Nội vụ', N150, 'nhà nước; thanh niên; lao động, tiền lương; việc làm; bảo hiểm xã hội;', 'vệ sinh lao động; người có công; bình đăng giới.', A8, 'NĐ 150/2025 Điều 8 khoản 1; OCR "bình đăng"')
lv('hai cấp · tài chính, ngân sách; đầu tư → Sở Tài chính', N150, '3. Sở Tài chính', 'tài chính; ngân sách nhà nước;', A8, 'NĐ 150/2025 Điều 8 khoản 3 (Sở Kế hoạch và Đầu tư cũ nhập vào)')
lv('hai cấp · công nghiệp, thương mại, xuất nhập khẩu → Sở Công Thương', N150, '4. Sở Công Thương', 'nhà nước về công thương,', A8, 'NĐ 150/2025 Điều 8 khoản 4')
lv('hai cấp · nông nghiệp; phòng, chống thiên tai; đất đai, môi trường → Sở Nông nghiệp và Môi trường', N150, '3. Sở Nông nghiệp và Môi trường', 'nguyên khoáng sản, địa chất; môi trường;', A8, 'NĐ 150/2025 Điều 8 khoản 5; OCR "3." cho "5."')
lv('hai cấp · xây dựng; giao thông vận tải, an toàn giao thông → Sở Xây dựng', N150, 'sở; thị trường bất động sản; vật liệu xây dựng; giao thông vận tải đường bộ,', 'đường sắt, đường thủy nội địa; an toàn giao thông', A8, 'NĐ 150/2025 Điều 8 khoản 6 (Sở Giao thông vận tải cũ nhập vào)')
lv('hai cấp · khoa học, công nghệ, chuyển đổi số → Sở Khoa học và Công nghệ', N150, '7. Sở Khoa học và Công nghệ', 'kinh tế số, xã hội số và chuyển đổi số;', A8, 'NĐ 150/2025 Điều 8 khoản 7 (Sở Thông tin và Truyền thông cũ chuyển phần bưu chính, viễn thông, chuyển đổi số vào)')
lv('hai cấp · văn hóa, thể thao, du lịch; báo chí, xuất bản → Sở Văn hóa, Thể thao và Du lịch', N150, '§. Sở Văn hóa, Thể thao và Du lịch', 'thê dục, thể thao; du lịch; báo chí;', A8, 'NĐ 150/2025 Điều 8 khoản 8; OCR "§.", "thê"')
lv('hai cấp · giáo dục, đào tạo, giáo dục nghề nghiệp → Sở Giáo dục và Đào tạo', N150, '9. Sở Giáo dục và Đào tạo', 'giáo dục thường xuyên;', A8, 'NĐ 150/2025 Điều 8 khoản 9; OCR "nghê"')
lv('hai cấp · y tế; bảo trợ xã hội, trẻ em → Sở Y tế', N150, '10. Sở Y tế', 'bảo trợ xã hội;', A8, 'NĐ 150/2025 Điều 8 khoản 10 (bảo trợ xã hội, trẻ em từ Sở Lao động - Thương binh và Xã hội cũ)')
# trước sắp xếp (NĐ 24/2014)
lv('ba cấp · đầu tư, đấu thầu, đăng ký kinh doanh → Sở Kế hoạch và Đầu tư', N24, '3. Sở Kế hoạch và Đâu tư:', 'đấu thầu; đăng ký kinh doanh;', A24, 'NĐ 24/2014 Điều 8 khoản 3; OCR "Đâu", "dầu tư"')
lv('ba cấp · công nghiệp, thương mại, xuất nhập khẩu → Sở Công Thương', N24, '5. Sở Công Thương:', 'xuất khâu, nhập khẩu;', A24, 'NĐ 24/2014 Điều 8 khoản 5; OCR "khâu"')
lv('ba cấp · nông nghiệp; phòng, chống thiên tai → Sở Nông nghiệp và Phát triển nông thôn', N24, '6. Sở Nông nghiệp và Phát triển nông thôn:', 'phòng, chống thiên tại;', A24, 'NĐ 24/2014 Điều 8 khoản 6; OCR "tại" cho "tai"')
lv('ba cấp · giao thông, an toàn giao thông → Sở Giao thông vận tải', N24, '7. Sở Giao thông vận tải:', 'vận tải; an toàn giao thông;', A24, 'NĐ 24/2014 Điều 8 khoản 7')
lv('ba cấp · đất đai, môi trường → Sở Tài nguyên và Môi trường', N24, '9. Sở Tài nguyên và Môi trường:', 'tài nguyên khoáng sản, địa chất; môi trường;', A24, 'NĐ 24/2014 Điều 8 khoản 9')
lv('ba cấp · công nghệ thông tin, báo chí, viễn thông → Sở Thông tin và Truyền thông', N24, '10. Sở Thông tin và Truyền thông:', 'công nghệ thông', A24, 'NĐ 24/2014 Điều 8 khoản 10')
lv('ba cấp · lao động, việc làm, người có công, bảo trợ xã hội → Sở Lao động - Thương binh và Xã hội', N24, '11. Sở Lao động - Thương binh và Xã hội:', 'người có công; bảo trợ xã hội;', A24, 'NĐ 24/2014 Điều 8 khoản 11')
lv('ba cấp · văn hóa, thể thao, du lịch → Sở Văn hóa, Thể thao và Du lịch', N24, '12. Sở Văn hóa, Thể thao và Du lịch:', 'thể dục, thể thao, du lịch', A24, 'NĐ 24/2014 Điều 8 khoản 12')
lv('ba cấp · khoa học và công nghệ → Sở Khoa học và Công nghệ', N24, '13. Sở Khoa học và Công nghệ:', 'Hoạt động khoa học và công nghệ;', A24, 'NĐ 24/2014 Điều 8 khoản 13')

# ---- 5. Phòng thuộc UBND cấp xã (hai cấp) ----
A15 = 'Điều 15. Các phòng chuyên môn được tô chức ở cấp xã'
add('phong_ubnd_xa', 'Văn phòng Hội đồng nhân dân và Ủy ban nhân dân', N150, doan(N150, '1. Văn phòng Hội đồng nhân dân và Ủy ban nhân dân tham mưu', sau=A15, so_tu=16), ghi_chu='NĐ 150/2025 Điều 15 khoản 1 (lĩnh vực văn phòng, tư pháp, đối ngoại)')
add('phong_ubnd_xa', 'Phòng Kinh tế (xã, đặc khu) hoặc Phòng Kinh tế, Hạ tầng và Đô thị (phường, đặc khu Phú Quốc)', N150, doan(N150, '2. Phòng Kinh tế (đối với xã, đặc khu)', cuoi='thị (đối với phường và đặc khu Phú Quốc)', sau=A15), ghi_chu='NĐ 150/2025 Điều 15 khoản 2')
add('phong_ubnd_xa', 'Phòng Văn hóa - Xã hội', N150, doan(N150, '3. Phòng Văn hóa - Xã hội tham mưu', sau=A15, so_tu=14), ghi_chu='NĐ 150/2025 Điều 15 khoản 3 (lĩnh vực nội vụ, giáo dục, văn hóa - khoa học - thông tin, y tế)')
add('phong_ubnd_xa', 'từ 01/01/2026: UBND cấp tỉnh quyết định khung số lượng và tên gọi các phòng chuyên môn cấp xã', 'nd_370_2025.ocr.txt',
    doan('nd_370_2025.ocr.txt', 'chính, Ủy ban nhân dân cấp tỉnh quyết định khung số lượng và tên gọi các', cuoi='phòng chuyên môn được áp dụng tại đơn vị hành chính câp xã'), ghi_chu='NĐ 370/2025 Điều 8 (viết lại Điều 16 NĐ 150/2025); OCR "câp". Hệ quả: tên phòng cấp xã có thể khác tên ở Điều 15 NĐ 150/2025')
add('phong_ubnd_xa', 'phòng có con dấu và tài khoản riêng (từ 01/01/2026)', 'nd_370_2025.ocr.txt',
    doan('nd_370_2025.ocr.txt', '“1. Phòng là cơ quan chuyên môn thuộc Ủy ban nhân dân cấp xã. Phòng', cuoi='có con dấu và tài khoản riêng'), ghi_chu='NĐ 370/2025 Điều 5 (viết lại Điều 11 khoản 1 NĐ 150/2025)')

# ---- 6. Hiệu lực các văn bản ----
H = 'so_ubnd_tinh.van_ban'
add(H, 'NĐ 24/2014/NĐ-CP có hiệu lực từ 20/5/2014', N24, doan(N24, 'Nghị ảnh này có hiệu lực thi hành kể từ ngày 20 tháng 5 năm 2014'), ghi_chu='NĐ 24/2014 Điều 14; OCR "Nghị ảnh" cho "Nghị định"')
add(H, 'NĐ 45/2025/NĐ-CP có hiệu lực từ 01/3/2025, thay thế NĐ 24/2014 và NĐ 107/2020', 'nd_45_2025.ocr.txt',
    doan('nd_45_2025.ocr.txt', 'Nghị định này có hiệu lực thi hành từ ngày 01 tháng 3 năm 2025, thay thế', cuoi='số 24/2014/NĐ-CP,'), ghi_chu='NĐ 45/2025 Điều 25')
add(H, 'NĐ 150/2025/NĐ-CP có hiệu lực từ 16/6/2025, thay thế NĐ 45/2025', N150,
    doan(N150, 'Nghị định này có hiệu lực thi hành từ ngày 16 tháng 6 năm 2025, thay thế', cuoi='Nghị định số 45/2025/NĐ-CP ngày 28 tháng 02 năm 2025'), ghi_chu='NĐ 150/2025 Điều 24')
add(H, 'NĐ 370/2025/NĐ-CP sửa đổi NĐ 150/2025, có hiệu lực từ 01/01/2026 (không sửa Điều 8, 9, 10 về tên và số lượng sở)', 'nd_370_2025.ocr.txt',
    doan('nd_370_2025.ocr.txt', 'Nghị định này có hiệu lực thi hành từ ngày 01 tháng 01 năm 2026'), ex='inferred',
    ghi_chu='NĐ 370/2025 Điều 13; vế "không sửa Điều 8, 9, 10" là SUY LUẬN từ việc NĐ 370 chỉ sửa Điều 1, 2, 4, 6, 11, 13, 15, 16, 19, 20, 21, 23, 24')

# ---- 7. Căn cứ phản hồi luật lô 2026-12-20 ----
T = 'tham_quyen_ban_hanh'
add(T, 'Đề án: bộ, cơ quan chuyên ngành chủ trì xây dựng, trình Chính phủ, Thủ tướng quyết định', 'nd_191_2026.ocr.txt',
    doan('nd_191_2026.ocr.txt', 'Chính phủ giao bộ, cơ quan chuyên ngành chủ trì nghiên cứu, xây dựng đề án,'), ghi_chu='NĐ 191/2026 Điều 17 khoản 3 điểm c. Phản hồi C0238')
add(T, 'Đề án thuộc thẩm quyền quyết định của Chính phủ, Thủ tướng (không phải văn bản Thủ tướng tự ký ban hành)', 'nd_191_2026.ocr.txt',
    doan('nd_191_2026.ocr.txt', 'đề án khác (sau đây gọi là đề án) thuộc thẩm quyền quyết định của Chính phủ,'), ex='inferred',
    ghi_chu='NĐ 191/2026 Điều 18 khoản 1; vế sau trong ngoặc là SUY LUẬN. Phản hồi C0238')
add(T, 'Chánh Văn phòng UBND tỉnh thông báo quyết định, kết luận của chủ tọa sau phiên họp', 'nd_314_2025.ocr.txt',
    doan('nd_314_2025.ocr.txt', '2. Sau mỗi phiên hợp, Chánh Văn phòng Ủy ban nhân dân cấp tỉnh có trách', cuoi='nhiệm thông báo kịp thời những quyết định, kết luận của chủ tọa phiên họp'),
    ghi_chu='NĐ 314/2025 Quy chế làm việc mẫu UBND cấp tỉnh, Điều 26 khoản 2; OCR "hợp" cho "họp". Cùng tham_quyen_ban_hanh:15 làm căn cứ phản hồi C0132')

if __name__ == '__main__':
    for c in moi: print(c['id'], '|', c['gia_tri'][:70], '|', c['evidence_span'][:110])
    print(len(moi), 'claim mới')
    if '--thu' not in sys.argv:
        with open('claims.jsonl', 'a', encoding='utf-8') as f:
            for c in moi: f.write(json.dumps(c, ensure_ascii=False) + '\n')
        rel = [('45/2025/NĐ-CP', '24/2014/NĐ-CP', '2025-02-28', '2025-03-01', 'nd_45_2025.ocr.txt', 'Nghị định số 24/2014/NĐ-CP ngày 04 tháng 4 năm 2014 của Chính phủ quy'),
               ('45/2025/NĐ-CP', '107/2020/NĐ-CP', '2025-02-28', '2025-03-01', 'nd_45_2025.ocr.txt', 'phố trực thuộc trung ương, Nghị định số 107/2020/NĐ-CP ngày 14 tháng 9'),
               ('150/2025/NĐ-CP', '45/2025/NĐ-CP', '2025-06-12', '2025-06-16', N150, 'Nghị định số 45/2025/NĐ-CP ngày 28 tháng 02 năm 2025 của Chính phủ quy')]
        with open('../kho_mau/so_thay_the_toan_van.jsonl', 'a', encoding='utf-8') as f:
            for a, b, na, nh, sn, sp in rel:
                assert chuan(sp) in txt(sn), sp
                f.write(json.dumps({'a': a, 'b': b, 'quan_he': 'thay_the', 'ngay_a': na, 'ngay_hieu_luc': nh, 'evidence_span': sp,
                                    'snapshot': 'so_thuoc_tinh/snapshots/' + sn, 'tu': 'toan_van', 'nhan': 'that', 'ghi_chu': 'Điều khoản hiệu lực: thay thế toàn bộ'}, ensure_ascii=False) + '\n')
        print(len(rel), 'quan hệ thay thế từ toàn văn')
