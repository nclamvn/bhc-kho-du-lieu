# Luật bất biến của kho

Mọi lượt chạy, tay hay theo lịch, phải giữ đủ mười luật này. Lượt nào không giữ được một luật thì dừng, không commit, ghi lý do vào báo cáo.

1. **Ba nhãn nguồn gốc, không trộn.** `that` là văn bản thật cào về, `tong_hop` là văn bản máy sinh, `INT` là phân loại nội bộ. Mỗi bản ghi mang đúng một nhãn.
2. **Bộ đề chấm chỉ gồm văn bản thật.** Không bao giờ dùng bản `tong_hop` để chấm hay đo một mô hình.
3. **Thuộc tính phải có dẫn chứng.** Mỗi claim trong `so_thuoc_tinh/claims.jsonl` có đoạn nguyên văn nằm trong bản chụp nguồn, kèm mã băm. Không có nguồn thì chiều đó để trống (honest-null), không tự điền.
4. **Dữ kiện không do máy đặt.** Số hiệu, ngày, hạn, cơ quan, người trong văn bản tổng hợp chỉ lấy từ `du_kien`, mà `du_kien` lấy từ chỉ mục văn bản thật hoặc sổ bộ máy. Thiếu thì để "…". Cổng G2 bắt.
5. **Văn bản tổng hợp là dự thảo.** Số văn bản và ngày ký để trống, người ký là "[Họ và tên]". Không dấu, không chữ ký, không hình con dấu. Không đưa ra ngoài kho như văn bản thật.
6. **Không thông tin cá nhân của người dân.** Văn bản thật được che bằng máy trước khi lưu toàn văn. Văn bản tổng hợp không được có số điện thoại, số định danh, email hay tên người ngoài dữ kiện. Cổng G3 bắt.
7. **Chỉ cào nguồn được phép.** Danh sách ở `cau_hinh.json`. Tôn trọng robots.txt, 1 yêu cầu mỗi giây. Nguồn chặn (403) thì không vượt. Không dùng kho v7 của VBHC, không dùng văn bản của khách.
8. **Cổng fail-loud, có răng.** Mỗi cổng có phép tiêm lỗi chứng minh nó cắn (`--rang`). Răng không cắn thì không chạy lượt sinh. Không nới ngưỡng để qua cổng.
9. **Bản trượt cổng vào cách ly, không sửa tay.** Ca máy thấy không thực tế thì ghi `khong_thuc_te`, không viết bừa. Lý do đi vào `phan_hoi_luat.jsonl` để J1 thêm ràng buộc.
10. **Chỉ nối thêm.** Không sửa hay xoá claim, chỉ mục hay bản tổng hợp cũ. Cần sửa thì thêm bản mới có ghi chú thay thế. Lịch sử Git là sổ kiểm toán.
11. **Miền thuế: không tạo thứ dùng được như hóa đơn thật.** Hóa đơn ảo chỉ ở dạng bản ghi JSON có nhãn `tong_hop`, không bao giờ xuất ra PDF, ảnh hay XML có chữ ký. Mã số thuế ảo phải sai chữ số kiểm tra; không dùng tên doanh nghiệp, cá nhân thật. Xem `mien/thue.md`.
12. **Miền ra soát: đáp án phải tất định.** Bản tiêm lỗi chỉ dùng quan hệ thay thế có trong `kho_mau/so_thay_the.jsonl` (có đoạn nguyên văn và docid). Không có quan hệ thì không tiêm.
13. **Thiếu thì để trống, không điền sẵn (quyết định của chủ kho, 18/12).** Văn bản hành chính nhà nước: bổ sung chỗ trống dễ và an toàn hơn nhiều so với sửa chỗ điền sai. Mọi thông tin cụ thể không có nguồn đủ tin cậy trong `du_kien` hoặc `dau_vao` (tên cơ quan, đơn vị, kể cả đơn vị phối hợp, nơi nhận, đơn vị soạn thảo trong dòng Lưu; tên người; số, ngày, hạn, số liệu, số hiệu) phải để "…". Trong sản phẩm, "…" hiển thị thành chỗ gạch chân để người dùng điền. Bản nào điền sẵn thông tin không có nguồn thì tính BỊA, dù thông tin đó có vẻ đúng. Cái gì không có dữ liệu chuẩn đủ tin cậy thì loại bỏ.
