# B4.4 V2 — sửa lỗi kết thúc sau một gói

## Bằng chứng từ phiên người dùng

Người dùng chạy V1: bias và verify qua, một frame N0 OK cùng bảy OFFLINE;
CRC/read/tx không lỗi. `run_end.reason = no_data`, frames_sent=valid_n0_sent=1;
start_us=128828612, end_us=128837016, chênh **8404 µs**, ngắn hơn timeout1s.
Chưa nhận đủ bốn file để xác thực số học/byte toàn phiên; các số này lấy từ log và
mục metadata người dùng dán, không phải kiểm độc lập toàn bộ dữ liệu gốc.

## Nguyên nhân trong code

Ở đầu loop, `now` được lấy trước thao tác I²C. Sau đọc status/data,
`last_fresh` được cập nhật bằng mốc mới hơn. Biểu thức cũ:

```cpp
now - last_fresh > 1000000
```

được tính với uint64_t. Khi last_fresh > now, phép trừ tràn thành số rất lớn,
firmware báo no_data dù vừa nhận dữ liệu tốt. V1 mock không cho clock tiến trong
lời gọi I²C nên bỏ sót tình huống này.

## Sửa trong V2

Lấy lại thời gian **sau I/O** khi kiểm timeout, đồng thời chặn phép trừ ngược:

```cpp
const uint64_t timeout_now = nowUs();
if (phase == RUN && timeout_now >= last_fresh &&
    timeout_now - last_fresh > 1000000)
    stopRun("no_data");
```

Firmware marker và logger yêu cầu cùng phiên bản `bmi270_crc_i2c_one_v2`.
Logger in firmware đã nhận và run_end_reason trực tiếp để dễ chẩn đoán.
Không nới gate QC, không đổi thời lượng, định dạng raw, baud, driver, filter hoặc range.

## Kiểm hồi quy đã thực hiện trên host

- Thêm thời gian I²C mock, ADC tick mock độc lập với thời điểm host đọc.
- Code cũ + mô hình timing mới: tái hiện **một frame, no_data**.
- Code V2 + cùng timing: chạy hết60s, **6000 N0 records, span59,9902s,
  reason=duration**, không read/tx lỗi trong mock.
- Trường hợp mock ngừng cấp dữ liệu mới sau50record: V2 vẫn dừng no_data khi
  quá1s từ lần fresh cuối. Không tắt bỏ cơ chế phát hiện mất dữ liệu.
- 18 raw-protocol +18 live/session/firmware-mock tests qua, không skip.

Tất cả timing/số mẫu hồi quy là giả lập. V2 được host g++ compile với Arduino/Wire/Bosch mocks,
chưa ESP32 toolchain build/flash hoặc đo bo thật trong môi trường này.

## Cách kiểm lại trên bo

Mở full project V2 trong thư mục mới → Build/Upload V2 → đóng monitor → chạy logger V2.
Giữ lại `crc_i2c_01`; ghi lượt mới vào `crc_i2c_02` và gửi bốn file sau SAVED.
Giữ yên cho bias60s+verify60s+ghi60s như trước; không cần H/L và không đổi dây.
Độ chính xác góc/ADC completeness/8node sync vẫn chưa được chứng minh bởi bài này.
