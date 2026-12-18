"""Báo cáo một lượt chạy: python3 cong_viec/bao_cao.py J2 '<dòng JSON tóm tắt của việc>'  → bao_cao/<ngày>_<việc>.md, in đường dẫn.
Số liệu tính lại từ kho (không gõ tay): chỉ mục thật theo loại, dữ liệu tổng hợp đạt / cách ly, độ phủ ma trận, phản hồi luật."""
import json, os, sys, collections, datetime as dt
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(GOC, *a)
def doc(d):
    out = []
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith('.jsonl'): out += [json.loads(l) for l in open(os.path.join(d, f), encoding='utf-8') if l.strip()]
    return out
viec, tom = sys.argv[1], json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
hom = dt.date.today().isoformat()
that = doc(P('kho_mau', 'chi_muc')); dat = doc(P('tong_hop', 'dat')); cl = doc(P('tong_hop', 'cach_ly'))
ma = [json.loads(l) for l in open(P('ma_tran', 'ma_tran.jsonl'), encoding='utf-8')]
co = {b['ca'] for b in dat}
ph = [json.loads(l) for l in open(P('tong_hop', 'phan_hoi_luat.jsonl'), encoding='utf-8')] if os.path.exists(P('tong_hop', 'phan_hoi_luat.jsonl')) else []
L = collections.Counter(r.get('loai', '?') for r in that)
G = collections.Counter(k for b in cl for k in b.get('loi_cong', {}))
md = [f'# Báo cáo {viec} · {hom}', '', '## Lượt này', '', '```json', json.dumps(tom, ensure_ascii=False, indent=1), '```', '',
      '## Toàn kho', '', f'- Văn bản thật trong chỉ mục: {len(that)} (toàn văn đã bóc: {len([f for f in os.listdir(P("kho_mau", "toan_van")) if f.endswith(".txt")])})',
      f'- Dữ liệu tổng hợp: {len(dat)} bản đạt, {len(cl)} bản cách ly; trượt theo cổng: {dict(G)}',
      f'- Ma trận: {len(ma)} ca; {len(co)} ca đã có ít nhất một bản đạt ({len(co) / max(1, len(ma)):.1%})',
      f'- Phản hồi luật (ca máy thấy không thực tế, chờ thêm ràng buộc ở J1): {len(ph)}', '',
      '## Văn bản thật theo loại (10 loại nhiều nhất)', '', '| Loại | Số |', '|---|---|'] + [f'| {k} | {v} |' for k, v in L.most_common(10)]
os.makedirs(P('bao_cao'), exist_ok=True)
p = P('bao_cao', f'{hom}_{viec}.md'); open(p, 'w', encoding='utf-8').write('\n'.join(md) + '\n'); print(p)
