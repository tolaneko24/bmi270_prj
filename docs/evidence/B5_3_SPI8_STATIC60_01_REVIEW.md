# B5.3 — static60_01, dải cuối 8 BMI270 (27/12/2026)

Verdict: PASS thu dữ liệu 60 s, không phải hiệu chuẩn gyro/accel, độ đúng góc hay nghiệm thu đồng bộ. Cùng pin, ODR 100 Hz, ±4g/±500°/s, baud 250000. Không có số DMM mới; N7 3,319 V là số người dùng báo trong harness_02, không gán cho phiên 60 s.

- 60,000652 s, 48.077 lượt đọc, 5921 packets gồm START/END; không lỗi CRC/sequence/count, không raw rail/zero sensor counter delta. Tất cả gate report/workflow PASS.
- Replay binary tạo raw/CSV khớp byte và report khớp semantically, analysis timing trùng workflow gốc. Gate count/rate/interval PASS. Nguồn lưu tại máy người dùng, SHA dưới đây.

| Node | Lượt đọc | Lượt/s | p95 gap (ms) | Max gap (ms) | Mean norm g |
|---|---:|---:|---:|---:|---:|
| N0 | 6084 | 101.386 | 10.000 | 12.000 | 1.00830 |
| N1 | 5945 | 99.076 | 11.000 | 13.290 | 1.00640 |
| N2 | 6025 | 100.407 | 10.711 | 12.289 | 1.00009 |
| N3 | 5974 | 99.564 | 11.000 | 12.868 | 1.00838 |
| N4 | 5939 | 98.977 | 11.290 | 13.254 | 1.00610 |
| N5 | 5989 | 99.818 | 10.815 | 12.873 | 0.98683 |
| N6 | 6033 | 100.542 | 10.427 | 12.674 | 1.01327 |
| N7 | 6088 | 101.545 | 10.296 | 12.968 | 1.00070 |

N0 anchor: 6083 cửa sổ, 5245 đúng một lượt/node, 838 không đủ đúng một/node (592 thiếu/247 lặp, chồng 1). Spread nhóm đầy đủ mean 8117,386 µs, p95 8915 µs, max 9724 µs. Không phải đếm mất ADC hoặc packet. Phiên không profile nên không có scan mới.

| File gốc | Bytes | SHA-256 |
|---|---:|---|
| serial(2).bin | 1121437 | da62d21b2cc0b1ee2777df071302ac8f1913669ad9f0901a4a3e99d3b76a59cd |
| samples(20261227-025541).csv | 2306839 | cb597d24724774f863476399852733cd10ff3befb13005a3fc9f8c415d4159a4 |
| report(20261227-025539).json | 4222 | c5a62b1d4915fbb4ea60e5153282f12d2f285730d012383acf339ad6ae2fe97b |
| workflow(1).json | 3308 | d898b61b1fabcebccdab2e36a4a92e46541d6a6fd8b52b7cbadfda5102054ead |

## Căn thời gian ước lượng, không phải đồng bộ phần cứng

Sử dụng target=t_eval−15ms; từng node tìm hai ước lượng theo thời điểm đọc kẹp target, SLERP riêng MEKF và complementary, dấu quaternion shortest arc, không extrapolate. Từ chối nếu thiếu bracket, bracket >25ms, nguồn cũ >50ms. Dựng đường cong tại target; lưu latest read spread và actual bracket times, không thay raw. Chế độ raw mặc định vẫn giữ gate 5ms, mode mới báo raw_group_5ms_met riêng. 15ms là delay thuật toán chọn, không phải latency end-to-end.

Timestamps của static60 thật + quaternion đơn vị giả, sau 1 s thử mỗi 25ms: 2261 hợp lệ, 0 từ chối, max bracket13,290 ms, max tuổi27,572 ms. Không chứng minh accuracy động, chỉ kiểm khả thi bracket. Full synthetic SPI8 190s, 152.000 records, stagger 1,25 ms/node: 2372/2372 nhóm aligned, 39,533 frame/s, max valid frame gap 26,25 ms, raw max spread 8,75ms, bracket10ms, age23,75ms, raw 5ms false. Kiểm bias/filter/curve synthetic PASS, viewer sinh HTML và raw corruption bị từ chối. 193/193 host tests PASS ở bản cuối. Kiểm host rotation 200°/s, dấu quaternion, thiếu bracket, gap, tuổi và integration. Không dùng synthetic làm số liệu thiết bị thật.

Tiếp theo theo Tung_23. Chưa nhận identity/endurance/calibration/demo/góc/hình. 
