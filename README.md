# Tung — ESP32-S3 / BMI270

**Tung muốn đọc hiểu và biết làm gì tiếp:** mở [Tung/README.md](Tung/README.md).
Thư mục riêng này viết ngắn bằng tiếng Việt; docs/ giữ hồ sơ chi tiết cho agent.

**Bước hiện tại12/12: thử N0 SPI riêng.** Nhánh `feat/b5-0-spi-one` từ B4.8
head2127a57. [Hướng dẫn từ đầu, sơ đồ/lệnh/file cần gửi](Tung/Tung_06_Test_tung_module_SPI.md).
Đã có Dupont/đồng hồ, header đã hàn theo user; **chưa có phép thử SPI thật**.
Pilot có mã/139 host tests đạt, chưa build ESP32/nạp/đo. Root I²C/Bosch/CRC/EKF
giữ nguyên. Bước được giao nhưng chưa có report/xác nhận luôn ghi **chưa thực hiện**.

Demo dựng đường cong 3D bề mặt từ **8 BMI270 qua SPI**. Hiện phần cứng đang chạy:
**1 BMI270 I²C + ESP32-S3 DevKitC-1 N16R8** là bản đã kiểm trước đó. Ngày 11/12,
người dùng xác nhận đã có đủ **8 BMI270 có SPI và bìa fomex**, đang chờ dây AWG;
chưa kiểm SPI/nguồn thật. Nhận module không đồng nghĩa hệ tám node đã hoạt động.

**Ưu tiên hiện tại:** [lộ trình 11/12 → nộp/bảo vệ](docs/ROADMAP_2026_12.md):
1 SPI → kiểm lần lượt 8 module → 2 SPI → 8 SPI → gá/tham chiếu ngoài → đánh giá.
[Nguồn tham số và quy tắc chấm](docs/VALIDATION_REFERENCE_POLICY.md) phân biệt
tiêu chuẩn IEEE, thông số hãng, tham chiếu độc lập và ngưỡng kỹ thuật tự đặt.

**Mốc đã kiểm:** B4.4 V2, phiên `crc_i2c_02`: 5933 N0 records/60s, 98,88 reads/s,
không CRC/read/tx lỗi trong đoạn ghi. N1…N7 OFFLINE. Chưa đạt hệ 8 node thật.

**Mốc B4.8 kế thừa: `feat/b4-8-ekf`.** Đã có EKF sáu trục offline và so sánh
gyro/complementary/EKF; firmware và viewer live cũ giữ nguyên. 129 host tests đạt,
0 skip; mô phỏng có cả ca EKF kém hơn. [Chạy bước mới](docs/RUN_EKF_COMPARISON.md).
HTML/biểu đồ EKF đã có tiếng Việt, kèm bảng và giải thích từng bài. Pull mã rồi
chạy lại vào thư mục mới để thay bản xem cũ; số liệu/thuật toán không thay đổi.

## Đọc theo nhu cầu

| Cần làm gì? | Đọc |
|---|---|
| Agent tiếp tục dự án | [AGENTS.md](AGENTS.md), rồi [trạng thái](docs/STATUS.md) |
| Tung đọc bản dễ hiểu | [Bắt đầu tại Tung/](Tung/README.md) |
| Thử module SPI mới đầu tiên | [Tung_06](Tung/Tung_06_Test_tung_module_SPI.md), [hồ sơ kỹ thuật](docs/RUN_SPI_ONE_PILOT.md) |
| Kế hoạch hiện hành khi đã có 8 module | [Lộ trình](docs/ROADMAP_2026_12.md), [nguồn/kiểm chứng](docs/VALIDATION_REFERENCE_POLICY.md) |
| Agent viết báo cáo LaTeX | [Bàn giao báo cáo](docs/REPORT_HANDOFF.md), [ma trận bằng chứng](docs/REPORT_EVIDENCE_MATRIX.md) |
| Mua dây, header và vật tư | [BOM đã thống nhất](docs/HARDWARE_BOM.md) |
| Chạy và hiểu EKF trên PC | [So sánh EKF](docs/RUN_EKF_COMPARISON.md), [mô hình](docs/EKF_MODEL.md), [checklist](docs/PLAN_EKF.md) |
| Biết đã thử gì, tránh làm lại | [Nhật ký kiểm](docs/TEST_LOG.md) |
| Biết lỗi và giới hạn | [Known issues](docs/KNOWN_ISSUES.md) |
| Chạy 8 bộ lọc từ dữ liệu thô mô phỏng khi chờ SPI | [B4.7.2](docs/RUN_SYNTHETIC_AHRS8.md) |
| Nối hướng8node vào đường cong, guardthiếunode | [B4.7](docs/RUN_CURVE8_PIPELINE.md) |
| Xem hướng trực tiếp qua CRC | [B4.6.2](docs/RUN_LIVE_ATTITUDE_CRC.md) |
| Tính hướng offline từ bộ file CRC | [B4.6.1](docs/RUN_ATTITUDE_CRC.md) |
| Chạy một BMI270 I²C | [Hướng dẫn V2](docs/RUN_I2C_V2.md) |
| Kiểm dừng/reset/kết nối lại | [B4.5 recovery](docs/RUN_RECOVERY.md) |
| Đưa bản này lên GitHub / dùng nhánh | [Git từng bước](docs/GIT_GUIDE.md) |
| Format dữ liệu | [Giao thức](docs/PROTOCOL.md) |
| Lộ trình dài và lịch sử trước repo | [Bản bàn giao lưu trữ](docs/archive/LO_TRINH_TUNG_CHECKLIST_v1_32.md) |

## Bố cục

`src/`, `include/`, `lib/`: firmware và Bosch SensorAPI.
`spi_one_pilot/`, `capture_spi_one.py`: bài một SPI riêng; build bằng `pio run -d spi_one_pilot`.
`capture_crc.py`, `packet_stream.py`, `protocol8.py`: logger/decoder PC.
`tests/`: kiểm host/mocks. `tools/`: demo giao thức và phân tích offline.
`docs/`: bàn giao và bằng chứng nhỏ; raw data đặt riêng trong `data/` (Git bỏ qua).

## Chạy lại bài I²C cũ khi cần

Mở thư mục này bằng PlatformIO; giữ I²C SDA8/SCL9, 0x68, 100kHz.
Firmware marker `bmi270_crc_i2c_one_v2`, data Serial460800, upload115200.

```powershell
py -m pip install -r requirements.txt
py capture_crc.py --port COM5 --seconds 60 --out data/crc_i2c_03.csv
```

Đóng Serial Monitor, giữ yên cho bias60s+verify60s+ghi60s. Không ghi đè phiên cũ.
**Việc tổ chức repo không yêu cầu nạp lại hoặc đo lại phiên02 đã đạt.**

Kiểm phần mềm tùy chọn: cài `requirements_attitude.txt`, rồi
`py -m unittest discover -s tests -v`.
139 tests ở B5.0 có cả g++ host và NodeVM tùy chọn; nếu compiler thiếu, bài phụ thuộc được skip, cần ghi rõ.
Host/mocks không thay kiểm bo thật.

**B4.5 hoàn tất bốn tình huống đã chọn:** Ctrl+C/reset/rútUSB và mở phiên mới.
Resume5933N0/60s, CRC/read/tx0; giữ ranh giới boot/phiên. Không phải auto-reconnect
hoặc reliability dài hạn. PR#1 là draft B4.5. **B4.6.1 đã có trên feat/b4-6-attitude-crc:**
attitude_core.py giữ baseline; attitude_crc.py kiểm đủ4file rồi xuất góc/đồthịoffline.
Offline đã được user chạy và gửiảnh. **B4.6.2 live_crc_01 đã kiểm đủ6file:**
5933N0/60s,0CRC/read/tx,live/batchkhớp; user xác nhậnGUIcậpnhật/lưuxong.
61hosttestsđạt. Xem [báo cáo](docs/evidence/B4_6_LIVE_CRC_01_REPORT.md).
Không cần đo lại hoặc nạpfirmware. B4.8 thêm EKF offline; chưa angletruth/8SPI thật hoặc live EKF.
Xem [hướng dẫn](docs/RUN_RECOVERY.md) và [trạng thái](docs/STATUS.md).
Sau mỗi bước cập nhật STATUS/TEST_LOG/KNOWN_ISSUES. Đây là prototype, chưa đo độ đúng
đường cong thật, ADC completeness, synchronization8 hoặc chẩn đoán.

Bosch library giữ nguyên giấy phép và source snapshot trong `lib/BoschBMI270SensorAPI/`.
Repo đã có remote GitHub và lịch sử commit. Tài liệu archive giữ bối cảnh cũ;
trạng thái hiện hành nằm ở STATUS và ma trận bằng chứng.


**Mốc B4.7 đã có:** nhánh feat/b4-7-curve-pipeline, 12 scene SYNTHETIC và kiểm tra chặn dựng khi chỉ có N0.
Người dùng đã xem hết giao diện và gửi hai summary khớp tham chiếu; B4.7.1 hoàn tất
ở phạm vi phần mềm và kiểm tra thiếu node. Chưa kiểm chứng hệ 8 cảm biến thật.
[Bước kế: chuẩn bị SPI](docs/NEXT_SPI_CHECKLIST.md) đã có link/ảnh module; cần kiểm
nguồn/bước chân thật và chốt GPIO/CS. Không cần đo lại hoặc nạp firmware hiện tại.

**B4.7.2 trong lúc chờ SPI:** thêm `attitude8.py` và `simulate_attitude8.py`.
Raw 6 trục mô phỏng đi qua CRC, 8 bộ lọc độc lập, rồi bộ dựng hình hiện có.
104 host tests đạt, không skip; chưa chạy phần cứng 8 SPI hoặc Kalman/EKF.
Chạy `py simulate_attitude8.py --out data/ahrs8_synthetic_01`, rồi mở HTML trong
folder đó. Xem [hướng dẫn và kết quả mong muốn](docs/RUN_SYNTHETIC_AHRS8.md).
Code một I²C, firmware, Bosch và dependencies giữ nguyên. Giao diện B4.7.2 mới chờ
người dùng mở; xác nhận B4.7.1 không tự áp dụng cho bản mới.


## Bàn giao báo cáo và BOM — cập nhật 10/12/2026

BOM chốt 26 AWG đỏ/đen cho nguồn, 28 AWG **một màu trắng** cho tín hiệu; dùng giấy/băng màu và nhãn chữ
CLK/MISO/MOSI/CS0…CS7. Nguồn mục tiêu 3,3 V từ DevKit chưa kiểm đủ tải;
chiều dài để sau. Đã có fomex làm đế thử theo PCB thật, PETG là dự phòng; miếng dán y tế
không gel đang được cân nhắc, chưa khẳng định bám chắc hơn Velcro. Header/Dupont
dự kiến 2,54 mm, cần đối chiếu bo thật.
[BOM](docs/HARDWARE_BOM.md) phân biệt thử trên bàn, đuôi bấm sẵn và tự bấm cos để tránh mua trùng.

Agent LaTeX bắt đầu ở [REPORT_HANDOFF](docs/REPORT_HANDOFF.md). Đã có phần một node
thật và mô phỏng để viết; EKF offline B4.8 đã có mã/kết quả, 8 SPI thật chưa chạy,
B4.7.2 mới vẫn chờ xác nhận preview. Nguồn báo cáo LaTeX chưa được nhập vào repo;
agent cần bộ mẫu để triển khai, không tự lấy thông tin bìa từ ví dụ.

