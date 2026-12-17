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

## Hai lượt thử lại

Các phiên `33a52999` và `91cd9a48` đều nhận đúng cặp 13, kết thúc
`init_failed` ở slot 0/GPIO5 với `-3`, 0 mẫu. Hai bộ serial/CSV đều khớp hash
trong report. Người dùng xác nhận đã thay bằng module N0 từng đọc được mà vẫn
lỗi; log ghi slot logic, không xác thực module vật lý trong từng lượt. Kết quả
chưa đủ để kết luận hỏng N1 hay hỏng GPIO5.

| File nhận | SHA-256 |
|---|---|
| `serial(8).txt` | `fe5ae6323865ace3654cae523aad215e489b4cdcd29d043a0547c7468935f34b` |
| `samples(8).csv` | `b7b45f3a0698d18ce8377e0375427960b96c1945c5d67e1ad7ed07a439e0ec92` |
| `report(8).json` | `76db1a5db0ca86dd323604d8ce86c950ff970d2fe9cdf0daca376ef664e4c701` |
| `serial(9).txt` | `53af82dd6c390f0eb5fc007eb61a740aeb64c98a05bff02df0af798698ea590e` |
| `samples(9).csv` | `b7b45f3a0698d18ce8377e0375427960b96c1945c5d67e1ad7ed07a439e0ec92` |
| `report(9).json` | `7972138cbeb7f8bc2c8773ad2e1987c3bccfc729c36215a85689cc54a0c54939` |

### Thử khoanh lỗi tiếp theo

1. Rút USB, tháo hẳn N3 khỏi bus. Giữ riêng module N0 đã biết hoạt động ở vị
   trí slot 0 với CS GPIO5; giữ nguồn, GND và ba dây SPI. Chạy cặp 13 với tên
   thư mục chẩn đoán mới. Nếu có `I,pre,0,36,1,0,1` và lỗi chuyển sang slot 1,
   N0 đã khởi tạo được qua GPIO5; slot 1 lỗi là dự kiến vì không cắm node thứ hai.
   Khi đó kiểm cách đấu N3 và ảnh hưởng lên bus/nguồn lúc cắm hai module.
2. Nếu vẫn lỗi slot 0, rút USB rồi chuyển **chỉ dây CS** của N0 từ GPIO5 sang
   GPIO4 và chạy cặp 02. Lỗi chuyển sang slot 1 nghĩa là giao tiếp hoạt động
   trên GPIO4; kiểm jumper, vị trí tiếp xúc/hàng cắm và đường CS qua GPIO5.
   Nếu cả hai cấu hình đều lỗi slot 0, ưu tiên kiểm lại nguồn, GND và bus chung.
   Các lượt này chỉ khoanh lỗi, không tính làm kết quả đo cặp.

### Lượt mới `9ad2911d`: GPIO5 vẫn không qua khởi tạo slot 0

Logger nhận đúng `PAIR 13` và CS 5/7, sau đó có `F,init,0,-3`.
Chưa sang slot 1 và CSV không có mẫu. Hash Serial/CSV khớp report.
Bộ file không chỉ ra module nào gắn vật lý hay N3 đã rút trong lượt này.
Bước còn lại để đối chiếu: chỉ cắm N0, giữ nguyên nguồn/GND/MISO/MOSI/SCK,
chuyển CS sang GPIO4 và chạy `--pair 02`. Ghi nhận kết quả slot 0, không
đánh giá PASS toàn cặp khi slot 1 cố ý để trống.

| File nhận | SHA-256 |
|---|---|
| `serial(10).txt` | `c48e6696378597ad2320150a266dda76ed50d94fe707a4a2ac16d949704cc35c` |
| `samples(10).csv` | `b7b45f3a0698d18ce8377e0375427960b96c1945c5d67e1ad7ed07a439e0ec92` |
| `report(10).json` | `a8f0e2d8335a89a5019d15d024ac11088a29f46b4d13fab582890fbff4730565` |

### Đối chứng GPIO4 — phiên `95de23c0`

Ba file khớp. Phiên cặp 02 chọn CS GPIO4/GPIO6 và ghi
`I,pre,0,36,1,0,1`: slot 0 qua khởi tạo, ID `0x24`.
Sau đó phiên dừng ở slot 1 với `F,init,1,-3`. Nếu slot 1 cố ý để trống
theo phép thử, đây là kết quả dự kiến. CSV không có mẫu vì firmware chỉ
bắt đầu thu sau khi cả hai slot khởi tạo xong, nên không đánh dấu test cặp đạt.

Kết quả đối chiếu với `9ad2911d` khoanh vùng đường CS GPIO5 nếu module, nguồn
và bus chung được giữ nguyên. Chưa đủ để kết luận chân ESP32 hỏng. Bước tiếp:
rút USB, dùng dây CS đã đọc được trên GPIO4 cắm vào đúng chân ghi GPIO5
(thay dây/hàng bo test nếu cần), chỉ để N0, chạy lại `--pair 13` ở thư mục
`diag_n0_cs5_02` hoặc tên mới. Nếu slot 0 qua và dừng ở slot 1 thì mới
gắn lại đúng N1/N3 để thu cặp; nếu vẫn lỗi slot 0, kiểm tiếp xúc/đường dây
GPIO5 trước khi cân nhắc đổi chân.

| File nhận | SHA-256 |
|---|---|
| `serial(20261217-201435).txt` | `ab0bb9d6f7a72789182287d10dafe65b3bfe0c48ef7d08038f72b639a5a255d7` |
| `samples(20261217-201435).csv` | `b7b45f3a0698d18ce8377e0375427960b96c1945c5d67e1ad7ed07a439e0ec92` |
| `report(20261217-201435).json` | `ace3144af52ecfe2cad66d0628d0d712667894c37d10044b23e56488e11414d3` |

### Thử lại GPIO5 sau đối chứng GPIO4 — phiên `9075dc4c`

Bản tin V3 xác nhận cặp 13 chọn GPIO5/GPIO7. Slot 0 vẫn báo
`F,init,0,-3` và dừng ngay; không tới GPIO7, không có mẫu. Ba file khớp hash
và nội dung. Kết quả lặp lại khác với đối chứng GPIO4 đã qua khởi tạo slot 0.
Nếu phép đấu giữ nguyên module và các dây khác, lỗi tập trung vào đường CS
GPIO5, chưa thể phân biệt jumper/hàng breadboard/tiếp xúc header với chân ESP32.

Không lặp lại nguyên cách đấu. Rút nguồn, kiểm tiếp xúc và thông mạch của dây
CS giữa hai đầu; nếu còn đi qua breadboard, thử nối thẳng GPIO5 tới CS của N0.
Giữ N3 tháo rời khi chẩn đoán. Nếu vẫn lỗi slot 0 sau khi xác nhận đường nối,
cân nhắc dùng GPIO dự phòng, cập nhật cùng lúc firmware, logger và bảng dây.
Cặp 46/57 có thể tiến hành độc lập, không đánh dấu cặp 13 đã đạt.

| File nhận | SHA-256 |
|---|---|
| `serial(20261217-201957).txt` | `de5003a8a1fb4011186771f9568d69c011f5e9c5347e103ad9b071fb4e05a2c5` |
| `samples(20261217-201957).csv` | `b7b45f3a0698d18ce8377e0375427960b96c1945c5d67e1ad7ed07a439e0ec92` |
| `report(20261217-201958).json` | `15c4c98f6e5d749f77ce8719a2bba8c708c482d640896372802bd6513b4be558` |
  
### Phép thử riêng GPIO7 tiếp theo

Người dùng muốn thử GPIO7 để phân biệt lỗi ở đường GPIO5. Firmware có
`PROBE,7` và `PROBE,5` chạy độc lập, không phụ thuộc thứ tự slot.
Dùng N0 trên cùng bộ dây và chỉ thay dây CS; xem
[hướng dẫn probe](../../Tung/Tung_07_Test_bon_cap_SPI.md#kiểm-cs-trước-khi-chạy-bài-cặp).
Chưa có log phần cứng cho probe; mapping đo cặp vẫn nguyên.

### GPIO7 qua phép thử đơn ở 250000 baud

Log người dùng gửi 18/12/2026 khi gửi chính xác `PROBE,7` bằng PySerial:

```text
I,pre,0,36,1,0,1
CS_PROBE,GPIO7,OK
```

Khởi tạo/readback trên GPIO7 đạt; mã chip 36 (0x24). Kết quả xác nhận UART
250000 truyền được lệnh và phản hồi trong phép thử đơn, chưa đánh giá thông
lượng trong phiên thu cặp. Không khẳng định GPIO5 hỏng. Giữ nguyên cùng module,
nguồn và dây SPI, đổi duy nhất đầu CS từ GPIO7 sang GPIO5 rồi gửi `PROBE,5`
để so trực tiếp qua cùng cách thử.

### GPIO5 không qua PROBE; đổi CS N1 sang GPIO8

Log người dùng 18/12/2026 khi gửi `PROBE,5` qua PySerial ở 250000 baud:

```text
F,init,0,-3
CS_PROBE,GPIO5,FAIL
```

Đối chứng GPIO7 đã OK; bằng chứng khoanh vào đường GPIO5 của cấu hình thử,
không xác minh được nguyên nhân vật lý. Đã đổi CS N1 sang GPIO8 trong firmware
và logger. Cặp 13 hiện là N1/GPIO8, N3/GPIO7. Không dùng GPIO5 trong mapping
hiện hành. Cần pull/upload lại; chưa có log GPIO8 hoặc lượt cặp 13 đạt.

**Kết quả sau đổi chân:** cặp 13 đã thu thật qua GPIO8/GPIO7 và đạt đọc/bias.
Xem [đối chiếu ZIP](B5_1_SPI_PAIRS_13_46_57_REVIEW.md). Không dùng kết quả này
để kết luận chân GPIO5 hỏng hoặc đã đo cách ly động.
