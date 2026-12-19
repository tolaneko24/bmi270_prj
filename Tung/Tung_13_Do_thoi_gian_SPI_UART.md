# Tung — tìm nguyên nhân nhịp đọc tám BMI270 chưa đều

## Kiểm gì và mong đợi gì?

Lượt trước đã thu đủ tám node, không CRC/sequence lỗi trong file nhận,
nhưng chỉ 89–93 lượt/s và có gap 26 ms. Bài này đo thời gian đọc STATUS, đọc sensor,
vòng quét, encode, chờ hàm gửi UART và delay. Chưa kết luận UART/SPI/GPIO là nguyên nhân.

Giữ cả tám trên bo trắng, dây/ngõ nguồn như lượt cũ; không xoay/chạm bo khi thu.
Mỗi lượt 30 s, không lấy bias. Chạy hai lượt cùng bản firmware để đánh giá ảnh hưởng
của profiling. Không đổi dây, baud hoặc INT1 trong phép đối chứng.

## Cập nhật và nạp

Đóng Serial Monitor. Mở PowerShell ở thư mục repo.
Lệnh stash chỉ giữ lại chỉnh sửa ở src/spi_eight.cpp (ví dụ Reason::TX bạn tự sửa);
không tự áp lại bản đó lên firmware mới. Không cần stash/pop dữ liệu đo.

```powershell
git status --short
git stash push -m "tung-before-spi8-timing" -- src/spi_eight.cpp
git switch feat/b5-0-spi-one
git pull --ff-only

$pio = "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe"
& $pio run -e esp32s3_spi_eight -t upload --upload-port COM5
```

Chỉ chạy tiếp khi Upload báo esp32s3_spi_eight SUCCESS. Nếu đường dẫn pio không có,
mở PlatformIO: New Terminal, dùng:
`pio run -e esp32s3_spi_eight -t upload --upload-port COM5`.

## Hai lượt thu

```powershell
py -m pip install -r requirements.txt
py .\capture_spi_eight.py --port COM5 --out .\data\spi8_control_01
py .\capture_spi_eight.py --port COM5 --profile --out .\data\spi8_timing_01
```

Mỗi lượt có DANG KHOI TAO, sau đó DANG GHI 30 s; chỉ tính giai đoạn đo sau dòng
DANG GHI. Lượt thứ hai thêm +TIMING. Giữ yên tới SAVED. Chạy xong thứ nhất mới
chạy thứ hai; script tự đóng/mở serial. Không cần Serial Monitor song song.
Nếu thư mục đã có, đổi hậu tố 01→02 ở cả tên control/timing và lệnh nén.

```powershell
Compress-Archive -Path .\data\spi8_control_01, .\data\spi8_timing_01 -DestinationPath .\data\spi8_timing_compare_01.zip
```

Gửi ZIP, mỗi thư mục có serial.bin, samples.csv, report.json. Nếu failed cũng giữ
đủ file và gửi; không tự thay ngưỡng. Tệp binary là nhị phân nên mở dạng text
không đọc được là bình thường.

## Đọc nhanh report

Lượt thường: như bài trước, có timing rỗng.
Lượt profiling: report.timing chứa mean_us, max_us, calls, total_us:
- status_N0…N7: hàm đọc STATUS, gồm chi phí API/driver.
- sensor_burst_N0…N7: hàm lấy mẫu Bosch, gồm SPI/API và parse.
- node_service_N0…N7: xử lý node, gồm STATUS, đọc sensor nếu sẵn và flush nếu có.
- scan: quét tám node. node_service nằm trong scan.
- loop_delay: thời gian thực tế của delay(1), gồm thời gian chờ lập lịch.
- encode: tạo khung/CRC/COBS trước Serial.write.
- serial_write: thời gian gọi Serial.write; có thể gồm chờ chỗ trong bộ đệm,
  không phải thời gian toàn bộ byte tới PC/render.

mean/max lớn ở vùng nào chỉ ra phần cần điều tra tiếp. Không cộng mọi mục vì có
phần lồng nhau. Không dùng wall-time này để nhận CPU utilization hay đồng bộ ADC.
Firmware chỉ gửi28 bảng timing sau khi dừng lấy mẫu và flush dữ liệu; không in
thống kê liên tục trong giai đoạn thu.

Kết quả mong đợi: hai bộ file đối chiếu được, đủ 28 metric ở lượt profiling và
có số định lượng để chọn phần cần sửa. Không bắt bài này phải đẹp hơn lượt trước.
Sau khi audit mới sửa nút thắt rồi chuyển sang dải/gá cuối.
