# Nhật ký kiểm — đọc trước khi yêu cầu đo lại

## Quy ước bằng chứng

- **Reported:** người dùng xác nhận, chưa đủ raw đối chiếu.
- **Host/mock:** kiểm phần mềm; không là dữ liệu đo bo thật.
- **Reviewed hardware run:** đủ tệp người dùng thu, được giải mã/đối chiếu độc lập.
- PASS luôn gắn phạm vi, không đồng nghĩa đồ án hoàn thành.

## Những phần nền đã làm trước repo

| Phần | Trạng thái | Giới hạn / hành động |
|---|---|---|
| Khởi tạo/nạp BMI270,6trục/đơn vị | Đã chạy trên1I²C | Giữ Bosch core/config baseline |
| Xác định±X/Y/Z | Người dùng đã xác nhận | Chưa bộ hiệu chuẩn định lượng6mặt |
| Bias60s + verify60s độc lập | Đã chạy theo phiên | Không dùng bias hằng cho module/boot mới |
| Static60s và bản ghi10phút | Đã phân tích | Phút đầu10phút có userchạm; không coi toàn bộ là static sạch |
| Gyro/tiltX-Y, quaternion/replay/live1node | Chức năng pilot đã chạy | Chưa yaw tuyệt đối/latency chuẩn/angle accuracy đầy đủ |
| GócX repeat03/04/05 | Đã đánh giá3lượt sơ bộ | Gá cũL16,2/H5,9; mean21,6835°,SD0,3947°; không tự dùng lại kích thước |
| GócY01/02/04 | Đã đánh giá3lượt sơ bộ | Gá cũL10,8/H5,9; mean33,9880°,SD0,8867°;Y03rơi, chỉchẩnđoán |
| B5môphỏng8node | User đã xem hết chức năng | Synthetic thẳng/C/S/3D, không thay8node thật |
| B4.3protocoldemo | User gửi PASS đúngcounts | Synthetic:200clean;195acceptedfaults,1CRC,1oversized,1EOF,1N3invalid |

Chi tiết/source links cũ trong [archive](archive/LO_TRINH_TUNG_CHECKLIST_v1_32.md).
Không yêu cầu lặp lại X/Y hoặc sáu tư thế cầm tay chỉ vì đổi chỗ lưu code.

## B4.4 V1 — lỗi thật đã xử lý

User build/nạp/chạy V1: bias/verify đi qua; chỉ1gói rồi no_data, start128828612,
end128837016µs (chỉ8404µs), CRC/read/tx0theolog. Chưa đủ4fileV1 để kiểm byte độc lập.
Đã tái hiện với mockI²Ccóthờigian: loop-startnow cũ hơn last_fresh làm uint64underflow.
V2 dùng nowUs sauI/O+guard. Giữ QC, không tăng timeout để che lỗi.
Xem [chi tiết sửa](archive/V2_TIMEOUT_FIX.md).

## B4.4 V2 — reviewed hardware run crc_i2c_02

- 07/12/2026, đủ CSV/serial.bin/metadata/events.jsonl; nguồn/hashes trong evidence.
- 5933rawN0 +41531OFFLINE rows=47464CSV;134events/6067acceptedpackets.
- Mọi raw/status/counter/time/unit và event payload khớp binary; frame0…5932/read1…5933.
- run_endduration60,000962s; readspan59,991852s;98,880095reads/s;0read/tx/CRC trongrun.
- 93COBSreject đều trướcREADY; không là lỗi của đoạn ghi60s.
- Mean gyro raw đoạn thứ ba sau trừ bias[-.003158,-.007119,+.001178]deg/s;
  không fit lại. Calibrationraw không log nên chỉ kiểm được summaryCRC của bias/verify.
- Normmean1,008798920g, cótransientngắn; chưa noise-lab/angletruth.
- **PASS một phiên thường**, chưa fault/recovery/lâu dài. SDreadinterval320,233µs còn mở.

## Host/software

- V2:18raw-protocol+18live/session/actualmain-mock tests đã qua trước starter.
- Regression I²C mock150µs status/750µs data: V1tái hiện1frame/no_data;
  V2mock60s6000record/span59,9902s/duration; genuine starvation vẫn timeout>1s.
- Kiểm sau tổ chức thư mục sẽ ghi ở docs/validation/REPO_LAYOUT_VALIDATION.json.
  Source firmware/runtime được giữ nguyên; chỉ điều chỉnh đường dẫn test/demo.
- Host g++ với realBoschheaders nhưng mockArduino/Wire/Boschcalls không thay ESP32 build/flash.

## Chờ thực hiện

- [ ] B4.5 dừng/reset/ngắt/kết nối lại trên bo.
- [ ] SPI1→2→8, nguồn/dây/CS/mapping và thông lượng thực.
- [ ] Heading/gá chung,7khoảng cách, curve thật có chuẩn đối chiếu.
- [ ] EKF offline so baseline trên cùng raw và chuẩn, tách tuning/test.

Sau mỗi lần thử thêm mục có: mục đích → cấu hình/commit → thao tác → dữ liệu/hash →
kết quả → giới hạn → bước tiếp. Không chỉ ghi “PASS” thiếu bằng chứng.
