# 01 — SPI pair và nạp firmware

## `esp32s3_spi_pair` là gì?

Đây là tên cấu hình PlatformIO để chạy firmware kiểm **hai BMI270 cùng lúc**.
Hai node chia sẻ các dây SPI và dùng hai chân CS riêng. V3 hỗ trợ các cặp
`02/13/46/57`. Logger lấy và kiểm lại bias khi cả hai đứng yên rồi hướng dẫn xoay
lần lượt để kiểm dữ liệu về đúng node.

## `Hard resetting via RTS pin...` và `SUCCESS` nghĩa là gì?

Esptool reset ESP32 qua đường điều khiển RTS để mạch khởi động sau khi nạp.
`esp32s3_spi_pair SUCCESS` trong log Upload nghĩa là PlatformIO báo nạp xong
cấu hình này. Điều đó chưa chứng minh các module đấu đúng hoặc đã đọc được;
để kiểm cần chạy logger và xem report của từng cặp.
[Nguồn: esptool ESP32-S3](https://docs.espressif.com/projects/esptool/en/latest/esp32s3/esptool/advanced-options.html).

## Pull code xong đã nạp firmware chưa?

`git pull` chỉ cập nhật file trên máy. Build dịch mã; Upload đưa firmware lên
ESP32. Nếu PowerShell báo `pio is not recognized`, lệnh PlatformIO chưa chạy;
mở **PlatformIO → New Terminal** trong VS Code rồi chạy lại. Xem
[hướng dẫn lệnh đầy đủ](../Tung_07_Test_bon_cap_SPI.md).

## Cắm hai module chung một bo, không xoay riêng, vì sao report ghi `review`?

Bài test có ba phần: đọc SPI, bias tĩnh và kiểm xoay riêng. Để cả hai nằm yên
vẫn dùng được dữ liệu đọc và bias. Pha xoay cần một module chuyển động trong
khi module còn lại đứng yên, nên lần này chưa thực hiện phần đó. `review`
không có nghĩa là lỗi SPI. Xem [ví dụ cặp 02](../../docs/evidence/B5_1_SPI_PAIR_02_STATIC_REVIEW.md).

## `failed`, `FAILED` và `firmware_failures` nghĩa là gì?

- **`SAVED: … | failed`** từ logger: phiên đo có lỗi hoặc không kết thúc hợp
  lệ. Mở `report.json`, xem `error` trước; nếu là `null`, xem `end.reason`,
  `end.slot` và `firmware_failures`. Ví dụ, `init_failed` là lỗi khởi tạo;
  `no_data` là không có mẫu mới trong thời gian chờ; `stopped` là phiên đã
  dừng. `slot` 0/1 là node đầu/sau trong cặp. Lưu file và xem nguyên nhân
  trước khi quy lỗi cho cảm biến.
- **`firmware_failures: []`** chỉ là danh sách trống: không có dòng lỗi do
  firmware gửi trong log. Vẫn xem `status` và các mục ở trên.
- **`[FAILED]`** sau `pio run`: xem dòng lỗi cụ thể phía trên để biết lỗi
  build hay upload. Dòng tổng kết riêng không đủ để xác định nguyên nhân.
- **`review`**: phiên đã kết thúc hợp lệ nhưng chưa đạt đủ kiểm tra. Ví dụ,
  cặp 02 đặt cùng bo và xoay chung chỉ kiểm được phản ứng khi xoay chung.

## Có thể thử GPIO7 khi GPIO5 bị lỗi trước không?

Có. Trên sơ đồ cũ, thử một module bằng `PROBE,7` đã OK, còn cùng phép
thử trên GPIO5 báo FAIL. Kết quả khoanh vào đường GPIO5 trong cách đấu đó,
chưa phân biệt được lỏng dây/header, bo test hay chân ESP32.
Bản mới đưa CS của N1 sang GPIO8 và giữ GPIO7 cho N3. Dùng `PROBE,8` để thử
đường mới nếu cần; `PROBE,5` ở bản mới không còn được hỗ trợ.

## Menu Serial Monitor chỉ có tới 250000: dùng thế nào?

Bản hiện tại của bài cặp dùng **250000 baud** ở ESP32, PlatformIO Monitor và
logger Python. Pull và Upload lại `esp32s3_spi_pair` một lần; code cũ trên bo
vẫn dùng 460800. Sau khi nạp, chọn 250000 trong menu hoặc chạy:

```powershell
pio device monitor --port COM5 --baud 250000 --echo --eol LF
```

Đây là baud UART; tốc độ Upload và tốc độ lấy mẫu IMU là các thiết lập riêng.
Thử GPIO chỉ cần vài dòng. Mức này dành cho bài cặp, chưa đo hoặc kết luận
đủ cho hệ tám node.

### Mở monitor khi PowerShell không nhận `pio`

Nếu đã nạp firmware và đã cài PySerial để dùng logger, đóng monitor cũ rồi mở
cổng trực tiếp từ PowerShell:

```powershell
py -m serial.tools.miniterm COM5 250000 --echo --eol LF
```

Gõ `PROBE,7` rồi Enter, chờ dòng `CS_PROBE`. Thoát Miniterm theo tổ hợp phím
hiện trên màn hình (mặc định Ctrl+]). Miniterm chỉ mở cổng serial, không thay
PlatformIO để build hoặc nạp firmware.

### Nếu monitor trả về `CS_PROBE,INVALID_GPIO`

Đây là lệnh bị từ chối khi đọc tham số, trước khi truy cập SPI. GPIO7 thuộc
bảng chân được phép thử; chưa kết luận lỗi cảm biến hay chân GPIO từ dòng này.
Thoát Miniterm để nhả COM5, rồi gửi đúng byte ASCII và LF bằng PowerShell:

```powershell
py -c "import serial,time; s=serial.Serial('COM5',250000,timeout=4); time.sleep(2); s.reset_input_buffer(); s.write(b'\nPROBE,7\n'); s.flush(); print(s.read(512).decode('ascii','replace')); s.close()"
```

LF đầu giúp kết thúc dòng cũ nếu còn sót. Xem dòng `CS_PROBE` cuối: GPIO7 OK
hoặc FAIL là kết quả thử; nếu vẫn INVALID_GPIO, giữ toàn bộ output để so với
bản firmware đã nạp.
  
## Có nên probe các chân trước bài cặp không?

Có, nhất là sau khi đổi GPIO hoặc đi lại dây. Cặp 13 hiện dùng GPIO8 và GPIO7;
chạy hai probe đó trước. Khi đã gắn đủ tám module, dùng `PROBE,ALL` một lần
để xem từng chân và tổng OK/FAIL. Bài cặp vẫn cần chạy để kiểm dữ liệu,
bias và chuyển động; probe chỉ xác nhận khởi tạo/đọc cấu hình.
