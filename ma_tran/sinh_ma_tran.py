"""Sinh ma trận ca kiểm phủ từng cặp (pairwise) cho dữ liệu tổng hợp, tất định theo hạt giống.

Chiều lấy từ so_thuoc_tinh/chieu.json (có dẫn chứng) cộng các chiều nội bộ khai trong cau_hinh.json
(nhãn nguồn INT). Luật ràng buộc ở RANG_BUOC: tổ hợp trái luật thể thức thì không sinh.
Phủ cặp: mọi cặp giá trị hợp lệ của hai chiều bất kỳ xuất hiện trong ít nhất một ca.
Chạy:  python3 ma_tran/sinh_ma_tran.py            # ghi ma_tran/ma_tran.jsonl + in số đo phủ
       python3 ma_tran/sinh_ma_tran.py --rang     # chứng minh bộ kiểm phủ và ràng buộc cắn
"""
import json, os, sys, random, itertools, hashlib, copy
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = json.load(open(os.path.join(GOC, 'so_thuoc_tinh', 'chieu.json'), encoding='utf-8'))
CFG = json.load(open(os.path.join(GOC, 'cau_hinh.json'), encoding='utf-8'))
MIEN = sys.argv[sys.argv.index('--mien') + 1] if '--mien' in sys.argv else None   # None = văn bản hành chính (ma trận gốc)
_M = CFG['ma_tran_theo_mien'][MIEN] if MIEN else CFG['ma_tran']
DUNG = _M['chieu_dung']                             # thứ tự chiều dùng trong ma trận
NOI_BO = _M['chieu_noi_bo']                         # chiều nội bộ (INT): {ten: [gia_tri...]}
TEN_RA = f'{MIEN}.jsonl' if MIEN else 'ma_tran.jsonl'; TEN_TK = f'thong_ke_{MIEN}.json' if MIEN else 'thong_ke.json'
def gia_tri(c): return NOI_BO[c] if c in NOI_BO else [x['gia_tri'] for x in CH[c]]
V = {c: gia_tri(c) for c in DUNG}

TAP_THE = {'Chính phủ, Thủ tướng Chính phủ', 'UBND tỉnh, thành phố trực thuộc TW', 'UBND cấp xã'}
KINH_GUI = {'Công văn', 'Tờ trình', 'Báo cáo'}
GIAY_PHIEU = {'Giấy mời', 'Giấy giới thiệu', 'Giấy nghỉ phép', 'Giấy ủy quyền', 'Phiếu gửi', 'Phiếu chuyển', 'Phiếu báo'}
KHONG_KHAN = GIAY_PHIEU | {'Hợp đồng', 'Biên bản', 'Bản ghi nhớ', 'Bản thỏa thuận', 'Quy chế', 'Quy định', 'Đề án', 'Dự án', 'Chương trình'}
BUT_PHE = {'Công văn', 'Báo cáo', 'Kế hoạch', 'Thông báo', 'Tờ trình', 'Công điện', 'Quyết định (cá biệt)', 'Chỉ thị'}
NGANG = {'Báo cáo', 'Kế hoạch', 'Chương trình', 'Phương án', 'Đề án', 'Dự án', 'Thông báo', 'Quyết định (cá biệt)', 'Công văn'}
def RANG_BUOC_THUE(a):
    g = a.get; tt = g('thue.thu_tuc') or ''; dt = g('thue.doi_tuong_nop_thue') or ''; dr = g('dang_dau_ra') or ''
    # thue.trach_nhiem_khai:04, :05 — tổ chức khấu trừ, nộp thay không đứng tên xin miễn giảm, khoanh, xóa nợ cho chính mình
    if dt.startswith('tổ chức, cá nhân khấu trừ') and any(k in tt for k in ('miễn thuế', 'khoanh', 'xóa', 'hoàn thuế')): return 'tổ chức khấu trừ, nộp thay không là chủ thể của thủ tục này'
    # thue.thu_tuc:10 — quyết định hoàn thuế là việc của cơ quan thuế: chỉ sinh dạng công văn trả lời của cơ quan thuế
    if tt.startswith('hoàn thuế: thủ trưởng') and dr != 'công văn trả lời của cơ quan thuế': return 'quyết định hoàn thuế thuộc cơ quan thuế'
    # thue.thu_tuc:04 — ấn định thuế do cơ quan thuế thực hiện, người nộp thuế chỉ hỏi
    if tt == 'ấn định thuế' and dr == 'công văn hỏi của người nộp thuế' and dt.startswith('tổ chức, cá nhân nước ngoài kinh doanh trên'): return 'chưa có căn cứ về ấn định thuế với nhà cung cấp nước ngoài trên nền tảng số'
    return None

# Luật v2 (18/12/2026) từ phan_hoi_luat lượt J3 đầu (17 ca không thực tế, 3 tác tử viết độc lập) và claim có sẵn.
LOAI_UY_QUYEN = {'Công văn', 'Thông báo', 'Giấy mời', 'Giấy giới thiệu', 'Giấy nghỉ phép', 'Phiếu gửi', 'Phiếu chuyển', 'Phiếu báo', 'Kế hoạch'}
CP_TTG = {'Nghị quyết (cá biệt)', 'Quyết định (cá biệt)', 'Chỉ thị', 'Công điện', 'Công văn', 'Tờ trình', 'Báo cáo', 'Kế hoạch', 'Chương trình', 'Đề án'}
KHONG_HAN_CHE_LUU_HANH = {'Giấy giới thiệu', 'Giấy nghỉ phép', 'Giấy ủy quyền', 'Bản thỏa thuận', 'Bản ghi nhớ', 'Hợp đồng'}
PHIEU = {'Phiếu gửi', 'Phiếu chuyển', 'Phiếu báo'}
def RANG_BUOC_V2(a):
    g = a.get; L = g('loai_van_ban'); cap = g('cap_ban_hanh') or ''; q = g('tham_quyen_ky')
    if q and q.startswith('ký trực tiếp') and cap.startswith('UBND'): return 'UBND làm việc tập thể: ký TM. hoặc KT. (che_do_lam_viec:02, tham_quyen_ban_hanh:14; phản hồi C0041, C0267)'
    if q in ('TUQ.', 'TL.') and L and L not in LOAI_UY_QUYEN: return 'TUQ., TL. chỉ cho văn bản thường xuyên (nguyen_tac_ky:03, :08; phản hồi C0025, C0292, C0136, C0324, C0337)'
    if q == 'TUQ.' and cap and (cap.startswith('UBND cấp xã') or cap.startswith('Chính phủ')): return 'không có đơn vị thuộc cơ cấu để giao ký thừa ủy quyền (nguyen_tac_ky:03; phản hồi C0136, C0080)'
    if q == 'TL.' and cap.startswith('UBND cấp xã') and not (g('cap_chinh_quyen') or '').startswith('hai'): return 'xã thời ba cấp không có Văn phòng có Chánh Văn phòng để giao ký thừa lệnh; tham_quyen_ban_hanh:18 là NĐ 315/2025, chỉ áp từ chính quyền hai cấp (phản hồi C0098 lô b)'
    if q == 'TL.' and cap.startswith('UBND cấp xã') and L and L != 'Thông báo': return 'cấp xã: Chánh Văn phòng ký thừa lệnh thông báo kết luận (tham_quyen_ban_hanh:18; phản hồi C0119)'
    if cap.startswith('Chính phủ') and L and L not in CP_TTG: return 'Chính phủ, Thủ tướng ban hành nghị quyết, quyết định, chỉ thị và một số văn bản hành chính (tham_quyen_ban_hanh:01, :03; suy luận; phản hồi C0004, C0057, C0192, C0080)'
    if L in KHONG_HAN_CHE_LUU_HANH and g('pham_vi_luu_hanh') and g('pham_vi_luu_hanh') != 'không giới hạn': return 'giấy tờ người nhận phải giữ hoặc xuất trình, không hạn chế lưu hành (suy luận; phản hồi C0318, C0256, C0324)'
    if g('pham_vi_luu_hanh') == 'XEM XONG TRẢ LẠI' and L and L not in {'Công văn', 'Thông báo', 'Báo cáo', 'Tờ trình', 'Kế hoạch', 'Phương án', 'Đề án', 'Công điện'}: return 'văn bản người nhận phải thi hành hoặc lưu giữ không đóng XEM XONG TRẢ LẠI (suy luận; AI kiểm C0037)'
    if q == 'Q.' and cap.startswith('Chính phủ'): return 'không có chức danh Quyền Thủ tướng; Thủ tướng vắng thì Phó Thủ tướng ký KT. (suy luận; phản hồi C0077, C0169 lô b)'
    if L == 'Thông cáo' and g('pham_vi_luu_hanh') and g('pham_vi_luu_hanh') != 'không giới hạn': return 'thông cáo để công bố công khai, không hạn chế lưu hành (suy luận; phản hồi C0181 lô b)'
    if L == 'Thông cáo' and g('do_khan') and g('do_khan') != 'không khẩn': return 'thông cáo công bố công khai, không đi đường văn thư có hạn xử lý nên không đóng độ khẩn (suy luận; phản hồi C0078 lô b)'
    if L == 'Giấy giới thiệu' and cap.startswith('Bộ') and q and q.startswith('ký trực tiếp'): return 'giấy giới thiệu cấp Bộ do Chánh Văn phòng hoặc thủ trưởng đơn vị ký TL. (suy luận; phản hồi C0136 lô b)'
    if L == 'Giấy ủy quyền' and q and not q.startswith('ký trực tiếp'): return 'giấy ủy quyền do chính người ủy quyền ký (suy luận; phản hồi C0119)'
    if L in PHIEU and q and q not in ('TL.', 'ký trực tiếp (không ghi quyền hạn)'): return 'phiếu do văn phòng ký thừa lệnh hoặc văn thư lập (suy luận; phản hồi C0272)'
    # Luật v4 (J1 21/12/2026, nhóm c và phản hồi lô 2026-12-20)
    if cap.startswith('Sở') and g('linh_vuc') == 'an ninh, trật tự': return 'Công an tỉnh là tổ chức ngành dọc, không phải sở thuộc UBND tỉnh; không sở nào quản lý an ninh, trật tự (so_ubnd_tinh.pham_vi:02, :03; suy luận; phản hồi C0137)'
    if q == 'TL.' and cap.startswith('Chính phủ'): return 'văn bản của Thủ tướng: Thủ tướng ký, Phó Thủ tướng ký thay, Bộ trưởng ký khi được ủy quyền; không có ký thừa lệnh (tham_quyen_ban_hanh:05, :06; suy luận; phản hồi C0090)'
    if L == 'Đề án' and cap.startswith('Chính phủ'): return 'đề án do bộ chủ trì xây dựng, trình Chính phủ, Thủ tướng quyết định; Thủ tướng không tự ký ban hành đề án (tham_quyen_ban_hanh:20, :21; suy luận; phản hồi C0238)'
    if L == 'Kế hoạch' and q in ('TUQ.', 'TL.') and cap.startswith('UBND tỉnh'): return 'văn bản thuộc thẩm quyền UBND tỉnh do Chủ tịch hoặc Phó Chủ tịch ký; Chánh Văn phòng chỉ thông báo kết luận (tham_quyen_ban_hanh:15, :22; suy luận; phản hồi C0132)'
    return None

def RANG_BUOC(a):
    if MIEN == 'thue': return RANG_BUOC_THUE(a)
    r2 = RANG_BUOC_V2(a)
    if r2: return r2
    """a: dict một phần. Trả về chuỗi lý do nếu trái luật, None nếu chưa thấy trái."""
    g = a.get; L = g('loai_van_ban'); nn = g('noi_nhan'); cap = g('cap_ban_hanh'); q = g('tham_quyen_ky')
    if L and nn and nn.startswith('Kính gửi') and L not in KINH_GUI: return 'Kính gửi chỉ cho công văn, tờ trình, báo cáo (PL I mục II.9.b)'
    if L == 'Công văn' and nn and not nn.startswith('Kính gửi'): return 'công văn phải có Kính gửi'
    if L == 'Thư công': return 'thư công: NĐ 30/2020 Điều 7 có loại này (claim loai_van_ban:29) nhưng Phụ lục II, III không có chữ viết tắt và mẫu; chưa có căn cứ thể thức nên tạm không sinh'
    if q == 'TM.' and cap and cap not in TAP_THE: return 'TM. chỉ cho cơ quan làm việc tập thể (NĐ 30/2020 Điều 13 khoản 2: claim che_do_lam_viec:02, tham_quyen_ky:09)'
    if L == 'Nghị quyết (cá biệt)' and ((q and q != 'TM.') or (cap and not cap.startswith('Chính phủ'))): return 'trong các cấp đang xét chỉ Chính phủ ban hành nghị quyết (UBND ban hành quyết định), ký TM. (claim tham_quyen_ban_hanh:01, :10, :12, tham_quyen_ky:01)'
    if q == 'TM.' and cap and cap.startswith('Chính phủ') and L and L != 'Nghị quyết (cá biệt)': return 'Thủ tướng ký văn bản của mình không ghi TM.; TM. CHÍNH PHỦ chỉ cho nghị quyết'
    if L in GIAY_PHIEU and cap and cap.startswith('Chính phủ'): return 'giấy, phiếu do văn phòng ban hành, không do Chính phủ, Thủ tướng'
    if L == 'Công điện' and (g('do_khan') == 'không khẩn' or (g('phu_luc') or 'không').startswith(('một', 'từ'))): return 'công điện là văn bản khẩn, không kèm phụ lục'
    if L in GIAY_PHIEU and ((g('phu_luc') or '').startswith(('một', 'từ')) or g('kieu_trinh_bay') == 'khổ ngang (có bảng, biểu)'): return 'giấy, phiếu không có phụ lục, khổ dọc'
    if L and g('kieu_trinh_bay') == 'khổ ngang (có bảng, biểu)' and L not in NGANG: return 'khổ ngang chỉ cho loại có bảng biểu'
    if L == 'Công điện' and cap and cap.startswith('Sở'): return 'công điện do Thủ tướng, Bộ trưởng, Chủ tịch UBND ký, không do sở'
    if cap == 'UBND cấp xã' and L == 'Công điện': return 'công điện cấp xã: chưa có mẫu thật, tạm loại'
    if L in KHONG_KHAN and g('do_khan') and g('do_khan') != 'không khẩn': return 'loại này không đóng dấu khẩn trong thực tế'
    if L and g('dau_vao') == 'bút phê trên văn bản đến' and L not in BUT_PHE: return 'bút phê chỉ sinh văn bản xử lý, trả lời'
    return None

def hoan_thanh_duoc(a):
    """Tìm vét cạn có lùi: có ca đủ chiều nào hợp luật chứa a không."""
    con = [c for c in DUNG if c not in a]
    def dfs(i, cur):
        if RANG_BUOC(cur): return False
        if i == len(con): return True
        return any(dfs(i + 1, dict(cur, **{con[i]: v})) for v in V[con[i]])
    return dfs(0, dict(a))

def cac_cap(V):
    out = set()
    for c1, c2 in itertools.combinations(DUNG, 2):
        for v1 in V[c1]:
            for v2 in V[c2]:
                if RANG_BUOC({c1: v1, c2: v2}) is None and hoan_thanh_duoc({c1: v1, c2: v2}): out.add((c1, v1, c2, v2))
    return out

def cap_phan(a):
    return {(c1, a[c1], c2, a[c2]) for c1, c2 in itertools.combinations(DUNG, 2) if c1 in a and c2 in a}

def cap_cua(ca):
    return {(c1, ca[c1], c2, ca[c2]) for c1, c2 in itertools.combinations(DUNG, 2)}

def sinh(V, hat=20261218, tim=40):
    rd = random.Random(hat); chua = cac_cap(V); tong = len(chua); cac_ca = []; bo_qua = set()
    while chua - bo_qua:
        tot = None
        for _ in range(tim):
            c1, v1, c2, v2 = rd.choice(sorted(chua - bo_qua))
            ca = {c1: v1, c2: v2}
            for c in rd.sample(DUNG, len(DUNG)):
                if c in ca: continue
                best, bd = None, -1
                for v in rd.sample(V[c], len(V[c])):
                    th = dict(ca, **{c: v})
                    if RANG_BUOC(th): continue
                    d = len(cap_phan(th) & chua)
                    if d > bd: best, bd = v, d
                if best is None: ca = None; break
                ca[c] = best
            if ca is None: continue
            ca = {c: ca[c] for c in DUNG}; moi = len(cap_cua(ca) & chua)
            if tot is None or moi > tot[0]: tot = (moi, ca)
        if tot is None or tot[0] == 0:
            bo_qua.add(rd.choice(sorted(chua - bo_qua))); continue
        cac_ca.append(tot[1]); chua -= cap_cua(tot[1])
    return cac_ca, tong, chua

def kiem_phu(cac_ca, V):
    can = cac_cap(V); co = set().union(*[cap_cua(c) for c in cac_ca]) if cac_ca else set()
    trai = [c for c in cac_ca if RANG_BUOC(c)]
    return len(can & co) / len(can), trai

def main():
    if '--rang' in sys.argv and MIEN == 'thue':
        bad = {c: V[c][0] for c in DUNG}; bad.update({'thue.doi_tuong_nop_thue': V['thue.doi_tuong_nop_thue'][4], 'thue.thu_tuc': 'xóa tiền thuế nợ'})
        r = RANG_BUOC(bad) is not None; print('răng ràng buộc thuế (khấu trừ xin xóa nợ):', 'CẮN' if r else 'KHÔNG CẮN')
        ca, _, _ = sinh(V); p, _ = kiem_phu(ca[:len(ca) // 2], V); r2 = p < 1; print(f'răng phủ thuế (phủ còn {p:.1%}):', 'CẮN' if r2 else 'KHÔNG CẮN')
        sys.exit(0 if r and r2 else 2)
    if '--rang' in sys.argv:
        ok = True
        bad = {c: V[c][0] for c in DUNG}; bad.update({'loai_van_ban': 'Giấy mời', 'noi_nhan': 'Kính gửi một nơi (cùng dòng)'})
        r = RANG_BUOC(bad) is not None; ok &= r; print('răng ràng buộc (giấy mời có Kính gửi):', 'CẮN' if r else 'KHÔNG CẮN')
        ca, _, _ = sinh(V); ca2 = ca[:len(ca) // 2]; p, _ = kiem_phu(ca2, V)
        r = p < 1; ok &= r; print(f'răng phủ (bỏ nửa ma trận, phủ còn {p:.1%}):', 'CẮN' if r else 'KHÔNG CẮN')
        ca3 = copy.deepcopy(ca); ca3[0]['loai_van_ban'] = 'Công điện'; ca3[0]['do_khan'] = 'không khẩn'
        _, trai = kiem_phu(ca3, V); r = bool(trai); ok &= r; print('răng ca trái luật lọt vào ma trận:', 'CẮN' if r else 'KHÔNG CẮN')
        sys.exit(0 if ok else 2)
    ca, tong, sot = sinh(V)
    p, trai = kiem_phu(ca, V)
    tich = 1
    for c in DUNG: tich *= len(V[c])
    with open(os.path.join(GOC, 'ma_tran', TEN_RA), 'w', encoding='utf-8') as f:
        for i, c in enumerate(ca, 1):
            h = hashlib.sha256(json.dumps(c, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:10]
            f.write(json.dumps({'ca': f'{"T" if MIEN == "thue" else "C"}{i:04d}-{h}', **c}, ensure_ascii=False) + '\n')
    tk = {'so_chieu': len(DUNG), 'to_hop_day_du': tich, 'cap_hop_le': tong, 'so_ca': len(ca), 'phu_cap': round(p, 4),
          'cap_khong_dung_duoc': len(sot), 'ca_trai_luat': len(trai)}
    json.dump(tk, open(os.path.join(GOC, 'ma_tran', TEN_TK), 'w'), indent=1)
    print(tk)
    if p < 1 or trai: sys.exit(2)

if __name__ == '__main__':
    main()
