# Bước kế — chuẩn bị tích hợp 8 BMI270 SPI

Cập nhật 18/12/2026. Bốn cặp đã đạt đọc và bias ở lượt riêng; đã có đủ dây.
**Hiện hành:** [thu tĩnh tám module trong 30 s](../Tung/Tung_09_Thu_tam_node_SPI.md).
8/8 đã qua [probe khi gắn chung](../Tung/Tung_08_Probe_tam_node.md), chưa có dữ liệu
tám luồng thật. Mã/host B5.2 đã sẵn sàng.
Xem [STATUS](STATUS.md) và [lộ trình](ROADMAP_2026_12.md). Các mục dưới là
yêu cầu tích hợp cuối.

## Thông tin đã có và phần còn kiểm

Đã nhận link sản phẩm và ảnh bo **BMI270 V1.3** từ người dùng; hàng chính có VCC,
GND, MISO, SDA/MOSI, SCL/SCLK, CS, INT1; hàng phụ SCX/SDX/INT2 chưa dùng trong bước đầu.
Không hỏi lại link hoặc yêu cầu chốt chiều dài ngay; người dùng muốn tính chiều dài sau.
Xem [BOM và pinout quan sát](HARDWARE_BOM.md).

Đã chọn nguồn mục tiêu **3,3 V từ chân 3V3 của DevKit**; dây 26 AWG đỏ/đen, 28 AWG
trắng có giấy/băng màu và nhãn chữ hai đầu, Dupont/header dự kiến 2,54 mm.
Chưa có kiểm đủ tải lúc thu tám luồng, schematic của module, đo VDDIO hoặc
xác nhận bước chân cơ khí. Mapping GPIO/CS thử bàn đã qua probe. Không suy khả năng chịu tín hiệu 5 V từ mô tả VCC của shop.

SPI đã được chốt. Không cần đo H/L của bài kê cũ để chuẩn bị bus.

## Trình tự triển khai sau khi có pinout

- [x] Chốt ESP32-S3 DevKitC-1 N16R8, hệ cuối 8 node SPI.
- [x] Có bản 1 I²C: CRC, quản lý phiên đo, phục hồi, xử lý offline/live và chặn dựng khi thiếu node.
- [x] Nhận link/ảnh module BMI270 V1.3, đối chiếu nhóm nhãn chân SPI chính.
- [x] Chốt lại dây tín hiệu một màu trắng có nhãn; nguồn mục tiêu 3V3 từ DevKit; xem BOM.
- [x] Người dùng xác nhận đã có đủ 8 module SPI, fomex và dây để thử.
- [x] User xác nhận Dupont/đồng hồ/header hàn/nhãn chân.
- [x] User báo đo được 3,3 V trên cả tám BMI270; xác nhận bước đo nguồn.
- [x] Có pilot một SPI riêng + logger ASCII;139 host tests/0skip (10 mới).
- [x] N0…N7 đo riêng: đã đối chiếu 24 file. Xem STATUS.
- [ ] Đo bo/chân cắm/lỗ/độ dày fomex, làm thử một đế chống xoay và giảm kéo dây;
  chọn miếng dán y tế không gel đúng chức năng cố định, chưa chốt sản phẩm hoặc hơn Velcro.
- [ ] Kiểm module thật: bước chân, nguồn/VDDIO, dòng tải và phần ổn áp/chuyển mức.
- [ ] Kiểm nguồn khi tăng 1 → 2 → 8; không coi lựa chọn 3V3 là đã kiểm đủ tải.
- [x] Đã chốt mapping bus/CS thử bàn và qua probe đủ tám khi cùng gắn.
- [ ] Chốt bảng NodeID → vị trí gá thật sau bài tác động riêng.
- [x] Một SPI đã kiểm khởi tạo, config, dữ liệu 6 trục và bias N0. B5.0 dùng ASCII.
- [x] Bốn cặp đã đọc và đạt bias tĩnh theo từng phiên.
- [ ] Xoay riêng để kiểm vị trí/nhãn, vì các node từng được xoay chung bo.
- [ ] Tám SPI: đo nhịp đọc, thông lượng, độ lệch thời điểm đọc và lỗi; lấy bias từng node.
  Cập nhật metadata/capture cho 8 node hoạt động; sửa kiểm tra đang cố định cho 1 I²C.
- [ ] Gá mô hình: dán N0…N7, xác định trục tiếp tuyến, đo 7 khoảng dọc vật liệu,
  xác nhận hướng gắn và hướng tham chiếu chung theo mốc biết trước.
- [ ] Đưa tám hướng hợp lệ vào curve_pipeline, kiểm bằng hình tham chiếu thật.
  Chỉ đặt cờ hiệu chuẩn sẵn sàng khi đã thực hiện và kiểm tra hiệu chuẩn tương ứng.

## Phần mô phỏng và chuẩn bị gá

Các bước đã giao nhưng chưa có report hoặc xác nhận đều **chưa thực hiện**;
host test không thay đo mạch.

Đã bổ sung [B4.7.2 — 8 bộ lọc trên raw mô phỏng](RUN_SYNTHETIC_AHRS8.md).
Code/host tests mô phỏng đã có. Chưa dùng bộ xử lý này cho dữ liệu tám node SPI thật.

Có thể chuẩn bị nhãn N0…N7 và bản vẽ chiều A→B trên giấy, giữ bộ dữ liệu và source
đã kiểm. Không cần lặp bài X/Y hoặc thu lại một node khi chưa có thay đổi/câu hỏi mới.
Hệ6trục vẫn cần mốc/gá xác lập hướng chung; không có heading tuyệt đối từ accel/gyro.
EKF offline B4.8 đã có, chưa live EKF trên SPI tám node. Hướng dẫn test/HTML phải theo mẫu
trong VALIDATION_REFERENCE_POLICY, không suy “đạt chuẩn” từ hình nhìn mượt.
Bộ SYNTHETIC B4.7 chỉ kiểm phần mềm, không thay các phép đo 8 node thật.
