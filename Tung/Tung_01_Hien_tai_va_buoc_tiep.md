# Tung — hiện tại và bước tiếp

Cập nhật 12/12/2026.

## Hiện có gì?

- ESP32-S3 DevKit N16R8, đủ **8 BMI270 hỗ trợ SPI**, bìa **fomex**.
- Đang chờ dây AWG; chưa xác nhận dây Dupont/đồng hồ đo đang có.
- Một cảm biến I²C đã chạy và có dữ liệu kiểm; logger CRC và xem góc live đã có.
- EKF offline, so sánh ba bộ lọc và dựng đường cong từ dữ liệu **mô phỏng** đã có.
- Bộ tám module mới **chưa có kết quả kiểm SPI thật**. Có đủ hàng chưa có nghĩa cả hệ đã chạy.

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

1. Đánh nhãn tám module **N0…N7** để không lẫn khi thử.
2. Làm **một đế fomex mẫu**, giữ module không xoay/rơ, chừa chân hàn và neo dây.
3. Xác nhận có dây Dupont/đồng hồ hay chưa để chọn bước đấu một SPI phù hợp.

Chưa đấu cả tám theo suy đoán hoặc dùng nguyên code I²C cho SPI. Bước một SPI sẽ có
sơ đồ chân, full code và lệnh riêng khi bắt đầu. Không cần đo lại bài I²C/X–Y cũ chỉ
vì có tài liệu mới.

Lịch làm việc đầy đủ: [lộ trình dự kiến](../docs/ROADMAP_2026_12.md).
