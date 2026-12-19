# B5.2.1 — profiling SPI/poll/UART trên tám node

Mã và host tests đã chuẩn bị; người dùng chưa upload/thu hai lượt mới.
Hướng dẫn [Tung_13](../Tung/Tung_13_Do_thoi_gian_SPI_UART.md).
Giữ môi trường esp32s3_spi_eight, CS/bus/ODR/range và UART 250000 như baseline.

## Tương thích và phép đo

RUN8,<nonce8hex> vẫn chạy đường dữ liệu thường. PROF8,<nonce8hex> yêu cầu
profiling; chỉ mã mới hiểu lệnh. Header SPI8 v1/raw records không đổi. Thêm loại
gói 4 PROFILE v1 chỉ có khi được yêu cầu, sau batch cuối và trước END.
Parser cũ từ chối loại 4; logger mới phải dùng --profile để nhận. Không âm thầm
đọc bản profiling như format cũ. CLI/CSV/raw và ngưỡng pilot cũ giữ nguyên.

Payload 27 byte little-endian <BBBIQIQ>:
version u8=1, metric u8, node u8, calls u32, total_us_u64, max_us_u32, window_us_u64.
Metric 0/1/2 lần lượt STATUS/sensor burst/node service với node 0…7;
metric 3/4/5/6 lần lượt scan/delay/encode/serialwrite với node 255. Tổng28 metric,
kể cả count0. Parser kiểm khóa, trùng khóa, window thống nhất, total/max/count,
đủ metric và calls sensorburst khớp số record. Gói vẫn có CRC/nonce/packet seq.

collecting chỉ bật sau START và tắt trước gửi summary. Trong run chỉ đọc
esp_timer và cộng counter; không gửi log riêng mỗi mẫu. Chốt snapshot sau flush
và postflight; window gồm phần này, còn cấu hình/init không thuộc counter.
START/PROFILE/END không thuộc thời gian serial_write được báo; flush dữ liệu
cuối thuộc counter. Metric hoàn tất/scan lỗi có thể không được cộng nếu finish
tắt collecting khi scope còn mở; run lỗi vẫn phải FAILED và không dùng làm timing
đại diện cho run duration. Bộ đếm không là đo CPU utilization.

STATUS/sensor tách riêng. node_service bao hàm các mục con và flush trong node;
scan bao hàm các node, còn flush ở cuối scan không nằm trong scan. Không cộng
các tổng lồng nhau. UART chỉ là wall-time hàm write, không phải delivery latency
hoặc thời gian dây/PC. Giao thức không cung cấp khẳng định đồng bộ ADC.

## Kiểm

158 tests PASS,0 skip trong bộ hiện hành: actual sketch và Bosch C trên host,
gồm4 ca mới về summary, UART wait giả lập4ms, profile/non-profile và summary lỗi.
Stub giữ hằng TX toàn cục để bắt xung đột Arduino. Host chưa là build/upload ESP32,
không mô phỏng được FreeRTOS/UART/dây thật. Không thay ngưỡng để PASS.
Không đổi source Bosch. Firmware chưa tối ưu nút thắt; đây là bước đo trước.

Baseline phần cứng: docs/evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md.
Cần hai run control/profile trên cùng firmware/dây để kiểm observer effect trước
khi so với baseline lịch sử (người dùng từng tự sửa Reason::TX).
