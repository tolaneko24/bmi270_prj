# Demo CS3 ngày 02/01/2027 · Ngang, gần đứng và về ngang

Phiên workflow(20270102-052653).json, report(20270102-052652).json, serial(20270102-052701).bin, samples(20270102-052701).csv, orientation(6).csv và curve(5).jsonl. Tệp gốc trong lượt gửi của Tùng. Kiểm trên mã da4295d. Workflow ghi live, cue_profile flexible, +Y dọc dải, bảy khoảng 64 mm, không dùng offset gia tốc. Tùng xác nhận chỉ cố định hai đầu N0 và N7. Chưa có chuẩn ngoài hoặc mã commit lúc đo.

## Kết quả demo

- Đạt 14/14 tiêu chí. Công cụ kiem_tra_demo_bmi270.py đối chiếu binary, CSV, báo cáo, thứ tự định hướng và số khung. Năm mã SHA-256 khớp workflow. 190,001660 s, 152.234 lượt đọc, 18.761 gói, 98,970–101,539 Hz, khoảng đọc lớn nhất 13,290 ms. Không phát hiện bão hòa. Chưa xác nhận đồng bộ ADC.
- FIT và VERIFY đạt 8/8 khi tính lại. Trị tuyệt đối residual lớn nhất 0,04261°/s ở N5 trục Z. Độ trôi hướng trong 60 s VERIFY theo workflow cao nhất tại N5, 2,554° so với giới hạn 3°. Theo dõi N5 ở các lượt sau.
- Trong 130–190 s, MEKF chấp nhận 36.972/48.073 cập nhật trọng lực (76,91%). Từ chối 10.879 theo NIS, 218 theo độ lớn và 4 theo hướng. Đầu ra có 2.295/2.295 khung hợp lệ, 38,25 khung/s, khoảng trống lớn nhất kể cả hai biên 33,016 ms.
- Log GUI trực tiếp ghi 1.970 khung riêng biệt, 32,83 khung/s trên 60 s, không dùng khung xem trước. Khoảng vẽ p95 là 47 ms, lớn nhất 437 ms. Chưa đo độ trễ đầu cuối.

## Dải có thay đổi tư thế trong hệ tọa độ chung

Góc nâng tính từ vectơ N0 tới N7 trong points_m bằng atan2(Δz, hypot(Δx, Δy)). Các khoảng dưới đây mô tả tín hiệu, không thay thế ba cửa sổ kiểm tĩnh định trước.

| Giây | Trung vị góc nâng MEKF | Diễn biến |
|---|---:|---|
| 130–132 | −0,33° | Gần ngang |
| 154–176 | 83,81° | Gần đứng, cực đại 89,33° tại 156,836 s |
| 188–190 | −0,22° | Gần ngang |

Cả phiên có khoảng cách N0–N7 ước lượng 446,95–447,91 mm. Khoảng cách vuông góc lớn nhất tới đường thẳng N0–N7 là 9,75 mm tại N3 ở 175,296 s. GUI Tk dùng hệ gắn với N0 nên khi quay cả dải, đường hiển thị có thể ít đổi. Hai bộ lọc chênh RMS tại N7 trong hệ chung 4,89 mm. Chưa có chuẩn độc lập để chấm độ chính xác hay xếp hạng bộ lọc.

## Cách gá và độ lệch giữa dải

Sau phiên đo, Tùng cho biết vật nặng ở các node giữa kéo dải hơi về phía sau. N1–N6 có thể dịch chuyển so với đường nối hai đầu. Đây là quan sát của người đo. Khoảng cách vuông góc trong không gian không cho biết chiều trước hoặc sau.

Kiểm lại SHA-256 của curve(5).jsonl và tính khoảng cách từ từng điểm MEKF tới đường thẳng qua N0 và N7 trong từng khung. Khoảng gần đứng 154–176 s có 842 khung, gồm cả chuyển động. N3 xa đường thẳng nhất trong 629 khung, N4 trong 212 khung và N2 trong 1 khung.

| Khoảng cách ước lượng (mm) | N1 | N2 | N3 | N4 | N5 | N6 |
|---|---:|---:|---:|---:|---:|---:|
| Trung vị từng node, 154–176 s | 1,96 | 5,33 | 6,99 | 6,54 | 5,08 | 2,99 |
| Tại 175,296 s | 2,98 | 7,71 | 9,75 | 9,15 | 7,07 | 3,94 |

Độ lệch tập trung ở giữa dải, phù hợp với quan sát khi gá hai đầu. Chưa thể tách biến dạng thực khỏi sai số ước lượng. Muốn kiểm tra, có thể chụp ngang cạnh dải cùng thước và các mốc tâm trong cùng mặt phẳng, đồng thời ghi mốc thời gian giữ. Ảnh một hướng chỉ đối chiếu được hình chiếu tương ứng.

## Kiểm tĩnh bổ sung

Chạy raw_checks với các khoảng trong hướng dẫn gá cứng. Không khai --rigid, --return-flat hoặc --same-setup. Cả ba khoảng có 0/8 node đủ tĩnh. 132–138 s đã nâng đến 18,2°, 153–162 s góc nâng dao động 72,6–89,3°, 183–189 s vẫn hạ từ khoảng 17,5° về gần ngang. Kết quả này chưa đủ chấm hồi vị, độ lặp lại hay bất biến hình học khi quay cứng. Không đổi kết luận demo.

Để kiểm riêng, dùng --rigid-cues với một gá cứng, giữ ngang tới 140 s, dựng 140–150 s, tựa gá gần đứng 150–165 s, hạ về cùng mốc trước 180 s và để yên tới SAVED. Ghi mốc thao tác thực tế.

## SHA-256

```text
workflow.json 92a32dede462c12422445eb7ba6104da99351822bbeefb407602a5d191091d32
serial.bin 9bfd1d91a563b9d8855a384b8378a39099dae6456944e1d4fdc2a55f19c877dd
samples.csv 5f0dc6803c47177ae8738f2df25fbba94645d68b94b1218f77c24a845a93030e
report.json 90794b3f741af38ae466943e05966b2291fce8658a4e88275779897e76d3851c
orientation.csv aed53c667dceff177b0fb2b8f1c2dba02b83dc0c80c4284fca403fef5f970f40
curve.jsonl 992b9bc421c11ab2e34128ea8082f9b0a4226cfafc961085ce5de682fefb9ddf
```
