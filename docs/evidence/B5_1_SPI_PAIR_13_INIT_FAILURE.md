# B5.1 V3 — Cặp N1 + N3 dừng ở bước khởi tạo

Phiên `5e674711`, 18/12/2026. COM5 đã mở và nhận đúng bản tin V3:
`B,BMI270_PAIR_V3,5e674711,1,3,5,7`. Log sau đó có `F,init,0,-3`
và `E,5e674711,init_failed,0,0,0`. Slot 0 là N1 trên GPIO5; firmware dừng
trước khi tới N3 trên GPIO7. CSV chỉ có tiêu đề; **không có mẫu để kiểm bias
hoặc chuyển động**.

Trong Bosch SensorAPI đi kèm dự án, `-3` là `BMI2_E_DEV_NOT_FOUND`: giá trị
đọc từ `CHIP_ID` không khớp kỳ vọng khi khởi tạo. Log không in giá trị đã đọc
và không xác lập lỗi do chính module. Bản tin bắt đầu chỉ xác nhận mapping
phần mềm, không xác nhận cách đấu vật lý.

Đối chiếu SHA-256 của Serial và CSV với report; cả hai khớp. Đã giữ nguyên dữ liệu:
  
| File nhận | SHA-256 |
|---|---|
| `serial(7).txt` | `334e578edfa64ab1afcef181b4811f9c7f62e73f3f928cfc89b063f0b0c2ea1a` |
| `samples(7).csv` | `b7b45f3a0698d18ce8377e0375427960b96c1945c5d67e1ad7ed07a439e0ec92` |
| `report(7).json` | `6cf92bed5010230881fafb43fff77968ff70e5ffba6c7c88eee854aad663c` |

Bước tiếp: rút USB, kiểm CS N1 → GPIO5, 3V3/GND và dây SPI chung GPIO10/11/12,
cắm lại và đo cặp 13 với thư mục `spi_pair_13_02` hoặc một tên chưa tồn tại.
Nếu vẫn lỗi slot 0, có thể thay N1 bằng một module đã đọc được để khoanh vùng
đường đấu GPIO5; lượt thay module là kiểm chẩn đoán, không ghi nhận là dữ liệu N1.
Không nạp lại chỉ vì lỗi này: log đã nhận đúng phiên bản và lệnh.
