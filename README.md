# Tung — ESP32-S3 / BMI270

**31/12/2026 — cấu hình sau sửa dây N0.** Giữ firmware và CS hiện dùng. Bắt đầu bằng [harness 30 s và demo Fast GUI](Tung/Tung_24_Demo_3D_realtime_fast.md) và [checklist hai ngày](Tung/Tung_26_Checklist_2_ngay.md). Các bước thử GPIO trước đây thuộc lịch sử. Chưa có log mới xác nhận phục hồi.

**Kiểm từng hộp fomex khi đang lắp:** [Tung_18 — lệnh kiểm gá 30s](Tung/Tung_18_Kiem_ga_tung_node.md).
Nạp session mới một lần, chọn đúng CS theo node, không cần nối đủ tám.
Chương trình phân biệt lỗi đọc, độ ổn định khi kéo dây và nghiêng biểu kiến.
Code/host đã chuẩn bị; chờ file node thật.

**Chạy tiếp từ dây/gá cuối:** [Tung_16 — toàn bộ lệnh tuần tự](Tung/Tung_16_Chay_tuan_tu_he_8_node.md)
· [Tung_17 — debug và backup](Tung/Tung_17_Debug_va_backup_SPI8.md).
Đã chuẩn bị env esp32s3_spi_eight_session cho 30–600 s và spi8_workflow.py cho
identity/bias/MEKF/curve/reference; 168 host tests đạt, chưa đo phần cứng cuối.
Tiếp tục từ harness 30 s, chỉ qua bài sau nếu PASS và thao tác đúng.
Firmware 30 s đã đo thật vẫn là mốc dự phòng 6736346.

**Tuần cuối:** [checklist 7 ngày](Tung/Tung_10_Checklist_7_ngay_cuoi.md) và
[spec số v1](Tung/Tung_11_Spec_he_thong.md). Spec tách mục tiêuđề xuất với kết quả đã đo;
bắtđầu viếtbáo cáo song song, không chờ đủ mọi test.

**Mốc hiện hành:** [lượt thu tám SPI thật đầu tiên đã đối chiếu](docs/evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md).
21.946 records/30 s, không CRC/sequence lỗi trong file nhận; nhịp đọc 89–93/s,
gap tới 26 ms. Bước kế là xác định nút thắt SPI/poll/UART, chưa hiệu chuẩn hoặc
nghiệm thu nhịp 100 Hz. Các mốc chưa thu bên dưới là lịch sử.

**Tung muốn đọc hiểu và biết làm gì tiếp:** mở [Tung/README.md](Tung/README.md).
Thư mục riêng này viết ngắn bằng tiếng Việt; docs/ giữ hồ sơ chi tiết cho agent.

**Bước hiện tại: [thu tĩnh tám BMI270 trong 30 giây](Tung/Tung_09_Thu_tam_node_SPI.md).**
Nhánh `feat/b5-0-spi-one`. Cả tám module đã qua kiểm riêng trên SPI v2; N0 có bias
sơ bộ được đối chiếu. Mặc định PlatformIO chọn `esp32s3_spi_pair`; env SPI một node
vẫn chọn riêng được. Pilot hai CS đã kiểm trên host; log máy người dùng báo Upload
thành công. **Bốn cặp đạt đọc SPI và bias tĩnh; 8/8 CS qua probe khi gắn chung. B5.2 có mã và kiểm host, chưa thu tám node thật.** Xem [STATUS](docs/STATUS.md) và
[hỏi đáp đồ án](Tung/Hoi_dap_do_an/README.md).
Firmware I²C giữ trong lịch sử; Bosch, CRC và EKF vẫn ở repo.

Demo dựng đường cong 3D bề mặt từ **8 BMI270 qua SPI**. Bản phần cứng đã kiểm trước đó là
**1 BMI270 I²C + ESP32-S3 DevKitC-1 N16R8**. Ngày 11/12,
người dùng xác nhận đã có đủ **8 BMI270 có SPI và bìa fomex**; ngày 18/12 đã báo đủ dây cho tám module.
Nguồn khi thu đủ tám node vẫn chưa được đo.

**Ưu tiên hiện tại:** [lộ trình 11/12 → nộp/bảo vệ](docs/ROADMAP_2026_12.md):
1 SPI → kiểm lần lượt 8 module → 2 SPI → 8 SPI → gá/tham chiếu ngoài → đánh giá.
[Nguồn tham số và quy tắc chấm](docs/VALIDATION_REFERENCE_POLICY.md) phân biệt
tiêu chuẩn IEEE, thông số hãng, tham chiếu độc lập và ngưỡng kỹ thuật tự đặt.

**Mốc đã kiểm:** B4.4 V2, phiên `crc_i2c_02`: 5933 N0 records/60 s, 98,88 reads/s,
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
| Nối hướng8 node vào đường cong, guardthiếunode | [B4.7](docs/RUN_CURVE8_PIPELINE.md) |
| Xem hướng trực tiếp qua CRC | [B4.6.2](docs/RUN_LIVE_ATTITUDE_CRC.md) |
| Tính hướng offline từ bộ file CRC | [B4.6.1](docs/RUN_ATTITUDE_CRC.md) |
| Tái lập bài I²C cũ (dùng bản lưu) | [Hướng dẫn V2](docs/RUN_I2C_V2.md) |
| Kiểm dừng/reset/kết nối lại | [B4.5 recovery](docs/RUN_RECOVERY.md) |
| Đưa bản này lên GitHub / dùng nhánh | [Git từng bước](docs/GIT_GUIDE.md) |
| Format dữ liệu | [Giao thức](docs/PROTOCOL.md) |
| Lộ trình dài và lịch sử trước repo | [Bản bàn giao lưu trữ](docs/archive/LO_TRINH_TUNG_CHECKLIST_v1_32.md) |

## Bố cục

`src/`, `include/`, `platformio.ini`: firmware SPI một node, cặp và tám node; `lib/`: Bosch SensorAPI.
`capture_spi_one.py`: ghi ba file kiểm N0; `capture_spi_eight.py`: bài thu tám node CRC.
`capture_crc.py`, `packet_stream.py`, `protocol8.py`: logger/decoder PC.
`tests/`: kiểm host/mocks. `tools/`: demo giao thức và phân tích offline.
`docs/`: bàn giao và bằng chứng nhỏ; raw data đặt riêng trong `data/` (Git bỏ qua).

## Build và ghi thử N0 SPI

Mở gốc repo trong VS Code, bấm **Build** và kiểm tra
`Processing esp32s3_spi_one`, `SUCCESS`, rồi **Upload**.
Xem [hướng dẫn N0](Tung/Tung_06_Test_tung_module_SPI.md) để đấu dây, lấy mã và chạy
`capture_spi_one.py`. Muốn tái lập bài I²C cũ, mở [bản I²C đã lưu](https://github.com/tolaneko24/bmi270_prj/tree/2127a5768230b6bf90e18765c4b6a6a5c214a26f)
trong thư mục khác.

Kiểm phần mềm tùy chọn: cài `requirements_attitude.txt`, rồi
`py -m unittest discover -s tests -v`.
Kiểm gồm g++ host, replay CRC bản I²C và NodeVM; xem [TEST_LOG](docs/TEST_LOG.md).
Host/mocks không thay kiểm bo thật.

**B4.5 hoàn tất bốn tình huống đã chọn:** Ctrl+C/reset/rútUSB và mở phiên mới.
Resume5933N0/60 s, CRC/read/tx0; giữ ranh giới boot/phiên. Không phải auto-reconnect
hoặc reliability dài hạn. PR#1 là draft B4.5. **B4.6.1 đã có trên feat/b4-6-attitude-crc:**
attitude_core.py giữ baseline; attitude_crc.py kiểm đủ4file rồi xuất góc/đồthịoffline.
Offline đã được user chạy và gửiảnh. **B4.6.2 live_crc_01 đã kiểm đủ6file:**
5933N0/60 s,0 CRC/read/tx,live/batchkhớp; user xác nhậnGUIcậpnhật/lưuxong.
61hosttestsđạt. Xem [báo cáo](docs/evidence/B4_6_LIVE_CRC_01_REPORT.md).
Không cần đo lại hoặc nạpfirmware. B4.8 thêm EKF offline; chưa angletruth/8 SPI thật hoặc live EKF.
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

