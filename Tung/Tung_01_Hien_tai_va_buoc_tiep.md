# Tung — hiện tại và bước tiếp (20/12)

**27/12 — CHỐT: N0 giữ CS GPIO4.** Tung xác nhận lỗi do dây lỏng và đã sửa (USER-REPORTED); chưa nhận dữ liệu harness sau sửa, nên chưa đánh dấu kiểm phục hồi PASS. Không có căn cứ kết luận GPIO4 hỏng. Không triển khai phương án CS9; giữ môi trường `esp32s3_spi_eight_session`, mapping N0..N7 = 4,8,6,7,15,16,17,18 và MISO10/MOSI11/SCK12. Bản CS9 chỉ là dự phòng lịch sử, không dùng cờ `--n0-cs9`. Nếu firmware chuẩn vẫn đang nạp thì không cần nạp lại. Giữ hiệu chuẩn sáu mặt PASS nếu cùng module/ID/hướng gá. Chạy harness30 vào thư mục mới, PASS thì tiếp tục angle-x record-only + replay; chưa có kết quả góc/hình. Giữ nguyên các phiên FAIL trước sửa và kết quả PASS lịch sử.

```powershell
py .\spi8_workflow.py run --port COM5 --mode harness --out .\data\harness_recheck_05
```

PASS thì cố định tạm cả dải trên tấm cứng và đo góc (giữ 130 s đầu nằm phẳng, sau đó theo cue; ghi H/L thực):

```powershell
py .\spi8_workflow.py run --port COM5 --mode angle-x --transition-seconds 20 --align-time --layout .\data\layout_final.json --accel-cal .\data\spi8_accel_cal_manual_01\workflow.json --out .\data\angle_x_final_03 --record-only
py .\spi8_workflow.py replay --mode angle-x --align-time --layout .\data\layout_final.json --source .\data\angle_x_final_03 --out .\data\angle_x_final_03_replay
```

**Lịch sử 27/12 — user báo N0 FAIL, N1 PASS khi MOUNT8 (chưa nhận raw/điện áp); thử chuyển CS N0 GPIO4→GPIO9. CODE/HOST, chưa nạp/thử thật.** GPIO9 trước là SCL I2C cũ và không nằm trong mapping SPI hiện tại; phải xác nhận chân trống. Bản `esp32s3_spi_eight_session_cs9` là môi trường riêng, không đổi default/CS cũ; MISO10/MOSI11/SCK12, N1..N7 giữ nguyên. Logger/workflow nhận `--n0-cs9` tường minh, START bắt buộc khớp mapping, replay tự kiểm pin từ report/raw metadata; giữ dữ liệu GPIO4 cũ. Cal cũ chỉ dùng khi cùng module/ID/hướng gá và xác nhận `--same-physical-nodes`; không thay số hoặc sửa file cal. 197/198 host tests qua ở lần chạy toàn bộ (fail do assertion danh sách env cũ), cập nhật assertion và chạy lại cả 11 test SPI-one đều PASS; host giả lập CS9 kiểm định đúng mapping, reject hai chiều, audit replay và không sửa dữ liệu cũ. Chưa build/nạp trên ESP32 thực. Tắt nguồn khi chuyển dây; chạy riêng N0 bằng --n0-cs9 rồi harness30, chỉ tiếp angle khi cả hai pass. Nếu vẫn FAIL không khẳng định chân GPIO4 hỏng, kiểm module/dây; giữ bản cũ để rollback. [Hướng dẫn](Tung_24_Doi_CS_N0_GPIO9.md).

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

**27/12 — PASS 60 s. Còn một ngày:** ưu tiên [hướng dẫn chạy nhanh từng bước](Tung_23_Ngay_cuoi_demo_va_doi_chung.md); độ bền & hiệu chuẩn PASS → layout → demo/đối chứng. Từ demo trở đi thêm `--align-time` + file hiệu chuẩn PASS; không cần nạp lại firmware. Kết quả 60s 48.077 lượt, 8/8 đạt nhịp; raw 5 ms chưa đạt, căn hướng trên PC đã thử host, chưa kiểm thực tế.

**27/12 — Bài dây cuối đã PASS. Làm tiếp [Tung_16 bước 2–3](Tung_16_Chay_tuan_tu_he_8_node.md#2-nạp-bản-session-một-lần).** N7 đo khi thu 3,319 V; 8 node đạt nhịp đọc. Giữ nguyên dây và nguồn. Sau 60 s PASS → identity → 10 phút → [hiệu chuẩn sáu mặt](Tung_22_Hieu_chuan_accel_sau_mat.md). Chưa được đánh dấu đồng bộ 5 ms hay demo đạt. [Kết quả](../docs/evidence/B5_3_SPI8_HARNESS_02_REVIEW.md). Các mục cũ là lịch sử.

**27/12 — bổ sung bước hiệu chuẩn accel:** sau harness và bài transport/identity/endurance PASS, làm [Tung_22](Tung_22_Hieu_chuan_accel_sau_mat.md) (365 s, 2 vòng 6 mặt). Dùng file calibration PASS cho MEKF/Complementary và mọi bài góc/hình. Bước đầu vẫn harness30. Code/host đã chuẩn bị, chưa đo thật.

**27/12 — dải 8 node đã lắp xong:** bạn đã báo 3,30 V tại ESP32 và 3,25 V node cuối, cách nhau 6,5 ± 0,1 cm, gá fomex/keo nến, dây vải/Velcro. Đi ngay đến [Tung_16 bước 1](Tung_16_Chay_tuan_tu_he_8_node.md#1-dây-cuối--30-s-b53) (harness 30 s); đo nguồn khi thu, giữ raw. Không suy PASS vì đã lắp. Đã xác nhận cả 8 +Z lên, +Y sensor dọc N0→N7; layout nhập +Y cho cả 8.

**27/12:** đã dán cố định (user xác nhận), N0 chậu, N7 phía trên. Chưa có bộ report kiểm cả dải cuối. Ưu tiên [Tung_16](Tung_16_Chay_tuan_tu_he_8_node.md) kiểm dây, layout, demo. Phần yaw tương đối và mốc neutral đã có code/host, cách chạy [Tung_21](Tung_21_Yaw_khung_chau_N0.md), thử sau demo PASS. Một SPI, 100 Hz, không từ kế, PCB riêng để sau. Không đổi số node/CS.

**21/12 bổ sung tiền kiểm thủ công:** [Tung_18](Tung_18_Kiem_ga_tung_node.md)
cho từng hộp có đầu header hướng xuống. Chưa có lượt thật. Sau khi đủ tám hộp,
chạy harness và các bước Tung_16. Dùng cùng session firmware.

**Đã làm và kiểm:** 8 module SPI riêng, bốn cặp, probe tám CS, thu đồng thời
tám node; TX buffer đã qua đối chiếu 24.038 mẫu/30s, nhịp98,97–101,54 lượt/s,
gap lớn nhất13,297ms, CRC/seq đúng trên bo trắng.
**Đã chuẩn bị:** toàn bộ mã chuỗi kiểm dây cuối, 60s/10min, identity, bias/verify,
PC MEKF+baseline, live/replay curve, mốc góc/shape và debug. 168 host tests PASS.
**Chưa thực hiện trên bo thật:** tất cả các bài dây cuối và sau đó; không đánh dấu
đã làm từ việc nhận code. Cần thực tế build/upload session.

- [Tung_15: làm dải/gá và dây](Tung_15_Tach_node_va_kiem_day_cuoi.md)
- [Tung_16: lệnh từng bài, PASS đi thẳng](Tung_16_Chay_tuan_tu_he_8_node.md)
- [Tung_17: FAIL, debug, firmware backup và replay](Tung_17_Debug_va_backup_SPI8.md)
- [Tung_11: spec có số](Tung_11_Spec_he_thong.md)

Bản demo vẫn DevKit N16R8 và 8 module SPI, không từ kế, không điện thoại,
PCB riêng để phát triển sau. Cần EKF PC thật và reference; MCU EKF là bước cuối
sau validation, chưa có. Nộp cuối tháng12, bảo vệ giữa tháng1; lịch 19–25/12 tạm tính.
