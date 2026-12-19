# EKF sáu trục — offline đã triển khai, tiếp tục tích hợp/đánh giá

**Quyết định cập nhật của người dùng:** mạch tự thiết kế chưa debug nên hiện
không sử dụng được; dùng ESP32-S3 DevKit và module BMI270 cho bản demo. Mạch
riêng để phát triển sau, người dùng tự trao đổi với GVHD, không đặt việc đó
thành điều kiện chặn tiến độ hiện tại. Hệ hiện tại không có từ kế; từ kế và
ứng dụng điện thoại để mở rộng. Giữ chuyển EKF lên ESP32 ở cuối lộ trình sau
khi bản PC chạy đúng với tám node thật; chưa có triển khai hoặc đo tài nguyên MCU.

## Bước cuối triển khai trên ESP32

Giữ mục này trong lộ trình. Trước tiên hoàn tất adapter tám SPI thật → tám trạng thái EKF trên PC → đường cong/live → đối chiếu baseline và tham chiếu. Sau đó profile tải SPI, UART, CPU/RAM, cân nhắc chuyển core lên ESP32 trong ngân sách chu kỳ 10 ms khi ODR 100 Hz; kiểm parity cùng input, thời gian, mất dữ liệu và thời gian chạy trước khi nhận hoàn tất. Việc chuyển MCU không thay thế đánh giá góc/shape. Không chuyển trước chỉ để đổi vị trí tính toán và không tự ghi mục này là đã hoàn thành.

Chốt với người dùng ngày 09/12/2026. Đồ án phải có phần triển khai và đánh giá
EKF (Extended Kalman Filter), giữ complementary hiện có để so sánh. Không chỉ
nhắc Kalman trong báo cáo mà chưa có mã và kết quả. B4.8 ngày 10/12/2026 đã có
core/adapter/bank SYNTHETIC, 129 tests đạt và kết quả offline. Xem
[mô hình](EKF_MODEL.md), [chạy](RUN_EKF_COMPARISON.md), [validation](validation/B4_8_EKF_VALIDATION.json).

## Mục tiêu và phạm vi

Ước lượng hướng bằng gyro và accel, xem xét trạng thái bias gyro và mức bất định.
Thiết kế bộ lọc cho mô hình quay phi tuyến; chốt quy ước quaternion, trạng thái,
phương trình và Jacobian trước khi viết mã. Không dùng ba bộ Kalman góc rời rạc
rồi mặc định đó là bộ ước lượng quay 3D đã được kiểm chứng.

Triển khai offline trên PC trước, tái sử dụng dữ liệu một I²C và mô phỏng có chuẩn.
ESP32 tiếp tục thu/truyền dữ liệu. Chưa yêu cầu chạy EKF trên vi điều khiển.
Không đổi firmware/config/range/ODR chỉ vì thêm bộ lọc trên PC.

## Trình tự và kết quả cần có

- [x] Thiết kế mô hình trạng thái, nhiễu quá trình/đo, khởi tạo covariance và quy ước.
- [x] Triển khai EKF có bias theo từng node/phiên; tránh bù cùng bias hai lần.
- [x] Xử lý accel không phù hợp mô hình trọng lực bằng gates, kèm ca vẫn bị đánh lừa;
  norm gần 1 g không chứng minh đứng yên, không bảo đảm loại hết tịnh tiến.
- [x] Kiểm công thức/Jacobian, tính hữu hạn, chuẩn hóa quaternion, covariance đối xứng
  và không âm trong giới hạn sai số số học; có bài quỹ đạo quay biết trước.
- [x] So sánh gyro-only, complementary và EKF trên cùng dữ liệu, thời gian và điều kiện
  khởi tạo. Không fit/tune trên đoạn chấm để ép bias hoặc góc về 0.
- [x] Dùng mô phỏng có chuẩn cho sai lệch góc; dữ liệu thật thiếu chuẩn chỉ báo
  những đại lượng có thể kiểm như độ phân tán, biến đổi theo thời gian và tính tái lập.
- [x] Kiểm chuyển động, nhiễu, bias và gia tốc tịnh tiến; báo cả trường hợp EKF kém hơn.
- [x] Kiểm mất mẫu/boot/session/epoch; giữ nguyên nguyên tắc không nối qua khoảng mất.
- [x] Mở rộng mỗi node một trạng thái/covariance; kiểm độc lập trước khi nối bộ dựng curve.
- [x] Lưu nhãn backend/cấu hình và số liệu so sánh; cập nhật hướng dẫn, báo cáo, trạng thái.
- [ ] Đánh giá phase lag/latency định lượng; hiện chỉ đồ thị trên cùng timebase.
- [ ] Hiệu chuẩn nhiễu/covariance consistency và đánh giá rộng hơn các ca phát triển.
- [ ] Tích hợp EKF vào viewer live sau khi chốt đánh giá offline, giữ baseline để đối chiếu.
- [ ] Kiểm tích hợp với dữ liệu SPI thật sau khi phần cứng hoạt động.

Hoàn tất phần EKF khi có mã chạy được, kiểm thử phù hợp, kết quả so sánh tái lập
và mô tả đúng giới hạn. Hiệu quả thực tế phải dựa vào kết quả; không đảm bảo mọi
trường hợp đều tốt hơn baseline.

## Giới hạn giữ nguyên

Accel/gyro sáu trục không cung cấp chuẩn yaw tuyệt đối. EKF không tự tạo tham chiếu
heading, đo khoảng cách, xác định vị trí từ IMU hoặc sửa xô dịch giữa da và module.
Common heading, hướng gá và 7 khoảng cách thật vẫn là các bước riêng.
104 host tests ở B4.7.2 là kết quả trước EKF; không ghi thành bằng chứng EKF.

B4.7.2 mới vẫn chờ người dùng gửi summary/xác nhận preview. Cập nhật yêu cầu EKF
không thay trạng thái phép thử đó và không yêu cầu lặp bài X/Y đã làm.

## Ghi chú cho agent báo cáo

Có thể viết cơ sở lý thuyết, triển khai offline và kết quả mô phỏng B4.8 theo validation.
Phần live/SPI/độ đúng thật vẫn đang thực hiện; không nâng mô phỏng thành thực nghiệm 8 node.
Phân biệt dự kiến, mô phỏng và dữ liệu phần cứng; không tự điền số liệu.
