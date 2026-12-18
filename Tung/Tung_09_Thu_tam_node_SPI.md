# Tung — thu 30 giây từ tám BMI270 qua SPI

**Đã đối chiếu lượt mới:** đủ tám node, 21.946 records/30 s; ba file khớp,
không lỗi CRC/sequence trong dữ liệu nhận. Nhịp đọc chưa đều 100 Hz.
Hướng dẫn dưới đây để tái lập khi cần; **hiện chưa cần chạy lại**.
Bước kế là kiểm thời gian SPI/poll/UART, rồi mới bias tám node cùng phiên.

**Cập nhật 19/12:** bản trước lỗi Build `TX is ambiguous`. Đã đổi tên lỗi
trong code thành TX_ERROR; không thay dây. Bạn đã thử capture nhưng chưa có
START/mẫu nào. Lấy bản mới rồi build/upload lại theo lệnh dưới; chỉ đo sau
SUCCESS. Đổi tên output thành `spi8_static_02` để giữ lượt lỗi 01.

**Đã làm:** gắn cả tám và chạy probe; log 8/8 CS OK. Bạn đo 3V3–GND trên bo,
không thấy sụt áp lúc tiền kiểm. Giữ nguyên dây và để trống INT1/INT2/SCX/SDX.

**Bài mới kiểm gì?** ESP32 lần lượt chọn từng cảm biến, đọc accel/gyro, rồi
gửi chung về PC ở 250000 baud. Phiên 30 giây cho biết mỗi node gửi được bao
nhiêu bản ghi, bao lâu giữa hai lần đọc và có lỗi truyền hay không. Chưa đo
độ chính xác góc hoặc độ đồng bộ ADC. Không cần xoay hay giữ bằng tay.

Từ thư mục gốc repo trong PowerShell (đóng tất cả Serial Monitor đang dùng COM5):

```powershell
git status --short
git switch feat/b5-0-spi-one
git pull --ff-only

$port = 'COM5'
$pio = "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe"
& $pio run -e esp32s3_spi_eight -t upload --upload-port $port
```

Nếu PowerShell không tìm thấy file đó, dùng **PlatformIO: New Terminal** trong
VS Code và chạy `pio run -e esp32s3_spi_eight -t upload --upload-port COM5`.
Kiểm tra Upload báo `esp32s3_spi_eight SUCCESS`, vì nút mặc định của repo
có thể chọn môi trường **pair**. Chỉ chạy bước sau khi Upload đã thành công.

```powershell
py -m pip install -r requirements.txt
py .\capture_spi_eight.py --port COM5 --out .\data\spi8_static_02
```

Khi thấy `DANG GHI 30 s`, giữ cả tám node nằm yên đến `SAVED`. Nếu đo nguồn,
đặt que đo chắc ở VCC/GND của module xa nhất trước khi bắt đầu; ghi số V lúc
trước và trong khi thu. Đừng chỉnh dây hoặc di chuyển bo trong lúc thu để đo.

`status: complete` nghĩa là đủ tám node và qua các kiểm tra của logger. Dự kiến
xấp xỉ 3.000 lượt đọc mỗi node nếu thực chạy gần 100 Hz; không ép đúng 3.000.
80–120 lượt đọc/s là dải sàng lọc của pilot; gửi báo cáo để xem nhịp thực tế và
các khoảng hở. Nếu `failed`, giữ nguyên thư mục và gửi cả báo cáo lỗi.

```powershell
Compress-Archive -Path .\data\spi8_static_02 -DestinationPath .\data\spi8_static_02.zip
```

Gửi ZIP (gồm `serial.bin`, `samples.csv`, `report.json`) và số V nếu đã đo.
Nếu đo lại tiếp, đổi hậu tố `02` thành `03` ở cả lệnh đo và lệnh nén. Không đưa raw
lên Git. Bước sau khi đối chiếu file: kiểm tác động riêng từng node để xác
nhận nhãn/vị trí và lập quy trình bias cho phiên tám node.

