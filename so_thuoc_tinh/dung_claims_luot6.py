"""J1 lượt 6 (18/12/2026, chạy tay trong phiên theo chỉ đạo chạy ngay): nhóm (k) hiệu lực các nghị định hóa đơn sau NĐ 254/2026.
Nguồn: Điều 43, 44 Nghị định 254/2026/NĐ-CP (bản OCR đã có trong snapshots). Nối vào claims.jsonl, không sửa dòng cũ."""
import json
C = [json.loads(l) for l in open('claims.jsonl', encoding='utf-8')]; moi = []
N = 'nd_254_2026.ocr.txt'
def add(gia_tri, span, ex='normalized', **kw):
    ch = 'thue.hieu_luc_van_ban'; n = len([c for c in C + moi if c['chieu'] == ch]) + 1
    moi.append(dict(id=f'{ch}:{n:02d}', mien='thue', chieu=ch, gia_tri=gia_tri, evidence_span=span, snapshot=N, extraction=ex, tier='A', **kw))
add('Nghị định 254/2026/NĐ-CP có hiệu lực từ 01/7/2026', '1. Nghị định này có hiệu lực thi hành từ ngày 01 tháng 7 năm 2026.')
add('Nghị định 123/2020/NĐ-CP hết hiệu lực từ 01/7/2026', 'a) Nghị định số 123/2020/NĐ- CP ngày 19 tháng 10 năm 2020 của Chính', ghi_chu='Điều 43 khoản 2 điểm a; OCR tách "NĐ- CP"')
add('Điều 1 Nghị định 41/2022/NĐ-CP hết hiệu lực từ 01/7/2026', 'b) Điều 1 Nghị định số 41/2022/NĐ-CP ngày 20 tháng 6 năm 2022 của', ghi_chu='Điều 43 khoản 2 điểm b')
add('Nghị định 70/2025/NĐ-CP hết hiệu lực từ 01/7/2026', '©) Nghị định số 70/2025/NĐ-CP ngày 20 tháng 3 năm 2025 của Chính phủ', ghi_chu='Điều 43 khoản 2 điểm c; "©)" là lỗi OCR của "c)"')
add('biên lai giấy tự in, đặt in theo NĐ 123/2020 dùng đến hết 31/12/2026, từ 01/01/2027 phải tiêu hủy', 'sử dụng cho đến hết ngày 31 tháng 12 năm 2026. Từ ngày 01 tháng 01 năm', ghi_chu='Điều 44 khoản 2')
add('hóa đơn đặt in của cơ quan thuế hết giá trị sử dụng từ 01/7/2026', 'quan thuế hết giá trị sử đụng. Cơ quan thuế, tổ chức kinh tế, tổ chức, hộ kinh', ghi_chu='Điều 44 khoản 3; OCR "sử đụng"')
with open('claims.jsonl', 'a', encoding='utf-8') as f:
    for c in moi: f.write(json.dumps(c, ensure_ascii=False) + '\n')
rel = [('254/2026/NĐ-CP', '123/2020/NĐ-CP', 'thay_the', 'a) Nghị định số 123/2020/NĐ- CP ngày 19 tháng 10 năm 2020 của Chính'),
       ('254/2026/NĐ-CP', '70/2025/NĐ-CP', 'thay_the', '©) Nghị định số 70/2025/NĐ-CP ngày 20 tháng 3 năm 2025 của Chính phủ')]
with open('../kho_mau/so_thay_the_toan_van.jsonl', 'a', encoding='utf-8') as f:
    for a, b, q, sp in rel:
        f.write(json.dumps({'a': a, 'b': b, 'quan_he': q, 'ngay_a': '2026-06-30', 'ngay_hieu_luc': '2026-07-01', 'evidence_span': sp,
                            'snapshot': 'so_thuoc_tinh/snapshots/' + N, 'tu': 'toan_van', 'nhan': 'that', 'ghi_chu': 'Điều 43 khoản 2: hết hiệu lực toàn bộ'}, ensure_ascii=False) + '\n')
print(len(moi), 'claim;', len(rel), 'quan hệ thay thế từ toàn văn')
