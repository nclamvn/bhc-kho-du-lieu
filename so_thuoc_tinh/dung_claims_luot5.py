"""J1 lượt 5 (18/12/2026, theo lịch): nhóm (i) miền thue — Luật Quản lý thuế 108/2025/QH15: đối tượng, trách nhiệm khai,
thủ tục, thời hạn khai nộp, tình huống (gia hạn, chậm nộp), phương thức nộp, mốc hiệu lực và chuyển tiếp.
Nối vào claims.jsonl, không sửa dòng cũ. Nguồn duy nhất: bản quét Luật 108/2025/QH15 (datafiles.chinhphu.vn, docid 216541),
OCR toàn bộ 65 trang (pdftoppm -r 200 + tesseract vie). Đoạn dẫn chứng chép nguyên văn bản OCR, kể cả lỗi OCR và rác số trang.
Luật giao Chính phủ, Bộ trưởng Bộ Tài chính quy định số ngày của thời hạn nộp hồ sơ khai thuế theo kỳ: chiều đó chỉ ghi
"giao Chính phủ quy định", không tự điền số ngày (honest-null cho tới khi chụp nghị định hướng dẫn).
Chạy từ thư mục so_thuoc_tinh/:  python3 dung_claims_luot5.py [--thu]   (--thu: chỉ kiểm đoạn dẫn chứng, không ghi)"""
import json, re, sys, unicodedata
def chuan(s): return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip()
C = [json.loads(l) for l in open('claims.jsonl', encoding='utf-8') if l.strip()]
L108 = 'luat_108_2025_qh15.ocr.txt'
VB = chuan(open('snapshots/' + L108, encoding='utf-8').read())
moi, hong = [], []
def add(chieu, gia_tri, span, ghi_chu, ex='normalized'):
    chieu = 'thue.' + chieu
    if chuan(span) not in VB: hong.append((chieu, gia_tri))
    n = len([c for c in C + moi if c['chieu'] == chieu]) + 1
    moi.append(dict(id=f'{chieu}:{n:02d}', mien='thue', chieu=chieu, gia_tri=gia_tri, evidence_span=span, snapshot=L108,
                    extraction=ex, tier='A', ghi_chu='Luật 108/2025/QH15 ' + ghi_chu))

# 1. Đối tượng: người nộp thuế (Điều 2 khoản 1)
D = 'doi_tuong_nop_thue'
add(D, 'tổ chức, hộ gia đình, hộ kinh doanh, cá nhân, cá nhân kinh doanh là người nộp thuế theo pháp luật về thuế',
    'a) Tổ chức, hộ gia đình, hộ kinh doanh, cá nhân, cá nhân kinh doanh là người nộp thuế theo quy định của pháp luật về thuế;', 'Điều 2 khoản 1 điểm a')
add(D, 'tổ chức, cá nhân nước ngoài kinh doanh hoặc có thu nhập phát sinh tại Việt Nam',
    'b) Tổ chức nước ngoài, cá nhân nước ngoài có hoạt động kinh doanh tại Việt Nam hoặc có thu nhập phát sinh tại Việt Nam là người nộp thuế', 'Điều 2 khoản 1 điểm b')
add(D, 'tổ chức, cá nhân nước ngoài kinh doanh trên nền tảng thương mại điện tử, nền tảng số khác',
    'c) Tổ chức nước ngoài, cá nhân nước ngoài có hoạt động kinh doanh trên nền tảng thương mại điện tử, nền tảng số khác là người nộp thuế', 'Điều 2 khoản 1 điểm c')
add(D, 'tổ chức, hộ gia đình, hộ kinh doanh, cá nhân nộp khoản thu khác thuộc ngân sách nhà nước',
    'Tổ chức, hộ gia đình, hộ kinh doanh, cá nhân, cá nhân kinh doanh nộp các khoản thu khác thuộc ngân sách nhà nước theo quy định của pháp luật;', 'Điều 2 khoản 1 điểm d (OCR in "đ)")')
add(D, 'tổ chức, cá nhân khấu trừ, nộp thay số thuế đã khấu trừ',
    'đ) Tổ chức, cá nhân thực hiện khấu trừ, nộp thay số thuế đã khấu trừ theo quy định của pháp luật về thuế', 'Điều 2 khoản 1 điểm đ')

# 2. Trách nhiệm khai, tính thuế (Điều 12, 13)
T = 'trach_nhiem_khai'
add(T, 'người nộp thuế tự khai và tự tính số thuế phải nộp',
    'Người nộp thuế phải khai chính xác, trung thực, đầy đủ các nội dung trong hồ sơ khai thuế, khoản thu khác đối với từng loại thuế, khoản thu khác và tự tính số tiền thuế, khoản thu khác phải nộp,', 'Điều 12 khoản 1')
add(T, 'cơ quan quản lý thuế tính thuế, thông báo thuế (trường hợp Chính phủ quy định)',
    'trừ trường hợp việc tính: thuế, khoản thu khác, thông báo thuế, khoản thu khác do cơ quan quán lý thuế thực hiện theo quy định của Chính phủ.', 'Điều 12 khoản 1; OCR "tính:", "quán"')
add(T, 'tổ chức, cá nhân nước ngoài trên nền tảng số: trực tiếp hoặc ủy quyền khai, nộp tại Việt Nam',
    'nền tảng thương mại điện tử, nên tảng số khác và các dịch vụ khác thì trực tiếp hoặc ủy quyền thực hiện việc khai, nộp thuế, khoản thu khác tại Việt Nam', 'Điều 12 khoản 2; OCR "nên tảng"')
add(T, 'tổ chức, cá nhân khấu trừ: khấu trừ thuế và khai, nộp số thuế đã khấu trừ',
    'phải thực hiện khấu trừ thuế của Tigườ nộp thuế và khai, nộp số thuế đã khấu trừ;', 'Điều 12 khoản 3 điểm a; OCR "Tigườ"')
add(T, 'tổ chức, cá nhân khai thay, nộp thay cho người nộp thuế',
    'phải thực hiện khai thay, nộp thay thuế, khoản thu khác cho người nộp thuế', 'Điều 12 khoản 3 điểm b')
add(T, 'hộ, cá nhân kinh doanh có doanh thu thuộc diện không chịu, không phải nộp thuế GTGT, TNCN: thông báo doanh thu thực tế',
    'thông báo đoanh thu thực tế phát sinh trong năm với cơ quan thuế;', 'Điều 13 khoản 1 điểm a; OCR "đoanh"')
add(T, 'hộ, cá nhân kinh doanh có doanh thu chịu thuế: tự xác định số thuế GTGT, TNCN phải nộp',
    'kinh doanh, cá nhân kinh doanh tự xác định số thuế giá trị gia tăng, thuế thu nhập cá nhân phải nộp', 'Điều 13 khoản 1 điểm b')
add(T, 'hộ, cá nhân kinh doanh dùng hóa đơn điện tử: Hệ thống thông tin quản lý thuế tự tạo lập tờ khai để hỗ trợ',
    'thống thông tin quản lý thuế tự động tạo lập tờ khai thuế để hỗ trợ hộ kinh doanh, cá nhân kinh doanh trong việc khai thuế và tính thuế', 'Điều 13 khoản 1 điểm b đoạn 2')
add(T, 'hộ, cá nhân kinh doanh trên nền tảng có chức năng đặt hàng và thanh toán: chủ quản nền tảng khấu trừ, khai thay, nộp thay',
    'nền tảng số khác có chức năng đặt hàng trực tuyến và chức năng thanh toán, chủ : quản nền tảng thương mại điện tử, nền tảng số khác (trong nước hoặc nước ngoài) ¡ 13,..« có trách nhiệm khấu trừ, khai thay và nộp thay',
    'Điều 13 khoản 4 điểm a; đoạn có rác số trang OCR "¡ 13,..«"')
add(T, 'hộ, cá nhân kinh doanh trên nền tảng không có chức năng đặt hàng và thanh toán: trực tiếp khai, tính, nộp thuế',
    'nền tảng số khác không có chức năng đặt hàng trực tuyến và chức năng thanh toán, hộ kinh doanh, cá nhân kinh doanh trực tiếp khai thuế, tính thuế và nộp thuế', 'Điều 13 khoản 4 điểm b')

# 3. Thủ tục (nội dung quản lý thuế, Điều 5, 10, 12, 14-21)
P = 'thu_tuc'
DS5 = 'a) Đăng ký thuế; khai thuế, tính thuế, khấu trừ thuế; nộp thuế, tiền chậm nộp, tiền phạt; ấn định thuế; hoàn thuế;'
add(P, 'đăng ký thuế (lần đầu, thay đổi thông tin, tạm ngừng, chấm dứt hiệu lực, khôi phục mã số thuế)',
    '1. Phạm vi đăng ký thuế bao gồm đăng ký thuế lần đầu; thông báo thay đổ thông tin đăng ký thuế; thông báo khi tạm ngừng hoạt động, kinh đoanh; chấm dứt hiệu lực mã số thuế; khôi phục mã số thuế.', 'Điều 10 khoản 1; OCR "thay đổ", "kinh đoanh"')
add(P, 'khai thuế, tính thuế, khấu trừ thuế', DS5, 'Điều 5 khoản 2 điểm a')
add(P, 'nộp thuế, tiền chậm nộp, tiền phạt', DS5, 'Điều 5 khoản 2 điểm a')
add(P, 'ấn định thuế', DS5, 'Điều 5 khoản 2 điểm a; chi tiết Điều 24, 25')
add(P, 'khai bổ sung hồ sơ khai thuế có sai, sót',
    'Người nộp thuế phát hiện hỗ sơ khai thuế, khoản thu khác đã nộp cho c quan thuế có sai, sót thì được khai bổ sung hồ sơ khai thuế', 'Điều 12 khoản 5; OCR "hỗ sơ", "c quan"')
add(P, 'gia hạn nộp hồ sơ khai thuế (bất khả kháng)',
    'Người nộp thuế không có khả năng nộp hồ sơ khai thuế, khoản thu khác đúng thời hạn trong trường hợp bất khả kháng', 'Điều 12 khoản 4')
add(P, 'gia hạn nộp thuế, tiền chậm nộp, tiền phạt',
    '7. Người nộp thuế được gia hạn nộp thuế, khoản thu khác, tiền chậm nộp, tiền phạt trong các trường hợp sau:', 'Điều 14 khoản 7')
add(P, 'xử lý tiền thuế, tiền chậm nộp, tiền phạt nộp thừa',
    '1. Số tiền thuế, khoản thu khác, tiền chậm nộp, tiền phạt nộp thừa là số tiên thuế, khoản thu khác, tiền chậm nộp, tiền phạt đã nộp lớn hơn số tiền thuế, khoản thu khác, tiền chậm nộp, tiền phạt phải nộp.', 'Điều 15 khoản 1; OCR "tiên"')
add(P, 'hoàn thuế: người nộp thuế lập, gửi hồ sơ hoàn thuế cho cơ quan quản lý thuế có thẩm quyền',
    'lập và gửi hồ sơ hoàn thuế cho cơ quan quản lý thuế có thâm quyên.', 'Điều 18 khoản 2; OCR "thâm quyên"')
add(P, 'hoàn thuế: thủ trưởng cơ quan quản lý thuế quyết định, cơ quan thuế quyết định khi hoàn thuế tự động',
    'b) Cơ quan thuế quyết định việc hoàn thuế đối với trường hợp hoàn thuế tự động quy định tại khoản 4 Điều nảy;', 'Điều 18 khoản 5 điểm a, b; OCR "nảy"')
add(P, 'miễn thuế, giảm thuế, không thu thuế, không chịu thuế: người nộp thuế lập, gửi hồ sơ',
    'thuế, khoản thu khác theo quy định tại khoản l Điều này (sau đây gọi là miễn thuế, giảm thuế), không thu thuế, không chịu thuế lập và gửi hề sơ cho cơ quan quản lý thuế có thâm quyền.', 'Điều 19 khoản 2; OCR "khoản l", "hề sơ"')
add(P, 'khoanh tiền thuế nợ', '1. Các trường hợp được khoanh tiền thuế nợ:', 'Điều 20 khoản 1')
add(P, 'xóa tiền thuế nợ', '1. Các trường hợp được xóa tiền thuế nợ:', 'Điều 21 khoản 1')

# 4. Thời hạn khai, nộp (Điều 10, 12, 14, 16)
H = 'thoi_han'
add(H, 'thời hạn nộp hồ sơ khai thuế và kỳ tính thuế: Luật giao Chính phủ quy định (Luật không nêu số ngày)',
    'các trường hợp không phải nộp hồ sơ khai thuế, khoản thu khác; kỳ tính thuế; thời hạn nộp hồ sơ khai thuế, khoản thu khác, trừ trường hợp quy định tại khoản 9 Điều này;',
    'Điều 12 khoản 8. Số ngày cụ thể (theo tháng, quý, năm, lần phát sinh) nằm ở nghị định hướng dẫn, chưa chụp: honest-null', ex='inferred')
add(H, 'thời hạn khai thuế sử dụng đất nông nghiệp, phi nông nghiệp và khoản thu khác: Bộ trưởng Bộ Tài chính quy định',
    'các nội dung sau: thời hạn nộp hồ sơ khai đối với thuế sử dụng đất nông nghiệp, thuế sử dụng đất phi nông nghiệp và khoản thu khác;', 'Điều 12 khoản 9')
add(H, 'thời hạn đăng ký thuế: theo quy định của Chính phủ',
    '4. Thời hạn đăng ký thuế; trách nhiệm của người nộp thuế, cơ quan quản lý thuế, cơ quan nhà nước, tổ chức, cá nhân có liên quan đến đăng ký thuế thực hiệu theo quy định của Chính phủ.', 'Điều 10 khoản 4; OCR "thực hiệu"')
add(H, 'nộp thuế khi tự tính: chậm nhất ngày cuối cùng của thời hạn nộp hồ sơ khai thuế',
    'a) Trường hợp người nộp thuế tự tính thuế, khoản thu khác thì thời hạn nộp thuế, khoản thu khác chậm nhất là ngày cuối cùng của thời hạn nộp hồ sơ khai thuế, khoản thu khác.', 'Điều 14 khoản 1 điểm a')
add(H, 'nộp thuế khi khai bổ sung: thời hạn nộp hồ sơ khai của kỳ tính thuế có sai, sót',
    'Đối với trường hợp khai bổ sung hỗ sơ khai thuế, khoản thu khác, thời hạn nộp thuế, khoản thu khác là thời hạn nộp hồ sơ khai thuế, khoản thu khác của kỳ tính thuế có sai, sót.', 'Điều 14 khoản 1 điểm a; OCR "hỗ sơ"')
add(H, 'tạm nộp theo quý: thời hạn nộp theo quy định của Chính phủ',
    'Đối với trường hợp tạm nộp theo quý, thời hạn nộp thuế thực hiện theo quy định của Chính phủ;', 'Điều 14 khoản 1 điểm a')
add(H, 'cơ quan quản lý thuế tính thuế, thông báo, quyết định: thời hạn ghi trên thông báo, quyết định',
    'thời hạn nộp thuế, khoản thu khác, tiền chậm nộp, tiền phạt là thời hạn ghi trên thông 14 | báo, quyết định của cơ quan quản lý thuế', 'Điều 14 khoản 1 điểm b; đoạn có rác số trang OCR "14 |"')
add(H, 'hàng hóa xuất khẩu, nhập khẩu: thời hạn nộp theo Luật Thuế xuất khẩu, thuế nhập khẩu',
    'thời hạn nộp thuế thực hiện theo quy định của Luật Thuế xuất khâu, thuế nhập khâu;', 'Điều 14 khoản 1 điểm c; OCR "khâu"')
add(H, 'gia hạn nộp hồ sơ khai theo tháng, quý, năm, từng lần phát sinh: không quá 30 ngày kể từ ngày hết thời hạn',
    'a) Đối với trường hợp khai thuế, khoản thu khác theo tháng, quý, năm, từng lần phát sinh nghĩa vụ thuế, khoản thu khác, thời gian gia hạn không quá 30 ngày kế từ ngày hết thời hạn nộp hồ sơ khai thuế, khoản thu khác.', 'Điều 12 khoản 4 điểm a; OCR "kế từ"')
add(H, 'gia hạn nộp hồ sơ khai quyết toán: không quá 60 ngày kể từ ngày hết thời hạn',
    'không quá 60 ngày kể từ ngày hết thời hạn nộp hồ sơ khai quyết toán thuế, khoản thu khác;', 'Điều 12 khoản 4 điểm a đoạn 2')
add(H, 'khai bổ sung hồ sơ có sai, sót: trong 05 năm kể từ ngày hết thời hạn nộp hồ sơ khai của kỳ có sai, sót',
    'thời hạn 05 năm kế từ ngày hết thời hạn nộp hỗ sơ khai thuế, khoản thu khác của kỳ tính thuế có sai, sót', 'Điều 12 khoản 5')
add(H, 'cơ quan quản lý thuế tự xác định, thông báo tiền chậm nộp sau 30 ngày kể từ ngày nộp tiền thuế nếu người nộp thuế chưa xác định',
    'Sau 30 ngày kế từ ngày người nộp thuế nộp tiền thuế, khoản thu khác, tiền phạt nhưng người nộp thuế chưa xác định số tiền chậm nộp thì cơ quan quản lý thuế xác định số tiền chậm nộp và thông báo cho người nộp thuế.', 'Điều 16 khoản 3')
add(H, 'cơ quan quản lý thuế thông báo tiền thuế nợ sau 30 ngày kể từ ngày hết thời hạn nộp mà chưa nộp',
    'sau 30 ngày kế từ ngày hết thời hạn nộp thuế, khoản thụ khác, người nộp thuế chưa nộp tiền thuế nợ thì cơ quan quản lý thuế thông báo cho người nộp thuế biết số tiền thuế nợ', 'Điều 16 khoản 4; OCR "thụ"')

# 5. Tình huống: chậm nộp, gia hạn, miễn tiền chậm nộp (Điều 4, 14, 16)
S = 'tinh_huong'
add(S, 'chậm nộp so với thời hạn nộp, thời hạn gia hạn: phải nộp tiền chậm nộp',
    'a) Người nộp thuế chậm nộp tiền thuế, khoản thu khác so với thời hạn nộp, thời hạn gia hạn nộp quy định tại Điều 14 của Luật này;', 'Điều 16 khoản 1 điểm a')
add(S, 'khai bổ sung làm tăng số thuế phải nộp hoặc giảm số đã miễn, giảm, hoàn: phải nộp tiền chậm nộp',
    'b) Người nộp thuế khai bổ sung hồ sơ khai thuế, khoản thu khác làm tăng số tiền thuế, khoản thu khác phải nộp', 'Điều 16 khoản 1 điểm b')
add(S, 'tổ chức khấu trừ, nộp thay nộp thiếu hoặc trễ hạn: nộp tiền chậm nộp thay người nộp thuế',
    'nộp tiền không đầy đủ, không đúng thời hạn theo quy định của pháp luật thì có trách nhiệm nộp tiền chậm nộp theo duy định thay cho người nộp thuế;', 'Điều 16 khoản 1 điểm h; OCR "duy định"')
add(S, 'mức tiền chậm nộp: 0,03%/ngày trên số tiền chậm nộp (cơ quan thuế và cơ quan hải quan)',
    'a) Mức tính tiền chậm nộp bằng 0,03%⁄/ngày tính trên số tiền thuế, khoản thu khác chậm nộp do cơ quan thuế quản lý thu và 0,03%/ngày',
    'Điều 16 khoản 2 điểm a; OCR "0,03%⁄/ngày" (dấu gạch phân số U+2044). Chính phủ được điều chỉnh mức này (khoản 6)')
add(S, 'bất khả kháng: thiệt hại vật chất do thiên tai, thảm họa, dịch bệnh, hỏa hoạn, tai nạn bất ngờ',
    '21. Trường hợp bất khả kháng là trường hợp người nộp thuế bị thiệt hại vật chất do gặp thiên tai, thảm họa, dịch bệnh, hỏa hoạn, tai nạn bất ngờ', 'Điều 4 khoản 21')
add(S, 'gia hạn nộp thuế: thiệt hại vật chất do bất khả kháng ảnh hưởng trực tiếp sản xuất, kinh doanh',
    'a) Bị thiệt hại vật chất, gây ảnh hưởng trực tiếp đến sản xuất, kinh doanh do gặp trường hợp bất khả kháng theo quy định của Luật này;', 'Điều 14 khoản 7 điểm a')
add(S, 'gia hạn nộp thuế: ngừng hoạt động do di dời cơ sở theo yêu cầu của cơ quan nhà nước',
    'b) Phải ngừng hoạt động do di đời cơ sở sản xuất, kinh doanh theo yêu câu của cơ quan nhà nước có thâm quyền', 'Điều 14 khoản 7 điểm b; OCR "di đời", "yêu câu", "thâm"')
add(S, 'gia hạn nộp thuế: trường hợp đặc biệt do Chính phủ quy định',
    'c) Gia hạn nộp thuế, khoản thu khác, tiền chậm nộp, tiền phạt trong trường hợp đặc biệt do Chính phủ quy định.', 'Điều 14 khoản 7 điểm c')
add(S, 'được gia hạn nộp thuế: không tính tiền chậm nộp trên số thuế nợ được gia hạn trong thời gian gia hạn',
    'Người nộp thuế được gia hạn theo quy định tại khoản này không phải nộp tiền chậm nộp tính trên số tiền thuế nợ được gia hạn trong thời gian gia hạn.', 'Điều 14 khoản 7 đoạn cuối')
add(S, 'bất khả kháng: được miễn tiền chậm nộp',
    'được miễn tiền chậm nộp nếu thuộc trường hợp bất khả kháng quy định tại khoản 21 Điều 4 của Luật này.', 'Điều 16 khoản 5 (OCR in "3.")')
add(S, 'đang khiếu nại, khởi kiện: vẫn phải nộp đủ tiền thuế, trừ khi có quyết định tạm đình chỉ',
    'vẫn phải nộp đủ số tiền thuế, khoản thu khác, tiền chậm nộp, tiền phạt phải nộp', 'Điều 14 khoản 1 điểm b đoạn 2')

# 6. Phương thức nộp, đồng tiền, ngày nộp (Điều 12 khoản 7, Điều 14 khoản 2-5)
M = 'phuong_thuc_nop'
add(M, 'nộp điện tử (Hệ thống thông tin quản lý thuế, dịch vụ công Kho bạc, dịch vụ thanh toán điện tử có kết nối)',
    'a) Nộp theo phương thức điện tử qua Hệ thống thông tin quản lý thuế; Hệ thống dịch vụ công trực tuyến của Kho bạc Nhà nước;', 'Điều 14 khoản 2 điểm a')
add(M, 'nộp trực tiếp (tổ chức thanh toán có kết nối, cơ quan quản lý thuế, tổ chức được ủy nhiệm thu)',
    'b) Nộp trực tiếp tại tổ chức cung ứng dịch vụ thanh toán,', 'Điều 14 khoản 2 điểm b')
add(M, 'ngày nộp (điện tử): ngày trích tiền từ tài khoản, ghi trên chứng từ nộp tiền',
    'a) Trường hợp nộp theo phương thức điện tử thì ngày nộp thuế, khoản thu khác, tiền chậm nộp, tiền phạt là ngày cơ quan, tô chức quy định tại điểm a khoản 2 Điều này trích tiền từ tài khoản', 'Điều 14 khoản 5 điểm a; OCR "tô chức"')
add(M, 'ngày nộp (trực tiếp): ngày thu tiền, ghi nhận trên chứng từ thu tiền',
    'b) Trường hợp nộp trực tiếp thì ngày nộp thuế, khoản thu khác, tiền chậm nộp, tiền phạt là ngày cơ quan, tổ chức quy định tại điểm b khoản 2 Điều này thu tiền của người nộp thuế', 'Điều 14 khoản 5 điểm b')
add(M, 'đồng tiền khai, tính, nộp: Đồng Việt Nam (ngoại tệ theo trường hợp Chính phủ quy định)',
    '7. Đồng tiền khai thuế, khoản thu khác là Đồng Việt Nam; đồng tiền tính thuế, khoản thu khác là Đồng Việt Nam.', 'Điều 12 khoản 7; Điều 14 khoản 3: khai bằng đồng tiền nào thì nộp bằng đồng tiền đó')
add(M, 'nộp theo mã định danh khoản phải nộp khi cơ quan quản lý thuế đã cung cấp',
    'danh khoản phải nộp thì người nộp thuế nộp theo mã định đanh khoản phải nộp.', 'Điều 14 khoản 4; OCR "đanh"')

# 7. Mốc hiệu lực, chuyển tiếp (Điều 52, 53)
E = 'moc_hieu_luc'
add(E, 'Luật 108/2025/QH15 có hiệu lực từ 01/7/2026 (trừ khoản 2 Điều 52)',
    '1. Luật này có hiệu lực th hành từ ngày 01 tháng 7 năm 2026, trừ quy định tại khoản 2 Điều này.', 'Điều 52 khoản 1; OCR "th hành"')
add(E, 'Điều 13 (hộ, cá nhân kinh doanh) và hóa đơn điện tử của hộ, cá nhân kinh doanh: hiệu lực từ 01/01/2026',
    '2. Quy định tại Điều 13 và việc sử dụng hóa đơn điện tử của hộ kinh doanh, cá nhân kinh doanh quy định tại Điều 26 của Luật này có hiệu lực thi hành từ ngày 01 tháng 01 năm 2026.', 'Điều 52 khoản 2')
add(E, 'Luật Quản lý thuế 38/2019/QH14 (sửa bởi Luật 56/2024/QH15) hết hiệu lực từ 01/7/2026, trừ chuyển tiếp',
    'hết hiệu lực thi hành kề từ ngày Luật này có hiệu lực thi hành, trừ guy định tại khoản l1 và khoản 3 Điều 53 của Luật này', 'Điều 52 khoản 3; OCR "kề", "guy", "l1"')
add(E, 'Điều 51 Luật 38/2019/QH14 hết hiệu lực từ 01/01/2026',
    'riêng quy định tại Điều 51 của Luật Quản lý thuế số 38/2019/QH14 hết hiệu lực thi hành kế từ ngày 01 tháng, 01 năm 2026.', 'Điều 52 khoản 3')
add(E, 'miễn, giảm, không thu phát sinh trước 01/7/2026: tiếp tục xử lý theo Luật 38/2019/QH14',
    'phát sinh trước ngày 01 tháng 7 năm 2026 thì tiếp tục xử lý theo quy định của Luật Quản lý thuế số 38/2019/QH14.', 'Điều 53 khoản 1')
add(E, 'tiền thuế nợ đến hết 30/6/2026: xử lý theo Luật 108/2025/QH15',
    '2. Các khoản tiền thuế nợ đến hết ngày 30 tháng 6 năm 2026 thì được xử lý theo quy định của Luật này.', 'Điều 53 khoản 2')
add(E, 'cuộc kiểm tra có quyết định trước 01/7/2026, chưa kết luận: tiếp tục theo Luật 38/2019/QH14',
    '3. Các cuộc kiểm tra có quyết định kiểm tra được ban hành trước ngày Luật này có hiệu lực thì hành nhưng chưa ban hành kết luận hoặc quyết định xử lý thì tiếp tục thực hiện theo quy định của Luật Quản lý thuế số 38/2019/QH14.', 'Điều 53 khoản 3; OCR "thì hành"')
add(E, 'giao dịch điện tử toàn bộ trong quản lý thuế: hoàn thành trước 01/01/2027 theo lộ trình Bộ trưởng Bộ Tài chính',
    'được thực hiện theo lộ trình đo Bộ trưởng Bộ Tài chính quy định, bảo đảm hoàn thành trước ngày 01 tháng 01 năm 2027.', 'Điều 52 khoản 4; OCR "đo"')

if hong:
    for x in hong: print('ĐOẠN KHÔNG CÓ TRONG NGUỒN:', *x)
    sys.exit(2)
print(len(moi), 'claim mới:', dict(__import__('collections').Counter(c['chieu'] for c in moi)))
if '--thu' not in sys.argv:
    with open('claims.jsonl', 'a', encoding='utf-8') as f:
        for c in moi: f.write(json.dumps(c, ensure_ascii=False) + '\n')
    print('đã nối vào claims.jsonl')
