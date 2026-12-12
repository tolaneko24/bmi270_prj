# Bước kế — chuẩn bị tích hợp 8 BMI270 SPI

Cập nhật 12/12/2026: **đã có đủ8 BMI270 có SPI và bìa fomex**, dây AWG đang chờ.
User xác nhận có Dupont/đồng hồ, nhãn chân đúng ảnh và header đã hàn.
**Bước hiện hành:** [Tung_06 — thử N0 riêng](../Tung/Tung_06_Test_tung_module_SPI.md),
[hồ sơ pilot](RUN_SPI_ONE_PILOT.md), nhánh feat/b5-0-spi-one. Code/host đã có;
chưa ESP32 build/flash/SPI thật. N0…N7 đều chưa thực hiện bài SPI.
Đây là xác nhận vật tư từ người dùng, chưa là SPI PASS. Xem lịch và điều kiện chuyển
bước ở [lộ trình hiện hành](ROADMAP_2026_12.md), cách chấm ở
[nguồn/tham chiếu](VALIDATION_REFERENCE_POLICY.md).

## Mục đích và kết quả mong muốn

Chốt module, pinout và cách ánh xạ N0…N7 trước khi viết/nạp lớp giao tiếp SPI.
Kết quả mong muốn: sơ đồ có thể đối chiếu và thử lần lượt 1 → 2 → 8 node,
dùng lại phần truyền CRC, lấy bias, kiểm chứng bias và viewer đã kiểm.
Người dùng báo đo được 3,3 V trên cả tám module. Chưa kiểm SPI thật, khả năng
cấp điện khi cả tám cùng chạy, gá hoặc nhịp đọc 100 Hz/node.

Hiện đã chốt ESP32-S3 DevKitC-1 N16R8 và hệ cuối gồm 8 BMI270 SPI.
Mạch đang chạy vẫn là 1 BMI270 I²C.
Không đổi mạch hoặc firmware hiện tại chỉ vì bước chuẩn bị này.
Khi thực hiện bài Tung_06 mới đấu một module và nạp pilot theo hướng dẫn đó.

## Thông tin đã có và phần còn kiểm

Đã nhận link sản phẩm và ảnh bo **BMI270 V1.3** từ người dùng; hàng chính có VCC,
GND, MISO, SDA/MOSI, SCL/SCLK, CS, INT1; hàng phụ SCX/SDX/INT2 chưa dùng trong bước đầu.
Không hỏi lại link hoặc yêu cầu chốt chiều dài ngay; người dùng muốn tính chiều dài sau.
Xem [BOM và pinout quan sát](HARDWARE_BOM.md).

Đã chọn nguồn mục tiêu **3,3 V từ chân 3V3 của DevKit**; dây 26 AWG đỏ/đen, 28 AWG
trắng có giấy/băng màu và nhãn chữ hai đầu, Dupont/header dự kiến 2,54 mm.
Chưa có kiểm đủ tải, schematic của module,
đo VDDIO hoặc xác nhận bước chân cơ khí. Cần làm các việc đó và chốt GPIO/CS trước khi
lắp đủ tám node. Không suy khả năng chịu tín hiệu 5 V từ mô tả VCC của shop.

SPI đã được chốt. Không cần đo H/L của bài kê cũ để chuẩn bị bus.

## Trình tự triển khai sau khi có pinout

- [x] Chốt ESP32-S3 DevKitC-1 N16R8, hệ cuối 8 node SPI.
- [x] Có bản 1 I²C: CRC, quản lý phiên đo, phục hồi, xử lý offline/live và chặn dựng khi thiếu node.
- [x] Nhận link/ảnh module BMI270 V1.3, đối chiếu nhóm nhãn chân SPI chính.
- [x] Chốt lại dây tín hiệu một màu trắng có nhãn; nguồn mục tiêu 3V3 từ DevKit; xem BOM.
- [x] Người dùng xác nhận đã nhận đủ8 module SPI và fomex; chờ AWG.
- [x] User xác nhận Dupont/đồng hồ/header hàn/nhãn chân.
- [x] User báo đo được 3,3 V trên cả tám BMI270; xác nhận bước đo nguồn.
- [x] Có pilot một SPI riêng + logger ASCII;139 host tests/0skip (10 mới).
- [ ] User build/nạp/thử N0, gửi ba file: **chưa thực hiện**.
- [ ] N1…N7 sau review N0: **chưa thực hiện**.
- [ ] Đo bo/chân cắm/lỗ/độ dày fomex, làm thử một đế chống xoay và giảm kéo dây;
  chọn miếng dán y tế không gel đúng chức năng cố định, chưa chốt sản phẩm hoặc hơn Velcro.
- [ ] Kiểm module thật: bước chân, nguồn/VDDIO, dòng tải và phần ổn áp/chuyển mức.
- [ ] Kiểm nguồn khi tăng 1 → 2 → 8; không coi lựa chọn 3V3 là đã kiểm đủ tải.
- [ ] Lập bảng: NodeID logic → vị trí gá → chân CS. Chọn GPIO cho bus và CS
  tránh xung đột với các chức năng đang dùng; đối chiếu sơ đồ chính thức của board.
- [ ] Một SPI: thay lớp bus của Bosch SensorAPI đang dùng; kiểm khởi tạo, config,
  dữ liệu thô 6 trục, đơn vị, bias, verify và truyền CRC trên module thật.
- [ ] Hai SPI: chọn CS độc lập, đối chiếu node/nhãn và kiểm không đọc nhầm hoặc
  sao chép dữ liệu giữa hai node. Chip ID giống nhau không xác định được vị trí node.
- [ ] Tám SPI: đo nhịp đọc, thông lượng, độ lệch thời điểm đọc và lỗi; lấy bias từng node.
  Cập nhật metadata/capture cho 8 node hoạt động; sửa kiểm tra đang cố định cho 1 I²C.
- [ ] Gá mô hình: dán N0…N7, xác định trục tiếp tuyến, đo 7 khoảng dọc vật liệu,
  xác nhận hướng gắn và hướng tham chiếu chung theo mốc biết trước.
- [ ] Đưa tám hướng hợp lệ vào curve_pipeline, kiểm bằng hình tham chiếu thật.
  Chỉ đặt cờ hiệu chuẩn sẵn sàng khi đã thực hiện và kiểm tra hiệu chuẩn tương ứng.

## Trong lúc chờ dây AWG

Hiện đã có Dupont/đồng hồ: có thể làm bài N0, không cần chờ AWG. Các bước đã giao
nhưng chưa có report hoặc xác nhận đều **chưa thực hiện**; host test không thay đo mạch.

Đã bổ sung [B4.7.2 — 8 bộ lọc trên raw mô phỏng](RUN_SYNTHETIC_AHRS8.md).
Code/host tests đã có; bước hiện tại là mở preview mới và gửi summary để xác nhận.
Chưa dùng bộ xử lý này cho dữ liệu thật và chưa thay driver I²C bằng SPI.

Có thể chuẩn bị nhãn N0…N7 và bản vẽ chiều A→B trên giấy, giữ bộ dữ liệu và source
đã kiểm. Không cần lặp bài X/Y hoặc thu lại một node khi chưa có thay đổi/câu hỏi mới.
Hệ6trục vẫn cần mốc/gá xác lập hướng chung; không có heading tuyệt đối từ accel/gyro.
EKF offline B4.8 đã có, chưa live EKF/SPI thật. Hướng dẫn test/HTML phải theo mẫu
trong VALIDATION_REFERENCE_POLICY, không suy “đạt chuẩn” từ hình nhìn mượt.
Bộ SYNTHETIC B4.7 chỉ kiểm phần mềm, không thay các phép đo 8 node thật.
