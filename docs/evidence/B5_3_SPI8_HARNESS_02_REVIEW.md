# B5.3 — harness_02, dải thật 8 node (27/12/2026)

**Kết luận:** PASS tiền kiểm vận chuyển/nhịp đọc 30 s sau khi cấp nguồn đúng. Không phải kết luận độ đúng góc, độ bền, đồng bộ ADC hoặc dựng đường cong. Harness_01 init_failed không có nguồn (user-reported), giữ lại như phép thất bại. N7 VCC–GND trong lúc thu: **3,319 V**, người dùng xác nhận số DMM chính xác; đạt mục tiêu kỹ thuật prototype 3,20–3,40 V, không có đo ripple. ESP32 3,30 V và N7 3,25 V trước thu là hai số đã báo trước đó, không dùng để tính sụt áp động tại cùng thời điểm.

## Bằng chứng thực nghiệm đã audit

- Raw SPI8 v1, 250000 baud, ODR cấu hình 100 Hz, ±4 g, ±500°/s. END duration 30,000662 s, 24.039 records, 2.968 packets gồm cả packet điều khiển/profile. Không lỗi CRC/sequence/count quan sát, không raw rail/zero-counter delta. Tất cả gate của report và workflow PASS.
- Mỗi dòng là lượt đọc MCU, không mặc định là mẫu ADC độc lập/đồng thời.

| Node | Số lượt | Lượt/s | p95 gap (ms) | Max gap (ms) | Mean norm accel (g) |
|---|---:|---:|---:|---:|---:|
| N0 | 3042 | 101.395 | 10.006 | 12.000 | 1.00822 |
| N1 | 2973 | 99.076 | 11.006 | 13.000 | 1.00650 |
| N2 | 3013 | 100.417 | 10.598 | 12.385 | 1.00010 |
| N3 | 2988 | 99.577 | 11.000 | 12.878 | 1.00863 |
| N4 | 2970 | 98.977 | 11.292 | 13.273 | 1.00642 |
| N5 | 2995 | 99.826 | 10.835 | 12.762 | 0.98726 |
| N6 | 3017 | 100.544 | 10.582 | 12.766 | 1.01362 |
| N7 | 3041 | 101.542 | 10.310 | 12.480 | 1.00092 |

Ngưỡng đã chốt 95–105 lượt/s/node, p95≤15 ms, max≤25 ms. Bo trắng B5.2.2 24038 records/30 s, 98.97–101.54, max 13.297 ms. Dải cuối chưa thấy giảm cadence trong 30 s. Scan firmware (một vòng polling, không đồng nghĩa một mẫu mới ở cả tám): 16.416 calls, mean 845,504 µs, max 2443 µs; UART write mean 42,691 µs, max 50 µs (bo trắng mean 42,67 µs, max 50 µs).

## Timing 8 node: chưa đạt gate đồng bộ đọc 5 ms

Cửa sổ liên tiếp N0: 3041, gồm 2613 nhóm chính xác 1 lượt mỗi node; spread mean 8123,387 µs, p95 8931 µs, max 9697 µs. 428 cửa sổ không đủ đúng một lượt/node (297 thiếu node, 132 lặp node, 1 thuộc cả hai); không phải mất/trùng mẫu ADC hoặc mất packet. Offline diagnostic mô phỏng lấy latest-read của 8 node, bắt đầu sau 1 s, thử nhóm mỗi 25 ms và chờ thêm tối đa 25 ms, theo dữ liệu timestamp, chưa chạy MEKF/curve: với giới hạn 5 ms thu 27 nhóm hợp lệ/29 s (~0,93 nhóm/s), 555 nhóm bị từ chối; 10 ms 1107 nhóm (~38,17 nhóm/s), 0 từ chối. Diagnostic 10 ms không thay thế gate 5 ms hay chứng minh đồng bộ ADC. Bảo toàn raw timestamp, đề xuất xử lý hướng trên PC về cùng mốc thời gian bằng interpolation quaternion có chặn gap/tuổi dữ liệu; kiểm độc lập sai số động và ghi rõ chỉ căn thời gian ước lượng, không sửa timestamp ADC. Chưa thực hiện.

## Nguồn và replay

| File gốc | Bytes | SHA-256 |
|---|---:|---|
| serial(1).bin | 561450 | 9f733af9637df8fa6cea99b0f999ecb7e97331ca030d4118cb3db43766d21f8f |
| samples(20261227-024740).csv | 1140850 | 5bf18bc0a1294bf0fb02781f51d4d89c5b0d83975151cdb8606fc75c63671635 |
| report(20261227-024740).json | 9544 | c682b04770530373c81c8d624fcaa628922d5fe0c7228606112b73954b26c427 |
| workflow.json | 3481 | 490d35dd377f1049d96b8ae53af13829afb8a3dc9d001d7a68a99a89e650ec |

Lưu raw tại máy Tung; hồ sơ Git chứa số liệu băm và review. Replay binary tạo lại đúng byte serial/CSV và report có cùng giá trị ngoại trừ mean_accel_norm_g khác do số thực vài ulp (≤4,3e−15). Sửa audit chỉ cho sai số tuyệt đối 1e−12 ở trường mean_accel_norm_g, các trường còn lại/byte raw/CSV/hash phải khớp; test phát hiện khác count, norm lớn và thiếu trường. 7 kiểm thử host liên quan PASS, replay thực PASS và analysis trùng workflow người dùng.

## Tiếp theo

Static60 → identity106 → endurance600 → accel-cal365 → layout theo bảy khoảng thật → căn thời gian và demo/đối chứng. Giữ nguyên pin, bus, ODR, baud. Chưa kiểm 60 s/10 phút, hiệu chuẩn gyro/accel dải thật, MEKF, góc/hình hoặc yaw. Nếu đã nạp session thì không cần nạp lại. Agent báo cáo dùng bằng chứng này cho Ch3/5, chưa ghi kết quả chưa đo.
