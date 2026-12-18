"""J2 · Kho mẫu thật, chạy hàng ngày: chụp các trang đầu danh sách vanban.chinhphu.vn, nối văn bản mới vào chỉ mục,
tải và bóc chữ một phần văn bản hành chính mới (có lớp chữ thì pdftotext, không thì OCR tiếng Việt), che thông tin
cá nhân bằng luật cơ bản. Lịch sự: 1 yêu cầu/giây, dừng khi cả trang đã có trong chỉ mục.

Chạy:  python3 cong_viec/j2_chi_muc.py [--trang-toi-da 10] [--tai-toi-da 30] [--ocr-toi-da 10]
Ra:    kho_mau/snapshots/<ngày>/pNNNN.html + SHA256SUMS; kho_mau/chi_muc/vanban_chinhphu.jsonl (nối thêm);
       kho_mau/toan_van/<docid>.txt; in một dòng JSON tóm tắt cho báo cáo.
Văn bản trong kho_mau là văn bản thật: chỉ dùng làm mỏ neo phân bố, làm nguồn cho cổng G6 và làm bộ đề.
"""
import re, json, os, sys, time, html, hashlib, datetime as dt, subprocess, tempfile
import requests
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U = 'https://vanban.chinhphu.vn/he-thong-van-ban'
ROW = re.compile(r"<tr>\s*<td>\s*<a href='/\?pageid=27160&docid=(\d+)'>\s*<span class=\"code\">([^<]*)</span>(.*?)</tr>", re.S)
S = requests.Session(); S.headers['User-Agent'] = 'Mozilla/5.0 (research crawler; polite, 1 req/s; bhc-kho-du-lieu)'
def arg(k, d): return int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
TRANG, TAI, OCR = arg('--trang-toi-da', 10), arg('--tai-toi-da', 30), arg('--ocr-toi-da', 10)

LOAI = {'QĐ': 'Quyết định (cá biệt)', 'CT': 'Chỉ thị', 'CĐ': 'Công điện', 'TB': 'Thông báo', 'BC': 'Báo cáo', 'TTr': 'Tờ trình',
        'KH': 'Kế hoạch', 'NQ': 'Nghị quyết (cá biệt)', 'HD': 'Hướng dẫn', 'CTr': 'Chương trình', 'QC': 'Quy chế', 'QyĐ': 'Quy định',
        'PA': 'Phương án', 'ĐA': 'Đề án', 'BB': 'Biên bản', 'GM': 'Giấy mời'}
QPPL = {'NĐ': 'Nghị định', 'QĐ': 'Quyết định (QPPL)', 'TT': 'Thông tư', 'NQ': 'Nghị quyết (QPPL)', 'VBHN': 'Văn bản hợp nhất', 'TTLT': 'Thông tư liên tịch'}
def phan_loai(code):
    c = re.sub(r'\s*/\s*', '/', code.strip().replace('\u00d0', '\u0110')); c = re.sub(r'\s*-\s*', '-', c)
    if re.search(r'/\d{4}/(QH|UBTVQH)\d+$', c): return 'Luật/Nghị quyết Quốc hội', 'VBQPPL'
    m = re.match(r'^[\dA-Za-z./]+?/(\d{4})/([A-ZĐa-z]+)-(.+)$', c)
    if m: return QPPL.get(m.group(2), f'QPPL khác ({m.group(2)})'), 'VBQPPL' if m.group(2) != 'VBHN' else 'Hợp nhất'
    m = re.match(r'^[\dA-Za-z./]+/([A-ZĐ][A-Za-zĐ]{0,4})-(.+)$', c)
    if m and m.group(1) in LOAI: return LOAI[m.group(1)], 'Hành chính'
    if re.match(r'^[\dA-Za-z./]+/[A-ZĐa-z]+-[A-ZĐa-z0-9.&]+$', c): return 'Công văn', 'Hành chính'
    return 'Chưa phân loại', 'Chưa rõ'

def che(t):
    """Che cơ bản: số điện thoại, email, dãy 9/12 chữ số, họ tên sau ông/bà (trừ khi ngay sau là chức vụ)."""
    t = re.sub(r'(?<!\d)(0\d{2,3}[ .]?\d{3}[ .]?\d{3,4}|\+84\d{9,10})(?!\d)', '[SĐT]', t)
    t = re.sub(r'[\w.]+@[\w-]+\.[\w.]+', '[EMAIL]', t)
    t = re.sub(r'(?<![\d/])(\d{12}|\d{9})(?![\d/])', '[SỐ ĐỊNH DANH]', t)
    t = re.sub(r'\b(ông|bà|Ông|Bà)\s+((?:[A-ZÀ-Ỹ][a-zà-ỹ]+\s){1,3}[A-ZÀ-Ỹ][a-zà-ỹ]+)(?!\s*,\s*(?:Chủ tịch|Phó|Giám đốc|Bộ trưởng|Thứ trưởng))',
               r'\1 [Họ và tên]', t)
    return t

def fields(s): return {m.group(1): html.unescape(m.group(2)) for m in re.finditer(r'<input type="hidden" name="([^"]+)" id="[^"]*" value="([^"]*)"', s)}
def lay(fn):
    for a in range(5):
        try: return fn()
        except Exception as e: print('thử lại', e, file=sys.stderr); time.sleep(4 * (a + 1))
    raise SystemExit('không với tới nguồn sau 5 lần')

def main():
    hom = dt.date.today().isoformat(); snapd = os.path.join(GOC, 'kho_mau', 'snapshots', hom); os.makedirs(snapd, exist_ok=True)
    cm = os.path.join(GOC, 'kho_mau', 'chi_muc', 'vanban_chinhphu.jsonl')
    co = {json.loads(l)['docid'] for l in open(cm, encoding='utf-8')} if os.path.exists(cm) else set()
    moi, s, sums = [], lay(lambda: S.get(U, timeout=60).text), []
    for p in range(1, TRANG + 1):
        tp = os.path.join(snapd, f'p{p:04d}.html'); open(tp, 'w', encoding='utf-8').write(s)
        sums.append(f'{hashlib.sha256(s.encode()).hexdigest()}  p{p:04d}.html')
        rows = list(ROW.finditer(s)); cu = 0
        for m in rows:
            docid, code, rest = m.group(1), html.unescape(m.group(2)).strip(), m.group(3)
            if docid in co: cu += 1; continue
            d = re.search(r'<span class="issued-date">(\d\d/\d\d/\d{4})</span>', rest)
            t = re.search(r'<span class="substract">(.*?)</span>', rest, re.S)
            files = re.findall(r'<a href="(https?://[^"]+)"[^>]*download', rest)
            if not d: continue
            dd, mm, yy = d.group(1).split('/'); loai, ht = phan_loai(code)
            moi.append({'docid': docid, 'so_ky_hieu': code, 'ngay_ban_hanh': f'{yy}-{mm}-{dd}',
                        'trich_yeu': html.unescape(re.sub(r'\s+', ' ', t.group(1)).strip()) if t else '',
                        'loai': loai, 'hinh_thuc': ht, 'tep': files, 'nguon': f'https://vanban.chinhphu.vn/?pageid=27160&docid={docid}',
                        'snapshot': f'kho_mau/snapshots/{hom}/p{p:04d}.html', 'dong_sha256': hashlib.sha256(m.group(0).encode()).hexdigest(),
                        'ngay_chup': hom, 'nhan': 'that'})
            co.add(docid)
        if not rows or cu == len(rows) or p == TRANG: break
        f = fields(s); f['__EVENTTARGET'] = 'ctrl_191017_163$grvDocument'; f['__EVENTARGUMENT'] = f'Page${p + 1}'
        time.sleep(1.0); s = lay(lambda: S.post(U, data=f, timeout=60).text)
    with open(os.path.join(snapd, 'SHA256SUMS'), 'a') as fo: fo.write('\n'.join(sums) + '\n')
    tai = ocr = 0; tv = os.path.join(GOC, 'kho_mau', 'toan_van'); os.makedirs(tv, exist_ok=True)
    for r in moi:
        if r['hinh_thuc'] not in ('Hành chính', 'VBQPPL') or not r['tep'] or tai >= TAI: continue
        pdf = next((u for u in r['tep'] if u.lower().endswith('.pdf')), None)
        if not pdf: continue
        time.sleep(1.0)
        try: b = S.get(pdf, timeout=120).content
        except Exception as e: r['loi_tai'] = str(e)[:120]; continue
        tai += 1; r['tep_sha256'] = hashlib.sha256(b).hexdigest()
        with tempfile.TemporaryDirectory() as td:
            fp = os.path.join(td, 'a.pdf'); open(fp, 'wb').write(b)
            txt = subprocess.run(['pdftotext', '-layout', fp, '-'], capture_output=True, text=True).stdout
            r['boc_chu'] = 'text_layer'
            if len(re.findall(r'\w', txt)) < 200:
                if ocr >= OCR: r['boc_chu'] = 'cho_ocr'; continue
                subprocess.run(['pdftoppm', '-r', '200', '-png', '-l', '8', fp, os.path.join(td, 'tr')], capture_output=True)
                txt = ''
                for png in sorted(f for f in os.listdir(td) if f.startswith('tr')):
                    txt += subprocess.run(['tesseract', os.path.join(td, png), '-', '-l', 'vie'], capture_output=True, text=True).stdout + '\n'
                ocr += 1; r['boc_chu'] = 'ocr_vie_8_trang_dau'
        open(os.path.join(tv, f'{r["docid"]}.txt'), 'w', encoding='utf-8').write(che(txt)); r['che'] = 'che_may_co_ban'
    with open(cm, 'a', encoding='utf-8') as fo:
        for r in moi: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    tk = {'viec': 'J2', 'ngay': hom, 'van_ban_moi': len(moi), 'tai': tai, 'ocr': ocr, 'tong_chi_muc': len(co),
          'theo_loai': {}}
    for r in moi: tk['theo_loai'][r['loai']] = tk['theo_loai'].get(r['loai'], 0) + 1
    print(json.dumps(tk, ensure_ascii=False))

if __name__ == '__main__':
    main()
