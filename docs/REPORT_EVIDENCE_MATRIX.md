# Ma trận bằng chứng để viết báo cáo

Cập nhật 09/12/2026. Dùng cùng [REPORT_HANDOFF.md](REPORT_HANDOFF.md).
Các nguồn kỹ thuật/bằng chứng dưới đây đã được đọc ở ref
`4a1f79a4183d96bc0c2250cbc3138b5c5a4bcb6d`; BOM và bàn giao mới được bổ sung trong
lần cập nhật tài liệu này. Agent viết báo cáo phải ghi commit thực tế đã đọc và
cập nhật ma trận riêng khi có thêm dữ liệu, không coi bảng này tự đồng bộ mãi mãi.

## Loại bằng chứng

- **IMPLEMENTED:** có mã; riêng điều này chưa chứng minh đã chạy trên phần cứng.
- **HOST/SYNTHETIC:** kiểm host, mock hoặc mô phỏng, không là đo 8 cảm biến thật.
- **REVIEWED ONE-NODE:** bộ file từ một cảm biến thật đã được đối chiếu độc lập
  theo biên bản; agent mới chỉ đọc biên bản thì không tự nhận mình đã audit raw.
- **USER-REPORTED:** người dùng xác nhận thao tác/giao diện hoặc cung cấp ảnh;
  không thay phép đo độ trễ, kiểm điện hoặc audit nguyên bộ dữ liệu.
- **PLANNED/PENDING:** chỉ viết mục tiêu, thiết kế dự kiến hoặc phần đang thực hiện.

## Các phần đã đủ căn cứ để viết trong đúng phạm vi

| ID | Nội dung | Mức bằng chứng / kết quả có thể dùng | Nguồn trong repo | Giới hạn phải kèm |
|---|---|---|---|---|
| E01 | Firmware một I²C, Bosch API, đọc 6 trục, config/đơn vị | IMPLEMENTED + REVIEWED ONE-NODE, marker V2 | [src/main.cpp](../src/main.cpp), [RUN_I2C_V2](RUN_I2C_V2.md), [B4.4](evidence/B4_4_CRC_I2C_02_REPORT.md) | Hiện chỉ N0 thật, N1…N7 OFFLINE; marker không là hash firmware nhị phân |
| E02 | Bias và verify độc lập | Quy trình vật lý 60 s fit + 60 s verify theo phiên đã chạy; summary qua CRC | [B4.4](evidence/B4_4_CRC_I2C_02_REPORT.md), [B4.5 resume](evidence/B4_5_RESUME_01_REPORT.md), [TEST_LOG](TEST_LOG.md) | Raw hai đoạn calibration vật lý không được log; không tuyên bố fit lại hai đoạn đó độc lập hoặc loại hết drift |
| E03 | Truyền/lưu dữ liệu bình thường | REVIEWED ONE-NODE, B4.4 có 5.933 raw N0 trong phiên 60 s, khoảng 98,88 lần đọc/s, không CRC/read/tx lỗi trong run | [B4.4](evidence/B4_4_CRC_I2C_02_REPORT.md), [protocol8.py](../protocol8.py), [capture_crc.py](../capture_crc.py), [PROTOCOL](PROTOCOL.md) | CSV có 8 record/frame nhưng chỉ một record đo thật; read rate không tự là ODR hoặc bằng chứng đầy đủ mẫu ADC |
| E04 | Ctrl+C | REVIEWED ONE-NODE, cancelled và giữ 271 N0 prefix | [cancel](evidence/B4_5_CANCEL_01_REPORT.md) | Không phải phiên complete; chưa xác nhận STOP ack hoặc lưu đủ mọi frame đã phát |
| E05 | Reset ESP32 | REVIEWED ONE-NODE, phát hiện boot mới, giữ 2.379 N0 cũ, không ghép boot vào CSV | [reset](evidence/B4_5_RESET_01_REPORT.md) | Không dùng các block bị loại ở biên reset để suy ra số mẫu ADC mất; chưa đo latency phát hiện |
| E06 | Mất USB | REVIEWED ONE-NODE, nhận lỗi serial, giữ 5.742 N0 prefix | [unplug](evidence/B4_5_UNPLUG_01_REPORT.md) | Có fragment cuối; không phải phiên complete, chưa kiểm đường stale-timeout thực |
| E07 | Mở phiên mới sau cắm lại | REVIEWED ONE-NODE, 5.933 N0, duration, bias/verify mới; chốt bốn tình huống B4.5 đã chọn | [resume](evidence/B4_5_RESUME_01_REPORT.md), [RUN_RECOVERY](RUN_RECOVERY.md) | Người dùng cắm lại và chạy script mới; không phải tự reconnect hoặc độ bền dài hạn |
| E08 | Tính hướng offline, complementary baseline | IMPLEMENTED + HOST; giữ baseline toán cũ, raw/bias trừ một lần | [attitude_core.py](../attitude_core.py), [attitude_crc.py](../attitude_crc.py), [offline validation](validation/B4_6_OFFLINE_VALIDATION.json), [RUN_ATTITUDE_CRC](RUN_ATTITUDE_CRC.md) | Chưa EKF; kết quả trên dữ liệu thiếu chuẩn ngoài không phải sai số góc tuyệt đối |
| E09 | Live một node và parity offline | REVIEWED ONE-NODE, live_crc_01 có 5.933 N0 và 5.933 hàng derived; không CRC/read/tx/reject/fragment; live/batch khớp tới precision CSV | [B4.6.2](evidence/B4_6_LIVE_CRC_01_REPORT.md), [attitude_live.py](../attitude_live.py), [live_attitude_crc.py](../live_attitude_crc.py) | Numeric parity là tính nhất quán phần mềm, không phải độ chính xác góc. GUI cập nhật/lưu xong là USER-REPORTED, chưa đo latency |
| E10 | Dựng curve từ 8 hướng và chặn dữ liệu thiếu điều kiện | HOST/SYNTHETIC, 12 scene/174 frame: 167 OK, 7 từ chối có chủ đích; một N0 thật trả INSUFFICIENT_NODES và 0 điểm | [pipeline validation](validation/B4_7_PIPELINE_VALIDATION.json), [curve_pipeline.py](../curve_pipeline.py), [CURVE8_CONTRACT](CURVE8_CONTRACT.md) | Mỗi cảnh có thể giả định gá/hệ chung đã biết; cờ ready không chứng minh hiệu chuẩn thật; guard read time không chứng minh ADC sync |
| E11 | Giao diện B4.7.1 | Hai summary khớp toàn bộ trường, người dùng xác nhận đã xem hết và ổn | [user preview confirmation](evidence/B4_7_USER_PREVIEW_CONFIRMATION.md) | Tách summary, NodeVM và USER-REPORTED GUI; không gọi là kiểm 8 node vật lý |
| E12 | Raw mô phỏng → 8 bộ lọc → curve B4.7.2 | IMPLEMENTED + HOST/SYNTHETIC: 725 raw frame/5.800 raw node record; 695 frame hướng, gồm 542 OK, 102 thiếu node, 51 epoch mismatch đúng chủ đích | [AHRS8 validation](validation/B4_7_2_AHRS8_VALIDATION.json), [attitude8.py](../attitude8.py), [simulate_attitude8.py](../simulate_attitude8.py), [hướng dẫn](RUN_SYNTHETIC_AHRS8.md) | 30 raw frame prefix không xuất thành frame hướng trong cảnh căn chỉnh lại. Bias 6 s + 6 s chỉ là mô phỏng. Chưa GUI user-confirmed, SPI thật, gia tốc tịnh tiến/nhiệt/da hoặc angle/curve accuracy thật |
| E13 | Số bài kiểm thử phần mềm | 104 host tests đạt, 0 skip ở mốc mã B4.7.2; gồm 88 bài trước + 16 mới | [AHRS8 validation](validation/B4_7_2_AHRS8_VALIDATION.json), [tests](../tests), [TEST_LOG](TEST_LOG.md) | 45/56/61/88/104 là các tổng ở mốc khác nhau, không cộng thành tổng mới; chưa kiểm EKF hoặc flash mới |
| E14 | Kiểm trục/góc X-Y trước repo | Pilot đã được ghi nhận trong nhật ký; chỉ viết dưới mức pilot/historical evidence | [TEST_LOG](TEST_LOG.md), archive được trỏ từ đó | Gá tự làm, có lượt rơi/chạm đã được ghi nhận; không đổi thành hiệu chuẩn đầy đủ hoặc độ đúng 3D. Cần raw/ngữ cảnh gốc nếu phân tích lại |

## Phần đã chốt yêu cầu hoặc thiết kế, chưa đủ để viết kết quả hoàn thành

| ID | Nội dung | Trạng thái hiện tại | Có thể viết | Còn cần |
|---|---|---|---|---|
| P01 | Hệ cuối 8 BMI270 SPI | Đã chốt mục tiêu, người dùng báo đã đặt; chưa nhận/kiểm | Kiến trúc mục tiêu, kế hoạch 1 → 2 → 8, chọn bus | Module thật, mapping/GPIO, driver, nguồn, thông lượng và capture/QC đa node |
| P02 | Bo BMI270 V1.3 và BOM | USER-REPORTED qua ảnh/mô tả; xem [BOM](HARDWARE_BOM.md) | Nhãn bo/pinout quan sát, vật tư và phương án nguồn dự kiến | Schematic/kiểm điện, bước chân, nguồn đủ tải và kích thước gá; không viết đã lắp xong |
| P03 | EKF/Kalman | Bắt buộc triển khai/đánh giá, **chưa có mã/kết quả** | Cơ sở lý thuyết có nguồn và kế hoạch trong [PLAN_EKF](PLAN_EKF.md) | Mô hình, mã, kiểm thử, đối chiếu baseline trên cùng dữ liệu; không gọi 104 tests là kiểm EKF |
| P04 | Heading chung, hướng gá, 7 khoảng cách | Chưa hiệu chuẩn/đo cho gá thật | Mô hình và phương pháp dự kiến theo [contract](CURVE8_CONTRACT.md) | Gá thực tế, đo vật liệu, căn chỉnh và kiểm lại sau reset; không dùng kích thước demo hoặc bài kê cũ |
| P05 | Sai lệch đường cong trên mô hình/cơ thể | Chưa có hệ 8 node thật và chuẩn hình dạng | Thiết kế thực nghiệm, chỉ số dự kiến và giới hạn | Dữ liệu tham chiếu độc lập, số lượt lặp, kết quả đầy đủ; không tự tạo RMSE/độ chính xác lâm sàng |
| P06 | Báo cáo LaTeX | Task đã được giao dưới dạng hướng dẫn, chưa nhận mẫu trong repo | Đề cương, phần đủ căn cứ ở bảng trên | ZIP mẫu, thông tin bìa, quy cách trường, kiểm biên dịch PDF |

## Cách sử dụng nguồn và hình

- Các báo cáo riêng là snapshot của mốc đó. Dòng “bước tiếp” hoặc “chưa làm” trong
  biên bản cũ không phủ định kết quả mới hơn trong STATUS/TEST_LOG.
- Code cho biết cách làm; bằng chứng thực nghiệm phải dẫn đúng biên bản và phạm vi.
  Phần lý thuyết cần tài liệu hãng/paper gốc đã kiểm, không lấy lời chat làm tài liệu khoa học.
- Khi chưa có bộ raw/figure gốc, tạo TODO cho hình đo thật; không dùng hình mô phỏng
  rồi đổi nhãn thành kết quả thực nghiệm. Biểu đồ mới từ mô phỏng phải có chữ SYNTHETIC.
- Không đưa raw, liên kết file riêng tư, boot/session hoặc dữ liệu nhạy cảm mới lên Git.
  Không đổi ngưỡng QC, bỏ mẫu hoặc fit lại bias trên đoạn chấm để làm kết quả đẹp.
- Các tuyên bố ADC completeness, yaw tuyệt đối, đồng bộ 8 node, GUI latency chuẩn,
  reliability dài hạn và độ chính xác đường cong thật vẫn chưa được chứng minh.
