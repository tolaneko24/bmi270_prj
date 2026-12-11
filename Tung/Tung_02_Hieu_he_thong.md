# Tung — hiểu hệ thống

## Mỗi phần làm gì?

| Phần | Nhiệm vụ |
|---|---|
| BMI270 | Đo gia tốc ba trục và tốc độ quay ba trục |
| ESP32 | Cấu hình/đọc các module, đánh dấu node và thời gian, đóng gói truyền về PC |
| Python trên PC | Nhận/lưu/kiểm dữ liệu, tính hướng và đường cong |
| HTML | Hiển thị kết quả để xem; bản so sánh EKF hiện tại là kết quả tính offline |

**Luồng dữ liệu:** cảm biến → ESP32 → gói có CRC → PC lưu dữ liệu → bộ lọc tính
hướng → dùng hướng gá/khoảng cách để dựng đường cong → hiển thị.

## Những từ sẽ gặp

- **Accel, ax/ay/az:** gia tốc theo trục cảm biến. Khi đứng yên, tín hiệu chủ yếu là
  trọng lực; nghiêng làm trọng lực phân bố sang các trục. Đơn vị g không phải độ góc.
- **Gyro, gx/gy/gz:** tốc độ quay, đơn vị °/s. Tích lũy tốc độ theo thời gian mới ra góc.
- **Bias:** độ lệch gyro khi lẽ ra tốc độ bằng 0. Trừ bias làm giảm drift, không bảo đảm
  hết trôi vì bias có thể đổi và phép đo còn nhiễu.
- **Roll/pitch/yaw:** cách biểu diễn hướng quay. Trong quy ước hiện tại, roll quanh X,
  pitch quanh Y; yaw là góc hướng. Sáu trục accel/gyro không tự cung cấp hướng Bắc
  hoặc một chuẩn yaw tuyệt đối. Gần pitch ±90° cần thận trọng với biểu diễn góc.
- **Quaternion:** bốn số biểu diễn hướng quay 3D. Không phải bốn cảm biến, cũng không
  phải tọa độ vị trí; phần mềm dùng nó để xử lý hướng quay.
- **CRC:** kiểm tính toàn vẹn gói truyền. CRC đúng không chứng minh góc đo đúng.

## Ba bộ ước lượng hướng

| Bộ lọc | Cách hiểu |
|---|---|
| Chỉ tích phân gyro | Cộng dồn tốc độ quay; độ lệch nhỏ có thể tích lũy thành trôi góc |
| Bộ lọc bù — Complementary | Kết hợp gyro với hướng trọng lực từ accel để hạn chế trôi nghiêng |
| EKF — Kalman mở rộng | Dự báo hướng/bias còn dư và mức bất định; xét xem có nên dùng accel để hiệu chỉnh |

EKF có thể sai khi accel bị nhầm là trọng lực; không mặc định mọi trường hợp đều tốt
hơn bộ lọc bù. Bản live một node cũ đang dùng baseline; thêm EKF offline chưa tự đổi nó.

## Vì sao tám hướng mới dựng được đường cong?

Phần mềm còn cần hướng module so với tiếp tuyến, hướng chung và khoảng cách giữa
các node. Tám cảm biến không tự đo ra bảy khoảng cách đó. Mục tiêu là đường cong
**bề mặt gắn cảm biến**; chưa tự suy ra cột sống/xương bên dưới.

I²C/SPI là cách ESP32 giao tiếp với module. SPI dự kiến dùng chung SCK/MOSI/MISO,
nhưng **mỗi module có CS riêng**. Các tên này không phải số chân GPIO; sơ đồ đấu sẽ chốt riêng.
