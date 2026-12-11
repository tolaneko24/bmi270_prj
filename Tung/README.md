# Tung — đọc từ đây

Cập nhật 12/12/2026. Thư mục này viết cho **bạn đọc hiểu và thực hiện**. Không cần
đọc hết tài liệu kỹ thuật trong docs/ để biết bước tiếp theo.

| Bạn cần gì? | Mở file |
|---|---|
| Biết đã làm đến đâu, làm gì tiếp | [Tung_01_Hien_tai_va_buoc_tiep.md](Tung_01_Hien_tai_va_buoc_tiep.md) |
| Hiểu cảm biến, ESP32 và bộ lọc làm gì | [Tung_02_Hieu_he_thong.md](Tung_02_Hieu_he_thong.md) |
| Đọc HTML EKF và các đường biểu đồ | [Tung_03_Doc_HTML_EKF.md](Tung_03_Doc_HTML_EKF.md) |
| Hiểu căn cứ kết luận và các file cần giữ | [Tung_04_Kiem_chung_va_luu_ket_qua.md](Tung_04_Kiem_chung_va_luu_ket_qua.md) |
| Xem vật tư, dây và đế fomex | [Tung_05_Vat_tu_va_de_ga.md](Tung_05_Vat_tu_va_de_ga.md) |

**Đọc file01 trước.** Các file còn lại mở khi cần; đây không phải bài kiểm tra kiến thức.
Mình sẽ cập nhật cả thư mục này và hồ sơ kỹ thuật khi có thông tin/kết quả mới trong
phiên làm việc. Agent vẫn dùng AGENTS.md và docs/ để kiểm nguồn/bằng chứng chi tiết.

Để lấy bản mới khi đang có repo trên máy:

```powershell
git status
git switch feat/b4-8-ekf
git pull --ff-only
```

Nếu Git báo thay đổi local/xung đột, giữ công việc và gửi thông báo; không reset --hard.
Sau pull, mở thư mục **Tung** trong repo bằng VSCode hoặc đọc trực tiếp trên GitHub.
Pull lấy mã/tài liệu mới; không tự chạy phép đo hoặc đổi HTML đã sinh từ lần trước.
