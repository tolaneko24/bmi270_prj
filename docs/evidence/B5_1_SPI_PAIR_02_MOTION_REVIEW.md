# B5.1 V3 — N0 + N2 có tín hiệu khi xoay, phiên dd9775df

**Kết luận:** Đọc SPI và bias tĩnh đạt lại; hai module đều phản ứng khi xoay.
Người dùng xác nhận hai module gắn trên cùng một bo và xoay cả bo. Hai node
cùng báo tốc độ quay là kết quả mong đợi. Bài xoay riêng chưa thực hiện; logger
vẫn ghi `review` vì áp tiêu chí một node xoay, một node yên. Phiên trước
[483de67d](B5_1_SPI_PAIR_02_STATIC_REVIEW.md) là lượt giữ yên đã xác nhận.

Ba file nhận 17/12/2026: xác minh hash serial/CSV khớp report, đối chiếu 12.107
bản ghi theo thứ tự với CSV và phát lại bằng parser/math hiện hành; kết quả
tính lại khớp báo cáo. Hai CHIP_ID là 0x24, cả hai readback đạt trước/sau, không
có lỗi firmware hoặc rail theo log. Số bản ghi: 6.083 ở N0 và 6.024 ở N2.

| Chỉ số | N0 | N2 |
|---|---:|---:|
| Độ lớn gia tốc trung bình trong hai pha tĩnh (g) | 1.00547 | 0.99636 |
| Dư bias gyro tuyệt đối lớn nhất sau bù (°/s) | 0.00463 | 0.00257 |
| P95 gyro đã bù ở pha yêu cầu xoay N0 (°/s) | 54,07 | 53,68 |
| P95 gyro đã bù ở pha yêu cầu xoay N2 (°/s) | 64,61 | 64,72 |

Độ lớn gia tốc được tính từ ba trục, quy đổi ở dải ±4 g theo
[datasheet Bosch](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf#page=12).
Hai pha trong file mang tên “xoay N0/N2”, nhưng thao tác thực tế là xoay chung
bo. Tiêu chí P95 dưới 5 °/s dành cho node đứng yên không áp dụng cho thao tác này. Các dữ liệu phù hợp hoạt động cơ bản của IMU; không
xác minh hàng chính hãng, độ đúng góc, đồng bộ lấy mẫu hoặc hiệu năng đủ tám node.

| File nhận | SHA-256 |
|---|---|
| `serial(6).txt` | `6266662cbf772a6343681fd7a719fecbdcec3771e61c10aaa293750915799700` |
| `samples(6).csv` | `5c682f26cac1cd45b9692872067143291aefdc42c76dd90e09ef49542ad9d91c` |
| `report(6).json` | `8d5043ab6faa9995802db8217802a742d13131e9ad554c43272ba221971140ae` |

Khi tách hai module trên dây nối, chạy lại để lần lượt xoay một module và giữ
module kia đứng yên. Dùng thư mục lượt mới, giữ nguyên hai bộ file đã gửi.
