# B5.1 V3 — đối chiếu cặp N0 + N2, phiên 483de67d

**Kết luận:** Đạt sàng lọc đọc SPI và bias tĩnh cho N0/N2. **Chưa đánh giá
xoay riêng**, người dùng xác nhận hai module cắm trên cùng bo, giữ yên cả hai
trong hai pha yêu cầu xoay. Trạng thái file gốc `review` giữ nguyên.

## Nguồn và kiểm tra

Ba tệp người dùng gửi trong cuộc trao đổi ngày 17/12/2026. Đối chiếu SHA-256
hai tệp dữ liệu với report; so tất cả 12.108 dòng data Serial với CSV theo
đúng thứ tự, node, slot, seq, pha, hai mốc thời gian và sáu kênh thô. Tính lại
số bản ghi, tốc độ đọc theo pha, bias, dư kiểm lại và P95 gyro từ dữ liệu gốc.

| File nhận | SHA-256 |
|---|---|
| `serial(5).txt` | `4c0798258dc6996604141f02f1df42aead50592f3778caa85f3f3c9390c554fa` |
| `samples(5).csv` | `666374b2527c88911c8aabdc8a0c400e081e84e2faab729521491e27805d48b0` |
| `report(5).json` | `bcca164b3e4363d254e59efc054c1fab521feae3dbeb03a2a997af2bdf500768` |

## Kết quả

| Hạng mục | N0 (CS GPIO4) | N2 (CS GPIO6) |
|---|---:|---:|
| Tổng số bản ghi | 6.083 | 6.025 |
| Số bản ghi BIAS / VERIFY / XOAY N0 / XOAY N2 | 2.028 / 2.028 / 1.014 / 1.013 | 2.009 / 2.008 / 1.004 / 1.004 |
| Tốc độ đọc MCU theo pha (lần/s) | 101,37–101,38 | 100,39–100,43 |
| Mã chip trước/sau | 0x24 / 0x24 | 0x24 / 0x24 |
| Dư bias tuyệt đối lớn nhất theo trục (°/s) | 0.00144 | 0.00394 |
| Độ lệch chuẩn gyro lớn nhất theo trục trong hai đoạn tĩnh (°/s) | 0.06856 | 0.06215 |
| P95 gyro đã trừ bias ở pha yêu cầu xoay đúng node (°/s) | 0.14061 | 0.11745 |

Hai seq liên tục, kết phiên `duration`, cấu hình trước/sau đạt, không có lỗi firmware
được báo hoặc giá trị thô chạm rail. Gate bias tĩnh dùng ngưỡng pilot dư dưới
0,05 °/s và độ lệch chuẩn dưới 0,15 °/s. P95 hai pha yêu cầu xoay thấp hơn ngưỡng
pilot 12 °/s, phù hợp việc không xoay. Không dùng ca này để kết luận cách ly động,
không mất mẫu ADC, đồng bộ hai IMU, độ chính xác góc hoặc nguồn khi tải tám node.

## Bước tiếp

Khi nối được hai module bằng dây rời, giữ một module yên và xoay module kia
theo lời nhắc. Ghi thư mục lượt mới `spi_pair_02_02`, giữ nguyên ba file lượt này.
Có thể thu các cặp khác để kiểm đọc và bias trong lúc chuẩn bị gá; không đánh
dấu hoàn thành cách ly động cho cặp chưa xoay riêng.
