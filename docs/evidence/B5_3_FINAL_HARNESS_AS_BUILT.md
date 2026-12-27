# B5.3 — thông tin lắp ráp dải cuối, 27/12/2026

**Cập nhật 27/12:** harness_02 trên dải cuối đã audit PASS truyền/nhịp đọc 30 s. Người dùng đo N7 VCC–GND **3,319 V trong lúc ghi dữ liệu**; đây là giá trị DMM do người dùng xác nhận, không phải phép đo ripple. Các giá trị 3,25 V và 3,30 V dưới đây là số báo trước thu, không lấy hiệu với 3,319 V khác thời điểm. [Review](B5_3_SPI8_HARNESS_02_REVIEW.md).

Nguồn: người dùng xác nhận trực tiếp trong hội thoại. USER-REPORTED; chưa có ảnh, raw hoặc report của dải hoàn chỉnh để audit. Không phải verdict PASS.

| Hạng mục | Giá trị/thực hiện do người dùng báo |
|---|---|
| Số node | 8 BMI270 và dây điện đã lắp hoàn chỉnh |
| Đầu tham chiếu | N0 phía khung chậu, N7 phía trên |
| Nguồn tại ESP32 | 3,30 V, cấp nguồn trước thu |
| Nguồn node cuối | 3,25 V, cấp nguồn trước thu |
| Chênh áp tính từ số báo | 0,05 V (xấp xỉ 1,52% của 3,30 V) |
| Khoảng cách các node kế nhau | 6,5 ± 0,1 cm theo báo cáo; cần đối chiếu tâm chip và ghi 7 số riêng khi lập layout |
| Khoảng tâm hai đầu dọc dải | 45,5 cm danh định; nếu cả 7 khoảng trong [6,4;6,6] cm thì tổng trong [44,8;46,2] cm (không phải số đo trực tiếp) |
| Hướng gá đã xác nhận | Cả 8: +Z hướng lên khi nằm phẳng; +Y sensor dọc N0→N7 (khai `tangent_sensor_axes` là +Y cho cả 8) |
| Đế | Fomex, module cố định keo nến |
| Dải | Dây vải khó co giãn, cố định Velcro |

Giá trị 3,25 V nằm trong mục tiêu điện áp kỹ thuật 3,20–3,40 V của prototype ở điều kiện đo được báo; được đo khi đã cấp nguồn, chưa thu dữ liệu đồng thời. Chưa xác minh ripple, sụt áp động, dòng hoặc chất lượng logic SPI. Không coi sai số thực nghiệm vị trí là ±1 mm bằng chỉ báo khoảng cách lắp.

User xác nhận +Z lên và +Y sensor hướng N0→N7 cho cả tám; layout hiện tại hỗ trợ trực tiếp. Trục +X của hệ chung theo chiều +Y sensor. Cần ghi đủ 7 khoảng tâm chip thật, ảnh lắp ráp nếu có. Không thay tên node, dây CS hoặc firmware chỉ từ thông tin lắp ráp.

## Bước tiếp
B5.3 harness 30 s trong [Tung_16](../../Tung/Tung_16_Chay_tuan_tu_he_8_node.md), giữ dải yên, đo nguồn lúc thu và lưu số V vào voltage.txt. Thu đủ 8 node, kiểm CRC/sequence/count, observed read rates 95–105/node/s, p95 gap ≤15 ms, max gap ≤25 ms, không rail/zero-counter. Các ngưỡng là gate pilot đã chốt. Sau PASS → bài 60 s, identity, endurance, layout, demo; nếu FAIL lưu cả dữ liệu và dùng Tung_17. Chưa tiến hành các bước này trên dải hoàn chỉnh theo dữ liệu hiện có.
