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

## Giới hạn đã biết

- Bảng lĩnh vực → tên sở trong `cong_viec/j3.py` là bảng nội bộ chưa có claim; J1 nhóm (c) đối chiếu.
- Cổng G2 chỉ bắt số hiệu và ngày; bịa về nghĩa (thêm việc, thêm bối cảnh) do AI kiểm ở J3 bước 4 bắt, theo bài học v8 (QĐ-44 của VBHC).
- Văn bản tổng hợp không dùng để chấm mô hình (luật 2).
