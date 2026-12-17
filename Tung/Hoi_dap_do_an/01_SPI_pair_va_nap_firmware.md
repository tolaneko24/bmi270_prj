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

Có. Sau khi nạp bản hỗ trợ probe, chỉ nối một module đã biết hoạt động và
gõ `PROBE,7` trong Serial Monitor; lệnh không phải khởi tạo GPIO5 trước như
bài cặp 13. Có thể đối chứng bằng `PROBE,5` sau khi chỉ đổi sợi CS.
Nếu 7 OK và 5 FAIL thì lỗi đi theo đường GPIO5 trong cách đấu đó. Kết quả
chưa phân biệt được giữa lỏng dây/header, đường qua bo test và chân ESP32.

## Menu Serial Monitor chỉ có tới 250000: có cần đúng 460800 không?

Firmware bài cặp V3 đặt Serial ở 460800 và logger Python mở COM ở cùng mức.
Để gửi lệnh `PROBE`, monitor cần khớp baud firmware; chọn 250000 trong
menu không tự đổi tốc độ trên ESP32. Nếu menu không liệt kê 460800, đóng
monitor cũ và dùng Terminal PlatformIO:

```powershell
pio device monitor --port COM5 --baud 460800 --echo --eol LF
```

Nếu lệnh báo không đặt được baud, giữ nguyên log lỗi để xác định giới hạn.
Khi cần giảm tốc độ thật, đổi đồng bộ firmware, cấu hình Monitor và logger
rồi nạp lại. Phép thử GPIO chỉ gửi vài dòng, không cần băng thông cao.
Tốc độ Upload là tùy chọn khác với tốc độ Serial Monitor.
