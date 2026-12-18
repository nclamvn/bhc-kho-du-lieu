"""Cổng cho bản hỏi đáp / công văn thuế tổng hợp (miền thue). Bản trượt vào cách ly.

Bản ghi: id, mien='thue', ca, thuoc_tinh {thue.thu_tuc, thue.doi_tuong_nop_thue, thoi_diem_su_viec, dang_dau_ra, muc_do_thong_tin},
         cau_hoi, tra_loi, can_cu [mã claim], sinh_boi, ngay_sinh, nhan='tong_hop'
Cổng:
  T1 CAN_CU     can_cu không rỗng; mọi mã claim có thật và thuộc miền thue
  T2 SO_HIEU    mọi số hiệu văn bản trong câu hỏi và trả lời phải xuất hiện trong claim được dẫn (máy không tự viện dẫn văn bản ngoài sổ)
  T3 SO_LIEU    mọi con số kèm đơn vị (ngày, tháng, năm, %) trong trả lời phải có trong claim được dẫn (không bịa thời hạn, mức phạt)
  T4 HIEU_LUC   việc phát sinh trước 01/7/2026 mà hỏi miễn, giảm: phải nêu Luật 38/2019/QH14; việc từ 01/7/2026 nhắc 123/2020 hoặc 70/2025
                thì phải nói đã hết hiệu lực; việc trước 01/7/2026 phải dẫn claim chuyển tiếp (thêm 18/12 sau AI kiểm)
  T5 RIENG_TU   không mã số thuế, số điện thoại, email, tên người thật; dùng [Tên doanh nghiệp], [MST]
  T6 THIEU      ca thiếu thông tin: trả lời phải hỏi lại hoặc để "…", không tự giả định
  T7 THE_THUC   công văn trả lời của cơ quan thuế phải có Quốc hiệu và Tiêu ngữ (NĐ 30/2020, Điều 8) (thêm 18/12 sau AI kiểm)
  T8 CHEP_KHUON (cổng của lô) một chuỗi ≥ 12 chữ ngoài dòng thể thức và không có nguyên văn trong sổ claim thuế, lặp ở ≥ 3 bản trong lô → cả các bản đó trượt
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
CHUYEN_TIEP = {'thue.moc_hieu_luc:03', 'thue.moc_hieu_luc:05', 'thue.moc_hieu_luc:06', 'thue.moc_hieu_luc:07'}
def T4(b):
    tt = b['thuoc_tinh']; t = nfc(b['tra_loi']); out = []
    if tt['thoi_diem_su_viec'].startswith('phát sinh trước') and 'miễn thuế' in tt['thue.thu_tuc'] and '38/2019' not in t:
        out.append('việc trước 01/7/2026 về miễn, giảm phải nêu Luật 38/2019/QH14 (thue.moc_hieu_luc:05)')
    if tt['thoi_diem_su_viec'].startswith('phát sinh trước') and not set(b.get('can_cu', [])) & CHUYEN_TIEP:
        out.append('việc trước 01/7/2026 phải dẫn claim chuyển tiếp (thue.moc_hieu_luc:03/05/06/07) để nói luật nào áp dụng')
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
QH = 'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM'; TN = 'Độc lập - Tự do - Hạnh phúc'
def T7(b):
    if not b['thuoc_tinh']['dang_dau_ra'].startswith('công văn trả lời'): return []
    t = nfc(b['tra_loi']).replace('Hoà', 'Hòa').replace('–', '-'); out = []
    if QH not in t.upper().replace('HOÀ', 'HÒA'): out.append('công văn cơ quan thuế thiếu Quốc hiệu')
    if TN.lower() not in t.lower(): out.append('công văn cơ quan thuế thiếu Tiêu ngữ')
    return out
CONG = [('T1', T1), ('T2', T2), ('T3', T3), ('T4', T4), ('T5', T5), ('T6', T6), ('T7', T7)]
THE_THUC_DONG = re.compile(r'^(CỘNG HÒA|CỘNG HOÀ|Độc lập|Số:|V/v|Kính gửi|Nơi nhận|- |\[|…, ngày|.*ngày … tháng)', re.I)
LUAT_CHU = ' '.join(re.findall(r'\w+|…', ' '.join(nfc(c['gia_tri']) + ' ' + nfc(c['evidence_span']) for c in CL.values() if c.get('mien') == 'thue').lower()))
def T8(lo, k=12, nguong=3):
    """cổng của lô: trả về {id: [lỗi]} cho các bản cùng chứa một chuỗi k chữ lặp ở ≥ nguong bản"""
    gap = {}
    for b in lo:
        if b.get('khong_thuc_te'): continue
        dong = [d for d in nfc(b.get('cau_hoi', '') + '\n' + b.get('tra_loi', '')).splitlines() if d.strip() and not THE_THUC_DONG.match(d.strip())]
        w = re.findall(r'\w+|…', ' '.join(dong).lower())
        for g in {' '.join(w[i:i + k]) for i in range(len(w) - k + 1)}: gap.setdefault(g, set()).add(b['id'])
    out = {}
    for g, ids in gap.items():
        if len(ids) >= nguong and g not in LUAT_CHU:
            for i in ids: out.setdefault(i, f'chuỗi lặp ở {len(ids)} bản: "{g[:80]}"')
    return {i: [v] for i, v in out.items()}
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
            ('T4', lambda b: b['thuoc_tinh'].update(thoi_diem_su_viec='phát sinh trước 01/7/2026')),
            ('T5', lambda b: b.update(cau_hoi=b['cau_hoi'].replace('[Tên doanh nghiệp]', 'Công ty TNHH Minh Phát'))),
            ('T5', lambda b: b.update(cau_hoi=b['cau_hoi'] + ' MST 0101234567.')),
            ('T6', lambda b: b['thuoc_tinh'].update(muc_do_thong_tin='thiếu thông tin (phải hỏi lại hoặc để "…")')),
            ('T7', lambda b: b['thuoc_tinh'].update(dang_dau_ra='công văn trả lời của cơ quan thuế'))]
    for ma, f in tiem:
        b = copy.deepcopy(MAU); f(b); can = ma in kiem(b); ok &= can; print(f'răng {ma}: {"CẮN" if can else "KHÔNG CẮN"}')
    cv = copy.deepcopy(MAU); cv['thuoc_tinh']['dang_dau_ra'] = 'công văn trả lời của cơ quan thuế'
    cv['tra_loi'] = 'CỤC THUẾ …\nCỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\nĐộc lập - Tự do - Hạnh phúc\n' + cv['tra_loi']
    sach = kiem(cv) == {}; ok &= sach; print('bản công văn đủ thể thức qua T7:', 'ĐẠT' if sach else kiem(cv))
    lo = []
    for i in range(3):
        x = copy.deepcopy(MAU); x['id'] = f'm{i}'; x['tra_loi'] += ' Trường hợp chưa đủ dữ kiện thì doanh nghiệp cần bổ sung hồ sơ chứng minh thiệt hại để cơ quan thuế có căn cứ xem xét giải quyết theo quy định.'; lo.append(x)
    can = len(T8(lo)) == 3 and T8(lo[:2]) == {}; ok &= can; print(f'răng T8: {"CẮN" if can else "KHÔNG CẮN"} (3 bản cùng câu khuôn; 2 bản thì không)')
    return ok
if __name__ == '__main__':
    if '--rang' in sys.argv: sys.exit(0 if rang() else 2)
    n = d = 0
    lo = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
    t8 = T8(lo)
    for b in lo:
        k = kiem(b)
        if b['id'] in t8 and 'KHONG_THUC_TE' not in k: k['T8'] = t8[b['id']]
        n += 1; d += not k
        print(json.dumps({'id': b['id'], 'dat': not k, 'loi': k}, ensure_ascii=False))
    print(f'TONG {d}/{n} đạt', file=sys.stderr); sys.exit(0 if d == n else 1)
