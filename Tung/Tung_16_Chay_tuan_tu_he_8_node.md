# Tung — chạy tuần tự từ dây cuối đến demo 3D (20/12/2026)

**30/12 — Tung chốt ưu tiên phát triển demo (USER DECISION):** tạm hoãn đối chứng góc thủ công ±X/±Y và nghiệm thu S09/S12 định lượng đến khi có chuẩn ngoài phù hợp. Giữ nguyên các raw, mốc và verdict PARTIAL/FAIL; không kết luận MEKF accuracy bằng dữ liệu thước thiếu chuẩn. Không yêu cầu lặp −X ngay. Ưu tiên đường cong 3D realtime và ổn định: GUI live cũ 68/60s (1,13Hz), replay 2.296/2.296 frame @38,27Hz (không phải live); bổ sung Tk canvas `--fast-gui` trên cùng pipeline/RUN8/MEKF/CF, giữ gate freshness và render ≥20/s, không nới QC. `--bundled-accel-cal` dùng đúng snapshot offset-only đã xác minh nếu cùng bộ module/ID/hướng gá; layout thật vẫn phải khai đúng. HOST: 219/219 tests PASS, 0 skip (6 test mới); 2.296 frame thật của replay cũ qua projection/freshness, không test GUI màn hình thật/ESP32 mới, chưa đo Hz hoặc latency end-to-end. Mục tiêu tiếp giữ N0 cố định, thẳng→C/S/3D nhẹ trên dải mềm gá chắc (nếu còn tấm cứng chỉ demo tấm thẳng, không ép cong); xem [hướng dẫn](Tung_24_Demo_3D_realtime_fast.md).

**27/12 — PASS 60 s. Còn một ngày:** ưu tiên [hướng dẫn chạy nhanh từng bước](Tung_23_Ngay_cuoi_demo_va_doi_chung.md); identity → độ bền 10 phút → hiệu chuẩn 6 mặt → layout → demo/đối chứng. Từ demo trở đi thêm `--align-time` + file hiệu chuẩn PASS; không cần nạp lại firmware. Kết quả 60s 48.077 lượt, 8/8 đạt nhịp; raw 5 ms chưa đạt, căn hướng trên PC đã thử host, chưa kiểm thực tế.

**27/12 — harness_02 PASS:** không làm lại bước 1. N7 3,319 V trong lúc thu, 8 node đạt nhịp. Nếu đã nạp `esp32s3_spi_eight_session`, bỏ qua bước 2, chạy bước 3 ngay. Trước demo phải giải quyết raw-group 5 ms; không coi rate PASS là sync. [Kết quả](../docs/evidence/B5_3_SPI8_HARNESS_02_REVIEW.md).

**27/12 — bổ sung bước hiệu chuẩn accel:** sau harness và bài transport/identity/endurance PASS, làm [Tung_22](Tung_22_Hieu_chuan_accel_sau_mat.md) (365 s, 2 vòng 6 mặt). Dùng file calibration PASS cho MEKF/Complementary và mọi bài góc/hình. Bước đầu vẫn harness30. Code/host đã chuẩn bị, chưa đo thật.

**27/12 — dải hoàn chỉnh do bạn xác nhận:** 8 node/dây, fomex/keo nến, dây vải ít co giãn, Velcro, spacing 65 ± 1 mm. Điện áp 3,30 V ESP32 và 3,25 V node cuối; đo lại node cuối trong harness30. Bắt đầu bước 1, không làm lại gá đã lắp chỉ vì hướng dẫn lịch sử. Cả 8 +Z lên và +Y sensor dọc N0→N7; layout nhập +Y cả 8 và ghi từng khoảng tâm chip thực. [Chi tiết](../docs/evidence/B5_3_FINAL_HARNESS_AS_BUILT.md).

**27/12:** N0 là đầu khung chậu, N7 phía trên, giữ đúng NodeID/CS và +X dọc từ N0→N7. Demo mặc định hiển thị đường cong theo hệ N0; score góc/shape vẫn ở hệ gá ban đầu. Sau demo PASS có thể kiểm yaw bằng [Tung_21](Tung_21_Yaw_khung_chau_N0.md). Nếu mặt −Z lên thì chưa khai layout +Z; cần xác nhận cách gá trước. Không cần nạp firmware mới cho yaw nếu đã có session.

**Bản đã chuẩn bị code/kiểm host, chưa có kết quả đo phần cứng mới.**
Bạn làm từng mục, thấy `workflow.json: PASS` và kiểm tra đúng thao tác thì đi tiếp,
không phải chờ agent. Nếu FAIL: giữ nguyên bộ file, xem
[Tung_17 — debug và backup](Tung_17_Debug_va_backup_SPI8.md).
PASS ở đây là gate kỹ thuật của từng phép kiểm, không đồng nghĩa nghiệm thu cả đồ án.

**21/12:** Khi còn đang gia công từng hộp, làm trước
[Tung_18 — kiểm gá từng node](Tung_18_Kiem_ga_tung_node.md).
Nếu đã nạp session mới từ Tung_18 thì dùng tiếp cho harness và các bài dài;
không cần upload lần nữa.

## 0. Chuẩn bị một lần
Làm xong [đế, chống xoay, neo dây và cách đấu](Tung_15_Tach_node_va_kiem_day_cuoi.md).
N0…N7 có CS lần lượt 4/8/6/7/15/16/17/18, MISO10 MOSI11 SCK12.
Đo nguồn ở node xa; tắt USB trước khi sửa dây. Giữ 3V3/GND chung.
Mở PowerShell trong thư mục repo (nơi có platformio.ini). Đóng Serial Monitor.

```powershell
git status --short
git fetch origin
git switch feat/b5-0-spi-one
git pull --ff-only
py -m pip install -r requirements_attitude.txt
$pio = "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe"
$port = 'COM5'
& $pio device list
```

Nếu Git chặn pull do file bạn sửa, đọc Tung_17. Nếu COM thay đổi, sửa $port theo device list.
Không phải nạp firmware sau mỗi bài. Dùng tên thư mục mới _02, _03... nếu đã tồn tại.

## 1. Dây cuối — 30 s (B5.3)
**Kiểm gì:** từ bo trắng chuyển sang dây và gá cuối có đọc đủ 8 node, CRC/nhịp đọc còn tốt?
Nằm yên cả dải, chạy bằng firmware `esp32s3_spi_eight` đã đạt 30 s trên bo trắng,
hoặc bản session mới (hỗ trợ lệnh cũ). Không nạp nếu đúng firmware đang trên bo.

```powershell
py .\spi8_workflow.py run --port $port --mode harness --out .\data\spi8_harness_01
```

Chờ DANG GHI rồi SAVED. File report.json vẫn giữ gate pilot 80–120; workflow.json
chấm thêm 95–105 lượt/s mỗi node, p95 gap≤15 ms, max gap≤25 ms, CRC/seq/count hợp lệ.
**PASS 30 s mới cho qua tiền kiểm.** DMM: đo VCC/GND ở module xa trước và lúc thu,
ghi số V thực và node. Kiểm nguồn 3,20–3,40 V là mục tiêu thiết kế, không phải spec chân IC.

## 2. Nạp bản session một lần
Thêm hỗ trợ yêu cầu thời lượng 30–600 s, không đổi pin, baud250000, SPI1 MHz,
ODR100 Hz, TX buffer2048. Firmware vẫn thu raw. Tất cả bài sau dùng bản này.

```powershell
& $pio run -e esp32s3_spi_eight_session
& $pio run -e esp32s3_spi_eight_session -t upload --upload-port $port
```

Nếu dùng nút Upload trong VSCode, chọn đúng **esp32s3_spi_eight_session**.
Chỉ tiếp khi Build/Upload SUCCESS; không chạy lệnh dài nếu bo vẫn chạy pair.

## 3. Nhịp đọc 60 s (S04/S05)
```powershell
py .\spi8_workflow.py run --port $port --mode static --out .\data\spi8_static60_01
```
Nằm yên đến SAVED. PASS cần đủ thời lượng/CRC/seq, 8 node 95–105 lượt/s, p95≤15 ms,
max≤25 ms, không rail/zero-counter. Đọc thời điểm MCU, không phải tốc độ ADC tuyệt đối.

## 4. Kiểm đúng từng node (B5.4)
```powershell
py .\spi8_workflow.py run --port $port --mode identity --out .\data\spi8_identity_01
```
Tổng 106 s. Trong mỗi lượt, có thông báo chuẩn bị 3 s, xoay riêng node được nêu 6 s,
ngừng 3 s. Giữ 7 node còn lại trên bàn; tránh kéo cả dải. Dùng gyro để phân biệt:
cửa sổ đo giữa lúc xoay (5 s), RMS node đích≥5°/s, peak≥15°/s, các node còn lại RMS≤3°/s,
RMS đích≥3 lần lớn nhất của node khác. Các ngưỡng là gate chức năng do đồ án đặt;
không đánh giá độ đúng góc. Nếu tất cả di chuyển cùng nhau không thể PASS nhận dạng.

## 5. Độ bền 10 phút (S02/S07)
```powershell
py .\spi8_workflow.py run --port $port --mode endurance --out .\data\spi8_10min_01
```
Để toàn bộ dải yên. Đo và ghi điện áp tại node xa trước, khoảng giữa và gần cuối.
Mục tiêu 3,20–3,40 V, không reset/tự ngắt, đủ END; CRC/seq hợp lệ.
Lưu số đo DMM trong file voltage.txt bên cạnh raw; không tự điền 3,3 V.
Đây là kiểm liên tục 10 phút; không coi kết quả DMM là đo ripple.

## 5b. Hiệu chuẩn gia tốc sáu mặt (offset)

Thực hiện [Tung_22](Tung_22_Hieu_chuan_accel_sau_mat.md) trên gá cứng.
Sau PASS:
```powershell
$cal = '.\data\spi8_accel_cal_01\workflow.json'
```
Nếu replay, chọn workflow.json PASS ở thư mục replay. Không nhập calibration của
node khác. Các lệnh dưới dùng cùng $cal. Nếu chỉ debug không hiệu chuẩn thì phải
ghi rõ và không tính đã hoàn tất phần bắt buộc.

## 6. Khai báo kích thước thật và hướng gắn (S11)
Dải nằm phẳng trên bàn, mặt +Z của mọi module lên trên. Chốt +X chung theo N0→N7,
+Y chung theo quy tắc bàn tay phải, +Z lên. Căn cạnh/trục sensor theo đường dọc dải,
không cho node xoay tương đối so với đế. Nếu module quay 90°/180° trong mặt phẳng,
điền trục sensor tương ứng hướng N0→N7 (+X/-X/+Y/-Y). Nếu gá nghiêng hoặc khác quy ước
này, cần sửa gá hoặc hiệu chuẩn ngoài trước; không khai báo bừa.
Đo từng khoảng tâm–tâm dọc dải phẳng bằng thước mm, đủ 7 số.

```powershell
py .\spi8_workflow.py layout --out .\data\layout_final.json
```

Không lấy 10 cm dây hoặc nominal 65 mm làm số đo nếu chưa đo. Lưu ảnh dải thẳng với
mốc trục, ảnh từng gá và kích thước. Layout không phải bằng chứng độ chuẩn hướng.

## 7. Bias, EKF và live 3D (B5.5–B5.6)
Để mạch ổn nhiệt vài phút nếu vừa cắm điện (thời gian vận hành đề xuất,
chưa phải warmup nhiệt đã hiệu chuẩn). Giữ dải **thẳng, phẳng, đúng hướng** lúc đầu.
Không rút USB/khởi tạo lại trong chu trình bias–demo.

```powershell
py .\spi8_workflow.py run --port $port --mode demo --layout .\data\layout_final.json --accel-cal $cal --out .\data\spi8_demo_01
```

- 0–5 s: chuẩn bị; 5–65 s: lấy bias gyro mỗi node; 65–125 s: verify đoạn khác.
  Tuyệt đối không chạm dải. Mỗi node cần đủ ≥5700 mẫu, đủ span, qua kiểm tĩnh,
  residual mean từng trục ≤0,05°/s. Không dùng đoạn verify để fit lại.
- 125–130 s: giữ yên; chờ báo BIAS VERIFY PASS và hướng dẫn DEMO.
- 130–140 s: giữ thẳng. 140–180 s: uốn nhẹ C, S, 3D, luôn giữ gốc N0 cố định.
  180–190 s: về thẳng và giữ yên. Tránh giật nhanh; mục tiêu ≤30°/s.
- Cửa sổ có EKF (đường chính) và complementary (so sánh) từ cùng raw.
  Có đủ 8 hướng hợp lệ, spread thời điểm đọc ≤5 ms, tuổi dữ liệu ≤50 ms mới dựng.
  Khi thiếu hoặc lệch nhịp, xóa đường cong cũ. Không thay bằng số ảo.
  Gốc N0 là mốc quy ước, yaw là tương đối, không biết heading tuyệt đối.
- PASS workflow: raw đạt, bias/verify 8 node, drift endpoint≤3°/60 s,
  xử lý đủ raw, nhóm hợp lệ và xuất ≥20/s; GUI có thêm gate số frame khác nhau
  thực sự vẽ/giây. Chưa đo p95 đọc→render vì chưa căn đồng hồ.
- Mỗi lần chạy init/bias mới. Chạy lại demo _02, _03 sau khi đóng phiên và khởi động
  lại bo; ghi có cần sửa dây/code không. Ba lần riêng mới là dữ liệu lặp demo.

Nếu máy yếu hoặc GUI lag, chạy `--record-only` theo Tung_17, rồi replay.
Xem lại HTML (không nối COM):
```powershell
py .\spi8_workflow.py view --source .\data\spi8_demo_01 --out .\data\spi8_demo_01\Tung_Demo_3D.html
start .\data\spi8_demo_01\Tung_Demo_3D.html
```

## 8. Độ đúng với mốc ngoài — chỉ sau khi demo ổn (S09/S12)
Dùng dải gắn chắc trên một tấm cứng cho bài góc. Chuẩn bị gá/mốc 0,+15,-15,+30,-30,+45,-45°
cho từng trục **chung**. Không dùng góc từ chương trình làm tham chiếu.
Nếu dùng độ cao, đo đúng hai điểm trên cùng mặt phẳng: H là chênh cao; L là
khoảng dọc mặt nghiêng giữa hai điểm thì theta=asin(H/L); nếu L là hình chiếu ngang
thì theta=atan(H/L ngang). Đo lại H/L mỗi cấu hình, ghi dấu theo trục quay.
Bất định góc mục tiêu ≤0,5°. Không nhập góc danh nghĩa nếu số đo thật khác.

Mỗi lượt tự lấy bias/verify và căn thẳng như trên. Sau 130 s, chương trình
nhắc lần lượt 7 thế: 5 s để đổi thế, 7 s giữ; chấm phần giữa khi đã ổn định.
Chuẩn bị mốc trước; nếu chưa kịp giữ tĩnh, lượt đó chưa hợp lệ.
```powershell
py .\spi8_workflow.py run --port $port --mode angle-x --layout .\data\layout_final.json --accel-cal $cal --out .\data\angle_x_final_01 --no-gui
py .\spi8_workflow.py reference --mode angle-x --out .\data\angle_x_final_01\reference.json
py .\spi8_workflow.py score --workflow .\data\angle_x_final_01\workflow.json --reference .\data\angle_x_final_01\reference.json --out .\data\angle_x_final_01\score.json
```
Lặp với angle-y và tên angle_y_final_01. Cần 3 lượt đặt lại độc lập cho mỗi trục,
đuôi 02,03. Score PASS khi EKF RMSE≤2°, max sai lệch≤5° trên trung bình mỗi thế/node
và tham chiếu đủ bất định; baseline cũng được tính cùng dữ liệu.

Bài shape: chuẩn bị trước hình thẳng/C/S phẳng có các điểm tâm node thật được đo
bằng thước/lưới ô mm trong cùng hệ gốc N0, cố định N0 và hướng mốc ban đầu.
Không best-fit, không lấy điểm từ curve để làm truth. Dùng dấu mốc để chuyển thế
trong 5 s và giữ yên (không đo 8 điểm chỉ trong 7 s). Bất định vị trí mục tiêu ≤5 mm.
Thế 3D sau các hình phẳng chỉ dùng demo định tính.
```powershell
py .\spi8_workflow.py run --port $port --mode shape --layout .\data\layout_final.json --accel-cal $cal --out .\data\shape_final_01 --no-gui
py .\spi8_workflow.py reference --mode shape --out .\data\shape_final_01\reference.json
py .\spi8_workflow.py score --workflow .\data\shape_final_01\workflow.json --reference .\data\shape_final_01\reference.json --out .\data\shape_final_01\score.json
```
Lặp 02,03 với đặt lại độc lập; mỗi hình thẳng/C/S RMSE điểm≤25 mm. Không có truth
3D độc lập thì ghi demo định tính. Nếu mốc ngoài chưa đủ, chỉ ghi "đã demo, chưa kiểm accuracy".

## 9. Lưu và bàn giao
Mỗi lần lưu đủ **serial.bin, samples.csv, report.json, workflow.json**;
bài EKF thêm orientation.csv, curve.jsonl, layout; bài mốc ngoài thêm reference.json,
score.json, ảnh/gá. Tập hợp trong thư mục data, không chỉnh CSV/ghi đè raw.
Ví dụ:
```powershell
Compress-Archive -Path .\data\spi8_harness_01 -DestinationPath .\data\spi8_harness_01.zip
Compress-Archive -Path .\data\spi8_demo_01 -DestinationPath .\data\spi8_demo_01.zip
```
Có thể gửi nhiều ZIP một lần để agent đối chiếu. Không cần chờ giữa các lượt PASS,
nhưng giữ cả lần FAIL và gửi khi cần debug. Số lần đo/ảnh vẫn phải xác nhận thực tế.
Bài mất nguồn/reset có hướng dẫn Tung_17. Tổng hợp file score/workflow bằng:
```powershell
$files = Get-ChildItem .\data\spi8_demo_0*\workflow.json
py .\spi8_workflow.py summary --inputs $files.FullName --out .\data\demo_summary.json
```
Script không cho tính một serial.bin đổi tên thành nhiều thử nghiệm.
Chuyển EKF lên ESP32 là bước sau cùng, cần kết quả PC thật, đo tài nguyên và đối chiếu
quaternion trước. Firmware hiện tại **chưa** chạy EKF trên MCU hoặc đo latency tuyệt đối.
