"""Cổng cho bản hỏi đáp / công văn thuế tổng hợp (miền thue). Bản trượt vào cách ly.

Bản ghi: id, mien='thue', ca, thuoc_tinh {thue.thu_tuc, thue.doi_tuong_nop_thue, thoi_diem_su_viec, dang_dau_ra, muc_do_thong_tin},
         cau_hoi, tra_loi, can_cu [mã claim], sinh_boi, ngay_sinh, nhan='tong_hop'
Cổng:
  T1 CAN_CU     can_cu không rỗng; mọi mã claim có thật và thuộc miền thue
  T2 SO_HIEU    mọi số hiệu văn bản trong câu hỏi và trả lời phải xuất hiện trong claim được dẫn (máy không tự viện dẫn văn bản ngoài sổ)
  T3 SO_LIEU    mọi con số kèm đơn vị (ngày, tháng, năm, %) trong trả lời phải có trong claim được dẫn (không bịa thời hạn, mức phạt)
  T4 HIEU_LUC   việc phát sinh trước 01/7/2026 mà hỏi miễn, giảm: phải nêu Luật 38/2019/QH14; việc từ 01/7/2026 nhắc 123/2020 hoặc 70/2025
                thì phải nói đã hết hiệu lực
  T5 RIENG_TU   không mã số thuế, số điện thoại, email, tên người thật; dùng [Tên doanh nghiệp], [MST]
  T6 THIEU      ca thiếu thông tin: trả lời phải hỏi lại hoặc để "…", không tự giả định
Chạy:  python3 cong/kiem_thue.py tep.jsonl     |    python3 cong/kiem_thue.py --rang
"""
import json, re, sys, os, copy, unicodedata
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CL = {}
for l in open(os.path.join(GOC, 'so_thuoc_tinh', 'claims.jsonl'), encoding='utf-8'):
    c = json.loads(l); CL[c['id']] = c
nfc = lambda s: unicodedata.normalize('NFC', s or '')
SO = re.compile(r'\b\d{1,4}/\d{4}/[A-ZĐ][A-Za-zĐđ0-9]*(?:-[A-ZĐa-zđ0-9]+)*')
SO_LIEU = re.compile(r'(\d+(?:[.,]\d+)?)\s*(%|ngày|tháng|năm)\b')
def nguon(b): return ' '.join(nfc(CL[i]['gia_tri']) + ' ' + nfc(CL[i]['evidence_span']) for i in b.get('can_cu', []) if i in CL)
def so_chuan(x): return re.sub(r'\s+', '', x).replace('NĐ-CP', 'NĐ-CP')
def T1(b):
    cc = b.get('can_cu') or []
    if not cc: return ['không có căn cứ']
    return [f'mã claim không có hoặc ngoài miền thuế: {i}' for i in cc if i not in CL or CL[i].get('mien') != 'thue']
def T2(b):
    ng = so_chuan(nguon(b)); t = nfc(b['cau_hoi'] + '\n' + b['tra_loi'])
    return [f'số hiệu ngoài căn cứ: {x}' for x in sorted(set(SO.findall(t))) if so_chuan(x) not in ng]
def T3(b):
    ng = nguon(b); out = []
    hay = {(str(int(float(n.replace(',', '.')))) if n.replace(',', '').replace('.', '').isdigit() and '%' != u else n, u) for n, u in SO_LIEU.findall(ng)}
    for n, u in SO_LIEU.findall(nfc(b['tra_loi'])):
        if u == 'năm' and len(n) == 4: continue                     # năm dương lịch (2026) kiểm ở T4
        k = (n if u == '%' else str(int(float(n.replace(',', '.')))), u)
        if k not in hay: out.append(f'số liệu không có trong căn cứ: {n} {u}')
    return out
def T4(b):
    tt = b['thuoc_tinh']; t = nfc(b['tra_loi']); out = []
    if tt['thoi_diem_su_viec'].startswith('phát sinh trước') and 'miễn thuế' in tt['thue.thu_tuc'] and '38/2019' not in t:
        out.append('việc trước 01/7/2026 về miễn, giảm phải nêu Luật 38/2019/QH14 (thue.moc_hieu_luc:05)')
    if tt['thoi_diem_su_viec'].startswith('phát sinh từ'):
        for so in ('123/2020', '70/2025'):
            for m in re.finditer(re.escape(so), t):
                if not re.search(r'hết hiệu lực|không còn hiệu lực', t[max(0, m.start() - 150):m.end() + 150]):
                    out.append(f'dẫn {so} cho việc từ 01/7/2026 mà không nói đã hết hiệu lực'); break
    return out
def T5(b):
    t = nfc(b['cau_hoi'] + '\n' + b['tra_loi']); out = []
    if re.search(r'(?<![\d/])\d{10}(?:-\d{3})?(?![\d/])', t): out.append('có dãy giống mã số thuế (10 hoặc 13 chữ số)')
    if re.search(r'(?<!\d)(0\d{9,10}|\+84\d{9,10})(?!\d)', re.sub(r'[ .-]', '', t)): out.append('có dạng số điện thoại')
    if re.search(r'[\w.]+@[\w-]+\.[\w.]+', t): out.append('có email')
    for m in re.finditer(r'\b(?:Công ty|công ty|ông|bà|Ông|Bà)\s+((?:TNHH|CP|Cổ phần)?\s*(?:[A-ZÀ-Ỹ][a-zà-ỹ]+\s?){2,5})', t):
        out.append(f'tên riêng: {m.group(0).strip()[:40]}')
    return out
def T6(b):
    if b['thuoc_tinh']['muc_do_thong_tin'].startswith('thiếu') and not re.search(r'…|cung cấp thêm|bổ sung thông tin|làm rõ|đề nghị .{0,30}cho biết', b['tra_loi']):
        return ['ca thiếu thông tin nhưng trả lời không hỏi lại hoặc để "…"']
    return []
CONG = [('T1', T1), ('T2', T2), ('T3', T3), ('T4', T4), ('T5', T5), ('T6', T6)]
def kiem(b):
    if b.get('khong_thuc_te'): return {'KHONG_THUC_TE': [b['khong_thuc_te']]}
    return {k: v for k, v in ((m, f(b)) for m, f in CONG) if v}

MAU = {'id': 'mau', 'mien': 'thue', 'ca': 'T0000', 'thuoc_tinh': {'thue.thu_tuc': 'gia hạn nộp hồ sơ khai thuế (bất khả kháng)',
       'thue.doi_tuong_nop_thue': 'tổ chức, hộ gia đình, hộ kinh doanh, cá nhân, cá nhân kinh doanh là người nộp thuế theo pháp luật về thuế',
       'thoi_diem_su_viec': 'phát sinh từ 01/7/2026', 'dang_dau_ra': 'hỏi đáp vướng mắc', 'muc_do_thong_tin': 'đủ thông tin để trả lời'},
       'cau_hoi': '[Tên doanh nghiệp] bị hỏa hoạn tháng 8/2026, không kịp nộp hồ sơ khai thuế quý III. Doanh nghiệp được gia hạn bao lâu?',
       'tra_loi': 'Theo Luật Quản lý thuế số 108/2025/QH15, hỏa hoạn là trường hợp bất khả kháng. Doanh nghiệp được gia hạn nộp hồ sơ khai thuế quý không quá 30 ngày kể từ ngày hết thời hạn nộp hồ sơ.',
       'can_cu': ['thue.thoi_han:09', 'thue.tinh_huong:05', 'thue.moc_hieu_luc:01'], 'sinh_boi': 'tay', 'ngay_sinh': '2026-12-18', 'nhan': 'tong_hop'}
def rang():
    ok = kiem(MAU) == {}; print('bản mẫu sạch:', 'ĐẠT' if ok else kiem(MAU))
    tiem = [('T1', lambda b: b.update(can_cu=[])), ('T1', lambda b: b.update(can_cu=['loai_van_ban:01'])),
            ('T2', lambda b: b.update(tra_loi=b['tra_loi'] + ' Xem thêm Nghị định 126/2020/NĐ-CP.')),
            ('T3', lambda b: b.update(tra_loi=b['tra_loi'].replace('30 ngày', '45 ngày'))),
            ('T4', lambda b: b.update(tra_loi=b['tra_loi'] + ' Thủ tục theo Nghị định 123/2020/NĐ-CP.', can_cu=b['can_cu'] + ['thue.hieu_luc_van_ban:02']) or None),
            ('T5', lambda b: b.update(cau_hoi=b['cau_hoi'].replace('[Tên doanh nghiệp]', 'Công ty TNHH Minh Phát'))),
            ('T5', lambda b: b.update(cau_hoi=b['cau_hoi'] + ' MST 0101234567.')),
            ('T6', lambda b: b['thuoc_tinh'].update(muc_do_thong_tin='thiếu thông tin (phải hỏi lại hoặc để "…")'))]
    for ma, f in tiem:
        b = copy.deepcopy(MAU); f(b); can = ma in kiem(b); ok &= can; print(f'răng {ma}: {"CẮN" if can else "KHÔNG CẮN"}')
    return ok
if __name__ == '__main__':
    if '--rang' in sys.argv: sys.exit(0 if rang() else 2)
    n = d = 0
    for l in open(sys.argv[1], encoding='utf-8'):
        if not l.strip(): continue
        b = json.loads(l); k = kiem(b); n += 1; d += not k
        print(json.dumps({'id': b['id'], 'dat': not k, 'loi': k}, ensure_ascii=False))
    print(f'TONG {d}/{n} đạt', file=sys.stderr); sys.exit(0 if d == n else 1)
