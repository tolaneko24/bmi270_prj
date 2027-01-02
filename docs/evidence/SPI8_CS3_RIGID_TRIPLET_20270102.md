# Ba phiên gá cứng CS3 · 02/01/2027

Tùng xác nhận dùng cùng gá, về đúng mốc và hướng, thấy đoạn cuối lệch trên GUI. ZIP rigid_20270102_155941.zip có ba bản ghi khác nhau. Không có chuẩn vị trí ngoài hoặc xác nhận khởi động nguội từng lần. Mã đối chiếu trên PC là 6670af3. Không thay dữ liệu, thuật toán, firmware hay ngưỡng.

## Kết luận

Cả ba lượt đạt 14/14 tiêu chí demo, không bão hòa. Cả ba đường MEKF lệch theo Y âm trong hệ gắn N0 sau khi về ngang. Dữ liệu curve.jsonl đã có độ lệch trước khi GUI làm mượt và vẽ. Hai lượt sau đủ điều kiện so hồi vị. Chưa đủ ba lượt đạt và chưa có lượt nào tĩnh đủ trong 153–162 s.

Dùng kiem_tra_demo_bmi270.audit riêng từng thư mục, confirm=True, rigid=(132,138,153,162,183,189), motion=((140,150),(165,180)), sau đó summarize với same_setup=True. Các mốc này dùng để kiểm tra thao tác theo lịch, không mặc định tấm đã đứng. Đã kiểm serial, CSV, báo cáo, thứ tự mẫu tư thế và mã băm. Tốc độ GUI dưới đây lấy từ log trực tiếp, không lấy từ chạy lại.

| Lượt | Mẫu | Khung 3D | GUI khung/s | Tĩnh ngang đầu / đứng / ngang cuối (trên 8) | Góc nâng cực đại ước lượng |
|---|---:|---:|---:|---|---:|
| 155252 | 152232 | 2292 | 34,05 | 8 / 0 / 7 | 88,73° |
| 155616 | 152231 | 2296 | 33,95 | 8 / 0 / 8 | 88,52° |
| 155941 | 152231 | 2296 | 33,48 | 8 / 0 / 8 | 88,66° |

Trong 153–162 s góc nâng còn thay đổi rõ. Hồi vị chỉ cần hai đoạn ngang 132–138 s và 183–189 s cùng gá, đủ tĩnh, đủ khung. Ở lượt 155252, độ lệch chuẩn gyro Y của N7 cuối phiên là 0,229°/s, vượt 0,15°/s. Giữ lượt đó để chẩn đoán và loại khỏi thống kê hồi vị.

## Độ lệch ngang của đoạn cuối

Y trung bình cuối trừ đầu (mm) theo pelvis_points_m. Cột cuối là hệ số góc hồi quy tuyến tính của Y tại N7 theo thời gian 183–189 s. Các số này mô tả dữ liệu, gồm cả lượt đầu không đủ tĩnh.

| Lượt | N1 | N2 | N3 | N4 | N5 | N6 | N7 | Tốc độ Y N7 (mm/s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 155252 | -1,23 | -3,32 | -6,98 | -11,52 | -15,59 | -17,84 | -17,70 | -0,60 |
| 155616 | -1,08 | -2,70 | -5,79 | -9,76 | -14,01 | -16,38 | -15,30 | -0,75 |
| 155941 | -1,03 | -2,53 | -5,56 | -9,26 | -12,52 | -13,42 | -10,88 | -0,51 |

Độ dịch chuyển 3D của N7 giữa hai vị trí trung bình (mm), chỉ hai lượt đủ điều kiện.

| Lượt | MEKF hệ N0 | CF hệ N0 | MEKF hệ chung | CF hệ chung |
|---|---:|---:|---:|---:|
| 155616 | 15,33 | 2,02 | 3,46 | 1,38 |
| 155941 | 10,90 | 0,39 | 8,39 | 0,08 |

MEKF hệ N0 trung bình 13,11 mm, độ lệch chuẩn mẫu 3,13 mm, n = 2. CF có độ dịch chuyển nhỏ hơn trên hai lượt này. Chưa chấm độ chính xác tuyệt đối. Hệ chung vẫn đặt gốc tại N0 nhưng không quay theo hướng N0.

## Kiểm sai lệch hướng sau chuyển động

Chạy lại AttitudeEKF từ giây 65 cho 8 node × 3 lượt với thời gian đọc, gia tốc, gyro trừ đúng bias FIT, giữ nguyên cấu hình và căn trục của LiveNode. Đối chiếu 300.457 quaternion đã căn với orientation.csv, sai khác thành phần tối đa 2,09 × 10⁻¹¹ (làm tròn lên). Trích residual_bias_dps từ trạng thái nội bộ khi chạy lại. Bảng dùng trung bình gyro Z đã trừ FIT, trung bình bias Z dư của MEKF và tốc độ yaw MEKF theo hồi quy tuyến tính, đơn vị °/s. Chỉ xét hai đoạn nằm ngang.

| Lượt | Node | Bias Z dư đầu | Gyro Z cuối sau FIT | Bias Z dư cuối | Tốc độ yaw cuối |
|---|---|---:|---:|---:|---:|
| 155252 | N0 | 0,0000 | -0,0050 | -0,1153 | 0,1097 |
| 155252 | N1 | 0,0000 | -0,0010 | -0,0149 | 0,0119 |
| 155252 | N2 | -0,0001 | -0,0023 | -0,0753 | 0,0723 |
| 155252 | N3 | -0,0000 | 0,0024 | 0,0938 | -0,0924 |
| 155252 | N4 | -0,0000 | -0,0014 | -0,0032 | 0,0004 |
| 155252 | N5 | -0,0001 | -0,0011 | 0,0492 | -0,0527 |
| 155252 | N6 | 0,0001 | -0,0009 | -0,1428 | 0,1420 |
| 155252 | N7 | -0,0002 | -0,0009 | -0,1843 | 0,1841 |
| 155616 | N0 | 0,0000 | 0,0026 | -0,1284 | 0,1298 |
| 155616 | N1 | 0,0001 | 0,0014 | -0,0200 | 0,0196 |
| 155616 | N2 | -0,0000 | 0,0057 | -0,0724 | 0,0753 |
| 155616 | N3 | 0,0004 | -0,0023 | 0,0921 | -0,0963 |
| 155616 | N4 | -0,0000 | 0,0003 | -0,0169 | 0,0150 |
| 155616 | N5 | -0,0001 | 0,0006 | 0,1076 | -0,1097 |
| 155616 | N6 | -0,0001 | 0,0002 | -0,1739 | 0,1726 |
| 155616 | N7 | -0,0000 | 0,0017 | -0,1887 | 0,1893 |
| 155941 | N0 | -0,0000 | 0,0040 | -0,1313 | 0,1355 |
| 155941 | N1 | 0,0001 | -0,0005 | -0,0379 | 0,0356 |
| 155941 | N2 | -0,0001 | -0,0018 | -0,0949 | 0,0911 |
| 155941 | N3 | -0,0001 | 0,0013 | 0,0878 | -0,0880 |
| 155941 | N4 | -0,0000 | -0,0011 | -0,0487 | 0,0452 |
| 155941 | N5 | -0,0000 | -0,0018 | 0,0539 | -0,0589 |
| 155941 | N6 | -0,0001 | -0,0005 | -0,2578 | 0,2579 |
| 155941 | N7 | -0,0000 | -0,0002 | -0,2805 | 0,2816 |

Trong hai lượt đủ tĩnh cuối, gyro Z sau FIT gần 0 nhưng MEKF tiếp tục trừ bias dư khác nhau từng node. Khi Z gần thẳng đứng, điều này tạo tốc độ yaw khác nhau. Chẳng hạn N0 và N3 ở lượt 155616 trôi ngược chiều. Việc đổi về hệ N0 rồi cộng bảy đoạn khiến chênh hướng thể hiện rõ ở cuối dải. Hiện tượng này giải thích phần trôi tiếp sau khi hạ. Chưa tách được toàn bộ phần lệch tích lũy trong chuyển động hoặc nguyên nhân khiến bias được ước lượng như vậy. Không kết luận hỏng N7.

Đo bổ sung với nguyên gá, đến vị trí đứng trước 150 s, giữ cố định đến 165 s, về ngang trước 180 s và không chạm tới SAVED. Ưu tiên kiểm bias dư khi chuyển thế bằng dữ liệu đã lưu trước khi cân nhắc thay đổi bộ lọc. Không tự zero hình dạng.

## SHA-256

```text
rigid_20270102_155252
workflow.json 2eb82166a1a4f8148d350e5378f56c82d80220e7da972043af6ff0bb053a0545
report.json bd87859dd2b74d5864df973d61998c497a2b5b7a4d34888a1b7119b7b6b0b07d
serial.bin 3d573bcab5c364ce0ea475344a3c35651792d6eb8a50079d546f3a5cb782b5e5
samples.csv abb0c880d239ee931ed4d66aec5696ed9cd1de56711059f2544e8bbed011981b
orientation.csv 43af2a6f37ed0db17e19489b1405e38cb674a1d791627e3dee193b5265147a2d
curve.jsonl 7227d150f6f1429c94b2fa6c1c6745b8017846162c082e862200c9861e8441a6
rigid_20270102_155616
workflow.json 00dab0f20e1ab6fad865784e30abc329ac3c183f01bcf61be7fcd42556f69dcc
report.json 5f1eeea3218b2b2e647993e0e6437744b51126a05c63a093a44c12da94fbf9ab
serial.bin 8d99af99fa1569aa0bc17f8643ee26cd64ea2b0faa35612e80ea68a66d1d3b73
samples.csv 119dbbf9443328b5be1c7e238c20ccb395bd1e55acf80ea7aff276bb394a7a80
orientation.csv 5ab934182d6c74b9339b7734ce1820936c8f562a92bd022d4b8f87a74cb524ff
curve.jsonl d8a0395de742da6866913e4947a828d38b319b99bdb38d18df356aa4b16863fb
rigid_20270102_155941
workflow.json 9f5fda7d3d4a905cac4dad94eb3c8e743b0745cf2fe9cdcda027c74c9549ccc4
report.json ed9aa1dd236bbdb4855d84fb3c7676e271260c1ab4ed713faef3ef185ecb3cdd
serial.bin d954a3404c8484307f0667586f270a9929ded723a84a0017e8160392e4b39453
samples.csv 0bea117978b4c028c0457eaacf859887edd4248551e46ccd96327a2187668e30
orientation.csv c255995ec8e6db72dc2b92d6249df947dcc8c44cce7ea1bbf0e89a5fec4dc0cb
curve.jsonl fe5bb440bb412ca045c58c62abdea210d5adceac154bfc85e2dafd62baa3cedb
```
