# B4.4 V2 firmware — RAW8 v1 và event/control v1

RAW8 type=1 giữ nguyên B4.3: header24 + 8 records×32 + CRC4 =284 body, tối đa287 wire.
Source flag synthetic=0 trên firmware hiện tại; N0 I²C, N1…N7 OFFLINE.
Boot_id là token lần boot, không phải định danh vật lý duy nhất.

## Gói event type=2

Cùng header little-endian `<2sBBIIQBBH>`:

| Trường | Giá trị/ý nghĩa |
|---|---|
| magic/version/type | T8 / 1 / 2 |
| seq | Event sequence riêng, không trộn với frame_seq của raw |
| boot_id | Cùng lần boot với raw |
| time_us | MCU lúc tạo event |
| node_count | 0 |
| source_flags | Bit0 synthetic; còn lại0 |
| record_bytes | Số byte JSON UTF-8 (1…2048), không phải record32 trong type này |

Tiếp sau header là JSON object có key `event`, rồi CRC32 u32 little-endian tính trên
header+JSON. Toàn bộ được COBS encode, kết thúc byte0. Cận body2076/wire2086byte.
JSON parser từ chối NaN/Infinity, payload không phải object hoặc thiếu tên event.
Độ dài packet buffer bị chặn. Event và RAW dùng chung một luồng binary;
không xen log debug ASCII từ ứng dụng vào giữa packet.

## Điều khiển PC→ESP32

Lệnh ASCII theo dòng tối đa95 ký tự; **chiều lệnh này chưa có CRC**:

| Lệnh | Hành vi |
|---|---|
| STOP | Dừng RUN bằng run_end reason=stopped, hoặc về IDLE |
| HELLO | Trả info về firmware/config/readiness |
| OPEN + 32 ký tự hex thường | Gắn session_id mới; xóa trạng thái bias/verify |
| BIAS | Chờ3s rồi lấy bias60s, heartbeat progress mỗi1s |
| VERIFY | Chờ3s rồi đo60s mới, không refit bias |
| START + số giây1…600 | Yêu cầu bias verified, đọc lại cấu hình, gửi run_start rồi raw |

Lệnh không hợp lệ/dài/busy tạo event error. JSON xác nhận session/duration/config
giúp host phát hiện sai nội dung lệnh; đây chưa phải cơ chế kiểm toàn vẹn hai chiều đầy đủ.

## Ràng buộc phiên

Host tạo session_id ngẫu nhiên128bit và yêu cầu event session phản hồi đúng nó.
Sau đó mọi event phải cùng boot/session, không nhận source synthetic trong logger live.
Raw không mang session_id128bit; được ghép vào phiên sau run_start của cùng boot,
frame_seq bắt đầu0, tăng liên tục; read_seq N0 bắt đầu1 và chỉ tăng khi đọc mới thành công.
Không ghép qua boot reset. Session/boot là định danh vận hành, không phải xác thực bảo mật.

Metadata truyền config đã đọc lại, core revision, mapping, unit scaling và bias/verify riêng.
Chỉ sau validate config+verify, host mới ghi giá trị đổi đơn vị; raw luôn còn trong binary.
N1…N7 OFFLINE không được đổi thành số đo0 hoặc dữ liệu nội suy để gọi là node thật.

run_end có số frame/validN0/read-error/tx-error/start/end. Host yêu cầu reason=duration,
số đếm trùng, seq/time tăng, không parser error trong phạm vi run, không invalid/rail N0,
span≥90%thời lượng, count≥80%ODR×thời lượng, và read rate80…120Hz (gate pilot).
Đây không kiểm mọi đặc tính ADC/timestamp/filter/mounting/hướng hoặc độ đúng góc.

CRC/parse lỗi ngoài phạm vi run (ví dụ text khởi động) được giữ trong serial.bin và tổng QC;
gates của run tính đúng từ packet run_start tới run_end, kể cả khi chúng chung một read chunk.
Không đánh đồng timestamp nhận chunk với thời gian nhận từng bit trên wire.

## Lớp stale

Producer NOT_READY nếu chưa có pair data-ready, không gửi cache như OK.
Thông thường phát raw theo fresh data; khi không fresh, gửi trạng thái tối đa mỗi50ms;
quá1s không fresh hoặc lỗi API thì kết thúc lỗi.
Host trong phiên timeout3s không có packet CRC/schema hợp lệ, và có deadline từng pha.
Chưa có GUI đường cong trong bản này; trạng thái lỗi được ghi và capture dừng.

## Kiểm/tài liệu API

- [Arduino-ESP32 I²C](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/i2c.html): Wire và setTimeOut.
- [pySerial API](https://pyserial.readthedocs.io/en/latest/pyserial_api.html): timeout, write_timeout, open/reset behavior.
- Bosch API trong lib giữ nguyên snapshot do người dùng cung cấp; giấy phép/snapshot đi kèm.

Format event và gates là thiết kế dự án; API tham khảo không chứng nhận định dạng này.
Không có thay đổi I²C→SPI ở bước này. Upload baud giữ115200, truyền dữ liệu mới cấu hình460800;
physical UART8N1 budget raw100Hz≤28700B/s≈62,3% của460800, chưa tính overhead khác/đo benchmark.

V2 sửa cách kiểm timeout sau I/O; version của wire vẫn là1. Ở firmware I²C đã lưu, marker là bmi270_crc_i2c_one_v2, logger V2 từ chối markerV1. Xem archive/V2_TIMEOUT_FIX.md.
