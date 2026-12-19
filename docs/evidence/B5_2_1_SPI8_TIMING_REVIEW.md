# B5.2.1 — đối chiếu control/timing trên tám BMI270

Ngày đối chiếu20/12/2026. Nguồn: spi8_timing_compare_01.zip, nguyên bản giữ ngoài Git.
SHA256ZIP: 0fd564e4bde66778e6f96aaa913f306e60b25fdf0eff901d70fcedecfdc9b152

## Kết luận

Hai lượt đều đạt transport pilot và đủ tám node; binary–CSV–report khớp.
Chờ Serial.write là phần chiếm wall-time lớn nhất đã đo:13,914815 s/
window 30,010040 s≈46,37%, mean5,395 ms/call, max 9,417 ms.
Không cộng scan với UART vì UART có thể nằm trong scan/node_service.

Control:22.061records/30,001651s, node 90,01–92,87reads/s, max gap 26 ms.
Profiling:22.018records/30,007651s, node 90,97–93,41reads/s, max gap 26 ms.
Tổng record giảm 0,195% giữa hai lượt; một cặp không đủ chứng minh observer effect
bằng0 hoặc đo độ lặp lại. Không có cải thiện100 Hz trong profiling.

## Kiểm độc lập và hash

Giải mã mọi blockCOBS, kiểm CRC/header/nonce/packetseq, START/END, độ dài mỗi
record/batch; kiểm node/seq/timestamp, so từng số nguyên CSV với binary.
Tính lại node QC và timing; số thực dung sai1e-12, không đổi ngưỡng.
Số summary đúng là **28** (3×8+4); tài liệu trước ghi 29 là lỗi đếm trong văn bản.
Firmware/parser dùng28 từ đầu, hai file thật không thiếu metric.

| Lượt | Packet | Record | CRC/packetseq lỗi | Metric |
|---|---:|---:|---:|---:|
| spi8_control_01 | 2594 | 22061 | 0 | 0 |
| spi8_timing_01 | 2609 | 22018 | 0 | 28 |

| File | Byte | SHA256 |
|---|---:|---|
| spi8_control_01/serial.bin | 511288 | 09eda0add6960955831be6b94c17f11f390e5ee74bf8e2be53e00880194ec1f0 |
| spi8_control_01/samples.csv | 1026920 | 757983c8a33bd52f1cf4b34ab4c82319449e28d019f7dea79d6de12390a1a09f |
| spi8_control_01/report.json | 3931 | 55aad11733aac58a0d5965b1403d871852febf160a9dcdb611189f9cf7715f70 |
| spi8_timing_01/serial.bin | 511337 | aa287d68c194fa64859490457d0c63fb43afd36c0dba5bb35d21c7b26f025969 |
| spi8_timing_01/samples.csv | 1031846 | f36dfe67d97bd90eb91961c370a007be300a6ef81646e24d547f1526c4d3a2cd |
| spi8_timing_01/report.json | 9247 | 8aac730d96870e88c407a37d21d42910d3b8a576bfa6a38acd4721708a612fbd |

## Các phần thời gian

| Vùng | Mean | Max | Tổng/window |
|---|---:|---:|---:|
| Một STATUS/node |45,39–45,98µs|54µs lớn nhất|≈8,15% cộng8node |
| Sensorburst/node |287,00–289,71µs|297µs lớn nhất|≈21,14% cộng8node |
| Encode |64,62µs|114µs|0,56% |
| Serial.write |5,395 ms|9,417 ms|46,37% |
| Delay(1) |1,013ms|1,505ms|22,55% |
| Scan (bao gồm vùng con) |3,009ms|17,019ms|67,01% |

Đây là thời gian trôi qua quanh lời gọi, không phải CPU utilization/ADC latency.
Readback khi kết thúc không thuộc các metric nhưng có trong window chốt snapshot.
Cả hai đều không raw rail/counter delta0. Norm N5≈0,9848g còn mở cho đánh giá
offset/scale sau. Không suy ADC completeness, sampling sync hoặc accuracycurve.

## Chọn thay đổi tiếp theo

Đã đối chiếu HardwareSerial.cpp chính thức Arduino-ESP32 tag2.0.17:
constructor khởi tạo _txBufferSize=0; setTxBufferSize phải gọi trước begin,
size>FIFO mới chọn TX ringbuffer. Đây là cơ sở thử request2048 byte trước
Serial.begin trong pilot UART0. Không tăng baud, bỏdelay, đổiSPI/INT1/ODR hoặc
đổi QC đồng thời. Dữ liệu cho thấy chờUART là mục tiêu ưu tiên; chưa chứng minh
một mình TX buffer giải quyết toàn bộ gap.

Code thử nghiệm mới +159 host tests đã có, chưa có upload/capture thật sau sửa.
Bài tiếp: cùng bo/dây, --profile vào spi8_txbuf_01; so serial_write và gap/rate
với phiên timing này. Dù hàm write bớt chờ, vẫn phải kiểm CRC/counts/độ trễ vì
buffer không làm baud nhanh hơn và có thể tích hàng đợi.

Nguồn triển khai:
https://github.com/espressif/arduino-esp32/blob/2.0.17/cores/esp32/HardwareSerial.cpp
