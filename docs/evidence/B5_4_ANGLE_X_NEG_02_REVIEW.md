# B5.4 — Angle X âm, phiên 02 (30/12/2026)

**AUDITED / RAW QC FAIL — saturation; chưa có kết quả MEKF hoặc CF để chấm.** Dữ liệu thật sau phiên mount-static 60 s. Giữ nguyên mã và ngưỡng trên main f0141ad (mã replay 8137439, các commit kế là docs). Không sửa raw/marker/bias/k/Q/R.

## Nguồn
5 tệp người dùng tải lên, không đưa raw lên Git:
| File | SHA-256 |
|---|---|
| serial(20261230-054439).bin | 22f915aa83614d90f0a1bd5267415a7a3f48c9b850e3606fadc6ec4e505cb3fe |
| samples(20261230-054443).csv | 3bc9382fad1cb646913310ddff2483c5e1a95256524b8019f65829254a9cdb3b |
| report(20261230-054431).json | bb121934e9724afe5683f41ce8d1ac7ad250e02ca6c49c62ee3e7e6b8e911b74 |
| workflow(8).json | 4e88715507292b8dffd94df08ae78853ae129b07ac9d1b6df2b93222a17eaa18 |
| manual_angles(1).json | ae075bd3b93b59066150b8abadc3909dc977ba1b3914a7d5b01e51951b4f9782 |

4 hash raw/manifest khớp workflow. Source accel cal offset-only 6 mặt đã PASS, workflow source 39210348f010cf9ae99259a8f851bd01653580fd46807760bbf15d4aea0acc89, layout +Y cả 8/7×64 mm metadata. Thước đọc độc lập 0, −13, −23°; uncertainty null, chỉ 2 mức âm và không có marker về 0 cuối. Giữ nguyên dấu theo manifest; không suy tư thế chưa có ảnh hoặc góc chính xác hơn thước.

## Raw audit
Capture decoder phát lại nguồn raw độc lập bằng RecordedPort; kiểm START/END, CRC/nonce/seq, row timestamp/read-seq/CS; CSV/hash và report khớp (reports_match). 59.210 gói, END 600,000650 s, 480.738 mẫu; 98,969699–101,539333 reads/s/node; max gap 13,386ms; 0 gap >15 ms, 0 zero sensor tick delta. Counts N0..N7 60824,59444,60234,59728,59382,59885,60323,60918. transport_integrity true; 6/7 gate PASS, no_saturated_rows false, report status failed, workflow FAIL. Không gọi cả phiên transport PASS.

9 hàng rail (+32767) tập trung t202,909227–203,051880 s, ngoài tất cả cửa sổ marker. 7 hàng gyro Y sensor (+500°/s nominal), 2 hàng accel Z (+4g nominal); không biết độ lớn thật vượt range.
| t MCU tương đối (s) | Node | Trục raw chạm rail |
|---:|---|---|
|202,909227|N5|gy|
|202,911172|N4|gy|
|202,913742|N1|az|
|202,914413|N7|az|
|202,919226|N5|gy|
|203,039124|N3|gy|
|203,039506|N5|gy|
|203,041880|N4|gy|
|203,051880|N4|gy|
Cụm nhiều node gần nhau có thể do xung/va chạm hoặc xê dịch, nguyên nhân chưa được user xác nhận. Không suy là hỏng cảm biến hay lỗi SPI; không tăng range, bỏ mẫu, cắt session, nới threshold hoặc tạo fake report để ép PASS.

Lệnh chuẩn spi8_angle_manual.py replay trả FAIL: Source mode/duration/layout mismatch or incomplete transport. audit_source từ chối status failed; không chạy MEKF/CF trên nguồn này, không có angle_comparison chính thức. Cổng no_saturated_rows chính là lỗi, không phải mismatch mode/duration/layout.

## Chẩn đoán đoạn tĩnh độc lập (KHÔNG MEKF/CF)
Từ CSV đã audit, chạy static_stats() đúng FIT 5–65 s và VERIFY 65–125 s, offset gia tốc đúng workflow, mean gyro FIT dùng cho kiểm VERIFY/mốc. 8/8 FIT và VERIFY stillness/residual đạt; residual max 0,00320116°/s N1 (ngưỡng 0,05); gyro SD lớn nhất FIT 0,05185, VERIFY 0,05934°/s N3. Đây là kiểm lại các cửa sổ tĩnh, không nâng overall status.

Cơ sở chẩn đoán: roll X = atan2(gy_common,gz_common), common vector từ bình quân accel đã trừ offset, đổi hệ tangent (+Y) theo common_gravity; không fit góc, không zero đầu, không MEKF. Đây chỉ là hướng trọng lực, so với góc thước do user nhập khi đủ stillness. Cửa sổ chấm 6s như marker gốc, vẫn chạy kiểm stillness() có bias FIT. 
| Node | 0° (142,150551–148,150551s) | −13° (286,674263–292,674263s) | −23° (370,798216–376,798216s) |
|---|---:|---:|---:|
|N0|-0,9095|-14,9662|-23,0536|
|N1|-0,4655|-15,1250|-23,5732|
|N2|-0,6846|-15,2028|-23,6090|
|N3|0,3289|-14,6484|-23,5585|
|N4|-0,6347|-14,9740|-23,8059 (FAIL stillness)|
|N5|-0,6021|-15,0497|-24,0505|
|N6|-0,7057|-14,7469|-23,9393|
|N7|-0,6026|-14,4237|-24,0175|

Mốc 0 và −13: 8/8 stillness đạt. Mean −0,53445°, −14,89208°; RMSE chẩn đoán so thước 0,63709°, 1,90813°, max abs 0,90946°, 2,20284°. Mốc −23: N4 gyro SD 0,15227°/s >0,15; 7/8 stillness, loại cả mốc nếu chấm chính thức; mean −23,70093° chỉ để tham khảo. Không tính RMSE chính thức hoặc so thuật toán từ bất kỳ mốc nào của phiên FAIL. Tại −13° 8 node cùng lệch âm, có thể là reference/gá/offset/scale; chưa xác định, không fit k từ hai mức. 0° không mặc định bàn ngang hoặc chính xác hơn độ chia thước. 

## Bước kế
Hỏi Tung có va chạm/sụt gá ở ~203s không, giữ nhẹ và kê từ từ; chống trượt gá, neo dây, kiểm N4/N5 và không tác động lúc giữ 10s. Đo lại −X vào thư mục mới angle_x_neg_03 (600s hoặc chia phiên nếu cần, giữ 130s đầu, 0° đầu/cuối, ≥3 mức âm thực đọc, không buộc góc chính xác, không Ctrl+C, chờ SAVED). Sau đó +X/±Y, lặp độc lập; nếu saturation tái diễn dù chuyển chậm, kiểm phần cứng/cơ khí trước xem range/thiết kế. Không kết luận rằng tĩnh trên skin sẽ đạt. Giữ mốc unit test host 213/213 đã chạy trước (docs-only ở lượt này).

## Bổ sung sau trao đổi với Tung
**30/12 — bổ sung USER-REPORTED (không thay marker):** Tung gửi ảnh terminal tại chiều cao kê tương ứng mốc −23° đã đo trước, nghi đọc bằng mắt sai do không có dụng cụ chuyên dụng; 8 giá trị X trong ảnh −23,83/−24,19/−24,22/−24,02/−23,90/−23,93/−23,62/−23,74°, mean −23,93125°, range 0,60°. Không có raw/timestamp/chuẩn độc lập của ảnh, không dùng IMU làm truth, không tự sửa −23° thành −24°. Tung còn báo vật nặng khi nghiêng bị rơi/trượt về hướng ngược; khả năng tạo xung ở gá nhưng chưa xác nhận trùng t203s. Ưu tiên cố định vật nặng riêng, neo dây, chặn/trợ đỡ gá để không trượt, đo thước ngay sau khi gá ổn định và đọc vuông góc; nếu dùng H/L cần phân biệt cạnh nghiêng/chiều ngang. Giữ verdict FAIL và lặp −X.
