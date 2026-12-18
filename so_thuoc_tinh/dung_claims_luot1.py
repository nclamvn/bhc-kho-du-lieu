"""J1 lượt 1 (18/12/2026, chạy tay): claim thuộc tính từ Phụ lục NĐ 30/2020 và sổ bộ máy VBHC.
Giữ lại để tái lập; các lượt sau thêm claim bằng cách nối vào claims.jsonl, không sửa claim cũ."""
import json, re
PL = 'nd30_phu_luc.layout.txt'; BM = 'vbhc_sot_bo_may.json'
loai = [(1,'Nghị quyết (cá biệt)','NQ'),(2,'Quyết định (cá biệt)','QĐ'),(3,'Chỉ thi','CT'),(4,'Quy chế','QC'),(5,'Quy định','QyĐ'),
 (6,'Thông cáo','TC'),(7,'Thông báo','TB'),(8,'Hướng dẫn','HD'),(9,'Chương trình','CTr'),(10,'Kế hoạch','KH'),(11,'Phương án','PA'),
 (12,'Đề án','ĐA'),(13,'Dự án','DA'),(14,'Báo cáo','BC'),(15,'Biên bản','BB'),(16,'Tờ trình','TTr'),(17,'Hợp đồng','HĐ'),
 (18,'Công điện','CĐ'),(19,'Bản ghi nhớ','BGN'),(20,'Bản thỏa thuận','BTT'),(21,'Giấy ủy quyền','GUQ'),(22,'Giấy mời','GM'),
 (23,'Giấy giới thiệu','GGT'),(24,'Giấy nghỉ phép','GNP'),(25,'Phiếu gửi','PG'),(26,'Phiếu chuyển','PC'),(27,'Phiếu báo','PB')]
C = []
def add(chieu, gia_tri, span, snap=PL, ex='verbatim', tier='A', **kw):
    C.append(dict(id=f'{chieu}:{len([c for c in C if c["chieu"]==chieu])+1:02d}', chieu=chieu, gia_tri=gia_tri,
                  evidence_span=span, snapshot=snap, extraction=ex, tier=tier, **kw))
for n, ten, vt in loai:
    add('loai_van_ban', 'Chỉ thị' if ten == 'Chỉ thi' else ten, f'{n}. {ten} {vt}', ex='normalized' if ten == 'Chỉ thi' else 'verbatim',
        viet_tat=vt, **({'ghi_chu': 'nguồn in "Chỉ thi" (lỗi chính tả của bản PDF)'} if ten == 'Chỉ thi' else {}))
add('loai_van_ban', 'Công văn', 'Mẫu 1.5 Công văn', ghi_chu='không có chữ viết tắt; số ký hiệu dạng số/CQ-ĐV')
for q in ['TM.', 'Q.', 'KT.', 'TL.', 'TUQ.']:
    add('tham_quyen_ky', q, 'như: “TM.”, “Q.”, “KT.”, “TL.”, “TUQ.” và quyền hạn chức vụ của người ký được', ex='verbatim')
add('tham_quyen_ky', 'ký trực tiếp (không ghi quyền hạn)', 'Quyền hạn, chức vụ của người ký được trình bày tại ô số 7a', ex='inferred',
    ghi_chu='trường hợp người đứng đầu ký trực tiếp; suy từ việc quyền hạn chỉ ghi khi ký thay')
add('do_khan', 'không khẩn', 'Khi soạn thảo văn bản có tính chất khẩn, đơn vị hoặc cá nhân soạn thảo văn', ex='inferred')
for k in ['khẩn', 'thượng khẩn', 'hỏa tốc']:
    add('do_khan', k, 'được chuyển phát nhanh, văn bản được xác định độ khẩn theo các mức sau: hỏa', ex='normalized',
        ghi_chu='câu nguồn xuống dòng: "...theo các mức sau: hỏa tốc, thượng khẩn, khẩn."')
add('pham_vi_luu_hanh', 'không giới hạn', 'Đối với những văn bản có phạm vi, đối tượng, sử dụng hạn chế, sử dụng các', ex='inferred')
for p in ['XEM XONG TRẢ LẠI', 'LƯU HÀNH NỘI BỘ']:
    add('pham_vi_luu_hanh', p, 'chỉ dẫn về phạm vi lưu hành như “XEM XONG TRẢ LẠI”, “LƯU HÀNH NỘI BỘ”.')
add('phu_luc', 'không có phụ lục', 'a) Trường hợp văn bản có Phụ lục kèm theo thì trong văn bản phải có chỉ dẫn', ex='inferred')
add('phu_luc', 'một phụ lục', 'a) Trường hợp văn bản có Phụ lục kèm theo thì trong văn bản phải có chỉ dẫn', ex='inferred')
add('phu_luc', 'từ hai phụ lục (đánh số La Mã)', 'về Phụ lục đó. Văn bản có từ hai Phụ lục trở lên thì các Phụ lục phải được đánh số', ex='normalized')
add('kieu_trinh_bay', 'khổ dọc', '2. Kiểu trình bày: Theo chiều dài của khổ A4.', ex='normalized')
add('kieu_trinh_bay', 'khổ ngang (có bảng, biểu)', 'thể được trình bày theo chiều rộng.', ex='normalized')
add('noi_nhan', 'Kính gửi một nơi (cùng dòng)', 'Nếu văn bản gửi cho một cơ quan, tổ chức hoặc một cá nhân thì từ “Kính gửi” và', ex='normalized',
    ap_dung=['Công văn', 'Tờ trình', 'Báo cáo'])
add('noi_nhan', 'Kính gửi nhiều nơi (gạch đầu dòng)', 'văn bản gửi cho hai cơ quan, tổ chức hoặc cá nhân trở lên thì xuống dòng, tên mỗi', ex='normalized',
    ap_dung=['Công văn', 'Tờ trình', 'Báo cáo'])
add('noi_nhan', 'chỉ khối Nơi nhận', 'c) Đối với những văn bản khác, nơi nhận bao gồm từ “Nơi nhận” và phần liệt', ex='normalized')
txt = open('snapshots/' + BM, encoding='utf-8').read()
add('cap_chinh_quyen', 'ba cấp (trước 01/7/2025)', '"ten": "ba cấp (tỉnh, huyện, xã)"', snap=BM, tier='INT', ex='normalized',
    ghi_chu='Luật 72/2025/QH15; sổ bộ máy VBHC mức xác minh chi_muc')
add('cap_chinh_quyen', 'hai cấp tỉnh và xã (từ 01/7/2025)', '"ten": "hai cấp (tỉnh và xã), không còn cấp huyện"', snap=BM, tier='INT', ex='normalized')
for cq, span in [('Chính phủ, Thủ tướng Chính phủ', '"loai": "thu_tuong"'), ('Bộ, cơ quan ngang bộ', '"loai": "co_quan_ngang_bo"'),
                 ('UBND tỉnh, thành phố trực thuộc TW', '"loai": "tinh_34"')]:
    add('cap_ban_hanh', cq, span, snap=BM, tier='INT', ex='inferred')
add('cap_ban_hanh', 'Sở, ban, ngành thuộc tỉnh', 'Tên của cơ quan, tổ chức chủ quản', ex='inferred')
add('cap_ban_hanh', 'UBND cấp xã', 'quan, tổ chức ban hành văn bản đóng trụ sở. Tên của cơ quan, tổ chức chủ quản', ex='inferred')
with open('claims.jsonl', 'w', encoding='utf-8') as f:
    for c in C: f.write(json.dumps(c, ensure_ascii=False) + '\n')
print(len(C), 'claim')
