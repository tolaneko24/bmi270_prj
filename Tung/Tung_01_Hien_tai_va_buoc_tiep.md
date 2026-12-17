# Tung — hiện tại và bước tiếp

Cập nhật 17/12/2026.

## Hiện có gì?

- ESP32-S3 DevKit N16R8, đủ **8 BMI270 hỗ trợ SPI**, bìa **fomex**.
- Bạn đã đặt vật tư cho bó dây. Dùng **Dupont và đồng hồ** có sẵn để tiếp tục
  đo bias từng module; module mới đã hàn header theo bạn xác nhận.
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

**Đo lại bias N4+N6 theo [hướng dẫn](Tung_07_Test_bon_cap_SPI.md).** Cả bốn cặp
đã đạt đọc theo từng phiên; 02, 13 và 57 đạt bias. Đặt yên bo trước khi mở
logger cho cặp 46, giữ yên xuyên suốt BIAS và VERIFY. Xoay riêng từng node
để sau khi tách gá được, chưa cần đo lại cặp đã đạt bias chỉ vì report còn `review`.
N0 đã có bias đo riêng; không cần lặp cả hai quy trình
cho cùng node. Nếu chưa chia được dây, [bài một module](Tung_06_Test_tung_module_SPI.md)
là cách dự phòng.

Nếu làm dải mẫu: đánh dấu **6,5 cm giữa hai tâm liền kề**, từ N0 tới N7 là
**45,5 cm**, dải khoảng **50–55 cm**. Đây là kích thước để thử gá trên mô hình;
sau lắp đo lại bảy khoảng dọc dải, rồi mới nhập vào chương trình.

Xem [đối chiếu đề cương gốc](../docs/DOI_CHIEU_NGUON_VA_CHIEU_DAI.md) và [lộ trình](../docs/ROADMAP_2026_12.md).
