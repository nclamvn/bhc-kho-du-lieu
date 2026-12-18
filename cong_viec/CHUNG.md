# Phần chung cho mọi lượt chạy theo lịch (J1, J2, J3)

Lượt chạy theo lịch là một phiên mới, không nhớ gì. Làm đúng thứ tự dưới đây.

## 1. Lấy kho

```bash
cd /home/claude && find . -maxdepth 1 -name '*:*'
[ -d bhc-kho-du-lieu/.git ] || git clone --depth 1 https://github.com/nclamvn/bhc-kho-du-lieu /home/claude/bhc-kho-du-lieu
cd /home/claude/bhc-kho-du-lieu && git pull -q --ff-only
```

Nếu chưa có quyền ghi, gọi công cụ `add_repo` (owner `nclamvn`, repo `bhc-kho-du-lieu`, access `push`) trước khi clone. Đọc `LUAT.md` trước khi làm gì khác.

## 2. Răng trước, việc sau

```bash
python3 so_thuoc_tinh/kiem_so.py --rang && python3 ma_tran/sinh_ma_tran.py --rang && python3 cong/kiem_ban_sinh.py --rang
```

Một răng không cắn thì dừng, không chạy việc, viết báo cáo lỗi (bước 4) và kết thúc.

## 3. Ghi vào kho

```bash
git add -A
git -c user.name="Nguyen Canh Lam" -c user.email="nclamvn@users.noreply.github.com" commit -q -m "<J?> <ngày>: <một dòng kết quả>

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git -c push.negotiate=true push -q origin main
```

Không commit tệp lớn hơn 50 MB. Không xoá tệp cũ (luật 10).

## 4. Báo cáo

```bash
python3 cong_viec/bao_cao.py J? '<dòng JSON tóm tắt mà script của việc in ra>'
```

Rồi tải tệp `bao_cao/<ngày>_J?.md` lên Google Drive, thư mục id `17sdJWk7dL2gWbZtKr2MFzGA9J7r2I60D` ("VBHC kho dữ liệu - báo cáo làm giàu"), bằng công cụ Google Drive `create_file` với `textContent` là nội dung tệp, `contentMimeType` `text/markdown`, tiêu đề `<ngày> <J?>`. Commit tệp báo cáo cùng lượt.

## 5. Khi nào báo người

Chỉ gửi thông báo (SendUserMessage) khi: răng không cắn, nguồn không với tới hai lượt liền, J3 trượt AI kiểm, hoặc kho vượt 1 GB. Lượt bình thường chỉ ghi báo cáo.
