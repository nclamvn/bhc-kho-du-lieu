"""J1 lượt 9 (28/12/2026, theo lịch): nhóm (e) tình trạng hiệu lực NĐ 30/2020/NĐ-CP (đã có văn bản thay thế chưa);
và xem phản hồi luật lô 2026-12-23 (C0229, C0283).

Nguồn:
  NĐ 30/2020/NĐ-CP (đã có: nd30_2020.ocr.txt)          Điều 37 hiệu lực, Điều 38 trách nhiệm thi hành
  QĐ 54/2026/QĐ-TTg (vanban.chinhphu.vn docid 220434) → qd_54_2026_ttg.ocr.txt  bản quét 22 trang, OCR
      pdftoppm -r 200 + tesseract vie; QPPL ký 27/11/2026, dẫn NĐ 30/2020 làm căn cứ ban hành
  Tìm kiếm vanban.chinhphu.vn/he-thong-van-ban, từ khóa "công tác văn thư", mọi năm, 100 dòng/trang, chụp 28/12/2026
      → vbcp_tim_cong_tac_van_thu_20261228.html (nguyên trang) và .txt (bảng kết quả, bỏ thẻ HTML)

Đoạn dẫn chứng lấy bằng doan(): cắt nguyên văn từ bản chữ đã gộp khoảng trắng (cùng phép chuẩn hoá của kiem_so.py).
Chạy:  python3 dung_claims_luot9.py --thu   (in, không ghi)
       python3 dung_claims_luot9.py         (nối vào claims.jsonl)
Không sửa dòng cũ (luật 10)."""
import json, sys, re, unicodedata, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def chuan(s): return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip()
_T = {}
def txt(sn):
    if sn not in _T: _T[sn] = chuan(open('snapshots/' + sn, encoding='utf-8').read())
    return _T[sn]
def doan(sn, dau, cuoi=None, sau=None):
    t = txt(sn); i0 = t.index(chuan(sau)) if sau else 0
    i = t.index(chuan(dau), i0)
    j = t.index(chuan(cuoi), i) + len(chuan(cuoi)) if cuoi else i + len(chuan(dau))
    s = t[i:j]; assert len(s) < 700, (dau, len(s)); return s

C = [json.loads(l) for l in open('claims.jsonl', encoding='utf-8')]; moi = []
def add(ch, gia_tri, sn, span, ex='normalized', tier='A', **kw):
    n = len([c for c in C + moi if c['chieu'] == ch]) + 1
    moi.append(dict(id=f'{ch}:{n:02d}', chieu=ch, gia_tri=gia_tri, evidence_span=span, snapshot=sn, extraction=ex, tier=tier, **kw))

N30, Q54, TIM = 'nd30_2020.ocr.txt', 'qd_54_2026_ttg.ocr.txt', 'vbcp_tim_cong_tac_van_thu_20261228.txt'
H = 'vbhc.hieu_luc_van_ban'

add(H, 'NĐ 30/2020/NĐ-CP ký ngày 05/3/2020', N30, doan(N30, 'Số: 30/2020/NĐ-CP Hà Nội, ngày 05 tháng 3 năm 2020'),
    ghi_chu='phần đầu văn bản (số, ký hiệu; địa danh, ngày)')
add(H, 'NĐ 30/2020/NĐ-CP có hiệu lực thi hành kể từ ngày ký (05/3/2020)', N30,
    doan(N30, 'Nghị định này có hiệu lực thi hành kể từ ngày ký.', sau='Điều 37. Hiệu lực thi hành'),
    ghi_chu='Điều 37; ngày ký lấy từ vbhc.hieu_luc_van_ban:01')
add(H, 'NĐ 110/2004/NĐ-CP về công tác văn thư hết hiệu lực từ ngày NĐ 30/2020 có hiệu lực', N30,
    doan(N30, 'số 110/2004/NĐ-CP ngày 08 tháng 4 năm 2004 của Chính phủ về công tác văn thư', 'hết hiệu lực từ ngày Nghị định này có hiệu lực pháp luật.', sau='Điều 37. Hiệu lực thi hành'),
    ghi_chu='Điều 37; OCR "sô" cho "số", "bỗ sung" cho "bổ sung"')
add(H, 'NĐ 09/2010/NĐ-CP (sửa NĐ 110/2004) hết hiệu lực từ ngày NĐ 30/2020 có hiệu lực', N30,
    doan(N30, 'Nghị định sô 09/2010/NĐ-CP ngày 08 tháng 02 năm 2010', sau='Điều 37. Hiệu lực thi hành'),
    ghi_chu='Điều 37, cùng câu với vbhc.hieu_luc_van_ban:03; OCR "sô" cho "số"')
add(H, 'Bộ trưởng Bộ Nội vụ triển khai thực hiện và kiểm tra việc thi hành NĐ 30/2020', N30,
    doan(N30, '1. Bộ trưởng Bộ Nội vụ có trách nhiệm triển khai thực hiện và kiểm tra', 'việc thi hành Nghị định này.'),
    ghi_chu='Điều 38 khoản 1')
add(H, 'QĐ 54/2026/QĐ-TTg (QPPL, Thủ tướng ký 27/11/2026) dẫn NĐ 30/2020 làm căn cứ ban hành', Q54,
    doan(Q54, 'Căn cứ Nghị định số 30/2020/NĐ-CP ngày 05 tháng 3 năm 2020 của Chính', 'phủ về công tác văn thư;'),
    ghi_chu='QĐ 54/2026/QĐ-TTg phần căn cứ; vanban.chinhphu.vn docid 220434')
add(H, 'QĐ 54/2026/QĐ-TTg có hiệu lực thi hành từ 27/11/2026', Q54,
    doan(Q54, 'Quyết định này có hiệu lực thi hành từ ngày 27 tháng 11 năm 2026.'), ghi_chu='Điều 30')
add(H, 'NĐ 30/2020/NĐ-CP còn hiệu lực ngày 27/11/2026', Q54,
    doan(Q54, 'Căn cứ Nghị định số 30/2020/NĐ-CP ngày 05 tháng 3 năm 2020 của Chính', 'phủ về công tác văn thư;'), ex='inferred',
    ghi_chu='suy từ vbhc.hieu_luc_van_ban:06, :07 và vbqppl.nguyen_tac:07 (NĐ 78/2025 Điều 62: căn cứ ban hành phải là văn bản đang có hiệu lực, hoặc có hiệu lực trước hoặc cùng lúc). Không phải văn bản tuyên bố hiệu lực')
add(H, 'văn bản điện tử bí mật nhà nước (QĐ 54/2026) theo thể thức, kỹ thuật trình bày của pháp luật về công tác văn thư', Q54,
    doan(Q54, '7. Văn bản điện tử bí mật nhà nước phải bảo đảm yêu cầu về thể thức và kỹ', 'theo quy định của pháp luật về công tác văn thư;'),
    ghi_chu='QĐ 54/2026 Điều 5 khoản 7; không ghi đích danh NĐ 30/2020')
add(H, 'đến 28/12/2026 chưa thấy nghị định thay thế NĐ 30/2020: tìm "công tác văn thư" trên vanban.chinhphu.vn, văn bản mới nhất là 30/2020/NĐ-CP', TIM,
    doan(TIM, '30/2020/NĐ-CP 05/03/2020 05/03/2020 Về công tác văn thư'), ex='inferred', tier='B',
    ghi_chu='bằng chứng vắng mặt: ô tìm kiếm chỉ khớp trích yếu; nghị định thay thế có trích yếu khác hoặc chưa đăng thì không thấy. Kết quả đứng đầu bảng (xếp theo ngày giảm dần). Cũng đã tìm năm 2025, 2026 các từ "văn thư", "văn bản hành chính", "thể thức", "văn bản điện tử", "Nghị định số 30/2020": không có nghị định nào về công tác văn thư')

if '--thu' in sys.argv:
    for m in moi: print(json.dumps(m, ensure_ascii=False))
    sys.exit()
with open('claims.jsonl', 'a', encoding='utf-8') as f:
    for m in moi: f.write(json.dumps(m, ensure_ascii=False) + '\n')
print(len(moi), 'claim mới')
