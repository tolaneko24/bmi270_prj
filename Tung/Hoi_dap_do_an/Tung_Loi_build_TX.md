# Tung — lỗi TX ở firmware tám node

**Hỏi:** Đổi sang esp32s3_spi_eight nhưng dòng 213 báo lỗi là sao?

**Trả lời:** Arduino có tên TX để chỉ chân phát UART. Firmware cũng đặt tên
một mã lỗi là TX nên compiler không biết dùng tên nào. Đã đổi mã lỗi thành
TX_ERROR; giữ nguyên giá trị truyền, chân cắm và tốc độ.

Build FAILED nghĩa là firmware mới chưa được tạo thành công và chưa được
nạp qua lần đó. Firmware cũ trên ESP32 có thể vẫn chạy, nên script tám node
chờ START sẽ không có dữ liệu. Không dùng lỗi build này để kết luận IMU hỏng.

Lấy code mới, Upload env esp32s3_spi_eight, đợi SUCCESS rồi thu vào thư mục
mới. Xem [hướng dẫn đầy đủ](../Tung_09_Thu_tam_node_SPI.md).
