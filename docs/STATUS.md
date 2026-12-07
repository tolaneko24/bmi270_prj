# Trạng thái hiện tại — 07/12/2026

## Đích và phần cứng

- Đã chốt với giảng viên: **8 node thật**, đã chốt **SPI** cho bản cuối.
- Hiện thực tế: 1 BMI270 I²C + ESP32-S3 DevKitC-1 N16R8; chưa nhận hàng SPI.
- Lịch nhận được người dùng báo khoảng một tuần sau 07/12, chưa là cam kết giao hàng.
- Nộp cuối12/2026, bảo vệ giữa01/2027; chưa xác nhận ngày chính thức.

## Mốc hiện hành

**B4.4 V2 đạt kiểm truyền một node trong phiên thường crc_i2c_02.**

| Bằng chứng | Kết quả |
|---|---|
| Cấu hình | I²C GPIO8/9,0x68,100kHz;ODR100Hz;±4g/±500dps |
| Firmware | bmi270_crc_i2c_one_v2 |
| Liên kết PC | Serial cấu hình460800; upload115200 |
| Phiên đã kiểm | 5933N0,47464CSV,134events; CRC/read/tx lỗi0trongrun |
| Thời gian | run60,000962s; readspan59,991852s;98,880095reads/s |
| Các node còn lại | N1…N7 OFFLINE, không dùng giá trị giả |
| Lỗi V1 | Timeout uint64 tràn, đã sửa V2 và thêm timing regression |

Đối chiếu đủ4file độc lập bằng COBS/struct/zlib, CSV/metadata/events/units khớp.
Chi tiết: [báo cáo](evidence/B4_4_CRC_I2C_02_REPORT.md),
[kết quả máy đọc](evidence/crc_i2c_02_independent_review.json).

## B4.5.1 — Ctrl+C đã kiểm trên dữ liệu bo

`recovery_cancel_01`: đủ4file, status cancelled/error operator_interrupt đúng.
271frame N0/2168CSV, readspan2,72884s, frame0…270/read1…271 liên tục.
403góihoànchỉnh(132event) đềuCRCđạt; CSV/event/metadata/unitkhớp binary.
Cuối raw còn98byte không có delimiter: metadata truncated_eof=1 khớp;
không đưa phần này thành số đo hoặc khẳng định CRC của phần chưa đủ.
Đạt kiểm hủy và lưu phần dữ liệu đã nhận, không phải phiên60s complete.
Không có run_end/STOPack nên chưa chứng minh firmware đã vềIDLE.
Xem [báo cáo](evidence/B4_5_CANCEL_01_REPORT.md).

## Bước tiếp: B4.5.2 — reset ESP32 trong lúc RECORDING

1. Theo [hướng dẫn recovery](RUN_RECOVERY.md), dùng recovery_reset_01, một lần nhấn RST/EN.
2. Không Ctrl+C hoặc rút cáp cùng lượt reset. Logger phải tự báo gián đoạn và giữ file.
3. Sau khi kiểm bộ file reset, thử mấtUSB rồi phiên kết nối lại bình thường riêng.
4. Sau thử lỗi và chạy lại thường, ghép lại phần ước lượng hướng với transport.
5. Khi SPI về, kiểm1SPI→2SPI→8SPI; căn heading/gá/bias riêng, đo timing và curve.

## Repo đã kết nối

Đã đọc trực tiếp tolaneko24/bmi270_prj; main và feat/b4-5-recovery cùng ở baseline
b081b186ecf203fc6f3d8fda277822be86ee975c trước cập nhật kết quả này.
Làm việc tiếp trên feat/b4-5-recovery. Chỉ bổ sung phân tích/docs/evidence,
không đổi firmware/logger/Bosch/config; không cần nạp lại vì cập nhật tài liệu.
Raw không commit; giữ ở data/ và nguồn đính kèm ghi trong báo cáo.

## Chưa đạt / không được bỏ qua

- Reset/ngắt/kết nối lại, STOPack sauCtrl+C, reliability dài hạn, 8nodeSPI chưa kiểm.
- Read-intervalSD≈320,233µs chưa đạt mốc<200µs; chưa quy nguồn jitter.
- Không suy ADC completeness, yaw tuyệt đối, synchronization8 hoặc độ đúng curve từ CRC PASS.
- X/Y chỉ pilot bằng gá tự làm; chưa scale/misalignment/temp calibration định lượng.
- EKF offline comparison chưa triển khai; chưa chứng minh bộ lọc sửa được xô dịch da/gá.
- Chưa chuẩn heading/mounting chung và chưa đo7khoảng cách cho mô hình8node.

Raw và source ZIP cũ có thể truy từ bản bàn giao archive và nguồn evidence. README/STATUS
không tự cấp quyền đọc các liên kết private bên ngoài cho agent khác; cần người dùng cấp nguồn.

