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
