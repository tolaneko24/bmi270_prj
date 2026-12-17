# B5.1 V3 — đối chiếu cặp 13, 46 và 57 ở 250000 baud

Nguồn: `check_pair.zip` do người dùng gửi ngày 18/12/2026, SHA-256
`4b810a0eb7e88fcdc2bb408bf57456669096aa39087ffab33101e2c47bbf045d`. Người dùng báo probe các chân đã thử đều OK và hai module
trong mỗi cặp gắn trên cùng bo, xoay chung. ZIP chứa ba bộ report/Serial/CSV;
không chứa log probe riêng.

**Kết luận:** 13 (N1/GPIO8 + N3/GPIO7), 46 (N4/GPIO15 + N6/GPIO17) và
57 (N5/GPIO16 + N7/GPIO18) đều đạt đọc SPI. Bias tĩnh đạt ở 13 và 57.
Cặp 46 cần đo lại bias vì có tín hiệu chuyển động ngay đầu pha BIAS. Cả ba
bộ có phản ứng khi xoay chung bo; bài **xoay riêng từng node chưa thực hiện**.
Giữ nguyên trạng thái `review` trong report gốc.

Đã kiểm tra CRC nội bộ ZIP, SHA-256 Serial/CSV ghi trong từng report, tất cả
35.975 bản ghi khớp từng trường và thứ tự giữa Serial và CSV. Phát lại log bằng
parser của repo cho kết quả giống report. Kết thúc theo thời lượng, seq liên
tục, ID 0x24 và đọc lại cấu hình trước/sau đạt cho cả sáu node; không có lỗi
firmware hoặc raw chạm rail. Đây là kiểm thu từng cặp trên UART 250000,
chưa chứng minh dùng được đồng thời tám node, không mất mẫu ADC, đồng bộ
IMU hay độ chính xác góc.

| Cặp | Node | Bản ghi | Tốc độ đọc MCU theo pha (lần/s) | Dư gyro lớn nhất sau bù (°/s) | Bias tĩnh |
|---|---|---:|---:|---:|---|
| 13 | N1 | 5.974 | 99.539–99.565 | 0.00345 | Đạt |
| 13 | N3 | 5.946 | 99.069–99.107 | 0.00801 | Đạt |
| 46 | N4 | 5.939 | 98.968–98.995 | 0.12699 | Chưa đạt |
| 46 | N6 | 6.033 | 100.537–100.544 | 0.14408 | Chưa đạt |
| 57 | N5 | 5.990 | 99.805–99.825 | 0.00131 | Đạt |
| 57 | N7 | 6.093 | 101.539–101.544 | 0.04312 | Đạt |

## Vì sao cặp 46 cần đo lại bias

Trong khoảng 0–1 s từ mẫu đầu của pha BIAS, độ lớn gyro đã trừ bias của
N4 và N6 lên khoảng 21,86 và 22,15 °/s. Độ lệch chuẩn gyro Z trong pha BIAS
khoảng 1,18 °/s ở cả hai node, vượt ngưỡng tĩnh 0,15 °/s. Pha VERIFY có
độ lệch chuẩn trên từng trục dưới 0,05 °/s, nhưng dư gyro Z là 0,127 và
0,144 °/s, vượt ngưỡng dư 0,05 °/s. Các số liệu chỉ ra đoạn dùng để ước
lượng bias không đủ tĩnh; chưa xác định thao tác cụ thể và không quy là lỗi
cảm biến. Không cắt dữ liệu để đổi verdict.

Lượt sau đặt bo yên trước khi mở logger, giữ yên xuyên suốt BIAS và VERIFY.
Nếu chỉ kiểm lại bias, có thể giữ yên tới `SAVED`. Dùng thư mục mới
`spi_pair_46_02`. Kiểm xoay riêng sau khi tách được hai module.

## Dữ liệu gốc nhận trong ZIP

| Thư mục | File | SHA-256 |
|---|---|---|
| `spi_pair_13_gpio8_01` | `report.json` | `d7af7eeb87a076662339016e808863d336db686fd5072d70d2a6783086a0c32e` |
| `spi_pair_13_gpio8_01` | `samples.csv` | `ce29cfaab34f6dc30dad7bc548143faa015a9f8577a8288d349123313199732b` |
| `spi_pair_13_gpio8_01` | `serial.txt` | `9bee6923702b49a91ecb311180d4b793806b7410cea28cf34ddd619772802ccf` |
| `spi_pair_46_01` | `report.json` | `939f26a883a18777c44d9990186db35efd470b1942663374bc1df3c824f64947` |
| `spi_pair_46_01` | `samples.csv` | `05b6883cf032b447347dcf15087925c266d50cd758bcc1ada12f1b200372c507` |
| `spi_pair_46_01` | `serial.txt` | `57d84a72083b2342ba4bb590349ff613cb82973a80b1dba8f4c3653ac3418740` |
| `spi_pair_57_02` | `report.json` | `042b4fa3a050000f0b3f319ba69c3bf6a6a0341dc26b1278e98c93dddbeeef1b` |
| `spi_pair_57_02` | `samples.csv` | `628b19d1c9eef716569bb409f9c59d02fb89eda64058791eda83d4efe63cb3a4` |
| `spi_pair_57_02` | `serial.txt` | `2a4c629394b841abe8da00bfa0b6b26d65f184a190b2732edc1f4f8697a17af3` |

## Lượt đo lại 46 — đạt bias

Ba file gửi sau khớp SHA-256 Serial/CSV trong report; 11.973 mẫu Serial
khớp từng trường CSV; phát lại parser khớp report. Cả hai đạt đọc và bias
tĩnh: N4 có 5.940 mẫu, dư tuyệt đối lớn nhất 0,00262 °/s; N6 có 6.033 mẫu,
dư lớn nhất 0,00297 °/s, đều dưới ngưỡng 0,05 °/s. Độ lệch chuẩn lớn nhất
theo trục là 0,04419/0,04059 °/s, đều dưới 0,15 °/s. Không có lỗi firmware
hoặc giá trị chạm rail; giữ nguyên `review` vì chưa thực hiện xoay riêng.
Lượt trước bias chưa đạt vẫn giữ để đối chiếu.

| File nhận | SHA-256 |
|---|---|
| `serial(20261217-213629).txt` | `99212b4a445f9190170e6fd6ae1d4bf583d67e2504ea3fb731f52bd07aeaf54f` |
| `samples(20261217-213629).csv` | `a88e6c30189b3ce25793606a8daa6914215b8aafa00d77b6dcae40ceeabce5cc` |
| `report(20261217-213628).json` | `123a680efd5655f638f681e7df224f2f7004a0c6c071dcd8224b761de6dfa3ee` |
