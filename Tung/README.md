# Tung — đọc từ đây

**Làm tiếp:** [Tung_15 — tách tám node và kiểm dây/gá cuối](Tung_15_Tach_node_va_kiem_day_cuoi.md).
LượtTXbuffer đã kiểm đạt pilot gần100 Hz; chưa cần nạpcode mới.

**Bước hiện hành:** [Tung_14 — thử TX buffer](Tung_14_Thu_TX_buffer_UART.md).
BàiTung_13 đã có kết quả thật được đối chiếu; không cần chạy lại từ đầu.

**Làm ngay:** [Tung_13 — đo thời gian SPI/UART](Tung_13_Do_thoi_gian_SPI_UART.md).
Mã mới đã kiểm host; cần nạp đúng env tám node rồi thu hai lượt 30 s trên bo trắng.
Chưa thay dây hoặc làm bias trong bài này.

**Điểm tiếp tục hiện hành:** [Tung_12 — bàn giao và bước tiếp](Tung_12_Ban_giao_buoc_tiep.md).
Chưa có firmware profiling mới; chưa yêu cầu nạp/đo lại.

**Bản tuần cuối:** [checklist 7 ngày](Tung_10_Checklist_7_ngay_cuoi.md) ·
[spec định lượng v1](Tung_11_Spec_he_thong.md). Ngày 19/12 user báo còn một tuần;
lịch 19–25/12 là giả định làmviệc, chưa phải hạnnộp đượcxác nhận.

**Mốc hiện hành:** [lượt thu tám SPI thật đầu tiên đã đối chiếu](../docs/evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md).
21.946 records/30 s, không CRC/sequence lỗi trong file nhận; nhịp đọc 89–93/s,
gap tới 26 ms. Bước kế là xác định nút thắt SPI/poll/UART, chưa hiệu chuẩn hoặc
nghiệm thu nhịp 100 Hz. Các mốc chưa thu bên dưới là lịch sử.

Cập nhật 18/12/2026. Thư mục này viết cho **bạn đọc hiểu và thực hiện**. Không cần
đọc hết tài liệu kỹ thuật trong docs/ để biết bước tiếp theo.

| Bạn cần gì? | Mở file |
|---|---|
| Biết đã làm đến đâu, làm gì tiếp | [Tung_01_Hien_tai_va_buoc_tiep.md](Tung_01_Hien_tai_va_buoc_tiep.md) |
| **Làm ngay: thu tĩnh tám BMI270** | [Tung_09_Thu_tam_node_SPI.md](Tung_09_Thu_tam_node_SPI.md) |
| Xem lại cách probe khi gắn tám node | [Tung_08_Probe_tam_node.md](Tung_08_Probe_tam_node.md) |
| Xem lại bài đo bốn cặp | [Tung_07_Test_bon_cap_SPI.md](Tung_07_Test_bon_cap_SPI.md) |
| Đo riêng một module nếu chưa chia được dây | [Tung_06_Test_tung_module_SPI.md](Tung_06_Test_tung_module_SPI.md) |
| Đọc lại câu hỏi và lời giải thích đã trao đổi | [Hỏi đáp đồ án](Hoi_dap_do_an/README.md) |
| Tự viết hoặc rà báo cáo theo mẫu của thầy | [Khung LaTeX và checklist](../docs/REPORT_LATEX_GUIDE.md) |
| Hiểu cảm biến, ESP32 và bộ lọc làm gì | [Tung_02_Hieu_he_thong.md](Tung_02_Hieu_he_thong.md) |
| Đọc HTML EKF và các đường biểu đồ | [Tung_03_Doc_HTML_EKF.md](Tung_03_Doc_HTML_EKF.md) |
| Hiểu căn cứ kết luận và các file cần giữ | [Tung_04_Kiem_chung_va_luu_ket_qua.md](Tung_04_Kiem_chung_va_luu_ket_qua.md) |
| Xem vật tư, dây và đế fomex | [Tung_05_Vat_tu_va_de_ga.md](Tung_05_Vat_tu_va_de_ga.md) |

**Đọc file 01 rồi làm file 09.** Đã kiểm riêng tám module, đo bốn cặp và probe 8/8 CS khi gắn chung; chưa thu tám node. Bước mới chỉ được
hướng dẫn mà chưa có report hoặc xác nhận đã làm luôn ghi **chưa thực hiện**.
Mình sẽ cập nhật cả thư mục này và hồ sơ kỹ thuật khi có thông tin/kết quả mới trong
phiên làm việc. Agent vẫn dùng AGENTS.md và docs/ để kiểm nguồn/bằng chứng chi tiết.

Để lấy bản mới khi đang có repo trên máy:

```powershell
git status
git fetch origin
git switch feat/b5-0-spi-one
git pull --ff-only
```

Nếu Git báo thay đổi local/xung đột, giữ công việc và gửi thông báo; không reset --hard.
Nếu chưa có nhánh local và Git không tự bám origin, dùng
`git switch --track origin/feat/b5-0-spi-one`.
Sau pull, mở thư mục **Tung** trong repo bằng VSCode hoặc đọc trực tiếp trên GitHub.
Pull lấy mã/tài liệu mới; không tự chạy phép đo hoặc đổi HTML đã sinh từ lần trước.

