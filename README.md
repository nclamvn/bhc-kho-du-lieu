# bhc-kho-du-lieu · Kho làm giàu dữ liệu văn bản hành chính và văn bản quy phạm

Kho riêng tư, chạy độc lập với mọi dự án mô hình. Mô hình thay được; dữ liệu là tài sản. Ba việc chạy theo lịch nuôi kho này, mỗi việc qua cổng kiểm có răng. Luật bất biến: [LUAT.md](LUAT.md).

## Ba lớp, ba mức tin cậy

| Lớp | Nội dung | Nguồn | Ai sinh |
|---|---|---|---|
| Hình thức | thể thức NĐ 30/2020: loại, thẩm quyền ký, độ khẩn, phạm vi lưu hành, phụ lục, khổ, nơi nhận | luật, có dẫn chứng nguyên văn | luật tất định |
| Phân bố | ma trận ca phủ từng cặp thuộc tính, trọng số từ kho thật | sổ thuộc tính + chỉ mục thật | thuật toán tất định |
| Nội dung | lời văn của dự thảo | mô hình viết; mọi dữ kiện lấy từ sổ thật | mô hình, qua 6 cổng + AI kiểm |

## Cấu trúc

```
so_thuoc_tinh/   claims.jsonl (thuộc tính có dẫn chứng), chieu.json (dựng từ claims), snapshots/ (bản chụp nguồn + SHA256SUMS), kiem_so.py
ma_tran/         sinh_ma_tran.py (phủ cặp có ràng buộc), ma_tran.jsonl, thong_ke.json
kho_mau/         chi_muc/ (chỉ mục văn bản thật), toan_van/ (toàn văn đã che), snapshots/ (bản chụp danh sách theo ngày)
tong_hop/        cho_sinh/ → nhap/ → dat/ | cach_ly/ ; kiem_ai/ ; phan_hoi_luat.jsonl
cong/            kiem_ban_sinh.py (cổng G1–G6), the_thuc_nd30.py (luật thể thức, chép từ vbhc-benchmark @89e11e0), thu_j3/ (mẫu chạy thử)
cong_viec/       CHUNG.md, J1.md, J2.md, J3.md (sổ tay cho lượt chạy theo lịch), j2_chi_muc.py, j3.py, bao_cao.py
bao_cao/         một tệp mỗi lượt; bản sao trên Drive "VBHC kho dữ liệu - báo cáo làm giàu"
```

## Lịch

| Việc | Nhịp | Làm gì |
|---|---|---|
| J1 Sổ thuộc tính | hàng tuần | cào văn bản quy định thể thức, thẩm quyền, bộ máy; thêm claim có dẫn chứng; xử lý phản hồi luật từ J3; dựng lại ma trận |
| J2 Kho mẫu thật | hàng ngày | chụp danh sách vanban.chinhphu.vn, nối chỉ mục, bóc chữ và che toàn văn văn bản mới |
| J3 Dữ liệu tổng hợp | hàng tuần | chọn ca ít dữ liệu nhất, viết dự thảo neo vào sổ thật, chạy cổng, AI kiểm 10 bản |

## Mốc khởi tạo (18/12/2026)

- Sổ thuộc tính lượt 1: 56 claim, 9 chiều, từ Phụ lục NĐ 30/2020 (PDF, mã băm trong SHA256SUMS) và sổ bộ máy VBHC. Loại "thư công" chưa có claim (honest-null) vì Phụ lục không liệt kê; J1 lấy từ thân nghị định.
- Ma trận: 11 chiều, 13.063.680 tổ hợp đầy đủ, 1.821 cặp hợp lệ, phủ 100% bằng 337 ca.
- Chỉ mục thật: 24.874 văn bản từ chỉ mục công khai kho v4 VBHC cộng 100 văn bản mới chụp ngày 18/12/2026.
- Răng: sổ thuộc tính 4/4, ma trận 3/3, cổng dữ liệu tổng hợp 9/9 đều cắn. Chạy thử J3 trên 3 ca: 1 đạt, 1 ca bị đánh dấu không thực tế, 1 bản cài ngày bịa bị G2 bắt (`cong/thu_j3/`).

## Miền mở ngày 18/12/2026 (theo đề xuất "miền khác": nơi bị cấm hoặc hạn chế dùng AI công cộng)

- **ra_soat_vbqppl** (`mien/ra_soat_vbqppl.md`): 14 claim loại văn bản quy phạm từ Luật 64/2025 (bản OCR); sổ thay thế 1.623 quan hệ thật rút từ trích yếu; 321 ca rà soát có đáp án tất định (E0 văn bản thật không lỗi 81, E1 căn cứ ban hành sau 80, E2 ngày sai 80, E3 căn cứ hết hiệu lực 80), bộ kiểm độc lập khớp 100%; 16 văn bản THẬT có căn cứ lệch chỉ mục (lỗi thật hoặc lỗi OCR), chờ người xem trong `kho_mau/ra_soat_loi_that.jsonl`.
- **thue** (`mien/thue.md`): 17 claim từ Nghị định 254/2026/NĐ-CP (7 loại hóa đơn, 10 nội dung bắt buộc). Chưa sinh dữ liệu: chờ J1 đủ chiều và khai ma trận miền. Luật 11 trong LUAT.md chặn hóa đơn ảo dùng được như thật.
- Miền đề xuất sau: thủ tục hành chính, đấu thầu và mua sắm công, quản trị doanh nghiệp nhà nước và liên doanh, văn bản của Đảng.

## Giới hạn đã biết

- Luật 64/2025 bản gốc còn cấp huyện; luật sửa đổi năm 2025 chưa vào sổ (J1 nhóm f).
- Miền ra_soat chỉ kết luận trên số hiệu văn bản trung ương (QĐ-UBND, NQ-HĐND trùng số giữa các tỉnh).

- Bảng lĩnh vực → tên sở trong `cong_viec/j3.py` là bảng nội bộ chưa có claim; J1 nhóm (c) đối chiếu.
- Cổng G2 chỉ bắt số hiệu và ngày; bịa về nghĩa (thêm việc, thêm bối cảnh) do AI kiểm ở J3 bước 4 bắt, theo bài học v8 (QĐ-44 của VBHC).
- Văn bản tổng hợp không dùng để chấm mô hình (luật 2).

## J1 lượt 18/12/2026 (theo lịch), nhóm (a): thân NĐ 30/2020

- Chụp bản quét NĐ 30/2020/NĐ-CP từ datafiles.chinhphu.vn (76 trang, OCR tiếng Việt `nd30_2020.ocr.txt`, PDF lưu kèm). 34 claim mới: loại "Thư công" (Điều 7, không có chữ viết tắt hay mẫu: viet_tat honest-null), 13 thành phần thể thức chính và bổ sung (Điều 8), 2 chế độ làm việc, 6 dẫn chứng thân nghị định cho thẩm quyền ký và 12 nguyên tắc ký (Điều 11, 13).
- Ma trận: thư công tạm không sinh (chưa có căn cứ thể thức); 1.821 cặp hợp lệ, 340 ca (trước 337).

## J1 lượt 2 ngày 18/12/2026 (chạy ngoài lịch), nhóm (b): thẩm quyền ban hành văn bản cá biệt theo cấp

- Chụp 5 nguồn từ datafiles.chinhphu.vn: Luật 63/2025/QH15, Luật 72/2025/QH15 (Công báo, có lớp chữ), NĐ 191/2026, 314/2025, 315/2025 (bản quét, OCR). 19 claim mới, chiều mới `tham_quyen_ban_hanh`.
- Ai ban hành công điện ở từng cấp: chưa có nguồn (honest-null); Phụ lục III chỉ nói chung "cơ quan, tổ chức hoặc chức danh nhà nước". Ma trận không đổi (340 ca).
