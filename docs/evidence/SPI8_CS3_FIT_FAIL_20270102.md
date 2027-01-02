# Demo CS3 ngày 02/01/2027 · Không đạt độ tĩnh khi ước lượng bias

Nguồn gồm workflow(20270102-050829).json, report(20270102-050829).json, serial(20270102-050832).bin, samples(20270102-050833).csv và orientation(5).csv. Không có tệp curve trong lượt gửi. Bản ghi dùng demo linh hoạt, xem trước chống rung bật, +Y dọc dải, 7 khoảng danh định 64 mm. Đối chiếu mã tại 1417e63.

## Kết quả kiểm lại trên PC

Giải mã serial bằng RecordedPort và capture. reports_match đạt, SHA-256 của serial và CSV trùng. Bốn tệp có mã đối chiếu đều khớp workflow. Thu đủ 190,000660 s, 152.233 lượt đọc, đủ 8 node, mọi tiêu chí truyền đạt, 0 lượt bão hòa. Đây là kiểm tra bản ghi, không đo lại phần cứng.

Trong spi8_workflow.py, static_stats tính trên [5, 65) giây. Tính lại khớp cả 8 mục fit. Độ lệch chuẩn lớn nhất trong ba trục gyro phải ≤ 0,15°/s. Đỉnh là chuẩn Euclid của vector gyro sau trừ trung bình cửa sổ, phải ≤ 2°/s. Các tiêu chí gia tốc và thời gian của FIT đều đạt.

| Node | Độ lệch chuẩn lớn nhất (°/s) | Đỉnh (°/s) | Số mẫu vượt 2°/s | FIT |
|---|---:|---:|---:|---|
| N0 | 0,079 | 2,106 | 1 | FAIL |
| N1 | 0,071 | 0,506 | 0 | PASS |
| N2 | 0,642 | 3,634 | 94 | FAIL |
| N3 | 0,949 | 5,527 | 387 | FAIL |
| N4 | 0,653 | 4,268 | 103 | FAIL |
| N5 | 0,629 | 3,850 | 92 | FAIL |
| N6 | 0,776 | 4,347 | 244 | FAIL |
| N7 | 0,224 | 1,197 | 0 | FAIL |

N0 vượt một lần tại 7,592 s. N2–N6 có mẫu vượt trong khoảng 9,442–34,591 s, N3 đạt đỉnh tại 11,576 s. Không xác định được nguồn dao động cơ học chỉ từ log. Khi chấm ở giây 65, chương trình báo `BIAS FIT stillness failed` và dừng phân tích. VERIFY chưa chạy. Tệp orientation chỉ có tiêu đề, không có khung 3D để đánh giá GUI. Xem trước sau bão hòa cần bộ lọc đã khởi tạo.

## Tư thế đầu phiên

Ngay giây đầu, trung bình cả dải có Y gần +0,982 g và Z gần +0,010 g. Theo layout, dải đã gần đứng. Kiểm riêng LiveNode.update trên mẫu đầu mỗi node từ giây 65 với trung bình gyro FIT cho thấy 8/8 bị từ chối vì tư thế. Z nằm trong khoảng −0,040 đến +0,031 g, thấp hơn mức +0,95 g. Đây là phép kiểm riêng trên PC. Lỗi thực tế xảy ra trước bước kiểm tư thế.

Đo lại với --rigid-cues. Đặt nằm ngang +Z lên, không chạm đến 140 s, dựng cả gá chậm trong 140–150 s, giữ gần đứng 150–165 s, hạ về ngang trong 165–180 s, giữ yên đến SAVED. Không chấm chuyển tư thế hoặc hồi vị từ lượt này. Giữ nguyên hai lượt PASS trước đó.

## SHA-256

```text
workflow.json edd179d9784a63a9e1e144d7ac9365e292d1c11f71df5feadc0f4edaa19ed9cf
serial.bin 0cd8ddab340517aa9587b8042d46cad10f5649a3f173783a91fdda910a8ab8b2
samples.csv 2af3ae0e3aa8752bfac7c010a3650b34163ccd7c2eee15f6b30f5548f8d9ff1d
report.json be5a7ecc09cd0187772e3cf1bbd7ccdf87ef0ec6ec2763f8ab28d60b160e88e6
orientation.csv f24eb061426640ccf69fb2f5518f1a243a660185b7b4a6d6563cabbe7bd26086
```
