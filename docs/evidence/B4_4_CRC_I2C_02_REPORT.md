# TUNG — B4.4: kiểm độc lập crc_i2c_02 trên dữ liệu người dùng

Ngày: 07/12/2026. **Kết luận: PASS kiểm truyền dữ liệu một BMI270 I²C trong phiên này.**
Firmware V2 đã chạy hết lượt ghi; lỗi V1 dừng sau một frame không xuất hiện ở lượt 02.
Đây là dữ liệu người dùng thu trên bo, tách biệt với các test host/mocks trước đó.

## 1. Kết quả chính

| Nội dung | Kết quả kiểm lại |
|---|---:|
| Firmware trong event có CRC | bmi270_crc_i2c_one_v2 |
| Node đang đọc thật theo cấu hình phiên | N0; N1…N7 OFFLINE |
| Raw frames | 5933 |
| Dòng CSV | 47464 = 5933 × 8 |
| Dòng OFFLINE | 41531 |
| Thời lượng từ run_start/end MCU | 60.000962 s |
| Span từ read đầu tới read cuối N0 | 59.991852 s |
| Tốc độ read quan sát N0 | 98.880095 Hz |
| Gói sự kiện có CRC | 134 |
| Tổng gói qua CRC/schema | 6067 |
| Gói lỗi/loại trong đoạn ghi | 0 |
| Khoảng trống/lặp/lùi frame_seq hoặc read_seq N0 | 0 |
| Raw chạm giới hạn int16 | 0 |
| Kết thúc | duration, count firmware/PC khớp |

Tất cả gate pilot trong metadata được tính lại và khớp, không chỉ đọc status complete.
Gói đầu/đếm N0 và dữ liệu sau chuyển đổi cũng đối chiếu với binary từng record.

## 2. Cách đối chiếu bốn file

Script đi kèm tự giải mã COBS, unpack little-endian bằng struct và tính CRC32 bằng zlib;
không import decoder từ firmware/logger để đưa ra kết luận này.

- Giải mã toàn bộ byte binary: 6067 packet hợp lệ, 5933 raw và 134 event.
- Kiểm mọi header, boot/source, ID duy nhất, trạng thái, placeholder và timestamp.
- Frame_seq liên tục 0…5932, read_seq N0 liên tục 1…5933; không ghép boot khác.
- Tất cả measurement/status/counter/time trong 47464 dòng CSV khớp binary.
- Mọi giá trị g và gyro đã trừ bias được tính lại, độ lệch số học lớn nhất với CSV = 0.0.
- 134 event headers/payloads khớp JSONL; configuration/bias/verify/run_start/run_end khớp metadata.
- Ô đo OFFLINE trong CSV để trống đúng quy ước, không coi placeholder wire0 là số đo0.
- Mốc PC nhận trong CSV/JSONL nhất quán và không lùi; chúng không nằm trong binary nên không thể tái tạo độc lập từ binary hoặc coi là latency chuẩn.

## 3. Bias và kiểm chứng

Bias phiên N0: [-0.109900316, -0.386225078, -0.196263056] °/s.
Lấy bias5933 samples/60s rồi verify bằng5933 samples/60s riêng; summary event qua CRC,
metadata trùng event và stillness/verify báo PASS.

| Trục | Residual trong verify, từ event (°/s) | Mean sau bias trong raw ghi60s, tính độc lập (°/s) | SD raw ghi60s sau bias (°/s) |
|---|---:|---:|---:|
| X | -0.002024046 | -0.003158232 | 0.045499677 |
| Y | -0.004441586 | -0.007118882 | 0.042219671 |
| Z | 0.003430849 | 0.001177908 | 0.045966750 |

Cả ba mean trong đoạn ghi đều nhỏ hơn0,05°/s về trị tuyệt đối. Không fit lại bias
trên đoạn ghi để ép mean về0. Residual0 trong chính bias_updated là kết quả tự trừ
mean đoạn fit, không phải kiểm chứng độc lập; kết luận verify dùng đoạn sau.

Raw samples trong hai đoạn calibration không được ghi vào binary, nên không thể
tính lại mean/SD/bias của chính hai đoạn đó. Chỉ có thể kiểm CRC và sự thống nhất
các summary, rồi tính độc lập đoạn raw thứ ba đã ghi đầy đủ.

## 4. Accel và các dao động ngắn

Norm accel đoạn ghi: mean **1.008798920 g**,
SD sample **0.001665200 g**,
min/max **0.984314758/1.032071819 g**.
Mean lệch1g khoảng **0.8799%**, chưa được hiệu chuẩn scale/misalignment định lượng.

Biểu đồ có các dao động ngắn trong accel/gyro, rõ hơn khoảng11s,25s và45s.
Chưa quy kết nguyên nhân rung/va chạm/cảm biến khi không có đối chiếu thao tác.
Giữ nguyên toàn bộ dữ liệu, không loại mẫu để làm đẹp. Chúng không tạo lỗiCRC
và không chặn kết luận transport; không gọi cả phiên là dữ liệu noise lab hoàn toàn bất động.
Không yêu cầu thu lại bài góc X/Y chỉ vì các dao động này.

## 5. Thời gian đọc

Interval N0: mean **10113.258935 µs**,
SD sample **320.232937 µs**,
median **10000.0 µs**,
min/max **8875/11000 µs**;
interval>15ms: **0**.

SD≈320µs chưa đạt mục tiêu<200µs nếu giữ tiêu chí timing trước đây. Điều đó không
làm CRC pilot thất bại; nguồn jitter chưa được quy tách. Tốc độ98,88Hz là tốc độ read
quan sát, không tự đồng nhất với ODR100Hz hoặc kết luận mất bao nhiêu mẫu ADC.

Sensor-counter delta trung bình 255.971173 ticks,
SD 8.106150 ticks; min/max225/279.
Counter tăng trong đoạn60s, không wrap ở đây; vẫn không phải ADC timestamp đã kiểm chuẩn.
Read_begin−frame_begin mean≈462.018µs
phản ánh lịch đọc status/data, không phải độ trễ tính từ ADC hoặc skew tám node.

## 6. Vì sao tổng decoder có93 rejected?

Kiểm theo vị trí byte xác nhận **toàn bộ93 block lỗi COBS nằm trước packet READY đầu tiên**.
Không có block lỗi trong calibration/events hợp lệ hoặc60s raw; tổng CRC mismatch0.
Đây là byte không phù hợp framing ở phần khởi tạo, phù hợp tình huống text/nhiễu lúc mở
cổng/reset; chưa chứng minh chính xác nguồn của chúng chỉ từ binary.
Giữ nguyên các byte đó trong file; không cộng nhầm vào lỗi truyền của đoạn ghi.

## 7. Phạm vi đạt và bước tiếp

Đạt một phiên truyền thật N0 với CRC/config/session/count đã đối chiếu độc lập,
và xác nhận V2 đã chạy hết thời lượng ở phiên02. Chưa kiểm reset/ngắt/kết nối lại
trong lúc ghi, chưa reliability dài hạn, chưa AHRS/EKF hoặc độ đúng góc,
chưa SPI/tám node thật/đồng bộ ADC/độ đúng đường cong.

Bước kế sau hỏi đáp: kiểm dừng và lỗi kết nối bằng các phiên riêng có nhãn,
dùng firmware V2 hiện tại khi phù hợp. Không cần H/L hoặc kê góc cho bài truyền.
Sau khi phần lỗi được kiểm mới tiếp ghép pipeline hướng với transport, rồi1SPI→2→8
khi hàng về; không nhân bản N0 để thay cho tám node thật.

## 8. Tái lập

Core phân tích dùng Python standard library. Đặt bốn input cùng thư mục, chạy:

```powershell
py analyze_crc_run.py --input-dir DUONG_DAN_THU_MUC_4_FILE --output-dir review_crc02
```

Thêm `--plot` nếu đã có matplotlib để tạo PNG. File JSON chi tiết và PNG trong bộ kết quả.
Script không sửa input; output cùng tên trong output-dir được ghi lại khi tái chạy.

## 9. Nguồn và checksum

- [crc_i2c_02.csv](https://chatgpt.com/library?file_id=libfile_c041b27c7b248191b52c44f26654544c&account_id=personal)
- [crc_i2c_02.serial.bin](https://chatgpt.com/library?file_id=libfile_078597a045ac81918ec54fc170cc4a50&account_id=personal)
- [crc_i2c_02.events.jsonl](https://chatgpt.com/library?file_id=libfile_3bfba76ee3588191a8d65f002f724074&account_id=personal)
- [crc_i2c_02.metadata.json](https://chatgpt.com/library?file_id=libfile_f9cc0145397c8191aea5e829239be7c0&account_id=personal)

| File | Bytes | SHA256 |
|---|---:|---|
| serial.bin | 1716202 | `ea03b07e386dea0cf4e8bcbbead98934d659b56d90d1cea2f35291bc25b8844f` |
| csv | 4507969 | `7082db43f5582e7579a2d5f8e035879a3929f9ff25cc211d3dd6875508c32a4a` |
| events.jsonl | 34318 | `cab7f1ea0479a474ed6fdc42d4d96713a2be124ec1f0dc8d330d797aa1225e51` |
| metadata.json | 4560 | `9e852bc8bd5a4482f12bf5c4ce768dcda908c2a160e02e03eab2152402bee879` |
