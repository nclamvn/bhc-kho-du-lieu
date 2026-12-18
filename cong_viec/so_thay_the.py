"""Dựng sổ quan hệ "A sửa đổi / bãi bỏ / thay thế B" từ trích yếu văn bản thật trong chỉ mục (miền ra_soat_vbqppl).
Tất định, chạy lại được: python3 cong_viec/so_thay_the.py → kho_mau/so_thay_the.jsonl (ghi đè: là bảng dẫn xuất từ chỉ mục, không phải dữ liệu gốc).
Mỗi quan hệ: a (số hiệu văn bản mới), b (số hiệu văn bản bị tác động), quan_he, ngay_a, docid_a, evidence_span (nguyên văn trích yếu), nguon.
Chỉ rút từ trích yếu nên thiếu nhiều quan hệ nằm trong Điều khoản thi hành; J1 bổ sung từ toàn văn sau, nhãn khác (tu='toan_van').
Cổng: evidence_span phải chứa nguyên văn số hiệu b; số hiệu a và b phải khác nhau; b không được ban hành sau a khi biết ngày b."""
import json, os, re, sys, collections
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(GOC, *a)
SO = r'(\d{1,4}/\d{4}/[A-ZĐ][A-Za-zĐđ0-9]*(?:-[A-ZĐa-zđ0-9]+)+)'
DT = re.compile(r'(Sửa đổi, bổ sung|sửa đổi, bổ sung|Bãi bỏ|bãi bỏ|Thay thế|thay thế|Ngưng hiệu lực|ngưng hiệu lực|Bổ sung|bổ sung)')
QH = {'sửa đổi, bổ sung': 'sua_doi_bo_sung', 'bãi bỏ': 'bai_bo', 'thay thế': 'thay_the', 'ngưng hiệu lực': 'ngung_hieu_luc', 'bổ sung': 'sua_doi_bo_sung'}
def main():
    rows = []
    for f in ('vbhc_v4_chi_muc.jsonl', 'vanban_chinhphu.jsonl'):
        p = P('kho_mau', 'chi_muc', f)
        if os.path.exists(p): rows += [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
    ngay = {r['so_ky_hieu']: r['ngay_ban_hanh'] for r in rows}
    out, seen, loai = [], set(), collections.Counter()
    for r in rows:
        ty = r.get('trich_yeu', '')
        if r.get('hinh_thuc') not in ('VBQPPL', 'Hợp nhất') and not re.search(r'/\d{4}/', r['so_ky_hieu']): continue
        for m in DT.finditer(ty):
            if re.search(r'(được|đã|bị)\s*$', ty[max(0, m.start() - 12):m.start()]): continue  # bị động: nói về sửa đổi đã có, không phải văn bản này
            doan = ty[m.start():]
            nxt = DT.search(doan, len(m.group(0)))
            doan = doan[:nxt.start()] if nxt else doan
            for b in re.findall(SO, doan):
                a = r['so_ky_hieu']
                if b == a or (a, b) in seen: continue
                if b in ngay and ngay[b] > r['ngay_ban_hanh']: continue
                q = 'hop_nhat' if r.get('hinh_thuc') == 'Hợp nhất' else QH[m.group(1).lower()]
                seen.add((a, b)); loai[q] += 1
                out.append({'a': a, 'b': b, 'quan_he': q, 'ngay_a': r['ngay_ban_hanh'], 'docid_a': r['docid'], 'evidence_span': ty,
                            'nguon': r.get('nguon', ''), 'tu': 'trich_yeu', 'nhan': 'that'})
    bad = [o for o in out if o['b'] not in o['evidence_span'] or o['a'] == o['b']]
    if bad: print('LỖI cổng sổ thay thế:', len(bad)); sys.exit(2)
    with open(P('kho_mau', 'so_thay_the.jsonl'), 'w', encoding='utf-8') as fo:
        for o in out: fo.write(json.dumps(o, ensure_ascii=False) + '\n')
    print(json.dumps({'viec': 'so_thay_the', 'quan_he': len(out), 'theo_loai': loai,
                      'b_co_trong_chi_muc': sum(o['b'] in ngay for o in out)}, ensure_ascii=False))
if __name__ == '__main__':
    main()
