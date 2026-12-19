# Tung — thử bộ đệm truyền UART sau khi đã đo timing

**Đã thực hiện và audit:** spi8_txbuf_01 đạt transport/timing pilot,
mean UART write42,67 µs,max 50 µs; nhịp98,97–101,54/s,max gap13,297 ms.
Không yêu cầu lặp bài trên bo trắng; sang [Tung_15](Tung_15_Tach_node_va_kiem_day_cuoi.md).
Các dòng “chưa đo” phía dưới là mốc hướng dẫn trước kết quả này.

## Kết luận và mục đích

Hai lượt trước đủ file, không CRC/sequence lỗi. Chờ Serial.write chiếm 46,37%
window, có lần 9,417 ms; đọc một mẫu sensor khoảng0,288 ms.
Bản thử thêm TX ringbuffer 2048 byte trước Serial.begin; giữ nguyênbaud 250000,
SPI 1 MHz,ODR 100 Hz,range,CS và các gateQC. Chưa có đo thật chứng minh bản này tốt hơn.

Đây là tối ưu phần gửi, không tăng tốc đường dây, không chứng minh đồng bộ ADC.
Có thể giảm thời gian chặn đọc nhưng tăng hàng đợi; cần kiểm cả timing và dữ liệu.

## Thao tác

Giữ nguyên tám module trên bo trắng. Đóng Serial Monitor.
Mở PowerShell tại thư mục repo; stash lưu chỉnh sửa src riêng nếu có,
không cần áp lại phần Reason::TX vào bản mới.

```powershell
git status --short
git stash push -m "tung-before-uart-txbuffer" -- src/spi_eight.cpp
git switch feat/b5-0-spi-one
git pull --ff-only

$pio = "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe"
& $pio run -e esp32s3_spi_eight -t upload --upload-port COM5
```

Chỉ chạy sau khi esp32s3_spi_eight báo Upload SUCCESS:

```powershell
py .\capture_spi_eight.py --port COM5 --profile --out .\data\spi8_txbuf_01
```

Giữ yên từ DANG GHI 30 s +TIMING đến SAVED. Nếu lỗi giữ log/file, không tự đổi gate.
Nếu báo tx_error với 0 mẫu, kiểm khả năng cấu hình TX buffer/UART trước khi đoán
cảm biến lỗi. Bản này dành cho UART0 như env đã đo, không chuyển sang USB CDC.

```powershell
Compress-Archive -Path .\data\spi8_txbuf_01 -DestinationPath .\data\spi8_txbuf_01.zip
```

Gửi ZIP mới gồm raw bin,CSV,JSON. Nếu thư mục đã có, đổi01→02 ở lệnh đo và nén.
Không cần đo lại control/profiling cũ, đã có baseline.

## Kết quả mong đợi

serial_write mean/max/total giảm, nhịp đọc/gap cải thiện, đủ metric và không
phát sinh lỗi CRC/counts hoặc mất dòng. Không nhận đạt 100 Hz chỉ vì report complete;
mình sẽ tính/so file thực tế với baseline. Nếu chưa tốt, giữ số liệu và chuyển
sang bước có ích tiếp theo, không đuổi một chỉ tiêu mãi.

Host 159 tests đã đạt; ESP32 build/upload và đo này vẫn cần người dùng thực hiện.
Sửa số metric trong tài liệu cũ: đúng 28=3×8+4, không 29. File bạn gửi đủ 28.
