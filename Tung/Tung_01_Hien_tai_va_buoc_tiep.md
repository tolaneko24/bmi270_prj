# Tung — hiện tại và bước tiếp

Cập nhật 14/12/2026.

## Hiện có gì?

- ESP32-S3 DevKit N16R8, đủ **8 BMI270 hỗ trợ SPI**, bìa **fomex**.
- Bạn đã đặt vật tư cho bó dây. Dùng **Dupont và đồng hồ** có sẵn để tiếp tục
  thử riêng N0; module mới đã hàn header theo bạn xác nhận.
- Một cảm biến I²C đã chạy và có dữ liệu kiểm; logger CRC và xem góc live đã có.
- EKF offline, so sánh ba bộ lọc và dựng đường cong từ dữ liệu **mô phỏng** đã có.
- Bạn báo đã đo được **3,3 V trên cả tám module**; nguồn dưới tải cả tám vẫn chưa thử.
- **N0…N7 đạt kiểm chức năng khi thử riêng trên SPI v2:** đủ 24 file, 0 lỗi đọc.
  Chỉ N7 ghi nhầm nhãn 3; gán theo thư mục và xác nhận của bạn.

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

**Làm bias gyro sơ bộ [N0](Tung_06_Test_tung_module_SPI.md) trước.** Vẫn chỉ cần
một bộ dây và firmware v2. Ghi hai lượt tĩnh 20 s: lượt lấy bias và lượt kiểm
riêng. Chưa có file bias mới. Trong lúc đó có thể chuẩn bị bus chung MOSI/MISO/SCK
và hai CS riêng cho N0 + N1; chưa cắm hai node với firmware v2 một module.

Lịch làm việc đầy đủ: [lộ trình dự kiến](../docs/ROADMAP_2026_12.md).
