"""Miền thue · bộ sinh hỏi đáp và công văn thuế TẤT ĐỊNH, không dùng mô hình ngôn ngữ.

  python3 cong_viec/sinh_thue_tat_dinh.py --lo 2026-12-18t   → tong_hop/thue/nhap/<lo>.jsonl (mỗi ca của ma_tran/thue.jsonl đúng một bản)

Nguyên tắc:
  - Câu trả lời ghép từ gia_tri của claim thuế (so_thuoc_tinh/claims.jsonl, mien == "thue"), CHÉP NGUYÊN VĂN trong ngoặc kép.
    Câu nối, câu mở, câu kết chỉ dẫn dắt, hỏi lại hoặc nêu giới hạn của sổ; không mang khẳng định pháp lý nào ngoài claim.
  - Chọn claim theo bảng ánh xạ tường minh THU_TUC (nhãn INT, phân loại nội bộ): thủ tục → các claim liên quan; đối tượng → claim
    thue.doi_tuong_nop_thue tương ứng. Thủ tục không có claim nội dung nào trong sổ (và không có claim chuyển tiếp đủ trả lời)
    thì ghi khong_thuc_te, không viết.
  - Thời điểm: "phát sinh từ 01/7/2026" dẫn thue.moc_hieu_luc:01; "phát sinh trước 01/7/2026" dẫn claim chuyển tiếp
    (moc_hieu_luc:03/05/06/07) theo bảng, nói luật áp dụng đúng như gia_tri của claim; không có claim chuyển tiếp riêng thì nói rõ
    sổ chưa đủ căn cứ, không tự kết luận.
  - Luật 13: mọi tên, số, ngày không có trong claim để "…" hoặc [..].
  - Biến thể câu chọn theo hạt giống (20261218) và theo thủ tục. Bộ sinh tự giữ một ràng buộc chống chép khuôn chặt hơn cổng T8
    (chuỗi 10 chữ ngoài nguyên văn claim không được có mặt ở 3 bản trở lên); bản vi phạm được sinh lại với hạt giống con kế tiếp.
"""
import json, os, re, sys, random, unicodedata, collections
GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(GOC, *a)
HAT = 20261218
NGAY_SINH = '2026-12-18'
SINH_BOI = 'sinh_thue_tat_dinh.py (không mô hình)'
nfc = lambda s: unicodedata.normalize('NFC', s or '')
CL = {}
for _l in open(P('so_thuoc_tinh', 'claims.jsonl'), encoding='utf-8'):
    _c = json.loads(_l)
    if _c.get('mien') == 'thue': CL[_c['id']] = _c
G = lambda i: nfc(CL[i]['gia_tri'])
MA_THEO_GT = {(c['chieu'], nfc(c['gia_tri'])): i for i, c in CL.items()}

# ───────────────────────── Bảng ánh xạ (INT: phân loại nội bộ, không phải sự thật pháp lý) ─────────────────────────
# chinh: claim nội dung luôn dẫn; them: claim nội dung dẫn tùy biến thể; theo_dt: claim thêm theo đối tượng (mã đuôi doi_tuong);
# ct: claim chuyển tiếp khi việc phát sinh trước 01/7/2026, 'du' = claim đó tự nói luật áp dụng cho thủ tục,
#     'neu' = chỉ áp dụng khi có điều kiện (câu điều kiện lấy chữ của chính claim); thiếu cả hai thì chỉ có moc_hieu_luc:03.
# canh: tình huống đủ thông tin; thieu: tình huống bỏ dữ kiện then chốt, bo_sung = dữ kiện phải hỏi lại, can = claim nhánh.
THU_TUC = {
    'thue.thu_tuc:01': dict(
        ten=['đăng ký thuế', 'thủ tục đăng ký thuế', 'việc đăng ký thuế'],
        chinh=['thue.thoi_han:03'], them=[], theo_dt={}, ct={},
        canh=[dict(canh='cần đăng ký thay đổi thông tin đã đăng ký thuế', hoi='việc thay đổi này có thuộc thủ tục đăng ký thuế không và thời hạn thực hiện xác định theo đâu'),
              dict(canh='chuẩn bị tạm ngừng hoạt động', hoi='tạm ngừng có phải làm thủ tục đăng ký thuế không, thời hạn ra sao'),
              dict(canh='mới phát sinh nghĩa vụ nộp thuế và chưa có mã số thuế', hoi='thời hạn đăng ký thuế lần đầu được quy định thế nào'),
              dict(canh='đã bị chấm dứt hiệu lực mã số thuế và muốn hoạt động trở lại', hoi='có thủ tục khôi phục mã số thuế không và thời hạn là bao lâu')],
        thieu=[dict(canh='cần làm thủ tục với cơ quan thuế liên quan đến mã số thuế', hoi='phải làm trong thời hạn nào', thieu='cụ thể là loại đăng ký thuế nào',
                    bo_sung=['việc cần làm là đăng ký lần đầu, thay đổi thông tin, tạm ngừng, chấm dứt hiệu lực hay khôi phục mã số thuế', 'ngày phát sinh việc cần đăng ký']),
               dict(canh='có thay đổi trong hoạt động kinh doanh', hoi='có phải đăng ký thuế lại không và hạn chót là khi nào', thieu='thay đổi cụ thể là gì',
                    bo_sung=['nội dung thay đổi (thông tin đăng ký, tạm ngừng hay chấm dứt hoạt động)', 'ngày có thay đổi'])]),
    'thue.thu_tuc:02': dict(
        ten=['khai thuế, tính thuế', 'việc khai thuế', 'thủ tục khai thuế, tính thuế, khấu trừ thuế'],
        chinh=['thue.thoi_han:01'], them=[],
        theo_dt={'01': ['thue.trach_nhiem_khai:01', 'thue.trach_nhiem_khai:02', 'thue.trach_nhiem_khai:07'],
                 '02': ['thue.trach_nhiem_khai:01', 'thue.trach_nhiem_khai:05'],
                 '03': ['thue.trach_nhiem_khai:03'],
                 '04': ['thue.thoi_han:02', 'thue.trach_nhiem_khai:02'],
                 '05': ['thue.trach_nhiem_khai:04', 'thue.trach_nhiem_khai:05']}, ct={},
        canh=[dict(canh='chưa rõ ai chịu trách nhiệm khai, tính số thuế phải nộp', hoi='trách nhiệm khai thuế thuộc về ai và thời hạn nộp hồ sơ khai thuế quy định ở đâu'),
              dict(canh='đang lập hồ sơ khai thuế cho kỳ đầu tiên', hoi='thời hạn nộp hồ sơ khai thuế và kỳ tính thuế được xác định thế nào'),
              dict(canh='muốn biết được tự tính thuế hay phải chờ cơ quan thuế thông báo', hoi='quy định về trách nhiệm khai và thời hạn khai là gì')],
        thieu=[dict(canh='cần khai thuế nhưng chưa xác định được kỳ khai', hoi='phải nộp hồ sơ khai khi nào', thieu='loại thuế và kỳ tính thuế',
                    bo_sung=['loại thuế hoặc khoản thu cần khai', 'kỳ tính thuế đang hỏi']),
               dict(canh='có khoản phải nộp ngân sách', hoi='đơn vị tự khai hay cơ quan thuế tính, hạn khai ra sao', thieu='khoản phải nộp là gì',
                    bo_sung=['tên khoản thuế hoặc khoản thu', 'kỳ phát sinh khoản phải nộp'])]),
    'thue.thu_tuc:03': dict(
        ten=['nộp thuế', 'việc nộp thuế, tiền chậm nộp', 'thủ tục nộp thuế, tiền chậm nộp, tiền phạt'],
        chinh=['thue.thoi_han:04'],
        them=['thue.phuong_thuc_nop:01', 'thue.phuong_thuc_nop:02', 'thue.phuong_thuc_nop:05', 'thue.phuong_thuc_nop:06', 'thue.tinh_huong:01', 'thue.tinh_huong:04'],
        theo_dt={'05': ['thue.tinh_huong:03']},
        ct={'neu': ('thue.moc_hieu_luc:06', ['khoản đang hỏi là tiền thuế nợ đến hết 30/6/2026', 'số phải nộp là nợ thuế tính đến hết 30/6/2026', 'đây là khoản nợ thuế tồn đến hết 30/6/2026'])},
        canh=[dict(canh='tự tính số thuế phải nộp', hoi='hạn nộp tiền thuế là khi nào và có thể nộp bằng cách nào', can=['thue.phuong_thuc_nop:01', 'thue.phuong_thuc_nop:02']),
              dict(canh='nộp tiền thuế qua dịch vụ thanh toán điện tử', hoi='ngày nào được tính là ngày đã nộp thuế', can=['thue.phuong_thuc_nop:01', 'thue.phuong_thuc_nop:03']),
              dict(canh='đang khiếu nại số thuế phải nộp', hoi='trong thời gian khiếu nại có phải nộp tiền thuế không', can=['thue.tinh_huong:11']),
              dict(canh='nộp tiền thuế chậm so với thời hạn', hoi='tiền chậm nộp được tính thế nào', can=['thue.tinh_huong:01', 'thue.tinh_huong:04'])],
        thieu=[dict(canh='đã nộp số thuế tự tính', hoi='ngày nộp thuế được ghi nhận theo ngày nào', thieu='hình thức nộp',
                    bo_sung=['nộp điện tử hay nộp trực tiếp', 'ngày ghi trên chứng từ'], can=['thue.phuong_thuc_nop:03', 'thue.phuong_thuc_nop:04']),
               dict(canh='nộp tiền thuế sau hạn', hoi='phải nộp thêm bao nhiêu tiền chậm nộp', thieu='số tiền nộp chậm và khoảng thời gian chậm',
                    bo_sung=['số tiền thuế nộp chậm', 'ngày hết thời hạn nộp', 'ngày đã nộp'], can=['thue.tinh_huong:01', 'thue.tinh_huong:04']),
               dict(canh='nhận thông báo còn nợ tiền chậm nộp', hoi='số tiền chậm nộp được xác định ra sao', thieu='khoản thuế nộp chậm và thời gian chậm',
                    bo_sung=['khoản thuế bị chậm', 'số ngày chậm nộp', 'số tiền thuế chậm nộp'], can=['thue.tinh_huong:01', 'thue.tinh_huong:04'])]),
    'thue.thu_tuc:04': dict(
        ten=['ấn định thuế', 'việc ấn định thuế', 'số thuế bị ấn định'],
        chinh=['thue.thoi_han:07'], them=['thue.tinh_huong:01', 'thue.phuong_thuc_nop:06', 'thue.trach_nhiem_khai:02'], theo_dt={},
        ct={'neu': ('thue.moc_hieu_luc:07', ['việc ấn định gắn với cuộc kiểm tra đã có quyết định trước 01/7/2026 và chưa kết luận', 'số thuế ấn định xuất phát từ cuộc kiểm tra quyết định trước 01/7/2026, chưa có kết luận', 'việc ấn định nằm trong cuộc kiểm tra chưa kết luận, có quyết định trước 01/7/2026'])},
        canh=[dict(canh='nhận được quyết định ấn định thuế của cơ quan quản lý thuế', hoi='số thuế ấn định phải nộp trong thời hạn nào'),
              dict(canh='không đồng ý với số thuế bị ấn định và đã gửi đơn khiếu nại', hoi='trong khi chờ giải quyết khiếu nại có phải nộp số thuế ấn định không', can=['thue.tinh_huong:11']),
              dict(canh='được cung cấp mã định danh khoản phải nộp cho số thuế ấn định', hoi='cách nộp và thời hạn nộp được xác định thế nào', can=['thue.phuong_thuc_nop:06'])],
        thieu=[dict(canh='bị cơ quan thuế ấn định thuế', hoi='phải nộp trước ngày nào', thieu='nội dung thông báo hoặc quyết định ấn định',
                    bo_sung=['số, ngày của thông báo hoặc quyết định ấn định', 'thời hạn nộp ghi trên văn bản đó']),
               dict(canh='nhận văn bản của cơ quan thuế về số thuế phải nộp thêm', hoi='nếu nộp muộn thì xử lý ra sao', thieu='văn bản đã nhận và thời hạn ghi trong đó',
                    bo_sung=['loại văn bản đã nhận (thông báo hay quyết định)', 'thời hạn nộp ghi trên văn bản'], can=['thue.tinh_huong:01']),
               dict(canh='được cơ quan thuế thông báo ấn định số thuế phải nộp', hoi='hạn nộp và hậu quả nếu chậm là gì', thieu='thời hạn ghi trên thông báo',
                    bo_sung=['ngày nhận thông báo', 'thời hạn ghi trên thông báo'], can=['thue.tinh_huong:01'])]),
    'thue.thu_tuc:05': dict(
        ten=['khai bổ sung hồ sơ khai thuế', 'việc khai bổ sung', 'khai bổ sung hồ sơ có sai, sót'],
        chinh=['thue.thoi_han:11'], them=['thue.thoi_han:05', 'thue.tinh_huong:02'], theo_dt={}, ct={},
        canh=[dict(canh='phát hiện hồ sơ khai thuế của một kỳ trước có sai, sót', hoi='được khai bổ sung trong thời hạn nào'),
              dict(canh='khai bổ sung làm tăng số thuế phải nộp', hoi='có phải nộp tiền chậm nộp không và hạn nộp số thuế tăng thêm là khi nào', can=['thue.tinh_huong:02', 'thue.thoi_han:05']),
              dict(canh='cần điều chỉnh hồ sơ khai đã nộp do kê khai sót', hoi='thời hạn khai bổ sung và thời hạn nộp số thuế khai bổ sung', can=['thue.thoi_han:05'])],
        thieu=[dict(canh='muốn sửa hồ sơ khai thuế đã nộp', hoi='còn được khai bổ sung không', thieu='kỳ tính thuế có sai, sót',
                    bo_sung=['kỳ tính thuế có sai, sót', 'ngày hết thời hạn nộp hồ sơ khai của kỳ đó']),
               dict(canh='cần khai bổ sung hồ sơ khai thuế', hoi='có bị tính tiền chậm nộp không', thieu='kết quả khai bổ sung làm tăng hay giảm số thuế',
                    bo_sung=['số thuế thay đổi tăng hay giảm sau khai bổ sung', 'số tiền chênh lệch'], can=['thue.tinh_huong:02']),
               dict(canh='phát hiện kê khai nhầm ở hồ sơ đã nộp', hoi='hạn chót để khai bổ sung là khi nào', thieu='kỳ khai có sai sót và hạn nộp hồ sơ của kỳ đó',
                    bo_sung=['hồ sơ khai của kỳ nào bị sai', 'hạn nộp hồ sơ khai của kỳ đó'])]),
    'thue.thu_tuc:06': dict(
        ten=['gia hạn nộp hồ sơ khai thuế', 'việc gia hạn nộp hồ sơ khai thuế', 'gia hạn hồ sơ khai thuế do bất khả kháng'],
        chinh=['thue.tinh_huong:05'], them=[], theo_dt={}, ct={},
        canh=[dict(canh='bị hỏa hoạn nên chưa nộp được hồ sơ khai thuế quý', hoi='được gia hạn nộp hồ sơ tối đa bao lâu', can=['thue.thoi_han:09']),
              dict(canh='bị thiên tai làm gián đoạn công việc, chưa kịp nộp hồ sơ khai quyết toán', hoi='thời gian gia hạn tối đa là bao nhiêu', can=['thue.thoi_han:10']),
              dict(canh='gặp tai nạn bất ngờ, chưa nộp được hồ sơ khai thuế tháng', hoi='thời hạn gia hạn được tính thế nào', can=['thue.thoi_han:09']),
              dict(canh='chịu ảnh hưởng của dịch bệnh, chậm lập hồ sơ khai quyết toán', hoi='có được gia hạn và gia hạn bao lâu', can=['thue.thoi_han:10'])],
        thieu=[dict(canh='gặp sự cố nên chưa nộp hồ sơ khai thuế đúng hạn', hoi='được gia hạn bao lâu', thieu='sự cố cụ thể và loại hồ sơ khai chưa nộp',
                    bo_sung=['sự việc đã xảy ra', 'loại hồ sơ khai chưa nộp (theo tháng, quý, năm, từng lần phát sinh hay quyết toán)'], can=['thue.thoi_han:09', 'thue.thoi_han:10']),
               dict(canh='có lý do khách quan khiến chưa nộp kịp hồ sơ khai', hoi='có xin gia hạn được không', thieu='lý do khách quan là gì',
                    bo_sung=['lý do chưa nộp kịp hồ sơ', 'thiệt hại vật chất (nếu có)', 'loại hồ sơ khai'], can=['thue.thoi_han:09', 'thue.thoi_han:10']),
               dict(canh='chưa kịp nộp hồ sơ khai do sự kiện ngoài ý muốn', hoi='thời gian gia hạn tối đa ra sao', thieu='sự kiện cụ thể và loại hồ sơ',
                    bo_sung=['sự kiện đã xảy ra và thiệt hại', 'hồ sơ khai theo kỳ hay hồ sơ quyết toán'], can=['thue.thoi_han:09', 'thue.thoi_han:10'])]),
    'thue.thu_tuc:07': dict(
        ten=['gia hạn nộp thuế', 'việc gia hạn nộp thuế, tiền chậm nộp', 'gia hạn nộp thuế, tiền chậm nộp, tiền phạt'],
        chinh=['thue.tinh_huong:09'], them=['thue.tinh_huong:10', 'thue.tinh_huong:01'], theo_dt={'05': ['thue.tinh_huong:03']},
        ct={'neu': ('thue.moc_hieu_luc:06', ['số thuế đề nghị gia hạn là tiền thuế nợ đến hết 30/6/2026', 'khoản xin gia hạn đã thành nợ thuế đến hết 30/6/2026', 'số thuế này là nợ tồn tính đến hết 30/6/2026'])},
        canh=[dict(canh='bị thiên tai gây thiệt hại vật chất, ảnh hưởng trực tiếp đến sản xuất', hoi='có được gia hạn nộp thuế không, trong thời gian gia hạn có tính tiền chậm nộp không', can=['thue.tinh_huong:06']),
              dict(canh='phải ngừng hoạt động để di dời cơ sở theo yêu cầu của cơ quan nhà nước', hoi='có thuộc trường hợp gia hạn nộp thuế không', can=['thue.tinh_huong:07']),
              dict(canh='đã được gia hạn nộp thuế', hoi='số thuế được gia hạn có bị tính tiền chậm nộp trong thời gian gia hạn không')],
        thieu=[dict(canh='gặp khó khăn nên muốn đề nghị gia hạn nộp thuế', hoi='có được gia hạn không', thieu='nguyên nhân khó khăn',
                    bo_sung=['nguyên nhân đề nghị gia hạn', 'thiệt hại hoặc thời gian ngừng hoạt động', 'khoản thuế, kỳ thuế đề nghị gia hạn'],
                    can=['thue.tinh_huong:06', 'thue.tinh_huong:07', 'thue.tinh_huong:08']),
               dict(canh='chưa nộp được tiền thuế đúng hạn', hoi='có cách nào được gia hạn và tránh tiền chậm nộp không', thieu='lý do chưa nộp được',
                    bo_sung=['lý do chưa nộp', 'số thuế và kỳ thuế liên quan'], can=['thue.tinh_huong:06', 'thue.tinh_huong:07', 'thue.tinh_huong:08', 'thue.tinh_huong:01']),
               dict(canh='muốn lùi thời hạn nộp một khoản thuế', hoi='điều kiện để được gia hạn là gì', thieu='lý do đề nghị lùi hạn',
                    bo_sung=['lý do cụ thể', 'thiệt hại vật chất hoặc yêu cầu di dời (nếu có)', 'số thuế đề nghị gia hạn'], can=['thue.tinh_huong:06', 'thue.tinh_huong:07', 'thue.tinh_huong:08'])]),
    # Sổ không có claim nội dung cho ba thủ tục dưới: luôn khong_thuc_te.
    'thue.thu_tuc:08': dict(chinh=[], ct={}),
    'thue.thu_tuc:09': dict(chinh=[], ct={}),
    'thue.thu_tuc:10': dict(chinh=[], ct={}),
    # Ba thủ tục dưới chỉ có claim chuyển tiếp: viết được khi việc phát sinh trước 01/7/2026, còn lại khong_thuc_te.
    'thue.thu_tuc:11': dict(
        ten=['miễn thuế, giảm thuế', 'hồ sơ miễn thuế, giảm thuế', 'việc miễn, giảm, không thu thuế'], chinh=[], them=[], theo_dt={},
        ct={'du': 'thue.moc_hieu_luc:05'}, thieu_so='điều kiện và hồ sơ miễn, giảm',
        canh=[dict(canh='có hồ sơ đề nghị giảm thuế cho một khoản thuế', hoi='hồ sơ được xử lý theo luật nào'),
              dict(canh='đề nghị miễn thuế cho một khoản thuế', hoi='nay áp dụng luật mới hay luật cũ'),
              dict(canh='thuộc diện không thu thuế đối với một khoản phải nộp', hoi='việc xử lý theo quy định nào')],
        thieu=[dict(canh='muốn làm hồ sơ để không phải nộp một khoản thuế', hoi='áp dụng luật nào', thieu='đề nghị miễn, giảm hay không thu thuế và khoản thuế cụ thể',
                    bo_sung=['đề nghị miễn thuế, giảm thuế hay không thu thuế', 'khoản thuế liên quan', 'ngày phát sinh việc miễn, giảm']),
               dict(canh='đã gửi hồ sơ về một khoản thuế được ưu đãi', hoi='hồ sơ còn được giải quyết theo luật cũ không', thieu='loại ưu đãi và thời điểm gửi hồ sơ',
                    bo_sung=['hồ sơ đề nghị miễn hay giảm', 'loại thuế được đề nghị', 'ngày gửi hồ sơ'])]),
    'thue.thu_tuc:12': dict(
        ten=['khoanh tiền thuế nợ', 'việc khoanh tiền thuế nợ', 'đề nghị khoanh nợ thuế'], chinh=[], them=[], theo_dt={},
        ct={'du': 'thue.moc_hieu_luc:06'}, thieu_so='điều kiện và hồ sơ khoanh nợ',
        canh=[dict(canh='có khoản tiền thuế nợ chưa nộp', hoi='đề nghị khoanh nợ thì xử lý theo luật nào'),
              dict(canh='đang nợ tiền thuế và muốn đề nghị khoanh', hoi='áp dụng luật mới hay luật cũ')],
        thieu=[dict(canh='có nợ thuế cũ', hoi='có được khoanh nợ không và theo luật nào', thieu='số tiền nợ và thời điểm phát sinh nợ',
                    bo_sung=['số tiền thuế nợ', 'thời điểm phát sinh khoản nợ', 'lý do đề nghị khoanh']),
               dict(canh='muốn tạm khoanh một khoản nợ thuế', hoi='hồ sơ khoanh nợ theo quy định nào', thieu='khoản nợ cụ thể',
                    bo_sung=['loại thuế đang nợ', 'kỳ thuế phát sinh nợ', 'tình trạng hoạt động hiện nay của đơn vị'])]),
    'thue.thu_tuc:13': dict(
        ten=['xóa tiền thuế nợ', 'việc xóa nợ tiền thuế', 'đề nghị xóa tiền thuế nợ'], chinh=[], them=[], theo_dt={},
        ct={'du': 'thue.moc_hieu_luc:06'}, thieu_so='điều kiện và hồ sơ xóa nợ',
        canh=[dict(canh='có khoản tiền thuế nợ khó thu hồi', hoi='việc đề nghị xóa nợ xử lý theo luật nào'),
              dict(canh='muốn đề nghị xóa khoản tiền thuế nợ', hoi='luật nào áp dụng cho khoản nợ này')],
        thieu=[dict(canh='có khoản nợ thuế không còn khả năng nộp', hoi='có được xóa nợ không và căn cứ luật nào', thieu='giá trị, thời điểm và nguyên nhân của khoản nợ',
                    bo_sung=['giá trị khoản nợ', 'tháng, năm bắt đầu nợ', 'nguyên nhân không nộp được']),
               dict(canh='đề nghị xóa một khoản tiền thuế nợ đã lâu', hoi='việc xóa nợ áp dụng luật mới hay luật cũ', thieu='khoản nợ đề nghị xóa',
                    bo_sung=['khoản thuế đề nghị xóa', 'kỳ phát sinh khoản nợ', 'giấy tờ chứng minh kèm theo'])]),
}
KHONG_CO = 'không có claim cho thủ tục này trong sổ'
def hoa(s): return s[:1].upper() + s[1:] if s else s

# ───────────────────────── Biến thể câu (chỉ dẫn dắt; không mang khẳng định pháp lý) ─────────────────────────
DT_MO_TA = {
    '01': ['là người nộp thuế theo pháp luật về thuế', 'là tổ chức nộp thuế', 'thuộc diện người nộp thuế', 'đang nộp thuế theo pháp luật về thuế', 'là đơn vị có nghĩa vụ nộp thuế',
           'có nghĩa vụ thuế', 'là người nộp thuế'],
    '02': ['là tổ chức nước ngoài có thu nhập tại Việt Nam', 'là tổ chức nước ngoài kinh doanh tại Việt Nam', 'là doanh nghiệp nước ngoài hoạt động ở Việt Nam',
           'có trụ sở ở nước ngoài, phát sinh thu nhập tại Việt Nam', 'thuộc tổ chức nước ngoài kinh doanh ở Việt Nam', 'là pháp nhân nước ngoài có thu nhập ở Việt Nam',
           'là đơn vị nước ngoài kinh doanh tại Việt Nam'],
    '03': ['là tổ chức nước ngoài bán hàng qua thương mại điện tử', 'là nhà cung cấp nước ngoài trên nền tảng số', 'là tổ chức nước ngoài kinh doanh qua nền tảng số',
           'bán dịch vụ từ nước ngoài qua nền tảng số', 'kinh doanh từ nước ngoài trên sàn thương mại điện tử', 'là nhà bán hàng nước ngoài trên sàn điện tử',
           'cung cấp dịch vụ số từ nước ngoài'],
    '04': ['có nghĩa vụ nộp khoản thu khác vào ngân sách', 'là tổ chức nộp khoản thu khác', 'phải nộp một khoản thu khác thuộc ngân sách nhà nước', 'đang nộp khoản thu khác vào ngân sách',
           'có khoản thu khác phải nộp ngân sách', 'là đơn vị nộp khoản thu ngoài thuế', 'nộp khoản thu khác cho ngân sách'],
    '05': ['là tổ chức khấu trừ, nộp thay số thuế đã khấu trừ', 'là đơn vị khấu trừ thuế và nộp thay', 'thực hiện khấu trừ thuế, nộp thay', 'có trách nhiệm khấu trừ và nộp thay thuế',
           'đang khấu trừ thuế để nộp thay', 'là bên khấu trừ, nộp thay', 'giữ lại tiền thuế khi chi trả để nộp thay'],
}
THOI_CAP = {True: ['Trước ngày 01/7/2026', 'Trước mốc 01/7/2026'], False: ['Từ ngày 01/7/2026', 'Kể từ 01/7/2026']}
THOI = {True: ['phát sinh trước ngày 01/7/2026', 'xảy ra trước 01/7/2026', 'có từ trước ngày 01/7/2026', 'phát sinh trước mốc 01/7/2026'],
        False: ['phát sinh từ ngày 01/7/2026', 'phát sinh kể từ 01/7/2026', 'xảy ra từ ngày 01/7/2026 trở đi', 'phát sinh từ mốc 01/7/2026']}
TU_XUNG = ['doanh nghiệp', 'đơn vị', 'chúng tôi']
# Lời dẫn = chủ đề (cụm danh từ) + đuôi; đuôi đa dạng để chữ đứng ngay trước nguyên văn claim không lặp qua nhiều bản.
TOPIC = {
    'thue.thu_tuc': ['Về thủ tục liên quan', 'Đối với tên thủ tục', 'Xét nhóm thủ tục', 'Liên quan đến thủ tục', 'Riêng tên gọi thủ tục'],
    'thue.thoi_han': ['Về thời hạn', 'Đối với hạn nộp', 'Liên quan đến thời hạn', 'Riêng mốc thời hạn', 'Xét thời hạn', 'Còn về hạn'],
    'thue.trach_nhiem_khai': ['Về trách nhiệm khai', 'Đối với người khai, tính thuế', 'Liên quan đến việc khai, tính thuế', 'Xét trách nhiệm khai', 'Còn về người có trách nhiệm khai'],
    'thue.phuong_thuc_nop': ['Về cách nộp', 'Đối với phương thức nộp', 'Liên quan đến việc nộp tiền', 'Xét hình thức nộp', 'Còn về việc nộp'],
    'thue.tinh_huong': ['Về tình huống nêu', 'Đối với trường hợp này', 'Liên quan đến tình huống', 'Xét trường hợp tương ứng', 'Riêng tình huống này', 'Với tình huống được hỏi'],
    'thue.doi_tuong_nop_thue': ['Về đối tượng hỏi', 'Đối với {ten}', 'Xét đối tượng nộp thuế', 'Liên quan đến đối tượng', 'Riêng trường hợp của {ten}'],
}
DUOI = [':', ', quy định nêu:', ', cần lưu ý:', ', xin trích:', ', nội dung như sau:', ', cụ thể:', ', theo đó:', ', văn bản ghi:', ', có thể đối chiếu:',
        ', xin dẫn nguyên văn:', ', quy định ghi rõ:', ', điểm cần biết là:', ', trích dẫn đầy đủ:', ', xin nêu lại:', ', trích dẫn như dưới:', ', có quy định:',
        ', điều cần nắm:', ', ghi nhận:', ', quy định viết:', ', cần nắm điều này:', ', phần trích gồm:', ', mời xem:', ', dẫn ra đây:']
DUOI_DT = [', thuộc nhóm:', ', ứng với:', ', nằm trong diện:', ', được hiểu là:', ', xếp vào:', ', tương ứng quy định về:', ', là trường hợp:',
           ', thuộc diện được nêu:', ', trùng với mô tả:', ', cụ thể như sau:', ', nhóm gồm:', ', theo phân loại:']
HL_SAU = ['Về hiệu lực', 'Về thời điểm áp dụng', 'Đối với mốc hiệu lực', 'Xét thời điểm phát sinh', 'Còn về luật áp dụng', 'Với việc phát sinh từ 01/7/2026', 'Liên quan đến hiệu lực']
HL_TRUOC_DU = ['Vì việc phát sinh trước 01/7/2026', 'Với việc phát sinh trước 01/7/2026', 'Về luật áp dụng cho việc trước 01/7/2026', 'Đối với thời điểm phát sinh trước 01/7/2026', 'Xét quy định chuyển tiếp']
KET_LUAN_DU = {'thue.moc_hieu_luc:05': ['Theo quy định chuyển tiếp này, việc miễn, giảm, không thu phát sinh trước 01/7/2026 tiếp tục xử lý theo Luật 38/2019/QH14.',
                                        'Như vậy, luật áp dụng là Luật 38/2019/QH14, đúng như quy định chuyển tiếp nêu trên.',
                                        'Tức là việc này vẫn xử lý theo Luật 38/2019/QH14.'],
               'thue.moc_hieu_luc:06': ['Theo quy định chuyển tiếp này, tiền thuế nợ đến hết 30/6/2026 xử lý theo Luật 108/2025/QH15.',
                                        'Như vậy, luật áp dụng cho khoản nợ này là Luật 108/2025/QH15, đúng như quy định chuyển tiếp nêu trên.',
                                        'Tức là khoản nợ tính đến hết 30/6/2026 xử lý theo Luật 108/2025/QH15.']}
KET_LUAN_CVH = {'thue.moc_hieu_luc:05': ['Theo đó, {tu} hiểu việc này tiếp tục xử lý theo Luật 38/2019/QH14.', '{Tu_cap} hiểu luật áp dụng là Luật 38/2019/QH14.'],
                'thue.moc_hieu_luc:06': ['Theo đó, {tu} hiểu khoản nợ đến hết 30/6/2026 xử lý theo Luật 108/2025/QH15.', '{Tu_cap} hiểu luật áp dụng cho khoản nợ là Luật 108/2025/QH15.']}
HOI_XAC_NHAN = ['Đề nghị {co} xác nhận cách hiểu trên và hướng dẫn thêm: {hoi}?', 'Kính đề nghị {co} cho biết cách hiểu trên có đúng không, và {hoi}.']
HL_03 = ['Về luật cũ', 'Về chuyển tiếp nói chung', 'Đối với luật cũ', 'Xét mốc hết hiệu lực của luật cũ', 'Còn về luật trước đây']
HL_MOI = ['Về luật mới', 'Đối với luật thay thế', 'Còn luật mới', 'Xét luật mới', 'Với luật mới', 'Liên quan đến luật mới', 'Riêng luật thay thế']
NEU = ['Nếu {dk}', 'Trường hợp {dk}', 'Khi {dk}', 'Riêng trường hợp {dk}']
# Câu "không có claim chuyển tiếp riêng": ghép từ ba mảnh ngắn (nguồn trích, thiếu chuyển tiếp, hệ quả), thứ tự ngẫu nhiên.
KR_NGUON = ['nội dung trên thuộc Luật 108/2025/QH15', 'trích dẫn trên lấy từ Luật 108/2025/QH15', 'đây là quy định của Luật 108/2025/QH15',
            'nguồn trích là Luật 108/2025/QH15', 'các điểm trên là theo Luật 108/2025/QH15', 'những quy định này là của Luật 108/2025/QH15', 'căn cứ đã dẫn là Luật 108/2025/QH15']
KR_THIEU = {'hd': ['chưa có chuyển tiếp riêng cho {tt}', 'không trích được điều khoản chuyển tiếp về {tt}', 'riêng {tt} chưa thấy quy định chuyển tiếp',
                   'về {tt}, không có trích dẫn chuyển tiếp riêng', 'chuyển tiếp dành cho {tt} không có trong phần trích', '{tt} chưa có điều khoản chuyển tiếp đi kèm'],
            'cvtl': ['văn bản này chưa đề cập chuyển tiếp riêng cho {tt}', 'riêng chuyển tiếp đối với {tt} không nêu tại đây', 'quy định chuyển tiếp riêng về {tt} chưa được dẫn',
                     'phần chuyển tiếp cho {tt} chưa trích dẫn', 'chuyển tiếp áp dụng cho {tt} không thuộc nội dung văn bản này'],
            'cvh': ['{tu} chưa tìm thấy chuyển tiếp riêng cho {tt}', 'riêng {tt}, {tu} chưa thấy điều khoản chuyển tiếp', 'quy định chuyển tiếp về {tt} {tu} chưa tìm được',
                    'về chuyển tiếp của {tt}, {tu} chưa rõ', '{tu} không thấy điều khoản chuyển tiếp nào cho {tt}']}
KR_HQ = {'hd': ['nên chưa đủ căn cứ kết luận luật áp dụng', 'vì vậy câu trả lời không tự kết luận', 'do đó luật áp dụng còn để …',
                'cần đối chiếu thêm (…)', 'nên chưa thể khẳng định áp dụng luật nào', 'nên phần luật áp dụng để trống (…)', 'chưa kết luận được'],
         'cvtl': ['đề nghị đơn vị đối chiếu thêm (…)', 'nội dung xác định luật áp dụng để …', 'luật áp dụng: …', 'văn bản này chưa kết luận luật áp dụng (…)',
                  'phần này để …'],
         'cvh': ['nên chưa rõ áp dụng luật nào', 'vì vậy chưa xác định được luật áp dụng', 'do đó cần cơ quan thuế hướng dẫn', 'nên rất cần được hướng dẫn',
                 'mong được chỉ dẫn thêm']}
def khong_rieng(rd, dang, **kw):
    a, b = rd.choice(KR_NGUON), rd.choice(KR_THIEU[dang]).format(**kw)
    if rd.random() < .5: a, b = b, a
    return f'{hoa(a)}; {b}, {rd.choice(KR_HQ[dang])}.'
THIEU_SO = {
    'hd': ['Nội dung về {x} chưa có trong phần trích dẫn, nên để ….', 'Về {x}: chưa có quy định được trích, phần này để trống (…).', '{X} không nêu ở đây; người dùng bổ sung sau (…).'],
    'cvtl': ['Về {x}: …', 'Nội dung {x} không thuộc phạm vi trả lời tại văn bản này (…).', 'Về {x}, [Tên doanh nghiệp] thực hiện theo quy định tại …'],
    'cvh': ['{Tu_cap} chưa tìm thấy quy định về {x} (…).', 'Về {x}, {tu} chưa rõ quy định (…).', '{Tu_cap} chưa nắm được {x} (…).'],
}
MO_HD = ['Câu hỏi của {ten} thuộc thủ tục {vv}. Các quy định liên quan được trích nguyên văn như sau.',
         '{Ten} hỏi về {tt}; dưới đây là các quy định có liên quan.',
         'Về {tt}, các quy định có thể đối chiếu gồm:',
         'Trả lời câu hỏi về {tt}:',
         'Với câu hỏi về {tt}, xin trích các quy định sau.',
         'Để trả lời về {tt}, xin dẫn nguyên văn các nội dung dưới đây.',
         'Liên quan đến {tt} mà {ten} nêu, có các quy định sau.',
         'Vướng mắc về {tt} được trả lời bằng các trích dẫn sau.',
         'Đối với {tt}, xin nêu các căn cứ trích dẫn.',
         '{Ten} có thể đối chiếu các quy định về {tt} dưới đây.']
KET_HD = ['Trả lời chỉ gồm các trích dẫn trên.', 'Ngoài ra chưa có nội dung khác.', 'Chi tiết khác để ….', 'Phần chưa trích, không nêu.',
          'Hết phần trích dẫn.', 'Các điểm khác: ….', '', '', '', '']
MO_THIEU = ['{Ten} chưa nêu {thieu}, nên chưa thể trả lời trọn vẹn về {tt}.',
            'Câu hỏi về {tt} còn thiếu {thieu}.',
            'Để trả lời về {tt}, cần biết {thieu}.',
            'Chưa thể kết luận về {tt} vì chưa rõ {thieu}.',
            'Thiếu {thieu}, phần trả lời về {tt} còn để ngỏ.',
            'Thiếu {thieu} thì chưa chọn được quy định cho {tt}.',
            'Với {tt}, dữ kiện then chốt là {thieu}.',
            'Trả lời về {tt} phụ thuộc vào {thieu}.',
            'Chưa rõ {thieu}; tạm nêu quy định về {tt}.',
            '{Tt} cần thêm dữ kiện: {thieu}.']
HOI_LAI = ['Đề nghị {ten} cho biết', 'Xin {ten} cung cấp thêm', 'Cần bổ sung thông tin sau', '{Ten} vui lòng làm rõ', 'Đề nghị bổ sung', 'Xin cho biết thêm',
           'Những điểm cần {ten} nêu rõ', 'Thông tin còn thiếu gồm', 'Cần {ten} gửi thêm']
CHO = ['Trong khi chờ bổ sung, xin trích:', 'Quy định theo từng khả năng:', 'Tùy dữ kiện bổ sung, có các quy định sau.',
       'Để {ten} đối chiếu trước:', 'Có thể dùng khi đủ dữ kiện:', 'Để đối chiếu sau khi bổ sung:',
       'Trước mắt, xin nêu trích dẫn.', 'Tham khảo:', '', '']
# công văn trả lời (Co: cách gọi cơ quan thuế trong thân văn bản)
CO = ['[TÊN CƠ QUAN THUẾ]', 'Cơ quan thuế', 'Cơ quan quản lý thuế']
MO_CVTL = ['{Co} nhận được công văn số … của [Tên doanh nghiệp] hỏi về {tt}. Ý kiến như sau:',
           'Trả lời công văn số … ngày … về {tt}, {co} có ý kiến như sau:',
           'Ngày …, {co} nhận được văn bản đề nghị hướng dẫn về {tt}. Nội dung trả lời:',
           'Về đề nghị tại công văn số … liên quan đến {tt}, {co} trả lời như sau:',
           'Tiếp nhận vướng mắc về {tt} ({thoi}), {co} có ý kiến:',
           'Về {tt} mà [Tên doanh nghiệp] nêu tại văn bản số …, xin trả lời:',
           'Đối với câu hỏi về {tt}, việc {thoi}, {co} hướng dẫn như sau:',
           '{Co} đã nhận công văn số … ngày … nêu vướng mắc về {tt}; trả lời như sau:',
           'Xét nội dung hỏi về {tt}, {co} có ý kiến:']
KET_CVTL = ['{Co} trả lời để [Tên doanh nghiệp] biết, thực hiện.', 'Đề nghị [Tên doanh nghiệp] căn cứ ý kiến trên để thực hiện.',
            'Trên đây là ý kiến trả lời về {tt}.', '{Co} thông báo để đơn vị được biết.', 'Đơn vị nghiên cứu, thực hiện theo nội dung nêu trên.',
            'Văn bản này trả lời công văn số … nêu trên.', 'Nội dung trả lời căn cứ các quy định đã trích dẫn.', 'Đề nghị đơn vị thực hiện đúng các quy định đã nêu.']
HOI_LAI_CV = ['Đề nghị [Tên doanh nghiệp] bổ sung', 'Để có cơ sở trả lời đầy đủ, đề nghị đơn vị cung cấp thêm', '{Co} đề nghị đơn vị làm rõ',
              'Đề nghị đơn vị gửi bổ sung thông tin về', 'Để trả lời dứt điểm, đề nghị [Tên doanh nghiệp] cho biết', 'Công văn chưa nêu, đề nghị bổ sung',
              'Đơn vị cần cung cấp']
# công văn hỏi
MO_CVH = ['{nnt} {dt}. {Thoi_cap}, {tu} {canh}.', '{nnt} {dt}. {Tu_cap} {canh}; sự việc {thoi}.',
          '{nnt} {dt}. Hiện {tu} {canh}, việc này {thoi}.', 'Hiện nay {nnt}, {dt}, {canh}; sự việc {thoi}.',
          '{Thoi_cap}, {nnt} {canh}. {Tu_cap} {dt}.', 'Đơn vị gửi văn bản này là {nnt}; {tu} {dt} và {canh} ({thoi}).',
          'Về tình hình của {nnt}: {tu} {canh}, {thoi}; {tu} {dt}.', '{Tu_cap} là {nnt}, {dt}. Việc {canh} {thoi}.']
BIET_CVH = ['Qua tìm hiểu, {tu} được biết các quy định sau:', 'Theo các quy định {tu} tìm hiểu được:', '{Tu_cap} đã đối chiếu các quy định sau:', 'Các quy định {tu} đã tham khảo gồm:',
            'Theo nội dung {tu} tìm hiểu:', 'Những quy định liên quan mà {tu} nắm được:', '{Tu_cap} đã tra cứu và thấy:', 'Căn cứ {tu} tìm được:', '']
HOI_CVH = ['Đề nghị {co} hướng dẫn: {hoi}?', '{Tu_cap} kính đề nghị {co} cho biết {hoi}.', 'Kính đề nghị hướng dẫn cụ thể {hoi}.',
           'Xin {co} cho ý kiến: {hoi}?', 'Đề nghị {co} trả lời {hoi}.', 'Câu hỏi cần giải đáp: {hoi}?', '{Tu_cap} chưa rõ {hoi}, kính mong được hướng dẫn.',
           'Vậy {hoi}? Rất mong {co} giải đáp.', 'Điều {tu} cần hỏi là {hoi}.']
KET_CVH = ['Trân trọng cảm ơn.', 'Rất mong nhận được hướng dẫn.', '{Tu_cap} xin trân trọng cảm ơn.', 'Mong sớm nhận được ý kiến trả lời.', '', '', '']
CHU_THICH_CVH = ['Dự thảo dưới đây còn để trống chỗ thiếu dữ kiện ({thieu}). Trước khi gửi, đề nghị bổ sung', 'Bản nháp công văn chưa đủ dữ kiện về {thieu}; cần cung cấp thêm',
                 'Công văn còn thiếu {thieu}, các chỗ "…" cần điền. Đề nghị cho biết', 'Chưa có {thieu}, nên dự thảo để "…" ở các chỗ tương ứng; cần bổ sung',
                 'Lưu ý: yêu cầu chưa nêu {thieu}. Thông tin cần có', 'Để công văn đủ ý, cần biết {thieu}; cụ thể', 'Thiếu {thieu} nên dự thảo còn chỗ trống. Hãy bổ sung',
                 'Trước khi ký gửi, điền các dữ kiện về {thieu}']
# câu hỏi
NNT = ['[Tên doanh nghiệp] (MST: [MST])', '[Tên doanh nghiệp] (mã số thuế: [MST])', '[Tên doanh nghiệp] (mã số thuế là [MST])',
       '[Tên doanh nghiệp] (MST là [MST])', '[Tên doanh nghiệp] ([MST])']
CH_HD = ['{nnt} {dt}. {Thoi_cap}, {tu} {canh}. Xin hỏi {hoi}?',
         'Chúng tôi là {nnt}, {dt}. Chúng tôi {canh}, việc này {thoi}. Cho hỏi {hoi}?',
         'Hỏi: {nnt} {dt} và {canh}; sự việc {thoi}. Vậy {hoi}?',
         '{Thoi_cap}, {nnt} ({dt}) {canh}. {Hoi_cap}?',
         'Đơn vị tôi là {nnt}, {dt}; {tu} {canh} và sự việc {thoi}. Đề nghị cho biết {hoi}.',
         'Vướng mắc: {canh}. Người hỏi là {nnt}, {dt}; thời điểm: {thoi}. Câu hỏi: {hoi}?',
         'Tình huống của {nnt}: {tu} {dt}, {canh}, {thoi}. Mong được giải đáp {hoi}.',
         '{Hoi_cap}? Đó là thắc mắc của {nnt}, {dt}, khi {canh} ({thoi}).',
         'Xin tư vấn: {canh}, {thoi}. Bên hỏi: {nnt}, {dt}. {Hoi_cap}?',
         'Mình ở {nnt}, {dt}. {Thoi_cap} {tu} {canh}. {Hoi_cap}?']
CH_CVH = ['Soạn giúp công văn của {nnt} gửi cơ quan thuế: {tu} {dt}, {canh}, sự việc {thoi}; cần hỏi {hoi}.',
          'Hãy soạn công văn hỏi cơ quan thuế cho {nnt}, {dt}. Tình huống: {canh} ({thoi}). Nội dung cần hỏi: {hoi}.',
          'Cần dự thảo công văn của {nnt}; {tu} {dt}, {canh}; việc {thoi}. Câu hỏi: {hoi}.',
          'Viết công văn để {nnt} hỏi cơ quan quản lý thuế. Bối cảnh: {tu} {dt}, {canh}, {thoi}. Muốn hỏi {hoi}.',
          'Dự thảo văn bản hỏi gửi cơ quan thuế. Người gửi: {nnt}, {dt}. Việc: {canh}; {thoi}. Điều cần hỏi: {hoi}.',
          'Nhờ soạn công văn: {nnt} {canh} ({thoi}), {tu} {dt}; muốn cơ quan thuế cho biết {hoi}.',
          '{Thoi_cap}, {nnt} {canh}. Đơn vị {dt}. Hãy viết công văn hỏi {hoi}.',
          'Lập công văn hỏi: {Hoi_cap}? Bên gửi là {nnt}, {dt}; {canh}, {thoi}.',
          'Đề nghị soạn văn bản cho {nnt} ({dt}) về việc {canh}, {thoi}, để hỏi {hoi}.',
          'Công văn cần soạn: {nnt}, {dt}, hỏi {hoi}; bối cảnh là {canh}, {thoi}.']
CH_CVTL = ['Cơ quan thuế nhận công văn của {nnt} ({dt}) trình bày: {canh}, việc {thoi}; doanh nghiệp hỏi {hoi}. Soạn công văn trả lời.',
           'Soạn công văn trả lời {nnt}. Doanh nghiệp {dt}, trình bày việc {canh} ({thoi}) và hỏi {hoi}.',
           'Dự thảo công văn của cơ quan thuế trả lời {nnt}; người hỏi {dt}. Nội dung hỏi: {canh}, {thoi}; {hoi}?',
           'Hãy soạn văn bản trả lời của cơ quan thuế cho {nnt}. Tình huống doanh nghiệp nêu: {canh}; sự việc {thoi}. Câu hỏi: {hoi}.',
           'Văn bản đến: {nnt}, {dt}, cho biết {canh} ({thoi}) và đề nghị hướng dẫn {hoi}. Yêu cầu: soạn công văn trả lời.',
           'Trả lời bằng công văn cho {nnt}: doanh nghiệp {dt}; {canh}; sự việc {thoi}. Họ hỏi {hoi}.',
           '{Hoi_cap}? Đây là câu hỏi của {nnt}, {dt}, khi {canh} ({thoi}). Soạn công văn trả lời.',
           'Cần công văn phúc đáp {nnt} ({dt}): {canh}, {thoi}; nội dung hỏi là {hoi}.']

# ───────────────────────── Dựng bản ghi ─────────────────────────
DONG_THE_THUC = re.compile(r'^(\[TÊN [A-ZÀ-Ỹ ]+\]|\[CHỨC VỤ[^\]]*\]|\[Họ và tên\]|CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM|Độc lập - Tự do - Hạnh phúc|Số: …/…|…, ngày … tháng … năm 2026|V/v .*|Kính gửi: .*|Nơi nhận:|- Như trên;|- …;|- Lưu: VT, …\.)$')

DUOI_SAU = ['trích nguyên văn', 'nguyên văn quy định', 'dẫn đầy đủ', 'giữ đúng câu chữ', 'đoạn trích', 'không lược bớt', 'câu gốc', 'đúng văn bản', 'theo câu chữ gốc',
            'bản gốc', 'chép lại', 'y nguyên', 'toàn văn đoạn', 'xem nguyên văn', 'đầy đủ câu chữ']
NOI = ['Ngoài ra,', 'Bên cạnh đó,', 'Kế đến,', 'Tiếp theo,', 'Đồng thời,', 'Mặt khác,', 'Thêm vào đó,', 'Cùng với đó,', 'Tiếp nữa,', 'Thêm nữa,']
def trich(rd, topic, ma, duoi=DUOI, noi=True, **kw):
    t = rd.moi(topic).format(**kw) if isinstance(topic, list) else topic.format(**kw)
    con = [x for x in NOI if x not in getattr(rd, 'noi_da', set())]
    if noi and con and rd.random() < .45:
        x = rd.choice(con); rd.noi_da = getattr(rd, 'noi_da', set()) | {x}; t = f'{x} {t[:1].lower()}{t[1:]}'
    duoi_sau = f' ({rd.moi(DUOI_SAU)})' if rd.random() < .5 else ''
    return f'{t}{rd.moi(duoi)} "{G(ma)}"{duoi_sau}.'

def dung(ca, rd):
    """Trả về bản ghi (dict) hoặc None nếu thủ tục không có claim (ghi khong_thuc_te ở ngoài)."""
    tt_ma = MA_THEO_GT.get(('thue.thu_tuc', nfc(ca['thue.thu_tuc'])))
    dt_ma = MA_THEO_GT.get(('thue.doi_tuong_nop_thue', nfc(ca['thue.doi_tuong_nop_thue'])))
    if not tt_ma or not dt_ma: raise SystemExit(f'ca {ca["ca"]}: thuộc tính không khớp claim nào trong sổ')
    sp = THU_TUC[tt_ma]; dt = dt_ma.split(':')[1]
    truoc = ca['thoi_diem_su_viec'].startswith('phát sinh trước')
    thieu = ca['muc_do_thong_tin'].startswith('thiếu')
    dang = {'hỏi đáp vướng mắc': 'hd', 'công văn hỏi của người nộp thuế': 'cvh', 'công văn trả lời của cơ quan thuế': 'cvtl'}[ca['dang_dau_ra']]
    ct_du = sp['ct'].get('du') if truoc else None
    if not sp['chinh'] and not ct_du: return None
    tt = rd.choice(sp['ten']); tu = rd.choice(TU_XUNG)
    kich = rd.choice(sp['thieu'] if thieu else sp['canh'])
    ten = tu if dang == 'cvh' else rd.choice(['[Tên doanh nghiệp]', 'doanh nghiệp', 'đơn vị', 'người hỏi'])
    co = rd.choice(CO); vv = re.sub(r'^(việc|thủ tục) ', '', tt)
    kw = dict(tt=tt, Tt=hoa(tt), vv=vv, ten=ten, Ten=hoa(ten), tu=tu, Tu=hoa(tu), Tu_cap=hoa(tu), co=co, Co=hoa(co), thoi=rd.choice(THOI[truoc]))
    # ── chọn claim nội dung
    dung_ma = ([tt_ma] if rd.random() < .6 else []) + [dt_ma] + list(sp['chinh']) + list(kich.get('can', [])) + list(sp['theo_dt'].get(dt, []))
    them = [m for m in sp['them'] if m not in dung_ma]
    if them: dung_ma += rd.sample(them, rd.randint(0, 1))
    seen = set(); dung_ma = [m for m in dung_ma if not (m in seen or seen.add(m))]
    noi_dung = [m for m in dung_ma if m not in (tt_ma, dt_ma)]
    rd.shuffle(noi_dung)
    dau = [m for m in dung_ma if m in (tt_ma, dt_ma)]
    if rd.random() < .5: dau.reverse()
    if rd.random() < .4: dau = dau[:1] + noi_dung[:1] + dau[1:]; noi_dung = noi_dung[1:]
    thu_tu = dau + noi_dung
    cau = []
    for i, m in enumerate(thu_tu):
        chieu = CL[m]['chieu']
        cau.append(trich(rd, TOPIC[chieu], m, DUOI_DT if chieu == 'thue.doi_tuong_nop_thue' else DUOI, noi=i > 0, **kw))
    # ── hiệu lực: các mảnh (claim chuyển tiếp kèm câu kết luận của nó; luật cũ; luật mới) xếp thứ tự ngẫu nhiên
    hl = []; can_cu = list(thu_tu); manh = []
    if not truoc:
        hl.append(trich(rd, rd.choice(HL_SAU), 'thue.moc_hieu_luc:01')); can_cu.append('thue.moc_hieu_luc:01')
    else:
        if ct_du:
            kl = KET_LUAN_CVH[ct_du] if dang == 'cvh' else KET_LUAN_DU[ct_du]
            manh.append([trich(rd, rd.choice(HL_TRUOC_DU), ct_du), rd.choice(kl).format(**kw)]); can_cu.append(ct_du)
        elif sp['ct'].get('neu'):
            m, dk = sp['ct']['neu']; manh.append([trich(rd, rd.choice(NEU), m, dk=rd.choice(dk))]); can_cu.append(m)
        if not ct_du or rd.random() < .6:
            manh.append([trich(rd, rd.choice(HL_03), 'thue.moc_hieu_luc:03')]); can_cu.append('thue.moc_hieu_luc:03')
            manh.append([trich(rd, rd.choice(HL_MOI), 'thue.moc_hieu_luc:01')]); can_cu.append('thue.moc_hieu_luc:01')
        rd.shuffle(manh); hl = [c for m in manh for c in m]
        if ct_du and sp.get('thieu_so'):
            x = sp['thieu_so']; hl.append(rd.choice(THIEU_SO[dang]).format(x=x, X=hoa(x), **kw))
        if not ct_du: hl.append(khong_rieng(rd, dang, **kw))
    if rd.random() < .4:
        cau = hl + cau
        for x in NOI:   # câu nối không đứng đầu đoạn trích
            if cau[0].startswith(x + ' '): cau[0] = hoa(cau[0][len(x) + 1:])
    else: cau = cau + hl
    seen = set(); can_cu = [m for m in can_cu if not (m in seen or seen.add(m))]
    # ── thiếu thông tin: hỏi lại
    hoi_lai = ''
    if thieu:
        muc = list(kich['bo_sung']); rd.shuffle(muc)
        kieu = rd.randrange(4)
        if kieu == 0: bs = '; '.join(f'({chr(97 + i)}) {b}: …' for i, b in enumerate(muc))
        elif kieu == 1: bs = '; '.join(f'{chr(97 + i)}) {b} …' for i, b in enumerate(muc))
        elif kieu == 2: bs = ', '.join(f'{b} (…)' for b in muc)
        else: bs = '; '.join(f'{b} — …' for b in muc)
        hoi_lai = (kich['thieu'], bs)
    # ── câu hỏi
    thoi = kw['thoi']; dtm = rd.choice(DT_MO_TA[dt])
    ckw = dict(dt=dtm, canh=kich['canh'], hoi=kich['hoi'], thoi=thoi, Thoi_cap=rd.choice(THOI_CAP[truoc]), tu=tu, Tu_cap=hoa(tu), Hoi_cap=hoa(kich['hoi']), co=co, Co=hoa(co), nnt=rd.choice(NNT))
    if dang == 'hd': cau_hoi = rd.choice(CH_HD).format(**ckw)
    elif dang == 'cvh': cau_hoi = rd.choice(CH_CVH).format(**ckw)
    else: cau_hoi = rd.choice(CH_CVTL).format(**ckw)
    # ── câu trả lời theo dạng
    if dang == 'hd':
        dong = []
        if thieu:
            dong.append(rd.choice(MO_THIEU).format(thieu=hoi_lai[0], **kw))
            dong.append(f'{rd.choice(HOI_LAI).format(**kw)}: {hoi_lai[1]}.')
            x = rd.choice(CHO).format(**kw)
            if x: dong.append(x)
        else:
            dong.append(rd.choice(MO_HD).format(**kw))
        dong += cau
        k = rd.choice(KET_HD)
        if k: dong.append(k)
        tra_loi = '\n'.join(dong)
    elif dang == 'cvtl':
        than = [rd.choice(MO_CVTL).format(**kw)]
        muc = ([f'{rd.choice(HOI_LAI_CV).format(**kw)}: {hoi_lai[1]}.'] if thieu else []) + cau
        if rd.random() < .5: than += [f'{i}. {c}' for i, c in enumerate(muc, 1)]
        else: than += muc
        than.append(rd.choice(KET_CVTL).format(**kw))
        tra_loi = '\n'.join(['[TÊN CƠ QUAN CHỦ QUẢN]', '[TÊN CƠ QUAN THUẾ]', 'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM', 'Độc lập - Tự do - Hạnh phúc',
                             'Số: …/…', '…, ngày … tháng … năm 2026', f'V/v {vv}', 'Kính gửi: [Tên doanh nghiệp] (MST: [MST])', ''] + than +
                            ['', 'Nơi nhận:', '- Như trên;', '- …;', '- Lưu: VT, ….', '', '[CHỨC VỤ NGƯỜI KÝ]', '[Họ và tên]'])
    else:  # cvh: thư của người nộp thuế; lời dẫn claim là "được biết", không phải lời khẳng định của cơ quan thuế
        mkw = dict(ckw); mkw['canh'] = kich['canh'] if not thieu else kich['canh'] + ' (…)'
        than = [rd.choice(MO_CVH).format(**mkw)] + [x for x in [rd.choice(BIET_CVH).format(**ckw)] if x]
        than += cau
        than.append(rd.choice(HOI_XAC_NHAN if ct_du else HOI_CVH).format(**ckw))
        k = rd.choice(KET_CVH).format(**ckw)
        if k: than.append(k)
        dau_cv = []
        if thieu: dau_cv = [f'{rd.choice(CHU_THICH_CVH).format(thieu=hoi_lai[0])}: {hoi_lai[1]}.', '']
        tra_loi = '\n'.join(dau_cv + ['[TÊN DOANH NGHIỆP]', 'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM', 'Độc lập - Tự do - Hạnh phúc', 'Số: …/…',
                                      '…, ngày … tháng … năm 2026', f'V/v hỏi về {vv}', 'Kính gửi: [TÊN CƠ QUAN THUẾ]', ''] + than +
                            ['', 'Nơi nhận:', '- Như trên;', '- Lưu: VT, ….', '', '[CHỨC VỤ NGƯỜI ĐẠI DIỆN]', '[Họ và tên]'])
    return dict(cau_hoi=cau_hoi, tra_loi=tra_loi, can_cu=can_cu)

# ───────────────────────── Tự kiểm của bộ sinh (độc lập với cổng) ─────────────────────────
CHU_CLAIM = ' ' + ' '.join(re.findall(r'\w+|…', ' '.join(G(i) for i in CL).lower())) + ' '
def tu_kiem(ban, ca):
    """Luật tự đặt: mọi claim dẫn có nguyên văn trong bài; mọi chữ số trong bài có trong claim được dẫn hoặc thuộc tính của ca."""
    t = ban['cau_hoi'] + '\n' + ban['tra_loi']
    for m in ban['can_cu']:
        if G(m) not in t: return f'claim {m} được dẫn mà không có nguyên văn'
    nguon = ' '.join(G(m) for m in ban['can_cu']) + ' ' + ' '.join(str(v) for v in ca.values()) + ' 2026'
    for s in re.findall(r'\d[\d/,.%]*', re.sub(r'^\d+\. ', '', t, flags=re.M)):
        s = s.rstrip('.,')
        if s not in nguon: return f'chữ số "{s}" không có trong claim được dẫn'
    return None

def ngram(ban, k=10):
    dong = [d for d in (ban['cau_hoi'] + '\n' + ban['tra_loi']).splitlines() if d.strip() and not DONG_THE_THUC.match(d.strip())]
    w = re.findall(r'\w+|…', nfc(' '.join(dong)).lower())
    return {g for g in (' '.join(w[i:i + k]) for i in range(len(w) - k + 1)) if f' {g} ' not in CHU_CLAIM}

DA_DUNG = collections.Counter()   # số lần mỗi biến thể đã có mặt trong các bản đã nhận của lô
class Bo(random.Random):
    """random.Random có choice ưu tiên biến thể ít dùng (trọng số 1/(1+n)^2), vẫn tất định theo hạt giống."""
    def __init__(self, hat):
        super().__init__(hat); self.chon = []
    def choice(self, seq):
        seq = list(seq); khoa = [json.dumps(o, ensure_ascii=False, sort_keys=True) for o in seq]
        i = self.choices(range(len(seq)), [1 / (1 + DA_DUNG[k]) ** 2 for k in khoa])[0]
        self.chon.append(khoa[i]); return seq[i]
    def moi(self, seq):
        """chọn biến thể chưa dùng trong chính bản này (nếu còn)"""
        da = self.__dict__.setdefault('da', set()); con = [o for o in seq if o not in da] or list(seq)
        o = self.choice(con); da.add(o); return o

def sinh(lo):
    ma = [json.loads(l) for l in open(P('ma_tran', 'thue.jsonl'), encoding='utf-8') if l.strip()]
    dem = collections.Counter(); ra = []; tk = collections.Counter(); lan_thu = []
    for ca in ma:
        thuoc_tinh = {k: v for k, v in ca.items() if k != 'ca'}
        goc = {'id': f'{lo}-{ca["ca"]}', 'mien': 'thue', 'ca': ca['ca'], 'thuoc_tinh': thuoc_tinh, 'nhan': 'tong_hop'}
        tot = None
        for lan in range(3000):
            rd = Bo(f'{HAT}|{ca["ca"]}|{lan}')
            b = dung(ca, rd)
            if b is None: break
            loi = tu_kiem(b, ca)
            if loi: raise SystemExit(f'{ca["ca"]}: bộ sinh vi phạm luật tự đặt: {loi}')
            g = ngram(b)
            if not any(dem[x] >= 2 for x in g): tot = (b, g, lan, rd.chon); break
        if tot is None and b is not None: raise SystemExit(f'{ca["ca"]}: không tìm được biến thể tránh chép khuôn sau 3000 lần')
        if b is None:
            ra.append({**goc, 'khong_thuc_te': KHONG_CO, 'sinh_boi': SINH_BOI, 'ngay_sinh': NGAY_SINH}); tk['khong_thuc_te'] += 1; continue
        b, g, lan, _ = tot; dem.update(g); lan_thu.append(lan); DA_DUNG.update(set(tot[3]))
        ra.append({**goc, **b, 'sinh_boi': SINH_BOI, 'ngay_sinh': NGAY_SINH}); tk['sinh'] += 1
    os.makedirs(P('tong_hop', 'thue', 'nhap'), exist_ok=True)
    with open(P('tong_hop', 'thue', 'nhap', f'{lo}.jsonl'), 'w', encoding='utf-8') as f:
        for r in ra: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(json.dumps({'viec': 'J3.thue.sinh_tat_dinh', 'lo': lo, 'hat': HAT, 'so_ban': len(ra), 'viet': tk['sinh'], 'khong_thuc_te': tk['khong_thuc_te'],
                      'lan_sinh_lai_toi_da': max(lan_thu or [0])}, ensure_ascii=False))

if __name__ == '__main__':
    if '--lo' not in sys.argv: sys.exit('dùng: python3 cong_viec/sinh_thue_tat_dinh.py --lo <lô>')
    sinh(sys.argv[sys.argv.index('--lo') + 1])
