# Đối chiếu đề cương và chiều dài dải 8 node — 15/12/2026

Mục tiêu giữ nguyên: một ESP32-S3 thu từ tám BMI270 có dây để dựng đường cong 3D **ước lượng của bề mặt lưng**. Bản đồ án trước mắt là demo trên mô hình có mốc đo ngoài. Kế hoạch nghiên cứu 10 tháng và bản thảo Q2 có phạm vi rộng hơn; biểu mẫu y đức, tên bài báo và các chỉ tiêu trong nguồn không phải kết quả.

| Nội dung | Nguồn ban đầu | Phương án và bằng chứng hiện tại |
|---|---|---|
| Giao tiếp | Kế hoạch §2.3–2.5: ESP-IDF, hai bus SPI chia 4+4 và pod riêng | Đã dùng Arduino/PlatformIO + Bosch SensorAPI; I²C là mốc một node. Cả tám module BMI270 V1.3 đã chạy **từng module riêng** với SPI v2; 16.022 bản ghi, 0 lỗi đọc. Dải gá fomex và bó dây dọc đang chuẩn bị. |
| Bus và thời gian | Kế hoạch §0.2 ghi 100 Hz và mục tiêu lệch dưới 100 µs; §5.1 ghi 200 Hz; TN5 nêu tiêu chí khác | Pilot cấu hình ODR 100 Hz, log ASCII, chưa ghép CRC vào SPI. Thử hai CS riêng rồi mới lên tám node; chốt topology/tốc độ sau khi đo nguồn, lỗi truyền và thời gian đọc. Thời điểm MCU đọc không chứng minh các IMU lấy mẫu đồng thời. |
| Hiệu chỉnh và ước lượng hướng | Kế hoạch §5.2 và TN2 mô tả gyro tĩnh, accel sáu tư thế và phạm vi hiệu chuẩn rộng hơn | N0 đã kiểm bias gyro sơ bộ bằng hai lượt tĩnh 20 s; chưa có bias N1…N7 và chưa có hiệu chỉnh trục gá sau lắp. EKF đã chạy offline; chưa chạy live trên tám node. Accel + gyro không cung cấp tham chiếu yaw tuyệt đối. |
| Dựng và kiểm chứng | Kế hoạch §5.5 đề xuất cung cong và Hermite; TN6 kiểm trên mô hình có tham chiếu, các bước sau có phạm vi nghiên cứu trên người | Baseline hiện lấy hướng tiếp tuyến tại từng gá và tích phân hình thang; đã thử với dữ liệu mô phỏng. Chưa có đường cong thật từ tám node. Bước thực nghiệm là so với hình học độc lập trên mô hình thẳng/C/S; thêm mô hình không đồng phẳng nếu muốn kiểm đúng nghĩa 3D. |

**Không sao chép GPIO35–37** từ bảng SPI3 trong đề cương: các chân này không khả dụng trên biến thể DevKitC-1 dùng module có Octal PSRAM như N16R8 ([tài liệu Espressif, mục Header Block](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide.html)). Chọn GPIO thuận tiện và khả dụng trên DevKit cho breakout, vì đây không phải bo tự thiết kế trong đề cương. Mapping v2 chỉ kiểm cho một module; [pilot hai CS](SPI_PAIR_PILOT.md) giữ ba chân bus và dùng bảng tám CS GPIO4/8/6/7/15/16/17/18 ngay từ bài cặp. Đã chạy hai node N0/N2; GPIO8 thay GPIO5 của N1, còn chờ đo cặp 13.

## Kích thước để lên dải mẫu

- Kế hoạch §3.2 ghi **42–52 cm từ C7 đến S2** để lên thiết kế; đây chưa phải số đo người dùng/mô hình. Nếu dùng thứ tự trên xuống: N0 tương ứng C7, N7 tương ứng S2. Bảy khoảng giữa tám tâm trung bình khoảng **6,0–7,4 cm** nếu chia đều phạm vi thiết kế.
- Gá demo có thể đánh dấu cách nhau **6,5 cm** trên dải dài **50–55 cm**, để hai đầu còn chỗ gá. Mốc tâm từ N0 (cm): **0 / 6,5 / 13 / 19,5 / 26 / 32,5 / 39 / 45,5**. Có thể để phôi khoảng 60 cm rồi cắt sau khi thử lắp.
- Chiều dài dùng trong thuật toán là tổng **7 khoảng tâm–tâm đo dọc dải** sau khi lắp, không dùng khoảng cách thẳng nối hai đầu khi đã uốn. Ghi từng khoảng theo đúng thứ tự, đổi sang mét cho `distances_m`. **35 cm = 7 × 5 cm** là bộ tham số mô phỏng hiện có. Dây còn cần đoạn tới ESP32, nhánh/cút và độ chùng; chưa chốt chiều dài dây hoặc chứng minh bus chạy được ở chiều dài đó.

Nguồn gốc đối chiếu: `01_KE_HOACH_NGHIEN_CUU_10_THANG.docx` (§0.2, §2.3–2.5, §3.2, §5.1–5.2, §5.5), `03_BO_THI_NGHIEM_TN1_TN10.docx` (TN2, TN5, TN6), bản thảo và hồ sơ y đức đi kèm. Xem [trạng thái](STATUS.md), [nhật ký kiểm thử](TEST_LOG.md), [hợp đồng dữ liệu dựng cong](CURVE8_CONTRACT.md) và [lộ trình](ROADMAP_2026_12.md).
