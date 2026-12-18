"""J3 · Sinh dữ liệu tổng hợp theo ma trận ca, hàng tuần. Hai bước tất định bao quanh bước viết của mô hình.

  python3 cong_viec/j3.py chon --so 50      → tong_hop/cho_sinh/<ngày>.jsonl: ca ít dữ liệu nhất + dữ kiện neo vào sổ thật
  (phiên Claude viết dau_vao và van_ban cho từng dòng, ghi tong_hop/nhap/<ngày>.jsonl, xem cong_viec/J3.md)
  python3 cong_viec/j3.py phan_loai <ngày>  → chạy cổng; bản đạt vào tong_hop/dat/<ngày>.jsonl, trượt vào tong_hop/cach_ly/<ngày>.jsonl

Dữ liệu tổng hợp là DỰ THẢO: số văn bản và ngày ký để trống ("Số: …/UBND-NN", "ngày … tháng … năm 2026"), người ký
"[Họ và tên]", không dấu, không chữ ký. Văn bản căn cứ là văn bản thật lấy từ chỉ mục (số hiệu, ngày, trích yếu, nguồn).
"""
import json, os, sys, random, datetime as dt, collections, subprocess, re
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(GOC, *a)
HOM = dt.date.today().isoformat()
LO = sys.argv[sys.argv.index('--lo') + 1] if '--lo' in sys.argv else HOM   # tên lô; nhiều lô trong ngày: 2026-12-18b, …
BM = json.load(open(P('so_thuoc_tinh', 'snapshots', 'vbhc_sot_bo_may.json'), encoding='utf-8'))['ban_ghi']
MOC = '2025-07-01'
# Bảng nội bộ (INT): lĩnh vực → (tên sở trước 01/7/2025, tên sở từ 01/7/2025, mã đơn vị trong ký hiệu công văn UBND, từ khoá tìm căn cứ).
# Tên sở sau sắp xếp theo đợt hợp nhất 3/2025; J1 phải đối chiếu lại bảng này với nguồn và ghi claim.
LV = {
 'tổ chức bộ máy, cán bộ': ('Sở Nội vụ', 'Sở Nội vụ', 'NC', ['biên chế', 'bộ máy', 'công chức', 'sắp xếp đơn vị hành chính', 'tinh gọn']),
 'tài chính, ngân sách': ('Sở Tài chính', 'Sở Tài chính', 'KT', ['ngân sách', 'dự toán', 'thuế', 'giải ngân']),
 'đất đai, tài nguyên, môi trường': ('Sở Tài nguyên và Môi trường', 'Sở Nông nghiệp và Môi trường', 'KT', ['đất đai', 'môi trường', 'khoáng sản', 'tài nguyên nước']),
 'xây dựng, giao thông': ('Sở Giao thông vận tải', 'Sở Xây dựng', 'KT', ['quốc lộ', 'đường bộ', 'cao tốc', 'giao thông', 'nhà ở']),
 'giáo dục, đào tạo': ('Sở Giáo dục và Đào tạo', 'Sở Giáo dục và Đào tạo', 'VX', ['giáo dục', 'đào tạo', 'học sinh', 'nhà giáo']),
 'y tế': ('Sở Y tế', 'Sở Y tế', 'VX', ['y tế', 'dịch bệnh', 'khám bệnh', 'bảo hiểm y tế']),
 'nông nghiệp': ('Sở Nông nghiệp và Phát triển nông thôn', 'Sở Nông nghiệp và Môi trường', 'NN', ['nông nghiệp', 'cây trồng', 'vật nuôi', 'thủy sản', 'lâm nghiệp']),
 'công thương, đầu tư': ('Sở Kế hoạch và Đầu tư', 'Sở Tài chính', 'KT', ['đầu tư', 'thương mại', 'công nghiệp', 'xuất khẩu']),
 'phòng chống thiên tai': ('Sở Nông nghiệp và Phát triển nông thôn', 'Sở Nông nghiệp và Môi trường', 'NN', ['bão', 'mưa lũ', 'thiên tai', 'sạt lở', 'hạn hán']),
 'an ninh, trật tự': ('Công an tỉnh', 'Công an tỉnh', 'NC', ['an ninh', 'trật tự', 'tội phạm', 'an toàn giao thông']),
 'khoa học, công nghệ, chuyển đổi số': ('Sở Thông tin và Truyền thông', 'Sở Khoa học và Công nghệ', 'KGVX', ['chuyển đổi số', 'khoa học, công nghệ', 'đổi mới sáng tạo', 'cơ sở dữ liệu']),
 'văn hóa, xã hội': ('Sở Lao động - Thương binh và Xã hội', 'Sở Nội vụ', 'VX', ['văn hóa', 'việc làm', 'an sinh', 'người có công', 'du lịch']),
}
def viet_tat_loai(L):
    import re as _
    for l in open(P('so_thuoc_tinh', 'claims.jsonl'), encoding='utf-8'):
        c = json.loads(l)
        if c['chieu'] == 'loai_van_ban' and c['gia_tri'] == L: return c.get('viet_tat')
def chu_tat(ten):
    bo = {'và', '-', ','}; w = [x for x in re.split(r'[\s,]+', ten) if x and x not in bo]
    return ''.join(x[0].upper() for x in w).replace('Đ', 'Đ')

def che_ten(t):
    """Sửa 18/12: che họ tên người thật trong trích yếu căn cứ (luật 6), giữ chức danh. Sửa lần 2: "Thường trực" không phải họ tên (phản hồi C0014 lô b)."""
    return re.sub(r'((?:Phó )?Thủ tướng(?: [Tt]hường trực)?(?: Chính phủ)?|Bộ trưởng|Chủ tịch|Phó Chủ tịch|Thứ trưởng|Tổng Bí thư|Chủ nhiệm)\s+((?:[A-ZĐÀ-Ỹ][a-zà-ỹđ]+\s?){2,4})(?=[\s,.;:)-]|$)',
                  lambda m: m.group(1) + ' [Họ và tên] ' if not re.match(r'(Chính|Ủy|Hội|Văn|Bộ|Ngân|Thanh|Kiểm)', m.group(2)) else m.group(0), t)

def nap_chi_muc():
    out = []
    for f in ('vanban_chinhphu.jsonl', 'vbhc_v4_chi_muc.jsonl'):
        p = P('kho_mau', 'chi_muc', f)
        if os.path.exists(p): out += [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
    return [r for r in out if r.get('so_ky_hieu') and r.get('ngay_ban_hanh') and r.get('trich_yeu')]

# Sửa 18/12 lô b (INT, J1 phải ghi claim): lĩnh vực → Bộ quản lý ngành; None = mọi Bộ (việc tổ chức nội bộ). Phản hồi C0147.
LV_BO = {'tổ chức bộ máy, cán bộ': None, 'tài chính, ngân sách': ['Tài chính', 'Kế hoạch và Đầu tư', 'Ngân hàng Nhà nước Việt Nam'],
 'đất đai, tài nguyên, môi trường': ['Tài nguyên và Môi trường', 'Nông nghiệp và Môi trường'], 'xây dựng, giao thông': ['Xây dựng', 'Giao thông vận tải'],
 'giáo dục, đào tạo': ['Giáo dục và Đào tạo'], 'y tế': ['Y tế'], 'nông nghiệp': ['Nông nghiệp và Phát triển nông thôn', 'Nông nghiệp và Môi trường'],
 'công thương, đầu tư': ['Công Thương', 'Kế hoạch và Đầu tư', 'Tài chính'],
 'phòng chống thiên tai': ['Nông nghiệp và Phát triển nông thôn', 'Nông nghiệp và Môi trường', 'Quốc phòng', 'Công an'],
 'an ninh, trật tự': ['Công an', 'Quốc phòng'], 'khoa học, công nghệ, chuyển đổi số': ['Khoa học và Công nghệ', 'Thông tin và Truyền thông'],
 'văn hóa, xã hội': ['Văn hóa, Thể thao và Du lịch', 'Lao động - Thương binh và Xã hội', 'Nội vụ', 'Dân tộc và Tôn giáo', 'Ủy ban Dân tộc']}
# Đính chính tên trong sổ bộ máy bị cắt ở dấu gạch khi trích (không sửa ảnh chụp, luật 10; phản hồi C0080 lô b). J1 sửa sổ ở lượt sau.
DINH_CHINH_TEN = {'Bà Rịa': 'Bà Rịa - Vũng Tàu'}

def co_quan(ca, rd):
    cap, sau = ca['cap_ban_hanh'], ca['cap_chinh_quyen'].startswith('hai')
    ngay_tk = '2026-06-30' if sau else '2024-06-30'
    hieu_luc = lambda b: (b.get('tu') or '0000') <= ngay_tk and (b.get('den') or '9999') >= ngay_tk
    tinh = rd.choice(sorted([b['ten'] for b in BM if b['loai'] in (('tinh_34', 'thanh_pho_tw') if sau else ('tinh_cu', 'thanh_pho_tw')) and hieu_luc(b)]) or ['…'])
    tinh = DINH_CHINH_TEN.get(tinh, tinh)
    lv = LV[ca['linh_vuc']]; L = ca['loai_van_ban']; vt = viet_tat_loai(L)
    TP = {b['ten'] for b in BM if b['loai'] == 'thanh_pho_tw' and hieu_luc(b)}       # sửa 18/12: thành phố trực thuộc TW không mang chữ "tỉnh"
    dvhc = tinh.upper() if tinh.startswith('Thành phố') else (f'THÀNH PHỐ {tinh.upper()}' if tinh in TP else f'TỈNH {tinh.upper()}')
    if cap.startswith('Chính phủ'):
        cq, chu_quan, dd, tat = 'THỦ TƯỚNG CHÍNH PHỦ', '', 'Hà Nội', 'TTg'
        if L == 'Nghị quyết (cá biệt)': cq, tat = 'CHÍNH PHỦ', 'CP'
    elif cap.startswith('Bộ'):
        ds = sorted([b['ten'] for b in BM if b['loai'] in ('bo', 'co_quan_ngang_bo') and hieu_luc(b)])
        hop = [b for b in ds if LV_BO.get(ca['linh_vuc']) is None or b in LV_BO[ca['linh_vuc']]]
        bo = rd.choice(hop or ds)
        DB = {'Ngân hàng Nhà nước': 'NHNN', 'Thanh tra Chính phủ': 'TTCP', 'Văn phòng Chính phủ': 'VPCP', 'Ủy ban Dân tộc': 'UBDT'}   # sửa 18/12 theo AI kiểm (ký hiệu thật trong chỉ mục kho v4)
        ngang = next((v for k, v in DB.items() if bo.startswith(k)), None)
        cq, chu_quan, dd, tat = (bo.upper() if ngang else f'BỘ {bo.upper()}'), '', 'Hà Nội', (ngang or 'B' + chu_tat(bo))
    elif cap.startswith('UBND tỉnh'):
        cq, chu_quan, dd, tat = f'ỦY BAN NHÂN DÂN\n{dvhc}', '', tinh, 'UBND'
    elif cap.startswith('Sở'):
        so = lv[1] if sau else lv[0]
        cq, chu_quan, dd, tat = so.upper(), f'UBND {dvhc}', tinh, 'S' + chu_tat(so.replace('Sở ', ''))
    else:
        cq, chu_quan, dd, tat = 'ỦY BAN NHÂN DÂN\nXÃ [TÊN XÃ]', '', '[Tên xã]', 'UBND'   # sửa 18/12: UBND không ghi cơ quan chủ quản
    # sửa 18/12 lô b (AI kiểm C0004): công văn mọi cấp có chữ viết tắt đơn vị soạn thảo hoặc lĩnh vực (PL I Phần I mục II.3.b)
    ky_hieu = f'…/{tat}-{lv[2]}' if L == 'Công văn' else f'…/{vt}-{tat}'
    return {'co_quan': cq, 'co_quan_chu_quan': chu_quan, 'dia_danh': dd, 'tinh': tinh, 'so_ky_hieu': ky_hieu}

def chon(n):
    ma = [json.loads(l) for l in open(P('ma_tran', 'ma_tran.jsonl'), encoding='utf-8')]
    dem = collections.Counter()
    for d in ('dat', 'nhap', 'cho_sinh'):
        for f in sorted(os.listdir(P('tong_hop', d))) if os.path.isdir(P('tong_hop', d)) else []:
            if f.endswith('.jsonl'):
                for l in open(P('tong_hop', d, f), encoding='utf-8'):
                    if l.strip(): dem[json.loads(l)['ca']] += 1
    rd = random.Random(int(HOM.replace('-', '')))
    ma.sort(key=lambda c: (dem[c['ca']], rd.random()))
    CM = nap_chi_muc(); out = []
    for ca in ma[:n]:
        sau = ca['cap_chinh_quyen'].startswith('hai'); nam = rd.choice([2025, 2026]) if sau else rd.choice([2021, 2022, 2023, 2024])
        lim = f'{nam}-06-30' if not sau else f'{nam}-12-31'
        kw = LV[ca['linh_vuc']][3]
        diem = lambda r: sum(k in r['trich_yeu'].lower() for k in kw)
        ung = [r for r in CM if r['ngay_ban_hanh'] <= lim and (not sau or r['ngay_ban_hanh'] >= MOC) and diem(r) >= 1
               and re.search(r'-(TTg|CP|VPCP)$|/\d{4}/(TT|TTLT)-B', r['so_ky_hieu']) and 'chinhphu' in r.get('nguon', '')
               and not re.search(r'tỉnh|thành phố', r['trich_yeu'])]
        if ung:
            top = max(map(diem, ung)); ung = [r for r in ung if diem(r) == top]
        cc = rd.sample(ung, min(len(ung), rd.choice([0, 1, 1, 2]))) if ung else []
        dk = co_quan(ca, rd); dk.update({'nam': nam, 'ngay': None, 'nguoi_ky': '[Họ và tên]',
              'can_cu': [{'so_hieu': r['so_ky_hieu'], 'ngay': r['ngay_ban_hanh'], 'trich_yeu': che_ten(r['trich_yeu']), 'nguon': r.get('nguon', '')} for r in cc]})
        goc = max([r['ngay_ban_hanh'] for r in cc] + [MOC if sau else f'{nam}-01-01'])
        d0 = min(dt.date.fromisoformat(goc) + dt.timedelta(days=rd.randint(5, 60)), dt.date.fromisoformat(lim) if not sau else dt.date(2026, 12, 31))
        dk['nam'] = d0.year
        if ca['dau_vao'].startswith('ý chỉ đạo đủ'):
            dk['han'] = (d0 + dt.timedelta(days=rd.randint(15, 45))).isoformat()
        out.append({'id': f'{LO}-{ca["ca"]}', 'ma_tran': 'v2', 'ca': ca['ca'], 'thuoc_tinh': {k: v for k, v in ca.items() if k != 'ca'}, 'du_kien': dk, 'nhan': 'tong_hop'})
    os.makedirs(P('tong_hop', 'cho_sinh'), exist_ok=True)
    with open(P('tong_hop', 'cho_sinh', f'{LO}.jsonl'), 'w', encoding='utf-8') as f:
        for r in out: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(json.dumps({'viec': 'J3.chon', 'ngay': HOM, 'so_ca': len(out), 'ca_chua_co_ban_nao': sum(1 for c in ma if dem[c['ca']] == 0),
                      'ca_thieu_can_cu': sum(1 for r in out if not r['du_kien']['can_cu'])}, ensure_ascii=False))

def phan_loai(ngay):
    nhap = P('tong_hop', 'nhap', f'{ngay}.jsonl')
    kq = subprocess.run([sys.executable, P('cong', 'kiem_ban_sinh.py'), nhap, '--kho', P('kho_mau', 'toan_van')], capture_output=True, text=True)
    loi = {json.loads(l)['id']: json.loads(l)['loi'] for l in kq.stdout.splitlines() if l.startswith('{')}
    dat = cl = 0
    for d in ('dat', 'cach_ly'): os.makedirs(P('tong_hop', d), exist_ok=True)
    with open(P('tong_hop', 'dat', f'{ngay}.jsonl'), 'a', encoding='utf-8') as fd, open(P('tong_hop', 'cach_ly', f'{ngay}.jsonl'), 'a', encoding='utf-8') as fc:
        for l in open(nhap, encoding='utf-8'):
            if not l.strip(): continue
            b = json.loads(l); e = loi.get(b['id'], {'cong': ['không có kết quả cổng']})
            if e:
                b['loi_cong'] = e; fc.write(json.dumps(b, ensure_ascii=False) + '\n'); cl += 1
                if 'KHONG_THUC_TE' in e:
                    with open(P('tong_hop', 'phan_hoi_luat.jsonl'), 'a', encoding='utf-8') as fp:
                        fp.write(json.dumps({'ngay': ngay, 'ca': b['ca'], 'thuoc_tinh': b['thuoc_tinh'], 'ly_do': e['KHONG_THUC_TE']}, ensure_ascii=False) + '\n')
            else: b['cong'] = 'G1-G6 đạt'; fd.write(json.dumps(b, ensure_ascii=False) + '\n'); dat += 1
    dem = collections.Counter(k for v in loi.values() for k in v)
    print(json.dumps({'viec': 'J3.phan_loai', 'ngay': ngay, 'dat': dat, 'cach_ly': cl, 'truot_theo_cong': dem}, ensure_ascii=False))

if __name__ == '__main__':
    if sys.argv[1] == 'chon': chon(int(sys.argv[sys.argv.index('--so') + 1]) if '--so' in sys.argv else 50)
    elif sys.argv[1] == 'phan_loai': phan_loai(sys.argv[2])
