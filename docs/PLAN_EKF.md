# EKF sáu trục — yêu cầu bắt buộc, chưa triển khai

Chốt với người dùng ngày 09/12/2026. Đồ án phải có phần triển khai và đánh giá
EKF (Extended Kalman Filter), giữ complementary hiện có để so sánh. Không chỉ
nhắc Kalman trong báo cáo mà chưa có mã và kết quả. Hiện chưa có EKF trong repo.

## Mục tiêu và phạm vi

Ước lượng hướng bằng gyro và accel, xem xét trạng thái bias gyro và mức bất định.
Thiết kế bộ lọc cho mô hình quay phi tuyến; chốt quy ước quaternion, trạng thái,
phương trình và Jacobian trước khi viết mã. Không dùng ba bộ Kalman góc rời rạc
rồi mặc định đó là bộ ước lượng quay 3D đã được kiểm chứng.

Triển khai offline trên PC trước, tái sử dụng dữ liệu một I²C và mô phỏng có chuẩn.
ESP32 tiếp tục thu/truyền dữ liệu. Chưa yêu cầu chạy EKF trên vi điều khiển.
Không đổi firmware/config/range/ODR chỉ vì thêm bộ lọc trên PC.

## Trình tự và kết quả cần có

- [ ] Thiết kế mô hình trạng thái, nhiễu quá trình/đo, khởi tạo covariance và quy ước.
- [ ] Triển khai EKF có bias theo từng node/phiên; tránh bù cùng bias hai lần.
- [ ] Xử lý accel không phù hợp mô hình trọng lực; norm gần 1 g không chứng minh đứng yên.
- [ ] Kiểm công thức/Jacobian, tính hữu hạn, chuẩn hóa quaternion, covariance đối xứng
  và không âm trong giới hạn sai số số học; có bài quỹ đạo quay biết trước.
- [ ] So sánh gyro-only, complementary và EKF trên cùng dữ liệu, thời gian và điều kiện
  khởi tạo. Không fit/tune trên đoạn chấm để ép bias hoặc góc về 0.
- [ ] Dùng mô phỏng có chuẩn cho sai lệch góc/độ trễ; dữ liệu thật thiếu chuẩn chỉ báo
  những đại lượng có thể kiểm như độ phân tán, biến đổi theo thời gian và tính tái lập.
- [ ] Kiểm chuyển động, nhiễu, bias và gia tốc tịnh tiến; báo cả trường hợp EKF kém hơn.
- [ ] Kiểm mất mẫu/boot/session/epoch; giữ nguyên nguyên tắc không nối qua khoảng mất.
- [ ] Mở rộng mỗi node một trạng thái/covariance; kiểm độc lập trước khi nối bộ dựng curve.
- [ ] Lưu nhãn backend/cấu hình và số liệu so sánh; cập nhật hướng dẫn, báo cáo, trạng thái.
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

Có thể viết cơ sở lý thuyết và phương pháp EKF với nguồn kiểm chứng. Phần triển khai/
thực nghiệm ghi đang thực hiện cho tới khi có mã và kết quả được bàn giao.
Phân biệt dự kiến, mô phỏng và dữ liệu phần cứng; không tự điền số liệu.
