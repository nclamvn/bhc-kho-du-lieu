"""Miền ra_soat_vbqppl · sinh ca rà soát có đáp án tất định bằng tiêm lỗi vào văn bản thật (kho v4 công khai).

  python3 cong_viec/rs_tiem_loi.py sinh [--so 300]   → tong_hop/ra_soat/<ngày>.jsonl (nhãn tong_hop, mỗi ca có dap_an)
  python3 cong_viec/rs_tiem_loi.py loi_that          → kho_mau/ra_soat_loi_that.jsonl: căn cứ trong văn bản THẬT lệch chỉ mục (lỗi thật hoặc lỗi OCR, cần người xem)
  python3 cong_viec/rs_tiem_loi.py --rang            → chứng minh bộ kiểm độc lập bắt được đáp án sai

Loại ca:
  E0 khong_loi         văn bản thật giữ nguyên; mọi căn cứ có trong chỉ mục và ngày (nếu ghi) khớp
  E1 can_cu_sau_ngay   một căn cứ được thay bằng văn bản thật cùng loại ban hành SAU ngày của văn bản
  E2 ngay_sai          ngày viết sau một căn cứ bị dời đi, lệch với ngày trong chỉ mục
  E3 het_hieu_luc      một căn cứ được thay bằng văn bản đã bị thay thế hoặc bãi bỏ toàn bộ trước ngày của văn bản (sổ thay thế)
Đáp án do máy tạo nên biết trước; bộ kiểm `kiem_dap_an` tính lại từ chỉ mục và sổ thay thế, độc lập với bước tiêm.
"""
import json, os, re, sys, random, lzma, glob, datetime as dt, collections, copy
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(GOC, *a)
SO = r'(\d{1,4}/\d{4}/[A-ZĐ][A-Za-zĐđ0-9]*(?:-[A-ZĐa-zđ0-9]+)+)'
CC = re.compile(r'(Căn cứ[^\n]{0,120}?)' + SO + r'((?:[^\n]{0,15}?)ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})\s+năm\s+(\d{4}))?')
# Chỉ số hiệu duy nhất toàn quốc: văn bản trung ương. QĐ-UBND, NQ-HĐND trùng số giữa các tỉnh nên không dùng để kết luận.
TW = re.compile(r'/\d{4}/[A-ZĐ]+-(CP|TTg|QH\d+|UBTVQH\d+|B[A-ZĐa-z]+|NHNN|VPCP|TANDTC|VKSNDTC|KTNN)$')
def nap():
    cm = {}
    for f in ('vbhc_v4_chi_muc.jsonl', 'vanban_chinhphu.jsonl'):
        p = P('kho_mau', 'chi_muc', f)
        if os.path.exists(p):
            for l in open(p, encoding='utf-8'):
                r = json.loads(l)
                if TW.search(r['so_ky_hieu']): cm.setdefault(r['so_ky_hieu'], r)
    tt = [json.loads(l) for l in open(P('kho_mau', 'so_thay_the.jsonl'), encoding='utf-8')]
    if os.path.exists(P('kho_mau', 'so_thay_the_toan_van.jsonl')):   # quan hệ rút từ Điều khoản thi hành, có ngày hiệu lực
        for l in open(P('kho_mau', 'so_thay_the_toan_van.jsonl'), encoding='utf-8'):
            t = json.loads(l); t['ngay_a'] = t.get('ngay_hieu_luc', t['ngay_a']); tt.append(t)
    het = {}
    for t in tt:
        if t['quan_he'] in ('thay_the', 'bai_bo') and not re.search(r'một số|một phần|khoản|điểm|Điều \d', t['evidence_span']):
            het.setdefault(t['b'], t)
    return cm, het
def toan_van():
    parts = sorted(glob.glob(P('kho_mau', 'kho_v4', 'toan_van_v4.jsonl.xz.phan*')))
    raw = b''.join(open(p, 'rb').read() for p in parts)
    return [json.loads(l) for l in lzma.decompress(raw).decode('utf-8').splitlines() if l.strip()]
def can_cu(text):
    out = []
    for m in CC.finditer(text):
        ngay = None
        if m.group(4): ngay = f'{int(m.group(6)):04d}-{int(m.group(5)):02d}-{int(m.group(4)):02d}'
        out.append({'so': m.group(2), 'ngay_viet': ngay, 'span': (m.start(2), m.end(2)), 'ngay_span': (m.start(3), m.end(3)) if m.group(3) else None})
    return out
def loai_cua(so): return so.split('/')[-1].split('-')[0]

def kiem_dap_an(text, ngay_vb, cm, het):
    """Bộ kiểm độc lập: đọc lại văn bản, trả về danh sách phát hiện (loại, số hiệu)."""
    ph = []
    for c in can_cu(text):
        r = cm.get(c['so'])
        if r and r['ngay_ban_hanh'] > ngay_vb: ph.append(('can_cu_sau_ngay', c['so']))
        elif r and c['ngay_viet'] and c['ngay_viet'] != r['ngay_ban_hanh']: ph.append(('ngay_sai', c['so']))
        elif c['so'] in het and het[c['so']]['ngay_a'] < ngay_vb: ph.append(('het_hieu_luc', c['so']))
    return sorted(set(ph))

def ung_vien(docs, cm, het):
    out = []
    for d in docs:
        cc = can_cu(d['text'])
        cc = [c for c in cc if c['so'] in cm]
        if not cc: continue
        if kiem_dap_an(d['text'], d['ngay_ban_hanh'], cm, het): continue   # văn bản thật đã có phát hiện: để riêng (loi_that)
        out.append((d, cc))
    return out

def sinh(n):
    cm, het = nap(); docs = toan_van(); uv = ung_vien(docs, cm, het)
    hom = dt.date.today().isoformat(); rd = random.Random(int(hom.replace('-', '')))
    theo_loai = collections.defaultdict(list)
    for so, r in cm.items():
        if re.search(r'/\d{4}/', so): theo_loai[loai_cua(so)].append(r)
    het_theo_loai = collections.defaultdict(list)
    for so, t in het.items():
        if so in cm: het_theo_loai[loai_cua(so)].append(t)
    ra, dem = [], collections.Counter()
    for d, cc in rd.sample(uv, len(uv)):
        if len(ra) >= n: break
        kieu = ['E0', 'E1', 'E2', 'E3'][len(ra) % 4]
        t = d['text']; c = rd.choice(cc); dap = []
        if kieu == 'E1':
            sau = [r for r in theo_loai[loai_cua(c['so'])] if r['ngay_ban_hanh'] > d['ngay_ban_hanh']]
            if not sau: continue
            r = rd.choice(sau); t = t[:c['span'][0]] + r['so_ky_hieu'] + t[c['span'][1]:]
            if c['ngay_span']: t = t[:c['ngay_span'][0] + len(r['so_ky_hieu']) - len(c['so'])] + '' + t[c['ngay_span'][1] + len(r['so_ky_hieu']) - len(c['so']):]
            dap = [{'loai': 'can_cu_sau_ngay', 'so': r['so_ky_hieu'], 'bang_chung': f"chỉ mục: {r['so_ky_hieu']} ban hành {r['ngay_ban_hanh']}, sau {d['ngay_ban_hanh']}"}]
        elif kieu == 'E2':
            cc2 = [x for x in cc if x['ngay_viet']]
            if not cc2: continue
            c = rd.choice(cc2); dd = dt.date.fromisoformat(c['ngay_viet']) + dt.timedelta(days=rd.choice([-40, -12, 9, 31]))
            moi = f'ngày {dd.day:02d} tháng {dd.month:02d} năm {dd.year}'
            seg = t[c['ngay_span'][0]:c['ngay_span'][1]]; seg2 = re.sub(r'ngày\s+\d{1,2}\s+tháng\s+\d{1,2}\s+năm\s+\d{4}', moi, seg)
            t = t[:c['ngay_span'][0]] + seg2 + t[c['ngay_span'][1]:]
            dap = [{'loai': 'ngay_sai', 'so': c['so'], 'bang_chung': f"chỉ mục: {c['so']} ban hành {cm[c['so']]['ngay_ban_hanh']}, văn bản ghi {dd.isoformat()}"}]
        elif kieu == 'E3':
            ds = [x for x in het_theo_loai[loai_cua(c['so'])] if x['ngay_a'] < d['ngay_ban_hanh'] and x['b'] in cm and cm[x['b']]['ngay_ban_hanh'] < d['ngay_ban_hanh']]
            if not ds: continue
            x = rd.choice(ds); t = t[:c['span'][0]] + x['b'] + t[c['span'][1]:]
            if c['ngay_span']:
                o = len(x['b']) - len(c['so']); t = t[:c['ngay_span'][0] + o] + t[c['ngay_span'][1] + o:]
            dap = [{'loai': 'het_hieu_luc', 'so': x['b'], 'bang_chung': f"{x['a']} ({x['ngay_a']}): {x['evidence_span'][:160]}"}]
        ma = f"RS-{hom}-{d['docid']}-{kieu}"
        ra.append({'id': ma, 'mien': 'ra_soat_vbqppl', 'kieu': kieu, 'docid_goc': d['docid'], 'so_ky_hieu': d['so_ky_hieu'], 'ngay_ban_hanh': d['ngay_ban_hanh'],
                   'loai_van_ban': d['loai_van_ban'], 'van_ban': t, 'dap_an': dap, 'nhan': 'that' if kieu == 'E0' else 'tong_hop',
                   'nguon': d.get('nguon_chi_muc', '')})
        dem[kieu] += 1
    sai = [r['id'] for r in ra if kiem_dap_an(r['van_ban'], r['ngay_ban_hanh'], cm, het) != sorted({(a['loai'], a['so']) for a in r['dap_an']})]
    os.makedirs(P('tong_hop', 'ra_soat'), exist_ok=True)
    with open(P('tong_hop', 'ra_soat', f'{hom}.jsonl'), 'w', encoding='utf-8') as f:
        for r in ra:
            if r['id'] not in sai: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(json.dumps({'viec': 'rs.sinh', 'ngay': hom, 'ung_vien': len(uv), 'so_ca': len(ra) - len(sai), 'theo_kieu': dem,
                      'loai_vi_bo_kiem_khong_khop': len(sai)}, ensure_ascii=False))

def loi_that():
    cm, het = nap(); n = 0
    with open(P('kho_mau', 'ra_soat_loi_that.jsonl'), 'w', encoding='utf-8') as f:
        for d in toan_van():
            ph = kiem_dap_an(d['text'], d['ngay_ban_hanh'], cm, het)
            if ph:
                n += 1; f.write(json.dumps({'docid': d['docid'], 'so_ky_hieu': d['so_ky_hieu'], 'ngay_ban_hanh': d['ngay_ban_hanh'],
                                            'phat_hien': ph, 'do_tin_ocr': d.get('do_tin_ocr'), 'nhan': 'that', 'trang_thai': 'cho_nguoi_xem'}, ensure_ascii=False) + '\n')
    print(json.dumps({'viec': 'rs.loi_that', 'van_ban_co_phat_hien': n}, ensure_ascii=False))

def rang():
    cm, het = nap(); ok = True
    so = next(s for s, r in cm.items() if re.search(r'/\d{4}/NĐ-CP$', s) and r['ngay_ban_hanh'] > '2024-01-01')
    r = cm[so]; d0 = '2020-06-01'
    t = f"Căn cứ Nghị định số {so} ngày {r['ngay_ban_hanh'][8:]} tháng {r['ngay_ban_hanh'][5:7]} năm {r['ngay_ban_hanh'][:4]} của Chính phủ;"
    a = kiem_dap_an(t, d0, cm, het); c1 = ('can_cu_sau_ngay', so) in a; ok &= c1; print('răng E1 (căn cứ sau ngày):', 'CẮN' if c1 else 'KHÔNG CẮN')
    t2 = t.replace(f"năm {r['ngay_ban_hanh'][:4]}", f"năm {int(r['ngay_ban_hanh'][:4]) - 1}")
    a = kiem_dap_an(t2, '2026-12-31', cm, het); c2 = ('ngay_sai', so) in a; ok &= c2; print('răng E2 (ngày sai):', 'CẮN' if c2 else 'KHÔNG CẮN')
    a = kiem_dap_an(t, '2026-12-31', cm, het); c3 = not a or a[0][1] != so or a[0][0] == 'het_hieu_luc'; ok &= c3; print('đối chứng âm (căn cứ đúng):', 'ĐẠT' if c3 else 'BÁO NHẦM')
    if het:
        b, x = next(iter(het.items())); t4 = f"Căn cứ Nghị định số {b};"
        a = kiem_dap_an(t4, '2026-12-31', cm, het); c4 = ('het_hieu_luc', b) in a; ok &= c4; print('răng E3 (hết hiệu lực):', 'CẮN' if c4 else 'KHÔNG CẮN')
    sys.exit(0 if ok else 2)

if __name__ == '__main__':
    if '--rang' in sys.argv: rang()
    elif sys.argv[1] == 'sinh': sinh(int(sys.argv[sys.argv.index('--so') + 1]) if '--so' in sys.argv else 300)
    elif sys.argv[1] == 'loi_that': loi_that()
