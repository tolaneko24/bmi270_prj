# 27/12/2026 — B5.4 dải thật, demo live và replay

## Kết luận

**Live: FAIL duy nhất GUI 20 Hz. Replay: PASS tất cả gate offline.** Tung xác nhận đã thấy đường cong biến dạng và nhìn ổn. Không đo lại phiên demo chỉ vì GUI. Chưa nghiệm thu tốc độ hiển thị, độ trễ, góc hoặc hình dạng theo mốc ngoài. Tên thư mục phiên live mới không được cung cấp; không giả định là `spi8_demo_04`. Log trước đó `spi8_demo_03` init_failed N0, không có mẫu; giữ riêng lần FAIL.

| Chỉ tiêu | Kết quả thật |
|---|---|
| Thời lượng / lượt đọc | 190,000652 s / 152.236 (8/8) |
| Nhịp đọc mỗi node | 98,972–101,542 lượt/s |
| p95 / max gap lớn nhất | 11,290 / 13,449 ms |
| CRC/sequence/count/no rail/zero-counter | PASS |
| Gyro FIT và VERIFY | 8/8 PASS, max abs residual 0,004541 °/s |
| Heading endpoint drift 60s | 0,026379–0,106576°; mốc tương đối, không absolute yaw |
| Frame hợp lệ MEKF + complementary | 2296/2296, 38,270 Hz, max gap 30,816 ms |
| Căn hướng SLERP | 15 ms delay; max bracket 13,290 ms, source age 27,375 ms |
| Raw spread nhóm N0 đủ 8 | 16.681 nhóm, p95 8,901 ms / max 10,013 ms; raw 5ms FAIL |
| GUI | 68 frame distinct / 60 s, 1,133/s theo gate; 1,150 Hz giữa lần vẽ đầu-cuối. FAIL 20 |
| Layout khai báo | 7 x 64 mm = 448 mm, +Y N0→N7, phẳng đã xác nhận, thước 1 mm |

## Đối chiếu dữ liệu

Các file upload `workflow(4).json`, `report(20261227-042807).json`, `samples(20261227-042814).csv`, `serial(5).bin`, `orientation.csv`, `curve.jsonl`. SHA-256 của 3 file raw khớp workflow; calibration SHA khớp file manual PASS đã audit. Từ binary chạy lại decoder, CSV và report đối chiếu khớp; replay cùng code tại commit d5f31c7a49891a1deac4ba555c7a4c1a779e20b0 (blob spi8_workflow.py 43c85f4e772a2a6cb741ed0d1f683e5308a5f98b), layout lưu trong workflow, --align-time và calibration đã áp dụng. Offline PASS 12/12 gate, analysis khớp hoàn toàn; curve 2296 frame, đủ 8 điểm finite, frame_seq 0–2295, khác số thực tối đa 2,08e-12; orientation 100156 hàng, sai khác số thực tối đa 1,01e-9 (khác nền tảng). Chi tiết SHA và số từng node ở [JSON](B5_4_SPI8_LIVE_DEMO_REVIEW.json). Raw không commit.

Trong đoạn 140–180 s, khoảng cách N0–N7 ước lượng (hệ chậu) biến thiên 328,6–447,9 mm; đây là bằng chứng chức năng dựng hình thay đổi, không phải sai số hình. Tại ~189 s vẫn có lệch ngang đầu dải so với lúc đầu; không có số đo xác minh tư thế cuối, không gán nguyên nhân cho yaw/drift hay lỗi cơ khí. Không dùng output làm mốc thật.

## Vì sao GUI FAIL

`finalize()` yêu cầu `rendered_per_demo_second >= 20` với GUI live (60 s demo). Vòng Matplotlib 3D gọi canvas.draw/flush_events/pause, lấy frame mới nhất và chỉ tính frame distinct thỏa điều kiện freshness. Số khung vẽ hợp lệ thấp hơn số khung tính được. Chưa profile được tỷ lệ do vẽ, lịch xử lý CPU hay freshness; không khẳng định chính xác nút thắt. Không nới gate hoặc đánh đổi raw. Workflow live FAIL gốc vẫn giữ. Replay không có GUI và không chứng minh live 20 Hz/latency.

## Bước tiếp theo

Không đo lại demo/cal; dùng raw replay đã PASS. Ưu tiên đối chứng góc và hình dạng trên gá với tham chiếu độc lập; sử dụng record-only + replay nếu PC lag. Không bịa mốc, uncertainty, số lặp, hoặc ghi clinical accuracy. Giữ yêu cầu 20 Hz GUI mở, tối ưu/profile khi còn thời gian. Không có ADC sync, identity riêng từng node trên dải cuối, hoặc MCU MEKF đã xác nhận. Xem Tung_23. 
