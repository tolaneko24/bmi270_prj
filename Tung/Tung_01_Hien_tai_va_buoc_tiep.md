# Tung — hiện tại và bước tiếp

Cập nhật 12/12/2026.

## Hiện có gì?

- ESP32-S3 DevKit N16R8, đủ **8 BMI270 hỗ trợ SPI**, bìa **fomex**.
- Đang chờ dây AWG; đã có **Dupont và đồng hồ**, module mới đúng nhãn chân đã gửi,
  đã hàn header theo bạn xác nhận. Có thể chuẩn bị bài một SPI, chưa cần chờ AWG.
- Một cảm biến I²C đã chạy và có dữ liệu kiểm; logger CRC và xem góc live đã có.
- EKF offline, so sánh ba bộ lọc và dựng đường cong từ dữ liệu **mô phỏng** đã có.
- Bạn báo đã đo được **3,3 V trên cả tám module**. Bài kiểm giao tiếp SPI thật
  và khả năng cấp nguồn khi cả tám cùng chạy vẫn chưa được xác nhận.

## Việc làm theo thứ tự

| Bước | Kiểm điều gì? | Kết quả cần có |
|---|---|---|
| 1. Một SPI | Nguồn, dây, driver và từng module có hoạt động không? | Khởi tạo/config đúng, đọc được dữ liệu đúng đơn vị; kiểm lần lượt cả tám bằng cùng cách đấu |
| 2. Hai SPI | ESP32 có chọn đúng từng module qua CS không? | Tác động một module thì dữ liệu đúng node thay đổi, không bị sao chép sang node khác |
| 3. Tám SPI | Nguồn/bus/thu dữ liệu có chịu được toàn bộ hệ không? | Đủ tám node trong bộ file đo, có số lỗi và thời điểm đọc từng node |
| 4. Gá và căn hướng | Cảm biến có giữ chắc và cùng hệ tham chiếu không? | Đế ổn định, hướng gá/hướng chung và bảy khoảng cách được xác định thực tế |
| 5. Đo có mốc ngoài | Góc/đường cong sai lệch bao nhiêu? | So với tham chiếu đo độc lập, ghi giới hạn và độ không chắc chắn của mốc đó |
| 6. Chốt demo/báo cáo | Kết quả có chạy lại và giải thích được không? | Code, file gốc, hình/bảng và kết luận khớp nhau |

## Bạn làm được ngay

**Làm [bài N0 SPI](Tung_06_Test_tung_module_SPI.md) trước:** nhãn N0, đấu một module,
build/nạp pilot và ghi 20 giây, rồi gửi ba file. File06 có đầy đủ sơ đồ,
lệnh, thông báo từng pha, cách đọc và điểm dừng. Sau khi đối chiếu mới chuyển module tiếp.

Nhãn các module còn lại, làm một đế fomex mẫu, nạp và đo SPI đều đang
**chưa thực hiện**. Việc mình hướng dẫn không tự tính là bạn đã làm; cần report
hoặc bạn xác nhận. Kết quả phần mềm do mình chạy và kết quả đo trên mạch tách riêng.

Full code SPI có ở nhánh `feat/b5-0-spi-one`, đã kiểm139 bài host; chưa build ESP32,
nạp/đo thật. Chưa đấu cả tám hoặc dùng nguyên code I²C cho SPI. Không cần đo lại
bài I²C/X–Y cũ chỉ vì có tài liệu mới. Đế mẫu làm sau/đồng thời khi chưa cần gá đo góc.

Lịch làm việc đầy đủ: [lộ trình dự kiến](../docs/ROADMAP_2026_12.md).
