# Tung — ngày cuối: hoàn thành bản demo 8 node và đối chứng (27/12)

**31/12/2026 — hướng dẫn lịch sử.** Tùng đã sửa dây N0 và cải thiện gá. Giữ nguyên CS và firmware hoạt động, chưa có lý do thử chân khác. Xem [quy trình hiện hành](Tung_24_Demo_3D_realtime_fast.md) và [checklist hai ngày](Tung_26_Checklist_2_ngay.md). Cần log mới của cấu hình sau sửa.

**27/12 — user báo N0 FAIL, N1 PASS khi MOUNT8 (chưa nhận raw/điện áp); thử chuyển CS N0 GPIO4→GPIO9. CODE/HOST, chưa nạp/thử thật.** GPIO9 trước là SCL I2C cũ và không nằm trong mapping SPI hiện tại; phải xác nhận chân trống. Bản `esp32s3_spi_eight_session_cs9` là môi trường riêng, không đổi default/CS cũ; MISO10/MOSI11/SCK12, N1..N7 giữ nguyên. Logger/workflow nhận `--n0-cs9` tường minh, START bắt buộc khớp mapping, replay tự kiểm pin từ report/raw metadata; giữ dữ liệu GPIO4 cũ. Cal cũ chỉ dùng khi cùng module/ID/hướng gá và xác nhận `--same-physical-nodes`; không thay số hoặc sửa file cal. 197/198 host tests qua ở lần chạy toàn bộ (fail do assertion danh sách env cũ), cập nhật assertion và chạy lại cả 11 test SPI-one đều PASS; host giả lập CS9 kiểm định đúng mapping, reject hai chiều, audit replay và không sửa dữ liệu cũ. Chưa build/nạp trên ESP32 thực. Tắt nguồn khi chuyển dây; chạy riêng N0 bằng --n0-cs9 rồi harness30, chỉ tiếp angle khi cả hai pass. Nếu vẫn FAIL không khẳng định chân GPIO4 hỏng, kiểm module/dây; giữ bản cũ để rollback. [Hướng dẫn](Tung_24_Doi_CS_N0_GPIO9.md).

**27/12 — harness_recheck_04 FAIL N0 (USER TERMINAL, chưa audit raw).** 30s harness cũng nhận END reason=init_failed, node0, duration0, counts8=0; loại trừ giả thuyết chỉ do lịch góc 324s nhưng chưa khoanh được init/config/readback. Không lặp đo dài hoặc reflash. Cô lập logic bằng session firmware hiện tại: `py .\capture_spi_eight.py --port COM5 --node 0 --out .\data\debug_N0_01`, rồi `--node 1 --out .\data\debug_N1_01` (giữ cả dải kết nối, chỉ CS đã chọn được kích hoạt). Đo VCC-GND N0 khi cấp nguồn; nếu N0 fail/N1 pass ưu tiên đường CS4/nguồn/module N0; nếu cả hai fail kiểm bus/nguồn chung; nếu cả hai pass kiểm tương tác 8 node. Cô lập vật lý hoặc thử dây/module tốt khi đã tắt nguồn nếu cần; chưa có kết quả. Giữ cal/demo PASS lịch sử, không nhận kết quả góc. Raw của lần angle_x_final_02 trước đã audit; lượt harness này chỉ log user.

**27/12 — angle_x_final_02 FAIL khởi tạo N0 (AUDITED).** Lệnh yêu cầu đúng 324 s, transition20, record-only. 4 file upload khớp hash raw; serial.bin 46 byte là duy nhất END packet CRC hợp lệ (seq0, reason=init_failed, node0, duration0, counts đều 0); CSV chỉ header, report và workflow FAIL. N0 CS GPIO4, đây là lần lặp lỗi init lúc demo_03 trước đó; chưa có dữ liệu điểm góc, không đánh giá MEKF/cal/gá hoặc nới ngưỡng. `initialize()` gộp init/config/readback nên chưa biết nguyên nhân hoặc xác nhận dây lỏng. Tắt USB, đo nguồn N0/kiểm CS4/MISO10/MOSI11/SCK12 và tiếp xúc; giữ session firmware; chạy harness30 riêng thư mục mới, PASS mới đo angle_x_final_03. Nếu còn FAIL khoanh vùng nguồn/dây/node trước khi thay cấu hình; giữ dữ liệu cũ. [Bằng chứng](../docs/evidence/B5_4_ANGLE_X_INIT_FAIL_02.md).

**27/12 — chuẩn bị đối chứng góc/hình, CODE/HOST; chưa đo thật.** Tung có tấm cứng khoảng 79–80 × 39,5–40 cm, không thể chuyển tư thế trong 5 s. Đã thêm `--transition-seconds 20` cho angle-x/angle-y/shape; 20 s chuyển, 7 s giữ, cửa sổ chấm 22–26,5 s trong mỗi slot, giữ nguyên ngưỡng và số pose. Angle 324 s/axis, shape 243 s; replay tự đọc lịch lưu trong workflow và từ chối lịch khác. Mặc định cũ 5 s vẫn giữ. 197 host tests PASS, không nạp firmware. Bắt đầu angle-x: kê ngang tấm trên cạnh dọc X chung; thước đo L dọc mặt tấm giữa A–B, H = chênh cao hai điểm cùng mặt. Ở L≈40 cm, mốc 15/30/45 cần H≈10,35/20/28,28 cm, chỉ là mục tiêu kê; ghi H/L thực, dấu theo trục chung, không nhập góc danh nghĩa thay tham chiếu. Cần uncertainty độc lập; chưa có số H/L từng pose. Giữ phiếu demo live FAIL GUI/replay PASS như đã audit. [Hướng dẫn](Tung_23_Ngay_cuoi_demo_va_doi_chung.md).

**27/12 — demo dải thật: LIVE FAIL riêng GUI; REPLAY PASS (AUDITED).** 152.236 lượt/190,000652 s, 98,972–101,542 lượt/s/node, p95 gap tối đa 11,290 ms, max 13,449 ms; gyro FIT/VERIFY 8/8, residual lớn nhất 0,004541°/s. 2296/2296 frame đường cong hợp lệ, 38,270 Hz; GUI chỉ 68 frame/60s (1,133/s; 1,150Hz giữa lần vẽ đầu-cuối) nên chưa đạt 20Hz. SLERP bracket max13,290ms, raw-group 5ms vẫn không đạt. Replay binary/CSV/report khớp, toàn bộ analysis và 2296 curve/100156 orientation tái tạo khớp sai số số thực nhỏ. Layout đã khai báo 7×64mm, +Y. Tung xác nhận thấy dựng đường cong hoạt động. [Bằng chứng](../docs/evidence/B5_4_SPI8_LIVE_DEMO_REVIEW.md). Giữ FAIL live, không đo lại demo/cal, chưa kết luận độ đúng góc/hình/latency. Bước tiếp đối chứng góc/hình tham chiếu độc lập, record-only + replay. Tối ưu GUI 20Hz để sau phần thực nghiệm; identity trên dải cuối và MCU MEKF chưa thực hiện.

**27/12 — manual accel-cal PASS (AUDITED), 8/8 node.** 12/12 mặt FIT/VERIFY độc lập được chọn, tổng 288.455 lượt/360,014860 s. FIT −Z lần đầu FAIL tĩnh ở N0/N3, đo lại PASS, giữ đủ 13 lần (312.494 lượt). Replay 12 binary/CSV/report và cả lần FAIL, SHA khớp; verdict và offset khớp, norm sai khác số thực tối đa 2,22e−16. Toàn bộ gate transport và cal của 12 mặt PASS. RMSE thành phần gia tốc VERIFY gộp 8×6×3: 0,024561→0,022426 g, giảm 8,69%; 7/8 node giảm, N0 tăng nhẹ 0,032336→0,032919 g; max residual component 0,097112 g N0 <0,10; max norm error 0,012300 g N4 <0,05; max |offset| 0,017004 g. Không tuyên bố độ đúng góc hay chuẩn phòng lab. [Bằng chứng](../docs/evidence/B5_3_ACCEL_CAL_MANUAL_01_REVIEW.md). Không đo lại cal. Bước tiếp: đo 7 khoảng tâm chip, layout +Y N0→N7/+Z lên, demo --align-time --accel-cal data/spi8_accel_cal_manual_01/workflow.json. Giữ dải phẳng yên 130s đầu, rồi theo cue C/S/3D. Nếu live GUI fail, giữ raw và replay; chưa nghiệm thu demo/đối chứng. Identity vẫn hoãn; MCU MEKF và Hermite để sau.

**27/12 — 10 phút PASS, cal hẹn giờ FAIL do chuyển mặt chưa xong/rung.** Không đo lại 10 phút. Chạy lệnh mới sau khi pull; mỗi mặt sẵn sàng mới Enter, giữ yên tới SAVED, thử lại chỉ mặt FAIL. Dùng workflow.json manual PASS cho demo. [Kết quả audit](../docs/evidence/B5_3_ENDURANCE_AND_ACCEL_CAL_01_REVIEW.md).

```powershell
py .\spi8_cal_manual.py --port COM5 --out .\data\spi8_accel_cal_manual_01
```

**27/12 — hoãn identity106 trên dải cuối (CHƯA THỰC HIỆN):** Tung báo 8 node đã cố định trên cùng dải vải, khi lắc N0 các node còn lại cũng rung. Gate xoay riêng từng node giả định 7 node khác gần như đứng yên nên không phù hợp thao tác hiện tại; không tháo gá, không đổi ngưỡng, không đánh dấu PASS. Probe 8 CS, kiểm 1 node/cặp và audit harness30/static60 đã xác nhận transport và mapping logic ở các giai đoạn; chưa chứng minh đối ứng vật lý từng node trên dải cuối qua chuyển động riêng. Do còn một ngày, chuyển ngay endurance600 → accel-cal365 → layout → demo/đối chứng. Bài identity để sau hoặc dùng gá cô lập/quan sát độc lập thích hợp. Agent báo cáo ghi rõ giới hạn, không suy ra kết quả chưa đo.

**Đã PASS, audit thật:** harness30 và static60 trên dải cuối. 8 node vẫn dùng session firmware, không nạp lại. N7 3,319 V trong harness30; chưa đo DMM 60s. Thời gian còn một ngày theo Tung. Không làm lại bài đã đạt. Không coi phần code/host/synthetic là kết quả thật.

## 1. Hiệu chuẩn accel thủ công — ĐÃ PASS, bỏ qua

Mở terminal repo, đóng Serial Monitor. Các phép đang chạy cứ để xong rồi mới pull.

```powershell
git switch feat/b5-0-spi-one
git pull --ff-only
$port = 'COM5'
py .\spi8_cal_manual.py --port $port --out .\data\spi8_accel_cal_manual_01
```

Chạy từng lệnh, không dán đồng thời. Identity106 đã hoãn theo lý do ở đầu file. Endurance 600s đã PASS, không đo lại. Cal hẹn giờ FAIL do chuyển tư thế/rung. Manual: mỗi mặt kê dải thật chắc, đợi hết rung và ENTER để thu 30s; chỉ chuyển mặt khi SAVED PASS. Hai vòng +X,-X,+Y,-Y,+Z,-Z. Nếu FAIL chỉ thử lại mặt hiện tại. +Y là N7 cao hơn N0, -Y ngược; ±X hai cạnh ngang; ±Z hai mặt, kê đỡ tránh đè module/dây. [Chi tiết sáu mặt](Tung_22_Hieu_chuan_accel_sau_mat.md).

Nếu calibration FAIL, kiểm report từng face rồi sửa thao tác/gá. Chỉ áp dụng file PASS. Nếu không thể hoàn thành do gá, vẫn có thể demo sơ bộ KHÔNG bù accel (bỏ --accel-cal), ghi rõ thiếu hiệu chuẩn; không báo hoàn thành yêu cầu. Nếu PC chậm, thu record-only, replay. Giữ mọi phiên FAIL.

## 2. Layout + demo (~4 phút cộng thao tác)

Đo 7 khoảng tâm chip thực bằng thước mm, tất cả trục dọc +Y và +Z lên như xác nhận. Cần gốc phẳng/cứng để bắt đầu. Dùng calibration từ chính 8 node này.

```powershell
py .\spi8_workflow.py layout --out .\data\layout_final.json
$layout = '.\data\layout_final.json'
$cal = '.\data\spi8_accel_cal_manual_01\workflow.json'
py .\spi8_workflow.py run --port $port --mode demo --align-time --layout $layout --accel-cal $cal --out .\data\spi8_demo_01 --record-only
py .\spi8_workflow.py replay --mode demo --align-time --layout $layout --source .\data\spi8_demo_01 --out .\data\spi8_demo_replay_01
py .\spi8_workflow.py view --source .\data\spi8_demo_replay_01 --out .\data\spi8_demo_replay_01\view.html
```

190 s: 5s chuẩn bị, 60s bias FIT, 60s VERIFY, 5s giữ yên. 130–140 giữ thẳng, 140–180 uốn chậm C/S/3D, 180–190 về thẳng. N0 giữ nguyên. Không xoắn/kéo dây. REPLAY dùng calibration lưu trong raw workflow; khớp hash raw. Mở view.html: MEKF xanh, Complementary cam, kéo timeline/góc nhìn. PASS replay chỉ là gate chức năng, không phải độ đúng. Kiểm xem hình thay đổi đúng lúc thao tác. Nếu muốn live lặp demo với thư mục mới, bỏ --record-only (PC có thể không đạt render20; giữ file gốc, replay nếu cần). --align-time không đồng bộ ADC, không nới raw 5ms: SLERP tại target read time trễ 15ms. Không coi 15ms là latency đo.

## 3. Đối chứng nhanh nhất có ý nghĩa (sau demo)

Đặt cả dải trên tấm cứng, chuẩn bị trước các gá 0,+15,-15,+30,-30,+45,-45 độ. Dùng tùy chọn mới 20s chuyển thế, 7s yên; 130s đầu giữ đúng dải phẳng để FIT/VERIFY. X chung dọc N0→N7, Y ngang, Z lên. Quay quanh X chung là roll (cạnh dọc là bản lề); quanh Y chung là pitch (cạnh ngang là bản lề). Dùng thước/giá kê đo thật hai điểm chênh cao và khoảng cách giữa đúng cặp điểm (sin θ=h/L nếu L đo dọc dải; tan nếu đo phương ngang). Độ phân giải dụng cụ và sai số kê xác định bất định; không nhập góc danh nghĩa khi chưa đo. Nếu không có gá đủ bảy mốc, ưu tiên đối chứng shape thẳng và C/S đo độc lập đã chuẩn bị; đánh dấu phần thiếu, không bịa.
     
```powershell
py .\spi8_workflow.py run --port $port --mode angle-x --transition-seconds 20 --align-time --layout $layout --accel-cal $cal --out .\data\angle_x_final_01 --record-only
py .\spi8_workflow.py replay --mode angle-x --align-time --layout $layout --source .\data\angle_x_final_01 --out .\data\angle_x_replay_01
py .\spi8_workflow.py reference --mode angle-x --out .\data\angle_x_final_01\reference.json
py .\spi8_workflow.py score --workflow .\data\angle_x_replay_01\workflow.json --reference .\data\angle_x_final_01\reference.json --out .\data\angle_x_replay_01\score.json
```
**Gá hiện tại:** kích thước xấp xỉ 80 × 40 cm. Ưu tiên angle-x trước vì dễ kê theo chiều ngang. Khi nhìn từ N0 về N7, +Y chung hướng trái; roll dương nâng cạnh +Y, roll âm nâng cạnh −Y. Với hai điểm đo L=40 cm dọc mặt tấm, H mục tiêu: 0°=0, 15°=10,35 cm, 30°=20,00 cm, 45°=28,28 cm. Đo L và H thật mỗi tư thế, cùng mặt tấm (không lấy chiều cao hộp hoặc tính dọc nền khi dùng sin). θ=asin(H/L) với dấu đã xác định. Nếu đo H bằng hiệu hai độ cao, tính sai số của cả hai phép đo; báo uncertainty thật, không mặc định là 0,5°. Nếu đo không tới góc danh nghĩa, vẫn ghi góc thực và phạm vi thực hiện; không tự nhận đã đủ ±45°. Dùng ghi chú thời gian và chụp ảnh gá nếu có. Không dùng tay đỡ trong cửa sổ giữ yên. Không nới ngưỡng.
 
Lặp angle-y nếu có gá, đổi tên thư mục. 324s mỗi lượt với --transition-seconds 20 (mặc định 219s nếu không chỉ định). RMSE/max error so cùng tham chiếu cho hai bộ lọc; mục tiêu nội bộ, không phải chuẩn IEEE. Nếu bất định >0,5°, score vẫn tính nhưng gate FAIL. Không đổi uncertainty để PASS.

Shape (243s với --transition-seconds 20): chuẩn bị thẳng, C, S trên một mặt phẳng tại mốc N0, đo trước tọa độ tâm 8 chip theo X,Y,Z chung bằng thước/mốc độc lập, N0=(0,0,0), cùng hướng N0 khi đầu mỗi pose. Chuẩn bị các mẫu để chuyển trong 20s. 3D cuối chỉ định tính, không có shape truth 3D. Ghi ảnh, toa độ, bất định từ dụng cụ. Không lấy tọa độ từ viewer làm tham chiếu. 

```powershell
py .\spi8_workflow.py run --port $port --mode shape --transition-seconds 20 --align-time --layout $layout --accel-cal $cal --out .\data\shape_final_01 --record-only
py .\spi8_workflow.py replay --mode shape --align-time --layout $layout --source .\data\shape_final_01 --out .\data\shape_replay_01
py .\spi8_workflow.py reference --mode shape --out .\data\shape_final_01\reference.json
py .\spi8_workflow.py score --workflow .\data\shape_replay_01\workflow.json --reference .\data\shape_final_01\reference.json --out .\data\shape_replay_01\score.json
```

Một lượt có thể ghi vào báo cáo là thử nghiệm lần đầu; mục tiêu ≥3 remount độc lập vẫn chưa đủ nếu chỉ một. Còn thời gian lặp để đánh giá độ lặp lại. Yaw tương đối N0 dùng trong demo; mốc neutral xác nhận ở yaw-demo là phần tiếp theo khi còn thời gian, không coi yaw tuyệt đối. MCU MEKF, Hermite, từ kế, PCB, mobile để phát triển sau.

## 4. Gửi bằng chứng để chốt báo cáo

Gửi zip từng thư mục raw (serial.bin, samples.csv, report.json, workflow.json), file layout, voltage, reference, score, workflow replay và ảnh/clip demo nếu có. Không cần gửi orientation.csv/curve.jsonl nặng nếu đã có raw + layout/cal. Agent đọc mã nguồn + audit, điền bảng số thật, giữ nguyên các kết quả FAIL. Ưu tiên deadline: hoàn thành demo trên bàn/gá, kiểm góc và hình độc lập, ghi giới hạn rõ. Không thử trên người nếu chưa đáp ứng quy trình nghiên cứu/phê duyệt liên quan.
