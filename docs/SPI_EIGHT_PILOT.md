# B5.2 — thử thu tĩnh tám BMI270, SPI8 v1

Điều kiện đầu vào: giữ dây/tám CS đã qua [probe trên bo thật](../Tung/Tung_08_Probe_tam_node.md).
Mã và kiểm host đã có. ESP32 build/upload thật, dữ liệu tám luồng và đo
nguồn khi thu **chưa có**. Hướng dẫn người dùng: [Tung_09](../Tung/Tung_09_Thu_tam_node_SPI.md).

ESP32 dùng polling từng STATUS, DRDY accel+gyro; cùng SPI mode 0, 1 MHz,
ODR cấu hình 100 Hz, accel ±4 g, gyro ±500 °/s như bài cặp. Kiểm đọc lại mỗi node
trước/sau. Ghi thời điểm ngay trước lần đọc burst trên đồng hồ chung của MCU và
giữ sensor counter 24-bit từng chip. Thứ tự CS và timestamp đều là thứ tự đọc,
không phải mốc ADC/synchronization. Không dùng bias từ bài cặp để tự gắn nhãn
đã bù cho file này. Cùng chip ID không chứng minh duy nhất từng module/vị trí.

## Dạng trên dây và tiêu chí

UART 250000, 8N1, tối đa danh nghĩa 25 kB/s. Khi đọc xấp xỉ 800 bản ghi/s,
20 byte/bản ghi là 16 kB/s trước overhead; batch truyền tối đa 16 mẫu hoặc
flush từ 10 ms, nhằm giữ tải danh nghĩa gần 19 kB/s ở mức 100 batch/s. Đây
là dự toán, không phải kết quả thông lượng thật. Giao thức riêng `S8` v1,
không đọc nhầm với RAW8 I²C hoặc ASCII pair.

- Start khi nhận lệnh `RUN8,<8 hex>`; firmware trả các khung START/BATCH/END với
  cùng nonce và số thứ tự gói. COBS + NUL; CRC32 trên header và payload,
  little endian. END có lý do, node lỗi nếu có và bộ đếm của tám node.
- Batch lưu mốc MCU 64-bit; mỗi bản ghi: node u8, seq u16, độ lệch đọc u16,
  counter 24-bit và sáu int16. PC giữ bản byte, CSV thô, JSON kiểm tra.
- Trọn phiên: đúng schema/nonce/seq/CRC, thời gian đủ, số mẫu khớp END, không
  rail, từng node có khoảng quan sát ≥95% thời lượng và tốc độ đọc 80–120/s.
  Hai ngưỡng cuối là sàng lọc kỹ thuật, không phải thông số chấp nhận của
  Bosch/IEEE. Báo gap >15 ms để rà, không tuyên bố số mẫu ADC mất. Dữ liệu
  vật lý phải được đối chiếu độc lập sau khi người dùng gửi đủ file.
- Host thật sự chạy sketch và Bosch C với tám chip giả có giá trị gyro riêng;
  kiểm wrap counter, xác định node sai chip/mất kết nối/hết DRDY, hỏng CRC,
  mất gói, nhầm phiên/giao thức, không có END và giữ file cũ. Mô phỏng không
  có tranh chấp UART, dây/nguồn hoặc tín hiệu thật.

ENV `esp32s3_spi_eight` tách nguồn. Hai môi trường một node và cặp vẫn có sẵn;
cặp giữ mặc định. Khi đạt pilot mới đánh giá đường truyền với dây cuối, định danh
vị trí từng node, bias/verify theo phiên, căn gá và ghép vào EKF/curve.
