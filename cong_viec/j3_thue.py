"""J3 miền thue: chon → tong_hop/thue/cho_sinh/<ngày>.jsonl (ca ít bản nhất + bảng claim thuế để viết);
phan_loai <ngày> → chạy cong/kiem_thue.py trên tong_hop/thue/nhap/<ngày>.jsonl, chia dat / cach_ly."""
import json, os, sys, random, datetime as dt, collections, subprocess
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = lambda *a: os.path.join(GOC, *a)
HOM = dt.date.today().isoformat()
def chon(n, lo=None):
    lo = lo or HOM
    ma = [json.loads(l) for l in open(P('ma_tran', 'thue.jsonl'), encoding='utf-8')]
    dem = collections.Counter()
    for d in ('dat', 'nhap', 'cho_sinh'):
        dd = P('tong_hop', 'thue', d)
        for f in (os.listdir(dd) if os.path.isdir(dd) else []):
            if f.endswith('.jsonl'):
                for l in open(os.path.join(dd, f), encoding='utf-8'): dem[json.loads(l)['ca']] += 1
    rd = random.Random(int(HOM.replace('-', ''))); ma.sort(key=lambda c: (dem[c['ca']], rd.random()))
    os.makedirs(P('tong_hop', 'thue', 'cho_sinh'), exist_ok=True)
    with open(P('tong_hop', 'thue', 'cho_sinh', f'{lo}.jsonl'), 'w', encoding='utf-8') as f:
        for c in ma[:n]:
            f.write(json.dumps({'id': f'{lo}-{c["ca"]}', 'mien': 'thue', 'ca': c['ca'], 'thuoc_tinh': {k: v for k, v in c.items() if k != 'ca'}, 'nhan': 'tong_hop'}, ensure_ascii=False) + '\n')
    bang = [{'id': c['id'], 'chieu': c['chieu'], 'gia_tri': c['gia_tri']} for c in map(json.loads, open(P('so_thuoc_tinh', 'claims.jsonl'), encoding='utf-8')) if c.get('mien') == 'thue']
    json.dump(bang, open(P('tong_hop', 'thue', 'bang_claim_thue.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(json.dumps({'viec': 'J3.thue.chon', 'so_ca': min(n, len(ma)), 'claim_thue': len(bang)}, ensure_ascii=False))
def phan_loai(ngay):
    nhap = P('tong_hop', 'thue', 'nhap', f'{ngay}.jsonl')
    kq = subprocess.run([sys.executable, P('cong', 'kiem_thue.py'), nhap], capture_output=True, text=True)
    loi = {json.loads(l)['id']: json.loads(l)['loi'] for l in kq.stdout.splitlines() if l.startswith('{')}
    for d in ('dat', 'cach_ly'): os.makedirs(P('tong_hop', 'thue', d), exist_ok=True)
    dat = cl = 0; dem = collections.Counter()
    with open(P('tong_hop', 'thue', 'dat', f'{ngay}.jsonl'), 'a', encoding='utf-8') as fd, open(P('tong_hop', 'thue', 'cach_ly', f'{ngay}.jsonl'), 'a', encoding='utf-8') as fc:
        for l in open(nhap, encoding='utf-8'):
            if not l.strip(): continue
            b = json.loads(l); e = loi.get(b['id'], {'cong': ['không có kết quả cổng']})
            if e: b['loi_cong'] = e; fc.write(json.dumps(b, ensure_ascii=False) + '\n'); cl += 1; dem.update(e.keys())
            else: b['cong'] = 'T1-T8 đạt'; fd.write(json.dumps(b, ensure_ascii=False) + '\n'); dat += 1
    print(json.dumps({'viec': 'J3.thue.phan_loai', 'ngay': ngay, 'dat': dat, 'cach_ly': cl, 'truot_theo_cong': dem}, ensure_ascii=False))
if __name__ == '__main__':
    if sys.argv[1] == 'chon': chon(int(sys.argv[sys.argv.index('--so') + 1]) if '--so' in sys.argv else 30, sys.argv[sys.argv.index('--lo') + 1] if '--lo' in sys.argv else None)
    else: phan_loai(sys.argv[2])
