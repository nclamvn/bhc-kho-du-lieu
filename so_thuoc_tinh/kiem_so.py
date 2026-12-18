"""Sổ thuộc tính: kiểm từng claim có dẫn chứng nguyên văn trong bản chụp nguồn, rồi dựng chieu.json.

Mỗi dòng claims.jsonl:
  id, chieu, gia_tri, evidence_span, snapshot, extraction (verbatim|normalized|inferred),
  tier (A = văn bản pháp luật gốc; B = nguồn chính thức khác; INT = sổ nội bộ đã có dẫn chứng riêng),
  ghi_chu (tuỳ chọn)
Cổng (fail-loud, mã thoát 2):
  SPAN_NOT_FOUND   evidence_span không nằm nguyên văn trong snapshot (so sau khi gộp khoảng trắng, NFC)
  SNAPSHOT_MISSING snapshot không có hoặc sai mã băm khai trong snapshots/SHA256SUMS
  DUP_ID           trùng id
  EMPTY_VALUE      gia_tri rỗng
Không có claim cho một chiều thì chiều đó honest-null, không tự điền.
Chạy:  python3 so_thuoc_tinh/kiem_so.py          # kiểm + dựng chieu.json
       python3 so_thuoc_tinh/kiem_so.py --rang   # tiêm lỗi, chứng minh cổng cắn
"""
import json, sys, os, re, hashlib, unicodedata, copy, collections
GOC = os.path.dirname(os.path.abspath(__file__))
def chuan(s): return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip()
def bam(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()

def nap_bam():
    p = os.path.join(GOC, 'snapshots', 'SHA256SUMS'); d = {}
    for l in open(p, encoding='utf-8'):
        if l.strip(): h, f = l.split(None, 1); d[f.strip()] = h
    return d

def kiem(claims, bam_khai):
    loi, seen, cache = [], set(), {}
    for c in claims:
        if c['id'] in seen: loi.append(('DUP_ID', c['id']))
        seen.add(c['id'])
        if not str(c.get('gia_tri', '')).strip(): loi.append(('EMPTY_VALUE', c['id']))
        sp = c['snapshot']; p = os.path.join(GOC, 'snapshots', sp)
        if not os.path.exists(p) or bam_khai.get(sp) != bam(p):
            loi.append(('SNAPSHOT_MISSING', c['id'])); continue
        if sp not in cache: cache[sp] = chuan(open(p, encoding='utf-8', errors='ignore').read())
        if chuan(c['evidence_span']) not in cache[sp]: loi.append(('SPAN_NOT_FOUND', c['id']))
    return loi

def dung_chieu(claims):
    ch = collections.OrderedDict()
    for c in claims:
        g = ch.setdefault(c['chieu'], collections.OrderedDict())
        g.setdefault(c['gia_tri'], []).append(c['id'])
    return {k: [{'gia_tri': v, 'claim': ids} for v, ids in g.items()] for k, g in ch.items()}

def main():
    claims = [json.loads(l) for l in open(os.path.join(GOC, 'claims.jsonl'), encoding='utf-8') if l.strip()]
    bk = nap_bam()
    if '--rang' in sys.argv:
        tests = []
        a = copy.deepcopy(claims); a[0]['evidence_span'] += ' câu bịa không có trong nguồn'; tests.append(('SPAN_NOT_FOUND', a))
        a = copy.deepcopy(claims); a[1]['id'] = a[0]['id']; tests.append(('DUP_ID', a))
        a = copy.deepcopy(claims); a[2]['gia_tri'] = ' '; tests.append(('EMPTY_VALUE', a))
        a = copy.deepcopy(claims); a[3]['snapshot'] = 'khong_co.txt'; tests.append(('SNAPSHOT_MISSING', a))
        ok = True
        for ma, a in tests:
            can = any(x[0] == ma for x in kiem(a, bk)); ok &= can
            print(f'răng {ma}: {"CẮN" if can else "KHÔNG CẮN"}')
        sach = not kiem(claims, bk); print('bản thật sạch:', sach)
        sys.exit(0 if ok and sach else 2)
    loi = kiem(claims, bk)
    if loi:
        for x in loi: print('LỖI', *x)
        sys.exit(2)
    out = dung_chieu(claims)
    json.dump(out, open(os.path.join(GOC, 'chieu.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(claims)} claim đạt; {len(out)} chiều:', {k: len(v) for k, v in out.items()})

if __name__ == '__main__':
    main()
