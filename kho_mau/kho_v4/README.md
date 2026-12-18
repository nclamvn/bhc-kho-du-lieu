# Kho văn bản v4 (bản dùng dựng bộ đề VBHC-Bench)

6.294 văn bản hành chính công khai của Chính phủ và ba tỉnh (Thái Nguyên, Hưng Yên, Quảng Trị), toàn văn đã bóc chữ và che thông tin cá nhân của người dân bằng máy. Thay đổi so với v3 và cách kiểm: `docs/thay_doi_v4.md`. Mô tả dữ liệu: `docs/data_card_v2.md`. Giấy phép và cách ghi nguồn: `LICENSE-DATA.md`.

| Tệp | Nội dung |
| --- | --- |
| `toan_van_v4.jsonl.xz.phan00`–`phan02` | Toàn văn, một văn bản một dòng, cắt ba phần cho dễ tải |
| `chi_muc_van_ban_v4.csv.xz` | Chỉ mục văn bản (số ký hiệu, ngày, trích yếu, loại, cơ quan) |
| `doi_chieu_toan_van_v4.csv` | Kết quả đối chiếu toàn văn với chỉ mục, từng văn bản |
| `loai_bo_v4.csv` | 150 văn bản bị loại và lý do |
| `can_nguoi_xem_v4.csv` | 1.212 điểm máy đề nghị người xem lại |
| `SHA256SUMS` | Mã băm từng tệp |

Ghép và giải nén:

```bash
cd kho_v4
sha256sum -c SHA256SUMS        # trên macOS: shasum -a 256 -c SHA256SUMS
cat toan_van_v4.jsonl.xz.phan00 toan_van_v4.jsonl.xz.phan01 toan_van_v4.jsonl.xz.phan02 | xz -d > toan_van_v4.jsonl
xz -dk chi_muc_van_ban_v4.csv.xz
```

SHA-256 của `toan_van_v4.jsonl` sau khi ghép: `3fb55ad27efb593d0913e59e7eb9b99cfa7c64d5a0f332723c87c17f04b7596d`.

Dựng lại bộ đề từ toàn văn (ra đúng từng byte như `m3/`):

```bash
VBHC_TOAN_VAN=kho_v4/toan_van_v4.jsonl python3 scripts/m3_dung_bo.py
```

## Thông tin cá nhân

Đã che bằng máy họ tên, số điện thoại, số định danh, địa chỉ của người dân; tên cán bộ khi đi liền chức vụ thì giữ (xem `docs/thay_doi_v4.md`). **Chưa có người thật kiểm**; lượt kiểm 100 mẫu do chuyên gia mô phỏng (AI) làm.

Quét lại trước khi đưa vào kho (07/12/2026), trong trường văn bản: 16 chuỗi có dạng số điện thoại và 4 dãy 12 chữ số. Đọc từng chỗ: phần lớn là chữ OCR nhiễu hoặc số trong bảng biểu; 3 là mã số doanh nghiệp, giấy chứng nhận đầu tư; 3 là số điện thoại của cơ quan hoặc người phát ngôn của cơ quan in trong văn bản công khai. Không thấy số của người dân. Gói bản chụp nguyên trang nguồn (`goi_snap_v4`) không đưa vào kho vì chưa qua bước che.

Thấy thông tin cá nhân của người dân còn sót, xin mở một issue và chỉ ghi `docid`, không dán lại thông tin đó.

## Bản vá 08/12/2026: che ngày sinh trong bảng nhân sự

Phép thử cài thông tin cá nhân giả (`scripts/thu_rang_pii.py`) cho thấy bộ che của kho bỏ lọt một số cách viết. Quét lại kho bằng lớp bổ sung (`scripts/che_bo_sung.py`) tìm thấy 7 văn bản có ngày sinh đứng cạnh họ tên trong bảng (kết quả bầu cử, danh sách ứng cử, danh sách đoàn đại biểu). Bản này thay 35 ngày sinh đó bằng `[NGÀY SINH]`. Không văn bản nào trong 7 văn bản thuộc bộ đề, và bộ đề dựng lại từ kho vẫn ra đúng từng byte như `m3/`.

SHA-256 của bản trước (còn trong lịch sử Git): `18204cdc50f74a916086d2191e72b4408ae990c12c4e21a274fef742760d99ac`.

Bản vá thứ hai (08/12/2026, đầu mối quyết che biển số): thay 32 biển số xe trong 18 văn bản (công điện về tai nạn giao thông) bằng `[BIỂN SỐ]`. SHA-256 trước bản vá này: `650ad29d6cae45cd35f7858c285a948017a6f0468acfebe966f9dfd5a30edaf7`. Bốn mục của bộ đề `m3/` (T1-0036, T1-0037, T2-0070, T3-0116) và một mục của `m12/` đổi theo, dựng lại từ kho đã vá.

Bản vá thứ ba (08/12/2026): che họ tên một người khiếu nại trong trích yếu và thân văn bản tn-73655 (bộ che bỏ lọt vì trước tên không có "ông/bà"); cùng chỗ trong chỉ mục văn bản, `m3/test_de.jsonl` (một đề T2), `m12/`. SHA-256 trước bản vá này: `70d4b02b9a25359caed887258f87ad87e66c5ebad65dbf93373ae65fc3ef7224`.

Chưa xử lý: 2 số di động in cạnh tên cơ quan (đầu mối liên hệ công vụ, giữ theo chính sách che số của người dân); 13 mã số doanh nghiệp bị che nhầm thành `[SĐT]`. Danh sách: `ket_qua/thu_rang/pii_quet_kho_v4.json`.
