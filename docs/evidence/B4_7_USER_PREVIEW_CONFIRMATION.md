# B4.7.1 — xác nhận chạy trên PC, 08/12/2026

Người dùng cung cấp hai summary và xác nhận đã xem hết giao diện, hoạt động ổn.

| Bộ | Kết quả đối chiếu |
|---|---|
| SYNTHETIC | 12 scene / 174 frame; 167 OK; 3 INSUFFICIENT_NODES; mỗi loại 1 STALE_TIMESTAMPS, READ_SKEW_EXCEEDED, LAYOUT_NOT_READY, MIXED_SOURCE |
| MEASURED một node | 1 frame được chọn sau audit; INSUFFICIENT_NODES; không có đường dựng |

Toàn bộ trường của hai summary khớp output tham chiếu đã sinh, bao gồm
hardware_eight_node_validated=false ở cả hai. Summary chỉ là số tổng hợp:
không thay một kiểm toán lại toàn bộ bundle/renderer trên máy người dùng.
Tương tác/render trên PC do người dùng xác nhận; NodeVM và 88 host tests là mức kiểm
ở môi trường phát triển. Chưa kiểm chứng hệ 8 node vật lý.

Chốt B4.7.1 ở phạm vi phần mềm, chặn dữ liệu không đủ điều kiện và xác nhận giao diện.
Không cần chạy lại hoặc đo thêm cho mốc này. Chưa có dữ liệu 8 SPI thật, hiệu chuẩn
hướng chung/hướng gắn, 7 khoảng cách đo hoặc đánh giá độ đúng đường cong.

Tiếp theo: [chuẩn bị SPI](../NEXT_SPI_CHECKLIST.md), trước tiên cần link/mã/pinout
module SPI đã chọn trước khi chốt GPIO và nguồn.
