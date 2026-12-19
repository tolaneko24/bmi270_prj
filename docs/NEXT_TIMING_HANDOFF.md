# Bàn giao task kế — profiling tám BMI270 SPI

**Task timing hoàn tất ở mức pilot bo trắng:** đã audit run TX buffer mới,
nhịp98,97–101,54/s,max gap13,297 ms,CRC/seq đúng.
Không tiếp tục tăngbaud/đổiINT1 vì chưa có nút thắt cần giải quyết.
Chuyển [Tung_15](../Tung/Tung_15_Tach_node_va_kiem_day_cuoi.md).
Nghiệm thu dài/latency/dây cuối là phần còn mở, không tựtick từ run 30 s.

**Mốc20/12:** đã audit đủ hai run. Bước profiling thật hoàn tất trong phạm vi
ZIP được gửi; chờ Serial.write là nút thắt ưu tiên (46,37%window,max 9,417 ms).
Đã chuẩn bị thửTX buffer 2048 byte/159 host tests, chưa đo bản đó. Bước kế là
[Tung_14](../Tung/Tung_14_Thu_TX_buffer_UART.md), không lặpcontrol/profile cũ.

**Kết quả chuẩn bị mới:** đã đọc sketch/driver/API; có firmware timer/counter,
summary cuối run và logger --profile. 158 host tests đạt; lệnh Windows đã giao ở
[Tung_13](../Tung/Tung_13_Do_thoi_gian_SPI_UART.md). Phần code/host đã hoàn thành.
Còn mở: build/upload ESP32, hai lượt control/profile và audit thực tế, sửa nút thắt
có đối chứng. Chưa xác nhận UART hoặc SPI gây gap. Các ô bên dưới giữ danh sách
giao việc gốc; trạng thái hiện hành là đoạn cập nhật này.

**Trình tự phần cứng:** một lượt profiling có đối chứng trên bo trắng hiện có trước;
sau đó chuyển sớm sang dải/dây cuối, giữ firmware/config để kiểm lại nguồn,
lỗi và timing (60 s, rồi 10 phút khi ổn). Chỉ bias/căn hướng/kiểm curve sau
khi gá cuối đã có. Làm đế/nhãn song song; chưa có xác nhận đã tách node.
Không đổi cả dây và firmware trong cùng phép đối chứng đầu tiên.

## Trạng thái đầu vào

Đọc AGENTS, STATUS, KNOWN_ISSUES và
[evidence](evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md) trước khi sửa.
Baseline mã: b4f7f45 (người dùng tự sửa Reason::TX; không có hash firmware bo);
baseline audit: 3e7c609, spec/lịch:5f4c018. Phiên thật 21.946 records/30 s,
89,47–93,06 reads/s/node; gap tới 26 ms, CRC/sequence đúng.
Không dùng cấu hình hay code đã có để suy ra đã đạt accuracy/sync.
Spec95–105/s là mục tiêu đề xuất, không phải gate pilot80–120/s hiện có.

**Quyết định cập nhật của người dùng:** mạch tự thiết kế chưa debug nên hiện
không sử dụng được; dùng ESP32-S3 DevKit và module BMI270 cho bản demo. Mạch
riêng để phát triển sau, người dùng tự trao đổi với GVHD, không đặt việc đó
thành điều kiện chặn tiến độ hiện tại. Hệ hiện tại không có từ kế; từ kế và
ứng dụng điện thoại để mở rộng. Giữ chuyển EKF lên ESP32 ở cuối lộ trình sau
khi bản PC chạy đúng với tám node thật; chưa có triển khai hoặc đo tài nguyên MCU.

## Nhiệm vụ được bàn giao, chưa thực hiện

- [ ] Đọc actual src/spi_eight.cpp, include/spi_port.h và API Bosch; xác định
  vùng cần profile, gồm STATUS, sensor burst, vòng quét, encode/gửi UART và delay.
- [ ] Thêm thống kê thời gian nhẹ theo vùng/node, có mean/max và số lần nếu cần;
  kiểm số đo monotonic trước/sau I/O, không uint64 underflow. Không printf từng
  mẫu, không thêm log gây nghẽn UART rồi nhận đó là timing baseline.
- [ ] Giữ ODR 100 Hz, ranges, 1MHz mode0, UART 250000 và mapping hiện hành trước
  lần đối chứng. Không vội đổi sang INT1/FIFO hoặc tăng baud.
- [ ] Nếu format thay đổi, version/decoder/test và tài liệu phải nhất quán;
  giữ lỗi/END/counts/session kiểm được, không âm thầm làm hỏng parser cũ.
- [ ] Kiểm actual sketch với mocks và Bosch C; Arduino stub phải giữ TX toàn cục
  để bắt lại lỗi build213. Host không thay ESP32 build/upload.
- [ ] Chuẩn bị full code, lệnh Windows với đường dẫn PlatformIO đầy đủ, script
  capture, tên output mới, thông báo pha và hướng dẫn gửi đủ raw/CSV/report.
- [ ] Sau file thật mới đối chiếu thời gian, CRC/seq/gap/counts, kiểm hiệu ứng
  profiling. Nếu chưa rõ nguyên nhân, ghi đúng giả thuyết; không khẳng định UART
  hoặc GPIO hỏng chỉ từ biểu đồ.
- [ ] Sửa nút thắt có căn cứ và so cùng điều kiện với baseline. Không nới QC/spec.
  Không dành toàn bộ tuần để đuổi100 Hz; tiếp tục tích hợp với timestamp thực và
  giới hạn ghi rõ nếu cần. Chỉ tick đã đo khi có log/report xác nhận.

## Sau task này

Nguồn/dây/gá cuối → node identity → bias/verify8 → căn hướng chung →
SPI8 adapter/EKF PC/curve/live → mốc ngoài → đóng băng/báo cáo.
EKF MCU là bước triển khai cuối sau kiểm PC, có profiling và parity riêng.
Báo cáo làm song song ở nhánh riêng theo REPORT_LATEX_GUIDE, không sửa raw/QC.

## Bàn giao trong lượt này

Chỉ có tài liệu và quyết định phạm vi. Chưa có firmware profiling, số timing,
raw đối chứng mới, live8 thật hoặc EKF MCU. Người dùng chưa cần đo/nạp lại.
