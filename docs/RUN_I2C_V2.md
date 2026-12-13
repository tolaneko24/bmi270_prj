# TUNG — B4.4 V2: một BMI270 I²C thật, sửa timeout sau gói đầu

> Bài I²C cũ: khi cần build hoặc nạp, mở [bản Git đã lưu](https://github.com/tolaneko24/bmi270_prj/tree/2127a5768230b6bf90e18765c4b6a6a5c214a26f).
> Nhánh SPI hiện chỉ build firmware SPI.

**Bản V2 sửa lỗi firmware V1 báo `no_data` ngay sau một gói.**
Giữ nguyên ngưỡng QC, range/ODR, bias/verify và cấu trúc gói. Phải nạp firmware V2
và chạy `capture_crc.py` trong thư mục V2; không chỉ đổi script Python.
Khi kết nối, logger phải hiện `Connected firmware: bmi270_crc_i2c_one_v2`.
Giữ toàn bộ `crc_i2c_01` làm bằng chứng lỗi; lượt chạy lại dùng `crc_i2c_02`.
Xem `archive/V2_TIMEOUT_FIX.md` để biết nguyên nhân và kiểm hồi quy.

Ngày: 07/12/2026. **Full project riêng để build/upload bằng PlatformIO.**
Đã kiểm logic trên host/mocks; **chưa build bằng toolchain ESP32 và chưa chạy phần cứng**
trong môi trường tạo file. Kết quả trên bo của bạn là bước kiểm tiếp theo.

## Bước này làm gì? Kết quả mong muốn?

ESP32 đọc BMI270 hiện có, phát gói raw N0…N7 có CRC. Chỉ N0 có phần cứng thật;
N1…N7 báo OFFLINE. PC kiểm phiên/config/bias, nhận và lưu dữ liệu, kiểm CRC/thứ tự/thời gian,
đối chiếu số gói với thông báo kết thúc.

Mong muốn ở lượt đầu: `status: complete`, `pass_transport_pilot: true`,
N0 có dữ liệu, bảy node còn lại OFFLINE; không lỗi CRC/read/tx, không mất seq quan sát.
Đây là kiểm đường truyền một node, chưa phải hệ 8 node thật hoặc kiểm độ đúng góc.

**Không cần H/L hoặc kê bo cho bài này.** Giữ bo nằm yên trên bàn/gá chắc.
Với bài góc trong tương lai, hỏi/xác nhận lại H, L và trục quay theo cách kê thực tế;
bo hình chữ nhật nên không tự dùng lại một L cho hai hướng.

## 1. Phần cứng giữ như bản I²C đã chạy

| Thành phần | Cấu hình |
|---|---|
| MCU | ESP32-S3 DevKitC-1 N16R8 |
| BMI270 | Module I²C hiện có, địa chỉ 0x68 |
| SDA / SCL | GPIO8 / GPIO9 |
| Bus | I²C 100 kHz; timeout yêu cầu 20 ms |
| Sensor ODR/range | 100 Hz, ±4 g, ±500 °/s, giữ filter baseline |
| Board→PC của project mới | 460800 baud cấu hình |
| Upload | 115200, giữ như cũ |

Giữ nguồn/GND/cách nối đang chạy ổn; không đổi sang SPI ở bước này.
Chưa cần TCA hoặc thêm cảm biến. Chưa chốt GPIO cho bộ SPI đang chờ hàng.
PlatformIO không thêm cờ USB/PSRAM, không thay partitions/flash size so baseline.
Nếu Serial thực là native USB thì baud khai báo không phải tốc độ bit trên dây;
độ tin cậy/thông lượng vẫn phải kiểm trên kết nối thực.

## 2. Giải nén và nạp full firmware

1. Giữ lại project cũ để đối chiếu/quay lại. Giải nén ZIP này vào **thư mục mới**.
2. Trong VS Code chọn **Open Folder**, mở thư mục chứa `platformio.ini` của bản mới.
3. Cắm ESP32 như trước, dùng PlatformIO **Build**, sau đó **Upload** với env `esp32s3`.
4. Nếu Build/Upload lỗi, gửi nguyên phần lỗi đầu tiên để sửa; chưa chạy logger với firmware cũ.
5. Đóng PlatformIO Serial Monitor và các chương trình đang giữ COM5 trước khi chạy logger.

`src/main.cpp`, các header và toàn bộ Bosch SensorAPI đã có sẵn, không cần chắp code.
Nguồn Bosch core được chép nguyên từ bản đã chạy, kèm giấy phép/source snapshot.

**Serial Monitor sẽ không hiện bảng CSV đọc được:** board phát binary.
Ký tự lạ trong monitor không dùng để kết luận sensor lỗi. Dùng logger đi kèm để giải mã.

## 3. Cài Python dependency và chạy

Trong terminal tại thư mục project mới:

```powershell
py -m pip install -r requirements.txt
py capture_crc.py --port COM5 --seconds 60 --out data/crc_i2c_02.csv --notes "B4.4 V2 timeout fix; one physical I2C node; static transport test"
```

Nếu cổng thay đổi sau nạp/cắm lại, dùng cổng Windows/PlatformIO đang nhận thực tế.
Không chạy `capture_bmi270.py` hoặc script B4.3 để đọc firmware này.

Logger tự thực hiện:

1. Gửi STOP/HELLO, xác nhận đúng firmware/cấu hình và mở nhãn phiên mới.
2. **BIAS:** chờ 3 giây rồi đo yên 60 giây.
3. **VERIFY:** chờ 3 giây rồi đo một đoạn yên 60 giây độc lập.
4. Nếu verify đạt, tự ghi raw binary/CSV trong 60 giây.
5. Nhận thông báo kết thúc có CRC, đối chiếu số gói, đóng file/cổng và in SAVED.

Giữ board/dây yên trong cả lượt đầu, tránh chạm bàn. Tổng thường khoảng 3–4 phút;
thời gian chờ ngắn sau mở cổng chỉ phục vụ khởi tạo/reset, không phải thời gian ổn nhiệt đã xác thực.
Màn hình có báo số mẫu trong lúc lấy bias/verify và báo RECORDING khi bắt đầu ghi.

Đầu ra mong muốn:

```text
Giu board yen: BIAS 60 s, sau do VERIFY 60 s. Moi giai doan cho 3 s.
...
RECORDING 60 s: N0 that, N1..N7 OFFLINE. Cho thong bao SAVED.
...
"status": "complete"
"pass_transport_pilot": true
...
SAVED: dong cong serial va cac file. Co the rut nguon sau dong nay.
```

Nếu `qc_failed`, xem gate nào false và gửi bộ file; không tự chỉnh ngưỡng để lấy PASS.
Khoảng 80…120 Hz là gate kỹ thuật sơ bộ của bản thử, không phải thông số sai số hãng.
Số record thực tế không phải bằng đúng 6000. Không suy mất ADC từ số dòng hoặc read_seq.

## 4. Bốn file cần gửi lại

| File | Nội dung |
|---|---|
| data/crc_i2c_02.csv | 8 dòng cho mỗi frame, raw và đơn vị được đổi theo cấu hình đã xác nhận |
| data/crc_i2c_02.serial.bin | Byte nhận nguyên trạng, gồm cả metadata/control packet và noise khởi động nếu có |
| data/crc_i2c_02.metadata.json | Phiên/boot/config/bias/verify/end/QC hoặc lỗi rõ ràng |
| data/crc_i2c_02.events.jsonl | Các sự kiện đã qua CRC/schema, kèm mốc PC nhận |

CSV có nhiều dòng OFFLINE là **đúng thiết kế**. Ô đo của node OFFLINE để trống,
không phải sao chép N0 hoặc số đo 0. Các trục raw giữ trước application bias;
gyro °/s được trừ bias riêng của phiên N0. Không có góc roll/pitch/yaw hoặc curve trong bản logger này.

Logger từ chối ghi đè nếu một trong bốn file đã tồn tại. Lượt sau dùng `_02`, `_03`…
Nếu fail bias/timeout vẫn giữ bằng chứng nhận được và metadata lỗi; CSV có thể rỗng.
Đợi SAVED và terminal trả về rồi mới rút nguồn. Ctrl+C là hủy phiên, không được báo complete.

## 5. Phạm vi đạt và việc chưa làm

- PASS chỉ áp dụng tiêu chí transport một node của phiên. Không chứng minh độ đúng góc,
  không chứng minh không mất mẫu ADC, không chứng minh đồng bộ/tốc độ tám node.
- Firmware kiểm readback cấu hình; mỗi OPEN phiên mới phải lấy bias và verify mới.
- Raw `t_read_us` là mốc MCU ngay trước data read; `t_frame_us` trước quét batch.
  Sensor counter là raw 24 bit. Mốc PC là thời điểm nhận chunk, không phải ADC timestamp/latency đã hiệu chuẩn.
- Nhãn nguồn hardware trên wire là khai báo của firmware, cần đối chiếu file/thiết bị thật;
  biên bản kiểm đi kèm chỉ dùng phần cứng giả lập.
- Nếu lỗi bus khi đang ghi: gửi record N0 IO_ERROR rồi kết thúc có lý do.
- Nếu cả luồng im hoặc CRC liên tục hỏng: host timeout và kết thúc thất bại.
- Nếu boot đổi: không ghép với phiên cũ, giữ file rồi dừng; không tự reconnect để trộn dữ liệu.
- Thử ngắt/reset/kết nối lại là lượt riêng **sau khi phiên bình thường được đánh giá**;
  chưa yêu cầu bạn rút dây/reset trong lượt chạy lại `_02`.
- Hệ cuối đã chốt **8 BMI270 SPI**. Hàng về sẽ kiểm 1 SPI→2→8; chưa có SPI code/bench trong project này.
- Bộ lọc quaternion/HTML cũ giữ ở project cũ. EKF offline vẫn là hạng mục chưa triển khai.

## 6. Nguồn và kiểm có thể chạy lại

`protocol8.py` và encoder RAW8 giữ layout B4.3. `packet_stream.py` bổ sung type-2 event JSON
có CRC; bản decoder B4.3 chỉ có raw không thay thế được bản mới. Xem `PROTOCOL.md`.

Tùy chọn kiểm host, không cần để nạp/chạy thông thường:

```powershell
py -m unittest discover -s tests -v
```

Bài thứ hai cần g++ để chạy actual `main.cpp` với Arduino/Wire/clock/Bosch mocks.
Nếu không có g++, các kiểm đó được skip; không cài compiler chỉ để dùng logger.
Môi trường tạo file đã chạy **18 + 18 tests, không skip**; bytes C++/Python tương thích,
mock phiên thường, CRC hỏng, fragmentation, reset, lỗi bus, thiếu end, timeout và metadata sai đều được kiểm.

V2 thêm thời gian trôi trong lời gọi I²C mock (150 µs status, 750 µs đọc dữ liệu),
clock ADC mock độc lập, phiên60s và trường hợp thật sự hết fresh-data hơn1s.
Đây là các thời gian tự tạo cho kiểm hồi quy, không phải đo timing phần cứng của bạn.

**Chưa có PlatformIO/ESP32 toolchain ở môi trường tạo file**, nên không coi kiểm host
là build/flash ESP32 thành công. Giữ `validation/B4_4_V2_HOST_VALIDATION.json` để biết chính xác mức đã kiểm.

Trong repo starter, demo/offline_decode B4.3 nằm tools/protocol_demo; fixture C++ ở tests/fixtures. Runtime và main.cpp giữ nguyên V2, không cần nạp lại chỉ vì tổ chức thư mục.
