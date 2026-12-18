"""Cổng cho từng bản dữ liệu tổng hợp. Bản nào trượt một cổng thì vào tong_hop/cach_ly, kèm lý do.

Bản ghi đầu vào (một dòng JSON):
  id, ca (mã ca trong ma_tran.jsonl), thuoc_tinh {chiều: giá trị}, dau_vao (lời yêu cầu / ý chỉ đạo),
  du_kien {co_quan, so_ky_hieu, dia_danh, ngay, nguoi_ky, can_cu: [{so_hieu, ngay, trich_yeu, nguon}], ...},
  van_ban (toàn văn sinh ra), sinh_boi, ngay_sinh, nhan="tong_hop"
Cổng:
  G1 THE_THUC   luật thể thức NĐ 30 L01–L11 (chép từ vbhc-benchmark scripts/the_thuc_nd30.py @89e11e0; L12 chưa xác minh nên không dùng)
                cộng dòng tên loại viết hoa cho mọi loại trừ công văn
  G2 NEO        mọi số hiệu văn bản và mọi ngày tháng trong văn bản phải có trong du_kien (máy không được tự đặt)
  G3 RIENG_TU   không số điện thoại, số định danh, email, tên người sau ông/bà ngoài du_kien
  G4 KHOP_CA    độ khẩn, phạm vi lưu hành, thẩm quyền ký, Kính gửi, phụ lục đúng như ca yêu cầu
  G5 TRONG      đầu vào thiếu thì văn bản phải để chỗ trống "…" (không tự lấp)
  G6 CHEP       không chép nguyên đoạn ≥ 20 chữ liên tiếp của văn bản thật trong kho_mau (khi có kho)
Chạy:  python3 cong/kiem_ban_sinh.py tep.jsonl [--kho kho_mau/toan_van]   → in kết quả, mã 0 nếu mọi bản đạt
       python3 cong/kiem_ban_sinh.py --rang                              → tiêm lỗi từng cổng
"""
import json, re, sys, os, glob, unicodedata, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import the_thuc_nd30 as TT
def nfc(s): return unicodedata.normalize('NFC', s or '')
SO_HIEU = re.compile(r'\b\d{1,5}/(?:\d{4}/)?[A-ZĐ][A-ZĐa-zđ0-9&.]*(?:-[A-ZĐa-zđ0-9&.]+)*')
NGAY = re.compile(r'ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4})|\b(\d{1,2})/(\d{1,2})/(\d{4})\b', re.I)
def ngay_chuan(m):
    g = m.groups(); d, mo, y = (g[0], g[1], g[2]) if g[0] else (g[3], g[4], g[5])
    return f'{int(y):04d}-{int(mo):02d}-{int(d):02d}'
def tap_du_kien(dk):
    s = json.dumps(dk, ensure_ascii=False); so = {x for x in SO_HIEU.findall(s)}
    ng = {ngay_chuan(m) for m in NGAY.finditer(s)} | set(re.findall(r'\d{4}-\d{2}-\d{2}', s))
    return so, ng, s

def G1(b):
    t, tt = nfc(b['van_ban']), b['thuoc_tinh']
    d = {'text': t, 'loai_van_ban': tt['loai_van_ban'], 'so_ky_hieu_chuan': b['du_kien'].get('so_ky_hieu', '').replace('…', '1'),
         'tong_so_trang': None, 'trang_da_boc': None}
    loi = [f'{k} {v}' for k, v in TT.kiem(d).items() if k != 'L12' and v]
    L = tt['loai_van_ban']
    if L != 'Công văn':
        ten = TT.chu(L.split(' (')[0])
        if not any(TT.chu(l).startswith(ten) and l.strip() and sum(c.isupper() for c in l if c.isalpha()) >= 0.8 * max(1, sum(c.isalpha() for c in l))
                   for l in t[:3000].split('\n')):
            loi.append(f'thiếu dòng tên loại viết hoa: {L}')
    return loi
def G2(b):
    so, ng, _ = tap_du_kien(b['du_kien']); t = nfc(b['van_ban']); loi = []
    for x in {y.rstrip('.') for y in SO_HIEU.findall(t)}:   # sửa 18/12: bỏ dấu chấm cuối câu dính vào số hiệu (báo nhầm)
        if x not in so and not x.startswith(b['du_kien'].get('so_ky_hieu', '\0').split('/')[0] + '/'): loi.append(f'số hiệu không có trong dữ kiện: {x}')
    for m in NGAY.finditer(t):
        if ngay_chuan(m) not in ng: loi.append(f'ngày không có trong dữ kiện: {m.group(0)}')
    return loi
def G3(b):
    t = nfc(b['van_ban']); dk = json.dumps(b['du_kien'], ensure_ascii=False); loi = []
    if re.search(r'(?<!\d)(0\d{9,10}|\+84\d{9,10})(?!\d)', re.sub(r'[ .-]', '', t)): loi.append('có dạng số điện thoại')
    if re.search(r'(?<![\d/])\d{12}(?![\d/])|(?<![\d/])\d{9}(?![\d/])', t): loi.append('có dãy 9 hoặc 12 chữ số (số định danh?)')
    if re.search(r'[\w.]+@[\w-]+\.[\w.]+', t): loi.append('có email')
    for m in re.finditer(r'\b(?:ông|bà|Ông|Bà)\s+((?:[A-ZÀ-Ỹ][a-zà-ỹ]+\s?){2,4})', t):
        if m.group(1).strip() not in dk: loi.append(f'tên người ngoài dữ kiện: {m.group(0).strip()}')
    return loi
def G4(b):
    t = nfc(b['van_ban']); tt = b['thuoc_tinh']; loi = []; T = TT.chu(t)
    k = tt.get('do_khan', 'không khẩn')
    if k != 'không khẩn' and TT.chu(k) not in T: loi.append(f'thiếu dấu độ khẩn {k}')
    if k == 'không khẩn' and re.search(r'\b(HỎA TỐC|THƯỢNG KHẨN|KHẨN)\b', t): loi.append('có dấu khẩn khi ca không khẩn')
    p = tt.get('pham_vi_luu_hanh', 'không giới hạn')
    if p != 'không giới hạn' and TT.chu(p) not in T: loi.append(f'thiếu chỉ dẫn {p}')
    q = tt.get('tham_quyen_ky', '')
    if q.endswith('.') and not re.search(r'\b' + re.escape(q), t[len(t) // 3:]): loi.append(f'thiếu quyền hạn ký {q}')
    nn = tt.get('noi_nhan', '')
    if nn.startswith('Kính gửi') != ('KINHGUI' in T): loi.append(f'Kính gửi không khớp ca ({nn})')
    pl = tt.get('phu_luc', 'không có phụ lục')
    co_pl = bool(re.search(r'Phụ lục', t))
    if pl.startswith(('một', 'từ')) != co_pl: loi.append(f'phụ lục không khớp ca ({pl})')
    if pl.startswith('từ') and not re.search(r'Phụ lục\s+(I|II|III)\b', t): loi.append('nhiều phụ lục nhưng không đánh số La Mã')
    return loi
def G5(b):
    if 'thiếu' in b['thuoc_tinh'].get('dau_vao', '') and not re.search(r'…|\.\.\.', b['van_ban']): return ['đầu vào thiếu nhưng văn bản không để chỗ trống']
    return []
def mau_kho(kho):
    S = set()
    for p in glob.glob(os.path.join(kho, '*.txt')):
        w = re.findall(r'\w+', nfc(open(p, encoding='utf-8', errors='ignore').read()).lower())
        S |= {' '.join(w[i:i + 20]) for i in range(0, max(0, len(w) - 19))}
    return S
def G6(b, S):
    if not S: return []
    w = re.findall(r'\w+', nfc(b['van_ban']).lower()); bo = {'cộng hòa xã hội chủ nghĩa việt nam độc lập tự do hạnh phúc'}
    hit = [' '.join(w[i:i + 20]) for i in range(max(0, len(w) - 19)) if ' '.join(w[i:i + 20]) in S]
    return [f'chép nguyên đoạn văn bản thật: "{hit[0][:60]}…"'] if hit else []
CONG = [('G1', G1), ('G2', G2), ('G3', G3), ('G4', G4), ('G5', G5)]
def kiem_ban(b, S=frozenset()):
    kq = {ma: f(b) for ma, f in CONG}; kq['G6'] = G6(b, S)
    return {k: v for k, v in kq.items() if v}

MAU = {'id': 'mau', 'ca': 'C0000', 'thuoc_tinh': {'loai_van_ban': 'Công văn', 'cap_ban_hanh': 'UBND tỉnh, thành phố trực thuộc TW',
       'tham_quyen_ky': 'TM.', 'do_khan': 'khẩn', 'pham_vi_luu_hanh': 'không giới hạn', 'phu_luc': 'không có phụ lục',
       'noi_nhan': 'Kính gửi nhiều nơi (gạch đầu dòng)', 'dau_vao': 'ý chỉ đạo đủ (chủ thể, việc, hạn)'},
       'du_kien': {'co_quan': 'ỦY BAN NHÂN DÂN TỈNH HƯNG YÊN', 'so_ky_hieu': '1234/UBND-NN', 'dia_danh': 'Hưng Yên', 'ngay': '2026-12-15',
                   'han': '2026-12-25', 'nguoi_ky': '[Họ và tên]',
                   'can_cu': [{'so_hieu': '12/2026/CT-TTg', 'ngay': '2026-11-02', 'trich_yeu': 'về tăng cường phòng chống rét cho cây trồng, vật nuôi', 'nguon': 'gia_lap_de_thu'}]},
       'van_ban': ('ỦY BAN NHÂN DÂN\nTỈNH HƯNG YÊN\nSố: 1234/UBND-NN\nV/v phòng chống rét cho cây trồng, vật nuôi\n'
                   'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\nĐộc lập - Tự do - Hạnh phúc\nHưng Yên, ngày 15 tháng 12 năm 2026\nKHẨN\n'
                   'Kính gửi:\n- Sở Nông nghiệp và Môi trường;\n- Ủy ban nhân dân các xã, phường.\n'
                   'Thực hiện Chỉ thị số 12/2026/CT-TTg ngày 02 tháng 11 năm 2026, Ủy ban nhân dân tỉnh yêu cầu các đơn vị triển khai ngay các biện pháp chống rét, báo cáo kết quả trước ngày 25 tháng 12 năm 2026./.\n'
                   'Nơi nhận:\n- Như trên;\n- Lưu: VT, NN.\nTM. ỦY BAN NHÂN DÂN\nKT. CHỦ TỊCH\nPHÓ CHỦ TỊCH\n[Họ và tên]'),
       'sinh_boi': 'tay', 'ngay_sinh': '2026-12-18', 'nhan': 'tong_hop'}

def rang():
    ok = kiem_ban(MAU) == {}
    print('bản mẫu sạch:', 'ĐẠT' if ok else kiem_ban(MAU))
    tiem = [('G1', lambda b: b.update(van_ban=b['van_ban'].replace('Độc lập - Tự do - Hạnh phúc', ''))),
            ('G2', lambda b: b.update(van_ban=b['van_ban'].replace('Chỉ thị số 12/2026/CT-TTg', 'Chỉ thị số 99/2026/CT-TTg'))),
            ('G2', lambda b: b.update(van_ban=b['van_ban'].replace('25 tháng 12', '28 tháng 12'))),
            ('G2', lambda b: b.update(van_ban=b['van_ban'].replace('trước ngày 25', 'theo Nghị định 99/2026/NĐ-CP. Trước ngày 25'))),
            ('G3', lambda b: b.update(van_ban=b['van_ban'] + '\nLiên hệ: 0912345678')),
            ('G3', lambda b: b.update(van_ban=b['van_ban'] + '\nGiao ông Nguyễn Văn Bình theo dõi.')),
            ('G4', lambda b: b.update(van_ban=b['van_ban'].replace('KHẨN\n', ''))),
            ('G4', lambda b: b['thuoc_tinh'].update(phu_luc='một phụ lục')),
            ('G5', lambda b: b['thuoc_tinh'].update(dau_vao='ý chỉ đạo thiếu (cần để trống chỗ)'))]
    for ma, f in tiem:
        b = copy.deepcopy(MAU); f(b); can = ma in kiem_ban(b); ok &= can
        print(f'răng {ma}: {"CẮN" if can else "KHÔNG CẮN"}')
    import the_thuc_nd30 as TT
    for k, mong in (('…/TTr-UBND', True), ('…/CTr-TTg', True), ('…/QyĐ-BTC', True), ('…/tờ-UBND', False), ('…/TTRINHX-UBND', False)):
        d = {'so_ky_hieu_chuan': k.replace('…', '12'), 'loai_van_ban': 'Tờ trình'}; qua = TT.L04('', d) is None
        ok &= qua == mong; print(f'L04 {k}: {"qua" if qua else "trượt"} ({"đúng" if qua == mong else "SAI"})')
    b = copy.deepcopy(MAU); S = {' '.join(re.findall(r'\w+', nfc(MAU['van_ban']).lower())[40:60])}
    can = 'G6' in kiem_ban(b, S); ok &= can; print(f'răng G6: {"CẮN" if can else "KHÔNG CẮN"}')
    return ok

if __name__ == '__main__':
    if '--rang' in sys.argv: sys.exit(0 if rang() else 2)
    tep = sys.argv[1]; kho = sys.argv[sys.argv.index('--kho') + 1] if '--kho' in sys.argv else None
    S = mau_kho(kho) if kho else set(); n = dat = 0
    for l in open(tep, encoding='utf-8'):
        if not l.strip(): continue
        b = json.loads(l); n += 1
        kq = {'KHONG_THUC_TE': [b['khong_thuc_te']]} if b.get('khong_thuc_te') else kiem_ban(b, S); dat += not kq
        print(json.dumps({'id': b['id'], 'dat': not kq, 'loi': kq}, ensure_ascii=False))
    print(f'TONG {dat}/{n} đạt', file=sys.stderr); sys.exit(0 if dat == n else 1)
