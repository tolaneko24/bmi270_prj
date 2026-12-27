# Tung — hiệu chuẩn accel sáu mặt cho tám node (27/12/2026)

**27/12 — manual accel-cal PASS (AUDITED), 8/8 node.** 12/12 mặt FIT/VERIFY độc lập được chọn, tổng 288.455 lượt/360,014860 s. FIT −Z lần đầu FAIL tĩnh ở N0/N3, đo lại PASS, giữ đủ 13 lần (312.494 lượt). Replay 12 binary/CSV/report và cả lần FAIL, SHA khớp; verdict và offset khớp, norm sai khác số thực tối đa 2,22e−16. Toàn bộ gate transport và cal của 12 mặt PASS. RMSE thành phần gia tốc VERIFY gộp 8×6×3: 0,024561→0,022426 g, giảm 8,69%; 7/8 node giảm, N0 tăng nhẹ 0,032336→0,032919 g; max residual component 0,097112 g N0 <0,10; max norm error 0,012300 g N4 <0,05; max |offset| 0,017004 g. Không tuyên bố độ đúng góc hay chuẩn phòng lab. [Bằng chứng](../docs/evidence/B5_3_ACCEL_CAL_MANUAL_01_REVIEW.md). Không đo lại cal. Bước tiếp: đo 7 khoảng tâm chip, layout +Y N0→N7/+Z lên, demo --align-time --accel-cal data/spi8_accel_cal_manual_01/workflow.json. Giữ dải phẳng yên 130s đầu, rồi theo cue C/S/3D. Nếu live GUI fail, giữ raw và replay; chưa nghiệm thu demo/đối chứng. Identity vẫn hoãn; MCU MEKF và Hermite để sau.

**27/12 — 10 phút PASS, cal hẹn giờ FAIL do chuyển mặt chưa xong/rung.** Không đo lại 10 phút. Chạy lệnh mới sau khi pull; mỗi mặt sẵn sàng mới Enter, giữ yên tới SAVED, thử lại chỉ mặt FAIL. Dùng workflow.json manual PASS cho demo. [Kết quả audit](../docs/evidence/B5_3_ENDURANCE_AND_ACCEL_CAL_01_REVIEW.md).

```powershell
py .\spi8_cal_manual.py --port COM5 --out .\data\spi8_accel_cal_manual_01
```

**27/12 — PASS 60 s. Còn một ngày:** ưu tiên [hướng dẫn chạy nhanh từng bước](Tung_23_Ngay_cuoi_demo_va_doi_chung.md); identity → độ bền 10 phút → hiệu chuẩn 6 mặt → layout → demo/đối chứng. Từ demo trở đi thêm `--align-time` + file hiệu chuẩn PASS; không cần nạp lại firmware. Kết quả 60s 48.077 lượt, 8/8 đạt nhịp; raw 5 ms chưa đạt, căn hướng trên PC đã thử host, chưa kiểm thực tế.

**Code/host đã chuẩn bị; chưa đo thật.** Thực hiện sau khi harness30/60s ổn,
firmware esp32s3_spi_eight_session đã nạp. Không đổi CS, bus, ODR100, range ±4g, baud250000.
Bù gyro bias vẫn thực hiện riêng trong mỗi phiên orientation.

## 1. Mục đích và điều kiện

Tìm offset ba trục của từng accelerometer. Khi tĩnh và trục sensor +X hướng lên,
accel đọc xấp xỉ (+1,0,0) g; mặt −X hướng lên thì (−1,0,0) g.
Tương tự ±Y, ±Z. Với mỗi trục j, lấy b_j=(mean_{+j,j}+mean_{−j,j})/2, đơn vị g.
Khi chạy bộ lọc sử dụng a_cal = a_raw/8192 − b, cùng offset cho MEKF và Complementary.
Hướng gá hiện dùng trục dọc +Y, +Z lên và căn heading theo mốc phẳng từng node; chưa ước lượng ma trận sai lệch gá tùy ý 3D. Kiểm bằng mốc góc/hình ngoài sau khi lắp.
Chỉ bù offset; nửa khoảng +/- được báo để nhận biết scale, chưa sử dụng bù scale,
không hiệu chuẩn ma trận lệch trục hay nhiệt độ. Không thay raw.

Tung xác nhận dải đã lắp: +Z của cả 8 sensor hướng lên khi trải phẳng,
+Y sensor dọc N0→N7. Cố định cả dải thẳng trên tấm cứng đủ dài và có giá đỡ/kê;
không làm cong dải, không tì lên chân header, không kéo dây. Đổi hướng cả tấm.
Ví dụ +Y lên là N7 cao hơn N0, tấm gần thẳng đứng; −Y là N0 cao hơn N7.
±X là hai cạnh ngang tương ứng dấu trục của module; ±Z là hai mặt phẳng.
Nhìn đúng ký hiệu trục sensor, không suy dấu từ mặt bo. Dùng hai khối kê có chiều cao
để giữ chắc cơ khí. Nếu không thể kê 6 hướng an toàn/cố định, chưa thực hiện bài,
không giữ run tay để cố PASS. Cần làm gá hoặc đo từng module với gá riêng rồi
hiệu chuẩn có truy vết phiên/node; chưa có công cụ gộp tám phiên riêng.

## 2. Phương án cũ: thu hai vòng cùng phiên (365 s, FAIL thực tế, không chạy lại)

```powershell
git switch feat/b5-0-spi-one
git pull --ff-only
py -m pip install -r requirements_attitude.txt
py .\spi8_workflow.py run --port COM5 --mode accel-cal --out .\data\spi8_accel_cal_01
```

5 s đầu chuẩn bị. Vòng FIT: +X,−X,+Y,−Y,+Z,−Z, mỗi mặt 30 s
(15 s chuyển/kê, 15 s giữ yên; script dùng đoạn 17–29 s).
Vòng VERIFY làm lại đúng 6 mặt, không dùng lại mẫu FIT. Tổng 365 s.
Terminal nhắc mặt và thời gian. Khi báo GIỮ YÊN thì bỏ tay.
Nếu thao tác không đúng, ghi lại mốc và không coi phiên đó là hợp lệ.

Mỗi node còn cần đúng chiều lực riêng (trục chính 0,85–1,15 g, trục phụ ≤0,15 g),
tĩnh, đủ ≥1140 records/12s và span≥11,5 s, không rail/gap>50ms ở mỗi cửa sổ.
Fit offset mỗi trục ≤0,15 g; VERIFY độc lập yêu cầu sai số norm≤0,05 g
và max sai số thành phần trung bình≤0,10 g. Đây là gate sàng lọc kỹ thuật
của đồ án, không phải chuẩn đo lường; sai số gá không được bỏ qua.
Báo before/after RMSE trên 18 thành phần trung bình của sáu tư thế verify/node,
offset_g, half_span_g, mean/std từng mặt. Không giả định mọi node sẽ cải thiện.
Không dùng file FAIL làm calibration. Không nới gate nhằm đạt PASS.

Nếu PC chậm, thu raw cùng lệnh thêm --record-only, rồi:
```powershell
py .\spi8_workflow.py replay --mode accel-cal --source .\data\spi8_accel_cal_01 --out .\data\spi8_accel_cal_replay_01
```
Replay kiểm binary/CSV/report và SHA. Dùng workflow.json của thư mục PASS được tạo.

## 3. Sử dụng khi dựng góc và đường cong

Sau đó tạo layout theo Tung_16, khai +Y cho cả tám và bảy khoảng tâm chip đã đo.
Ví dụ:
```powershell
$cal = '.\data\spi8_accel_cal_manual_01\workflow.json'
py .\spi8_workflow.py run --port COM5 --mode demo --align-time --layout .\data\layout_final.json --accel-cal $cal --out .\data\spi8_demo_cal_01
```
Áp dụng --accel-cal cho demo, yaw-demo, angle-x/y, shape. Giữ đúng module/CS;
nếu thay module, thay range hoặc nghi có thay đổi offset, đo lại. Chương trình
ghi exact calibration + SHA nguồn trong workflow, tự dùng khi replay phiên
đã ghi calibration; không tự lấy calibration từ file khác. Raw giữ nguyên.
Có thể chạy baseline chưa hiệu chuẩn để debug/đối chứng nếu cần; phải ghi rõ,
không tính là hoàn tất phần bắt buộc.

## 4. Dữ liệu cần gửi

Gửi serial.bin, samples.csv, report.json, workflow.json (và ảnh gá/ghi chú mặt).
Điều kiện PASS chỉ chứng minh fit/verify theo gá được khai; cần chuẩn góc/hình
độc lập ở các bài sau. Không dùng số mô phỏng làm kết quả thiết bị thật.
