# Ma trận bằng chứng để viết báo cáo

[02/01/2027 · Gá cứng 240 s](evidence/SPI8_RIGID_LONG_20270102.md) · Code/host. Chưa có dữ liệu phần cứng cho lịch mới.

[02/01/2027 · Phiên giữ bias dư 203047](evidence/SPI8_LIVE_HOLD_02_20270102.md) · Đo trực tiếp 33,6 khung/s, 15/15. Đã so sánh ngoại tuyến trên cùng dữ liệu, không gộp thống kê hồi vị.

[02/01/2027 · Phiên giữ bias dư 200314](evidence/SPI8_LIVE_HOLD_01_20270102.md) · Đã kiểm dữ liệu thật. Chỉ báo sự cố N0 và chất lượng thu, chưa đủ bằng chứng hồi vị.

[02/01/2027 · Chế độ MEKF tùy chọn](evidence/SPI8_LIVE_BIAS_20270102.md) · Tùy chọn giữ bias dư đã tích hợp trên PC. Bản đo mới cần residual_bias_held, trạng thái GUI và kiểm các khoảng tĩnh. Không tính phát lại từ cùng serial thành lượt độc lập.

[02/01/2027 · Thử bias dư trên PC](evidence/SPI8_BIAS_STUDY_20270102.md) · Ba lượt trên cùng gá, 6.884 khung có đối chiếu với đầu ra gốc. Chấm hồi vị 155616 và 155941. Loại 155252 vì N7 không đủ tĩnh cuối. Chưa có lượt độc lập để kiểm tra khả năng áp dụng phương án mới.

[02/01/2027 · Ba phiên gá cứng](evidence/SPI8_CS3_RIGID_TRIPLET_20270102.md) · Đủ tĩnh ngang đầu 3/3, ngang cuối 2/3, khi dựng theo lịch 0/3. Còn thiếu một lượt đủ tĩnh đầu cuối để có ba kết quả hồi vị.

[02/01/2027 · Gá cứng CS3 lượt 1](evidence/SPI8_CS3_RIGID_01_20270102.md) · Gá cứng, demo 2.293/2.293 khung. Trong 166–181 s quan sát bổ sung, góc nâng trung vị 88,70°, độ lệch lớn nhất mỗi khung có trung vị 1,68 mm. Chỉ 6/8 node đủ tĩnh trong đoạn này.

[02/01/2027 · Demo CS3 ngang → gần đứng → ngang](evidence/SPI8_CS3_UPRIGHT_20270102.md) · Demo 14/14, khung 3D 38,25 Hz. Nâng gần đứng rồi về ngang theo đường nối N0–N7. Chưa xác nhận gá cứng, cả ba cửa sổ kiểm tĩnh đạt 0/8. N3 có trung vị 6,99 mm và cực đại 9,75 mm khi gần đứng. Gá hai đầu cho phép biến dạng thật. Chưa xác định độ đúng hình học.

[02/01/2027 · Demo CS3 dừng ở FIT](evidence/SPI8_CS3_FIT_FAIL_20270102.md) · Đạt truyền dữ liệu, 0 mẫu bão hòa, FIT 1/8 đạt. Không có đầu ra tư thế. Không suy ra lỗi phần cứng hoặc sai số hình học.

[02/01/2027 · Demo CS3 PASS lần hai](evidence/SPI8_CS3_PASS_02_20270102.md) · Bản raw mới, 152.233 lượt đọc và 2.295 khung hợp lệ, không dùng khung xem trước. Kiểm tĩnh cuối 0/8. Độ lệch hình học 67,35 mm tại N4 là ước lượng nội bộ.

[02/01/2027 · Demo CS3 tiếp theo](evidence/SPI8_CS3_PASS_20270102.md) · 14/14 tiêu chí đạt. Không bão hòa, 2.295 khung 3D và 1.945 khung GUI đo, 0 khung xem trước. Hồi vị, lặp lại và chuẩn độc lập còn mở.

[Demo CS3 ngày 02/01/2027](evidence/SPI8_CS3_LIVE_20270102.md) · Live đã vẽ 855 khung xem trước sau bão hòa, tách khỏi 1.204 khung đo. FAIL vì gián đoạn hình học và bão hòa. Không có chuẩn hình dạng hoặc hồi vị.

## 01/01/2027 · [CS3 và bão hòa](evidence/SPI8_CS3_SHOCK_20270101.md)

| Hạng mục | Bằng chứng | Giới hạn |
|---|---|---|
| Truyền thông | Harness 24.036 và Endurance 480.731 lượt đọc PASS | Chưa chứng minh đồng bộ ADC |
| GUI Tk thực | 1.804 lần vẽ khung mới/60 s | Demo FAIL, mất 7,773 s cuối của đường cong, chưa đo độ trễ |
| Xem trước sau bão hòa | Thử ngoại tuyến, tiếp tục sau cả 2 đợt | Không có giá trị đo sau biên đầu. Chưa thử live bản mới |

## 31/12/2026 · Dòng bổ sung cho báo cáo

| Đối tượng | Bằng chứng dùng được | Giới hạn |
|---|---|---|
| Cơ khí và N0 | Tùng xác nhận sửa dây và cải thiện gá | Chờ log mới và xác nhận mapping, không kết luận GPIO hỏng hay đã phục hồi đạt |
| Phần mềm | 249/249 unit test và 7/7 kịch bản tích hợp mô phỏng | Kiểm host trên eff5d62 có bản vá cục bộ, không phải số đo thiết bị |
| Demo 27/12 | 2.296 khung / 60 s, 38,267 Hz, gap lớn nhất tính hai biên 31,210 ms, một raw | Live GUI FAIL 1,133 Hz, chưa có Fast GUI live hoặc latency, chưa đạt S13 |
| MEKF | 43.173 nhận, 4.901 từ chối trong [130, 190), N7 từ chối 27,84% | Không suy thành mất gói hoặc độ chính xác. Ba trường mới từ replay |
| CF và MEKF | RMS chênh N7 4,668 mm ở hệ chung và 4,672 mm ở hệ N0 | Không có chuẩn để xếp hạng. Độ nhạy N0 chỉ là giả định |
| S09, S11, S12, S14 | Có quy trình và công cụ giữ yên, so tọa độ, hồi vị, lặp lại | Chờ layout, mốc thực, ba lượt, chuẩn ngoài và bất định. Ảnh phẳng chỉ cho hình chiếu |
| Ứng dụng | Đích phát triển là bề mặt lưng | Chưa đo trên người. Chưa xác nhận ảnh hưởng mô mềm, gá, trượt và an toàn |

[Biên bản PC và replay](evidence/B5_4_DEMO_QC_20261231.md) · [Checklist](../Tung/Tung_26_Checklist_2_ngay.md) · [Lệnh đo](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — Tung chốt ưu tiên phát triển demo (USER DECISION):** tạm hoãn đối chứng góc thủ công ±X/±Y và nghiệm thu S09/S12 định lượng đến khi có chuẩn ngoài phù hợp. Giữ nguyên các raw, mốc và verdict PARTIAL/FAIL; không kết luận MEKF accuracy bằng dữ liệu thước thiếu chuẩn. Không yêu cầu lặp −X ngay. Ưu tiên đường cong 3D realtime và ổn định: GUI live cũ 68/60s (1,13Hz), replay 2.296/2.296 frame @38,27Hz (không phải live); bổ sung Tk canvas `--fast-gui` trên cùng pipeline/RUN8/MEKF/CF, giữ gate freshness và render ≥20/s, không nới QC. `--bundled-accel-cal` dùng đúng snapshot offset-only đã xác minh nếu cùng bộ module/ID/hướng gá; layout thật vẫn phải khai đúng. HOST: 219/219 tests PASS, 0 skip (6 test mới); 2.296 frame thật của replay cũ qua projection/freshness, không test GUI màn hình thật/ESP32 mới, chưa đo Hz hoặc latency end-to-end. Mục tiêu tiếp giữ N0 cố định, thẳng→C/S/3D nhẹ trên dải mềm gá chắc (nếu còn tấm cứng chỉ demo tấm thẳng, không ép cong); xem [hướng dẫn](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — bổ sung USER-REPORTED (không thay marker):** Tung gửi ảnh terminal tại chiều cao kê tương ứng mốc −23° đã đo trước, nghi đọc bằng mắt sai do không có dụng cụ chuyên dụng; 8 giá trị X trong ảnh −23,83/−24,19/−24,22/−24,02/−23,90/−23,93/−23,62/−23,74°, mean −23,93125°, range 0,60°. Không có raw/timestamp/chuẩn độc lập của ảnh, không dùng IMU làm truth, không tự sửa −23° thành −24°. Tung còn báo vật nặng khi nghiêng bị rơi/trượt về hướng ngược; khả năng tạo xung ở gá nhưng chưa xác nhận trùng t203s. Ưu tiên cố định vật nặng riêng, neo dây, chặn/trợ đỡ gá để không trượt, đo thước ngay sau khi gá ổn định và đọc vuông góc; nếu dùng H/L cần phân biệt cạnh nghiêng/chiều ngang. Giữ verdict FAIL và lặp −X. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — −X phiên 02 (AUDITED / RAW QC FAIL, saturation):** 480.738 mẫu/600,000650s, 59.210 gói CRC/seq đúng, raw/CSV/report/hash khớp, END đầy đủ; no_saturated_rows false (9 hàng tại t202,909–203,052s; N1/N3/N4/N5/N7, 7 gyro Y và 2 accel Z raw chạm +32767). Không có MEKF/CF score vì replay chuẩn từ chối source FAIL. Chẩn đoán riêng FIT/VERIFY tĩnh 8/8 đạt, residual max0,003201°/s. Mốc thước 0/−13/−23°, accel offset-only mean X −0,534/−14,892/−23,701°; 0 và −13 đủ stillness, RMSE accel chẩn đoán 0,637/1,908°; −23 N4 gyro SD0,15227>0,15 (loại mốc nếu chấm). Không ghi thành MEKF/accuracy PASS hoặc fit k. Chưa rõ nguyên nhân xung, không có 0° cuối/đủ 3 mức âm. Đo lại −X chuyển chậm/chống trượt và không chạm khi giữ; giữ toàn bộ raw FAIL. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — mount-static 60 s (AUDITED / TRANSPORT PASS):** 48.074 records/60,000650 s, 5.925 CRC/seq đúng, END đầy đủ, 7/7 gate PASS; N0 đọc 6.083 records, 8/8 98,97–101,54 Hz, max gap 13,289 ms, 0 gap >15 ms/saturation. Sau t5 mean tilt 0,150–0,691°, SD cửa sổ 0,005–0,017°, max tilt 0,704° N4; max pair N2/N4 1,147°. N7 19 MOVE t4,61–16,00 s do gyro SD>0,15°/s (max 0,416); từ 16,26–59,97 s cả 8 LEVEL liên tục. Offset-only, không MEKF/zero/k; ngưỡng thao tác, chưa accuracy hoặc nghiệm thu gá. Kiểm neo dây N7/7 khoảng chuẩn, tiếp tục ±X/Y; A/B và 3 reboot vẫn mở. Không đổi code/firmware. [Bằng chứng](evidence/B5_4_MOUNT_STATIC_60S_REVIEW.md).

**30/12 — mount-live thật (AUDITED / DIAGNOSTIC, OPERATOR_STOP):** 71.287 mẫu/88,970515 s; 8.776 gói hoàn chỉnh CRC/seq đúng, 1 byte COBS dở khi dừng, không END; 8/8 node 98,97–101,54 reads/s (N0 9.020 mẫu, hồi phục đọc); max gap 13,298 ms, 0 gap >15 ms/saturation. Raw failed do cancelled by operator, không transport PASS. 14 bảng cuối t=85,27–88,71 s đều 8/8 LEVEL; mean tilt 0,274–0,680°, max 0,688° N4; max pair ở bảng cuối 1,119° N2/N4. N7 MOVE tại ~83,68–85,01 s. Offset-only, không MEKF/zero/k; chưa có chuẩn ngang/ảnh gá/khoảng cách mới và A/B đồng điều kiện; chưa nghiệm thu cơ khí/góc/độ trễ. N0 init_failed trước đó, Tung báo dây lỏng; chưa xác định dây nào, không kết luận GPIO4 hỏng. Bước kế giữ yên 60 s trên mặt chuẩn, kiểm dây/7 khoảng, lặp 3 lần khởi động, sau đó ±X/Y. [Bằng chứng](evidence/B5_4_MOUNT_LIVE_01_REVIEW.md).

**30/12 — công cụ hỗ trợ chỉnh gá (CODE/HOST ban đầu):** 213 tests host PASS, xem [mount-live](SPI8_MOUNT_LIVE.md). Replay dữ liệu cũ xác nhận dụng cụ chỉ hiện tilt từ accel đã offset, không MEKF, không fit/zero, không phải dữ liệu thật mới/độ đúng góc. Cần đo A/B gá thực, chưa đánh dấu đạt cơ khí.

**30/12 — kế hoạch bổ sung:** [checklist STATUS](STATUS.md) là danh sách việc cần làm; chưa có evidence mới cho Allan/adaptive/mô mềm/người. Dây nối gây xô/tilt gá là USER-REPORTED, cần đối chứng trước/sau. Giữ nguyên kết luận phiên góc X PARTIAL.

**30/12 — phiên góc X tự chọn vật lý 1 (AUDITED / PARTIAL).** Raw 5 tệp/hash khớp, replay 336.533 lượt/420,001661s 8 node, transport và processing PASS, FIT/VERIFY 8/8 residual max0,035770°/s; 11.097/11.097 frame hợp lệ @38,266Hz replay. Mốc 0° đủ QC (MEKF RMSE1,725°, max3,791° N6; CF 1,727°/3,795°); mốc +11,7° nhập có dấu nhầm: Tung xác nhận nâng cạnh phải nhìn N0→N7, nên tham chiếu chẩn đoán −11,7°, thước chia 1°, tổng uncertainty chưa rõ. Mốc nghiêng **FAIL stillness N5/N7** (gyro SD 0,167/0,299°/s >0,15), không tính RMSE chính thức; góc MEKF trung bình −14,786°, delta trung bình −13,718° (chẩn đoán, không S09 PASS). Giữ nguyên raw/marker, không nới gate. N6 lệch phẳng cần kiểm gá. Tiếp tục ±X/±Y nhiều mức, 0° đầu/cuối, lặp độc lập; rồi động/shape chuẩn cứng trước mô mềm. CLI bổ sung lời nhắc dấu theo cạnh kê, 17 targeted host tests PASS; firmware/filter không đổi. [Bằng chứng](evidence/B5_4_ANGLE_X_MANUAL_01_REVIEW.md).

**28/12 — ĐO GÓC TĨNH TỰ CHỌN (CODE/HOST; chưa đo thật).** User đã có thước đo góc, muốn kê vật bất kỳ và nhập góc đọc độc lập. Bổ sung `spi8_angle_manual.py` trên firmware session RUN8 hiện có (CS4, không reflash), giữ gyro FIT/VERIFY 130 s, sau đó nhập góc thực đã kê, giữ 10 s; chỉ đối chiếu 6 s trung tâm nhất quán theo MCU timestamp, replay cả chuyển động cho MEKF/CF, kiểm raw/hash và stillness từng mốc. Dùng offset-only đã PASS nếu cùng bộ module/ID/hướng gá; không đổi k. Git có layout và snapshot offset rút gọn giữ nguyên hệ số/hash nguồn để pull chạy ngay; file workflow hiệu chuẩn gốc và raw vẫn ở máy đo. Không ép 15/30/45°, không gán góc thước chưa đo, bất định không rõ giữ null. Đây là pilot, không thay S09 fixed 7 mốc/3 lần độc lập; chưa có sai số góc thực hoặc verdict mới. Host: 203 tests PASS trước guard, 16 targeted PASS sau guard/snapshot, 190s synthetic replay 3/3 mốc đủ QC (chỉ host). [Hướng dẫn](SPI8_MANUAL_ANGLE.md).

**27/12 — CHỐT: N0 giữ CS GPIO4.** Tung xác nhận lỗi do dây lỏng và đã sửa (USER-REPORTED); chưa nhận dữ liệu harness sau sửa, nên chưa đánh dấu kiểm phục hồi PASS. Không có căn cứ kết luận GPIO4 hỏng. Không triển khai phương án CS9; giữ môi trường `esp32s3_spi_eight_session`, mapping N0..N7 = 4,8,6,7,15,16,17,18 và MISO10/MOSI11/SCK12. Bản CS9 chỉ là dự phòng lịch sử, không dùng cờ `--n0-cs9`. Nếu firmware chuẩn vẫn đang nạp thì không cần nạp lại. Giữ hiệu chuẩn sáu mặt PASS nếu cùng module/ID/hướng gá. Chạy harness30 vào thư mục mới, PASS thì tiếp tục angle-x record-only + replay; chưa có kết quả góc/hình. Giữ nguyên các phiên FAIL trước sửa và kết quả PASS lịch sử.

**Lịch sử 27/12 — user báo N0 FAIL, N1 PASS khi MOUNT8 (chưa nhận raw/điện áp); thử chuyển CS N0 GPIO4→GPIO9. CODE/HOST, chưa nạp/thử thật.** GPIO9 trước là SCL I2C cũ và không nằm trong mapping SPI hiện tại; phải xác nhận chân trống. Bản `esp32s3_spi_eight_session_cs9` là môi trường riêng, không đổi default/CS cũ; MISO10/MOSI11/SCK12, N1..N7 giữ nguyên. Logger/workflow nhận `--n0-cs9` tường minh, START bắt buộc khớp mapping, replay tự kiểm pin từ report/raw metadata; giữ dữ liệu GPIO4 cũ. Cal cũ chỉ dùng khi cùng module/ID/hướng gá và xác nhận `--same-physical-nodes`; không thay số hoặc sửa file cal. 197/198 host tests qua ở lần chạy toàn bộ (fail do assertion danh sách env cũ), cập nhật assertion và chạy lại cả 11 test SPI-one đều PASS; host giả lập CS9 kiểm định đúng mapping, reject hai chiều, audit replay và không sửa dữ liệu cũ. Chưa build/nạp trên ESP32 thực. Tắt nguồn khi chuyển dây; chạy riêng N0 bằng --n0-cs9 rồi harness30, chỉ tiếp angle khi cả hai pass. Nếu vẫn FAIL không khẳng định chân GPIO4 hỏng, kiểm module/dây; giữ bản cũ để rollback. [Hướng dẫn](../Tung/Tung_24_Doi_CS_N0_GPIO9.md).

**27/12 — harness_recheck_04 FAIL N0 (USER TERMINAL, chưa audit raw).** 30s harness cũng nhận END reason=init_failed, node0, duration0, counts8=0; loại trừ giả thuyết chỉ do lịch góc 324s nhưng chưa khoanh được init/config/readback. Không lặp đo dài hoặc reflash. Cô lập logic bằng session firmware hiện tại: `py .\capture_spi_eight.py --port COM5 --node 0 --out .\data\debug_N0_01`, rồi `--node 1 --out .\data\debug_N1_01` (giữ cả dải kết nối, chỉ CS đã chọn được kích hoạt). Đo VCC-GND N0 khi cấp nguồn; nếu N0 fail/N1 pass ưu tiên đường CS4/nguồn/module N0; nếu cả hai fail kiểm bus/nguồn chung; nếu cả hai pass kiểm tương tác 8 node. Cô lập vật lý hoặc thử dây/module tốt khi đã tắt nguồn nếu cần; chưa có kết quả. Giữ cal/demo PASS lịch sử, không nhận kết quả góc. Raw của lần angle_x_final_02 trước đã audit; lượt harness này chỉ log user.

**27/12 — angle_x_final_02 FAIL khởi tạo N0 (AUDITED).** Lệnh yêu cầu đúng 324 s, transition20, record-only. 4 file upload khớp hash raw; serial.bin 46 byte là duy nhất END packet CRC hợp lệ (seq0, reason=init_failed, node0, duration0, counts đều 0); CSV chỉ header, report và workflow FAIL. N0 CS GPIO4, đây là lần lặp lỗi init lúc demo_03 trước đó; chưa có dữ liệu điểm góc, không đánh giá MEKF/cal/gá hoặc nới ngưỡng. `initialize()` gộp init/config/readback nên chưa biết nguyên nhân hoặc xác nhận dây lỏng. Tắt USB, đo nguồn N0/kiểm CS4/MISO10/MOSI11/SCK12 và tiếp xúc; giữ session firmware; chạy harness30 riêng thư mục mới, PASS mới đo angle_x_final_03. Nếu còn FAIL khoanh vùng nguồn/dây/node trước khi thay cấu hình; giữ dữ liệu cũ. [Bằng chứng](evidence/B5_4_ANGLE_X_INIT_FAIL_02.md).

**27/12 — chuẩn bị đối chứng góc/hình, CODE/HOST; chưa đo thật.** Tung có tấm cứng khoảng 79–80 × 39,5–40 cm, không thể chuyển tư thế trong 5 s. Đã thêm `--transition-seconds 20` cho angle-x/angle-y/shape; 20 s chuyển, 7 s giữ, cửa sổ chấm 22–26,5 s trong mỗi slot, giữ nguyên ngưỡng và số pose. Angle 324 s/axis, shape 243 s; replay tự đọc lịch lưu trong workflow và từ chối lịch khác. Mặc định cũ 5 s vẫn giữ. 197 host tests PASS, không nạp firmware. Bắt đầu angle-x: kê ngang tấm trên cạnh dọc X chung; thước đo L dọc mặt tấm giữa A–B, H = chênh cao hai điểm cùng mặt. Ở L≈40 cm, mốc 15/30/45 cần H≈10,35/20/28,28 cm, chỉ là mục tiêu kê; ghi H/L thực, dấu theo trục chung, không nhập góc danh nghĩa thay tham chiếu. Cần uncertainty độc lập; chưa có số H/L từng pose. Giữ phiếu demo live FAIL GUI/replay PASS như đã audit. [Hướng dẫn](../Tung/Tung_23_Ngay_cuoi_demo_va_doi_chung.md).

**27/12 — demo dải thật: LIVE FAIL riêng GUI; REPLAY PASS (AUDITED).** 152.236 lượt/190,000652 s, 98,972–101,542 lượt/s/node, p95 gap tối đa 11,290 ms, max 13,449 ms; gyro FIT/VERIFY 8/8, residual lớn nhất 0,004541°/s. 2296/2296 frame đường cong hợp lệ, 38,270 Hz; GUI chỉ 68 frame/60s (1,133/s; 1,150Hz giữa lần vẽ đầu-cuối) nên chưa đạt 20Hz. SLERP bracket max13,290ms, raw-group 5ms vẫn không đạt. Replay binary/CSV/report khớp, toàn bộ analysis và 2296 curve/100156 orientation tái tạo khớp sai số số thực nhỏ. Layout đã khai báo 7×64mm, +Y. Tung xác nhận thấy dựng đường cong hoạt động. [Bằng chứng](evidence/B5_4_SPI8_LIVE_DEMO_REVIEW.md). Giữ FAIL live, không đo lại demo/cal, chưa kết luận độ đúng góc/hình/latency. Bước tiếp đối chứng góc/hình tham chiếu độc lập, record-only + replay. Tối ưu GUI 20Hz để sau phần thực nghiệm; identity trên dải cuối và MCU MEKF chưa thực hiện.

**27/12 — manual accel-cal PASS (AUDITED), 8/8 node.** 12/12 mặt FIT/VERIFY độc lập được chọn, tổng 288.455 lượt/360,014860 s. FIT −Z lần đầu FAIL tĩnh ở N0/N3, đo lại PASS, giữ đủ 13 lần (312.494 lượt). Replay 12 binary/CSV/report và cả lần FAIL, SHA khớp; verdict và offset khớp, norm sai khác số thực tối đa 2,22e−16. Toàn bộ gate transport và cal của 12 mặt PASS. RMSE thành phần gia tốc VERIFY gộp 8×6×3: 0,024561→0,022426 g, giảm 8,69%; 7/8 node giảm, N0 tăng nhẹ 0,032336→0,032919 g; max residual component 0,097112 g N0 <0,10; max norm error 0,012300 g N4 <0,05; max |offset| 0,017004 g. Không tuyên bố độ đúng góc hay chuẩn phòng lab. [Bằng chứng](evidence/B5_3_ACCEL_CAL_MANUAL_01_REVIEW.md). Không đo lại cal. Bước tiếp: đo 7 khoảng tâm chip, layout +Y N0→N7/+Z lên, demo --align-time --accel-cal data/spi8_accel_cal_manual_01/workflow.json. Giữ dải phẳng yên 130s đầu, rồi theo cue C/S/3D. Nếu live GUI fail, giữ raw và replay; chưa nghiệm thu demo/đối chứng. Identity vẫn hoãn; MCU MEKF và Hermite để sau.

**27/12 — endurance600 PASS (AUDITED); accel-cal_01 FAIL (AUDITED).** Dải thật thu 480.763 lượt/600,000663 s, 98,975–101,545 lượt/s, p95 gap tối đa 11,289 ms, max13,481 ms; CRC/sequence/count/rail/zero-counter PASS, không có số DMM mới. Cal365 thu đúng 292.460 lượt/365,000648 s, tất cả gate transport PASS, nhưng 7/12 cửa sổ mặt FAIL ở cả 8 node: FIT +X,−X,−Y,−Z; VERIFY +X,−Y,−Z; VERIFY +X 0/8 đúng hướng do còn xoay từ −X sang +X ngay trong cửa sổ; các mặt khác đạt hướng nhưng rung/chuyển tư thế. N0 VERIFY +X: t202–214 s trung bình [−0,503;0,474;0,221] g, tới cuối pha mới đúng +X. FIT −X có đỉnh gyro norm N0 274,1°/s trong cửa sổ; FIT −Z t172–176 vẫn đang xoay. Chưa áp dụng offset; giữ nguyên FAIL. [Bằng chứng](evidence/B5_3_ENDURANCE_AND_ACCEL_CAL_01_REVIEW.md). Bước tiếp: **manual cal** bằng `py .\\spi8_cal_manual.py --port COM5 --out .\\data\\spi8_accel_cal_manual_01` (mỗi mặt 30s, ENTER sau khi kê xong, chỉ đo lại mặt FAIL, 12 mặt FIT/VERIFY độc lập). Giữ cửa sổ 17–29s và mọi gate nguyên bản; nguồn raw riêng mỗi lần, không nạp firmware. Khi PASS dùng workflow.json manual cho --accel-cal, layout → demo/đối chứng. Chưa có kết quả manual thật. Identity vẫn hoãn.

**27/12 — hoãn identity106 trên dải cuối (CHƯA THỰC HIỆN):** Tung báo 8 node đã cố định trên cùng dải vải, khi lắc N0 các node còn lại cũng rung. Gate xoay riêng từng node giả định 7 node khác gần như đứng yên nên không phù hợp thao tác hiện tại; không tháo gá, không đổi ngưỡng, không đánh dấu PASS. Probe 8 CS, kiểm 1 node/cặp và audit harness30/static60 đã xác nhận transport và mapping logic ở các giai đoạn; chưa chứng minh đối ứng vật lý từng node trên dải cuối qua chuyển động riêng. Do còn một ngày, chuyển ngay endurance600 → accel-cal365 → layout → demo/đối chứng. Bài identity để sau hoặc dùng gá cô lập/quan sát độc lập thích hợp. Agent báo cáo ghi rõ giới hạn, không suy ra kết quả chưa đo.

**27/12 — static60_01 PASS (AUDITED), còn 1 ngày theo Tung.** 48.077 lượt/60,000652 s, 98,977–101,545 lượt/s/node, p95 gap lớn nhất 11,290 ms, max 13,290 ms, CRC/sequence/count/rail/zero-counter gates PASS. Replay raw và CSV khớp byte, timing analysis trùng. Dải thật ổn ở 60 s; chưa có điện áp mới của phiên này. [Review](evidence/B5_3_SPI8_STATIC60_01_REVIEW.md). Chạy identity106 → endurance600 → accel-cal365 → layout → demo/góc/hình. Nếu một bài FAIL, lưu bằng chứng và ghi rõ chưa đạt; không lặp các bài đã PASS. Hướng dẫn gấp: [Tung_23](../Tung/Tung_23_Ngay_cuoi_demo_va_doi_chung.md). Tập trung bản PC, MEKF + complementary, góc/hình tham chiếu trước; MCU MEKF, Hermite, mag, PCB/mobile chỉ mở rộng.

**27/12 — CODE/HOST: căn thời gian ước lượng hướng.** Tùy chọn `--align-time` dùng SLERP (shortest arc) hai quaternion liên tiếp của mỗi node tại cùng mốc MCU đọc, trễ có chủ đích 15 ms; không ngoại suy, bracket ≤25 ms, tuổi nguồn ≤50 ms. Lưu mốc read gốc và cặp thời điểm cho từng node, raw-group 5 ms vẫn được báo riêng, không đổi gate raw hoặc khẳng định ADC sync. Raw 60 s: 5245 nhóm N0 đủ 8, p95 8,915 ms, max 9,724 ms; kiểm khả thi chỉ timestamp (quaternion đơn vị giả) 2261/2261, max bracket13,290 ms/age27,572 ms. SYNTHETIC full demo 190 s 152.000 lượt, 2372/2372 frame, 39,53 frame/s, raw spread8,75 ms, aligned bracket10 ms; không phải đo MEKF/góc/hình hay latency thật. Sau hiệu chuẩn cần demo thực với flag, nếu PC lag dùng record-only+replay, vẫn giữ raw. Không nhập số mô phỏng vào bảng kết quả thật.

**27/12 — B5.3 harness_02: PASS (AUDITED), dây/gá cuối.** 24.039 lượt đọc/30,000662 s, 8/8 node 98,977–101,542 lượt/s, p95 gap tối đa 11,292 ms, max gap 13,273 ms, CRC/sequence/count hợp lệ, không rail/zero-counter. N7 VCC–GND trong lúc thu **3,319 V** (user-reported DMM; đạt mục tiêu thiết kế 3,20–3,40 V, chưa đo ripple). [Bằng chứng](evidence/B5_3_SPI8_HARNESS_02_REVIEW.md). Lỗi harness_01 không nguồn đã qua khi cấp đúng nguồn; không cần đổi firmware/GPIO. Bước tiếp: session firmware đã nạp thì giữ nguyên, static60 → identity → endurance600 → accel-cal → layout; chỉ tiếp khi PASS từng bài. Read-time spread nhóm đủ 8 node p95 8,931 ms, max 9,697 ms; không đạt mục tiêu 5 ms, chưa nghiệm thu đồng bộ/dựng curve. Trước demo cần xử lý căn thời gian trên PC có kiểm chứng, giữ nguyên gate 5 ms cho raw group; không tự nới hoặc gọi ADC sync. Các mục trước đây là lịch sử. Chương 5 có thể báo kết quả transport thật, phân biệt rõ giới hạn 5 ms và mốc nguồn trước/lúc thu. Chưa điền kết quả hiệu chuẩn, thuật toán, góc/hình.

**27/12 CODE/HOST, chưa đo:** thêm accel-cal hai vòng sáu mặt và gate stillness/face/verify, sử dụng offset trước cả MEKF/complementary; thêm read-time nhóm N0, count window thiếu/lặp, scan profile, decoder packet integrity. Không ghi offset/độ chính xác/đồng bộ thực tế từ mô phỏng. [Tung_22](../Tung/Tung_22_Hieu_chuan_accel_sau_mat.md).

**27/12 — USER-REPORTED AS-BUILT:** [B5.3 as-built](evidence/B5_3_FINAL_HARNESS_AS_BUILT.md); đủ tám node và cơ khí/dây hoàn thành theo người dùng. Điện áp 3,30→3,25 V, spacing 65±1 mm, không có raw/harness hoặc ảnh; user xác nhận cả 8 +Z lên và +Y hướng N0→N7. Chỉ dùng làm thông số mô tả mẫu, không coi là PASS transport/đồng bộ/độ đúng hay DMM dưới tải.

**27/12 USER-REPORTED + CODE/HOST:** dải đã dán cố định, N0 ở khung chậu theo người dùng; chưa có ảnh/mốc giải phẫu/bảy khoảng đo và kiểm điện/gá toàn bộ. Có mã N0-relative và yaw-neutral replay trên PC; mô phỏng kiểm tính bất biến quay chung, drift riêng, từ chối mốc chưa xác nhận hoặc không tĩnh/phẳng. Chưa có chỉ tiêu yaw thật, TN4 Allan/3h/<2°/10 phút, không mag/absolute heading, chưa kiểm chuẩn 3D. Báo cáo mô tả phương pháp ở phần thiết kế, để trống kết quả thực nghiệm chưa có. [Tung_21](../Tung/Tung_21_Yaw_khung_chau_N0.md).

**21/12 USER-REPORTED (partial):** one post-solder screen reports both static
windows PASS and six axis-response gates True. No node label, overall verdict,
raw files or hashes received. Do not report overall or 8-node PASS; no angle truth.
See TEST_LOG. Actual eight-node reviewed evidence remains B5.2.2.

**21/12 CODE/HOST ONLY:** one-node mounting screening prepared:
MOUNT8, static before/held cable/after, thresholds and report.
Real enclosure alignment, cable retention, height, reference and eight-node
harness measurements remain pending. [Details](SPI8_MOUNT_SCREEN.md).

**20/12 code/host only:** B5.3–B5.6 [prepared workflow](SPI8_FINAL_WORKFLOW.md),
168 host tests and synthetic full-session replay. Can describe firmware protocol
duration extension/overflow guard, bias/verify methodology, quaternion alignment,
EKF/baseline/curve and reference/QC policies as implementation. Cannot report
final harness transport, isolated motion, actual bias/curve/reference/recovery or
MCU EKF as achieved. Physical data still stops at B5.2.2.

**B5.2.2 — REVIEWED EIGHT-NODE:** [TXbuffer thật](evidence/B5_2_2_SPI8_TXBUF_REVIEW.md),24.038 records,
raw/CSV/report khớp,0 CRC/seq; UART wall-mean giảm99,21% ở hai phiên đối chứng.
Nhịp98,97–101,54/s,max gap13,297 ms trong30 s; chưa nhận nghiệm thu60 s/10 phút,
dây cuối, đồng bộ ADC, bias8phiên,accuracygóc/shape hoặc latency render.

**B5.2.1 REVIEWED EIGHT-NODE:** [control/profile](evidence/B5_2_1_SPI8_TIMING_REVIEW.md)
hai bộ tổng44.079records, khớp raw/CSV/report và timing. UARTwrite46,37%window,
sensorburst≈0,288 ms; chưa có lợi ích TX buffer được đo. Không gọi đây là lỗibit
trên đường UART hoặc sampling ADC đã đủ. Code thửbuffer có159 host tests,
không đưa số giả lập hoặc mục tiêu tốc độ thành kết quả thực nghiệm.

**B5.2.1 timing:** có mã và158 host tests, không có đo thực tế mới. Summary profiling
chỉ chờ thời gian gọi hàm, không chứng minh ADC/sync hoặc UART-to-render latency.
Không đưa số4ms từ injected host test thành thời gianUART đo trên bo.
Xem[SPI8_TIMING_PROFILE](SPI8_TIMING_PROFILE.md).

## B5.2 — bằng chứng mới nhất

REVIEWED EIGHT-NODE TRANSPORT: [đủ ba file](evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md),
21.946 records/30,006652 s; CRC và sequence không lỗi, CSV khớp binary.
Nhịp thực 89,47–93,06/s, gap tới 26 ms; chưa có sampling sync, ADC completeness,
bias tám node cùng phiên hoặc độ đúng góc/curve. Các đoạn “chưa thu” phía dưới
là snapshot lịch sử, không phủ định lượt mới này.

Cập nhật 19/12/2026. Dùng cùng [REPORT_HANDOFF.md](REPORT_HANDOFF.md).
Nhánh hiện hành feat/b5-0-spi-one kế thừa B4.8. Bước chỉ mới hướng dẫn mà chưa
có report/file hoặc lời xác nhận đã làm thì **chưa thực hiện**. N0…N7 đã đối chiếu khi thử riêng trên v2;
cả bốn cặp đã đo thật, 8/8 đã probe khi gắn chung; chưa thu tám luồng.
B4.8 trên nhánh `feat/b4-8-ekf`, từ base `e6f6c87`; thêm mã/validation EKF offline.
Các mục E01–E14 giữ phạm vi/mốc bằng chứng trước B4.8, không nâng lại mức kiểm.
Agent viết báo cáo phải ghi commit thực tế đã đọc và
cập nhật ma trận riêng khi có thêm dữ liệu, không coi bảng này tự đồng bộ mãi mãi.

## Loại bằng chứng

- **IMPLEMENTED:** có mã; riêng điều này chưa chứng minh đã chạy trên phần cứng.
- **HOST/SYNTHETIC:** kiểm host, mock hoặc mô phỏng, không là đo 8 cảm biến thật.
- **REVIEWED ONE-NODE:** bộ file từ một cảm biến thật đã được đối chiếu độc lập
  theo biên bản; agent mới chỉ đọc biên bản thì không tự nhận mình đã audit raw.
- **USER-REPORTED:** người dùng xác nhận thao tác/giao diện hoặc cung cấp ảnh;
  không thay phép đo độ trễ, kiểm điện hoặc audit nguyên bộ dữ liệu.
- **PLANNED/PENDING:** chỉ viết mục tiêu, thiết kế dự kiến hoặc phần đang thực hiện.

## Các phần đã đủ căn cứ để viết trong đúng phạm vi

| ID | Nội dung | Mức bằng chứng / kết quả có thể dùng | Nguồn trong repo | Giới hạn phải kèm |
|---|---|---|---|---|
| E01 | Firmware một I²C, Bosch API, đọc 6 trục, config/đơn vị | IMPLEMENTED + REVIEWED ONE-NODE, marker V2 | [firmware I²C ở mốc lưu](https://github.com/tolaneko24/bmi270_prj/blob/2127a5768230b6bf90e18765c4b6a6a5c214a26f/src/main.cpp), [RUN_I2C_V2](RUN_I2C_V2.md), [B4.4](evidence/B4_4_CRC_I2C_02_REPORT.md) | Hiện chỉ N0 thật, N1…N7 OFFLINE; marker không là hash firmware nhị phân |
| E02 | Bias và verify độc lập | Quy trình vật lý 60 s fit + 60 s verify theo phiên đã chạy; summary qua CRC | [B4.4](evidence/B4_4_CRC_I2C_02_REPORT.md), [B4.5 resume](evidence/B4_5_RESUME_01_REPORT.md), [TEST_LOG](TEST_LOG.md) | Raw hai đoạn calibration vật lý không được log; không tuyên bố fit lại hai đoạn đó độc lập hoặc loại hết drift |
| E03 | Truyền/lưu dữ liệu bình thường | REVIEWED ONE-NODE, B4.4 có 5.933 raw N0 trong phiên 60 s, khoảng 98,88 lần đọc/s, không CRC/read/tx lỗi trong run | [B4.4](evidence/B4_4_CRC_I2C_02_REPORT.md), [protocol8.py](../protocol8.py), [capture_crc.py](../capture_crc.py), [PROTOCOL](PROTOCOL.md) | CSV có 8 record/frame nhưng chỉ một record đo thật; read rate không tự là ODR hoặc bằng chứng đầy đủ mẫu ADC |
| E04 | Ctrl+C | REVIEWED ONE-NODE, cancelled và giữ 271 N0 prefix | [cancel](evidence/B4_5_CANCEL_01_REPORT.md) | Không phải phiên complete; chưa xác nhận STOP ack hoặc lưu đủ mọi frame đã phát |
| E05 | Reset ESP32 | REVIEWED ONE-NODE, phát hiện boot mới, giữ 2.379 N0 cũ, không ghép boot vào CSV | [reset](evidence/B4_5_RESET_01_REPORT.md) | Không dùng các block bị loại ở biên reset để suy ra số mẫu ADC mất; chưa đo latency phát hiện |
| E06 | Mất USB | REVIEWED ONE-NODE, nhận lỗi serial, giữ 5.742 N0 prefix | [unplug](evidence/B4_5_UNPLUG_01_REPORT.md) | Có fragment cuối; không phải phiên complete, chưa kiểm đường stale-timeout thực |
| E07 | Mở phiên mới sau cắm lại | REVIEWED ONE-NODE, 5.933 N0, duration, bias/verify mới; chốt bốn tình huống B4.5 đã chọn | [resume](evidence/B4_5_RESUME_01_REPORT.md), [RUN_RECOVERY](RUN_RECOVERY.md) | Người dùng cắm lại và chạy script mới; không phải tự reconnect hoặc độ bền dài hạn |
| E08 | Tính hướng offline, complementary baseline | IMPLEMENTED + HOST; giữ baseline toán cũ, raw/bias trừ một lần | [attitude_core.py](../attitude_core.py), [attitude_crc.py](../attitude_crc.py), [offline validation](validation/B4_6_OFFLINE_VALIDATION.json), [RUN_ATTITUDE_CRC](RUN_ATTITUDE_CRC.md) | Baseline B4.6 không phải EKF; kết quả thiếu chuẩn ngoài không là sai số góc tuyệt đối. EKF mới ở E15 |
| E09 | Live một node và parity offline | REVIEWED ONE-NODE, live_crc_01 có 5.933 N0 và 5.933 hàng derived; không CRC/read/tx/reject/fragment; live/batch khớp tới precision CSV | [B4.6.2](evidence/B4_6_LIVE_CRC_01_REPORT.md), [attitude_live.py](../attitude_live.py), [live_attitude_crc.py](../live_attitude_crc.py) | Numeric parity là tính nhất quán phần mềm, không phải độ chính xác góc. GUI cập nhật/lưu xong là USER-REPORTED, chưa đo latency |
| E10 | Dựng curve từ 8 hướng và chặn dữ liệu thiếu điều kiện | HOST/SYNTHETIC, 12 scene/174 frame: 167 OK, 7 từ chối có chủ đích; một N0 thật trả INSUFFICIENT_NODES và 0 điểm | [pipeline validation](validation/B4_7_PIPELINE_VALIDATION.json), [curve_pipeline.py](../curve_pipeline.py), [CURVE8_CONTRACT](CURVE8_CONTRACT.md) | Mỗi cảnh có thể giả định gá/hệ chung đã biết; cờ ready không chứng minh hiệu chuẩn thật; guard read time không chứng minh ADC sync |
| E11 | Giao diện B4.7.1 | Hai summary khớp toàn bộ trường, người dùng xác nhận đã xem hết và ổn | [user preview confirmation](evidence/B4_7_USER_PREVIEW_CONFIRMATION.md) | Tách summary, NodeVM và USER-REPORTED GUI; không gọi là kiểm 8 node vật lý |
| E12 | Raw mô phỏng → 8 bộ lọc → curve B4.7.2 | IMPLEMENTED + HOST/SYNTHETIC: 725 raw frame/5.800 raw node record; 695 frame hướng, gồm 542 OK, 102 thiếu node, 51 epoch mismatch đúng chủ đích | [AHRS8 validation](validation/B4_7_2_AHRS8_VALIDATION.json), [attitude8.py](../attitude8.py), [simulate_attitude8.py](../simulate_attitude8.py), [hướng dẫn](RUN_SYNTHETIC_AHRS8.md) | 30 raw frame prefix không xuất thành frame hướng trong cảnh căn chỉnh lại. Bias 6 s + 6 s chỉ là mô phỏng. Chưa GUI user-confirmed, SPI thật, gia tốc tịnh tiến/nhiệt/da hoặc angle/curve accuracy thật |
| E13 | Số bài kiểm thử phần mềm | 104 host tests đạt, 0 skip ở mốc mã B4.7.2; gồm 88 bài trước + 16 mới | [AHRS8 validation](validation/B4_7_2_AHRS8_VALIDATION.json), [tests](../tests), [TEST_LOG](TEST_LOG.md) | 45/56/61/88/104 là các tổng ở mốc khác nhau, không cộng thành tổng mới; chưa kiểm EKF hoặc flash mới |
| E14 | Kiểm trục/góc X-Y trước repo | Pilot đã được ghi nhận trong nhật ký; chỉ viết dưới mức pilot/historical evidence | [TEST_LOG](TEST_LOG.md), archive được trỏ từ đó | Gá tự làm, có lượt rơi/chạm đã được ghi nhận; không đổi thành hiệu chuẩn đầy đủ hoặc độ đúng 3D. Cần raw/ngữ cảnh gốc nếu phân tích lại |
| E15 | EKF offline B4.8 và so sánh cùng input | IMPLEMENTED + HOST/SYNTHETIC: constrained MEKF6, 129 tests/0 skip (104 cũ + 25 mới); sáu ca ×2.001 mẫu, bank8 121 frame OK và mất N3 chặn curve. Hai bộ một I²C cũ ×5.933 N0 qua reviewer/adapter, originals không đổi | [core](../attitude_ekf.py), [bank](../attitude8_ekf.py), [CLI](../compare_filters.py), [model](EKF_MODEL.md), [validation](validation/B4_8_EKF_VALIDATION.json) | Có ca false-gravity EKF kém complementary; gain constraint riêng, không phải bộ lọc định vị đầy đủ của Solà. Development/regression, chưa test mù/phase lag/covariance consistency/live/8 SPI thật; đo thật thiếu angletruth nên không có accuracy/RMSE góc |

### E16 — pilot một SPI, mức code/host

IMPLEMENTED + HOST: pilot riêng, actual sketch + vendored Bosch C chạy với SPI/
register emulator;139 tests/0 skip (10 mới). [Hồ sơ](RUN_SPI_ONE_PILOT.md),
[validation](validation/B5_0_SPI_ONE_HOST_VALIDATION.json) của lần host ban đầu.
ASCII không CRC/bias/AHRS. Complete chỉ là hoàn tất capture chức năng,
không accuracy hoặc hệ8.

### E17 — N0 thật qua SPI v1

REVIEWED ONE-NODE: đối chiếu đủ 3 file, 2.027 mẫu/19,981709 s, 0 lỗi đọc và
0 raw rail. [TEST_LOG](TEST_LOG.md). Chân MISO13/MOSI11/SCK12/CS10, v1. Không
suy bias/noise/accuracy, toàn vẹn bit hoặc tương thích sơ đồ v2.

### E18 — N0 thật qua SPI v2

REVIEWED ONE-NODE: 3 file đối chiếu, 2.027 mẫu/19,984710 s, 0 lỗi đọc, 0 raw
rail. Chân MISO10/MOSI11/SCK12/CS13. [TEST_LOG](TEST_LOG.md). Không suy độ chính
xác góc, bias/nhiễu tĩnh (lượt có xung gyro ngắn) hoặc nhiều node.

### E19 — N1 thật qua SPI v2

REVIEWED ONE-NODE: 3 file đối chiếu, 1.981 mẫu/19,980710 s, 0 lỗi đọc, 0 raw rail.
N1 dùng dây v2, thử riêng trên cùng ESP32. [TEST_LOG](TEST_LOG.md). Chưa ghép
hai module, chưa suy độ đầy đủ ADC, bias/noise hay độ chính xác góc.

### E20 — tám BMI270 thử riêng từng module trên SPI v2

REVIEWED SINGLE-MODULE RUNS: 8 bộ × 3 file khớp, 16.022 bản ghi, 0 lỗi đọc/rail.
N7 có nhãn gốc 3, ánh xạ N7 dựa trên thư mục và xác nhận người dùng; các lượt
khác nhãn đúng. [TEST_LOG](TEST_LOG.md). Không rút kết luận chạy cùng lúc,
đồng bộ, đầy đủ ADC, bias hoặc độ đúng góc.

### E21 — bias gyro sơ bộ trên N0 SPI v2

REVIEWED ONE-NODE: hai lượt độc lập theo cửa sổ, cùng boot, mỗi lượt 2.027 mẫu.
Fit bằng mean lượt đầu, áp dụng vào lượt kiểm để đánh giá sai lệch còn lại;
giảm độ lớn sai lệch trung bình trên cả ba trục. [TEST_LOG](TEST_LOG.md).
Đây là bù offline cùng phiên, chưa chứng minh ổn định qua nhiệt/khởi động lại,
độ chính xác góc hoặc bias của module khác. Không công bố hệ số riêng trong repo.

## Phần đã chốt yêu cầu hoặc thiết kế, chưa đủ để viết kết quả hoàn thành

| ID | Nội dung | Trạng thái hiện tại | Có thể viết | Còn cần |
|---|---|---|---|---|
| P01 | Hệ cuối8SPI | Bốn cặp đã đạt đọc/bias ở các lượt riêng; người dùng báo đủ dây, chưa thu tám node đồng thời | Vật tư; [kế hoạch1→2→8](ROADMAP_2026_12.md) | Mapping8CS/nguồn/capture thật, CRC/bias/verify SPI; nhận hàng không là PASS |
| P02 | Bo/BOM/gá | Có8 SPI/fomex, Dupont/đồng hồ, nhãn chân/header hàn theo user12/12; AWG chờ, [BOM](HARDWARE_BOM.md) | Phương án nguồn/đế/dây, mapping pilot1SPI | Kiểm điện/nguồn/gá chưa thực hiện; không viết PETG bắt buộc hoặc hệ đã chạy |
| P03 | EKF/Kalman | Bắt buộc, offline B4.8 đã có mã/kết quả (E15), phần còn lại đang làm | Mô hình, mã offline, so sánh có chuẩn mô phỏng và cả ca thất bại | Phase lag/nhiễu/consistency, live và SPI thật; không gọi 104 tests cũ là kiểm EKF hoặc temporal SD là accuracy |
| P04 | Heading chung, hướng gá, 7 khoảng cách | Chưa hiệu chuẩn/đo cho gá thật | Mô hình và phương pháp dự kiến theo [contract](CURVE8_CONTRACT.md) | Gá thực tế, đo vật liệu, căn chỉnh và kiểm lại sau reset; không dùng kích thước demo hoặc bài kê cũ |
| P05 | Sai lệch đường cong trên mô hình/cơ thể | Chưa có hệ 8 node thật và chuẩn hình dạng | Thiết kế thực nghiệm, chỉ số dự kiến và giới hạn | Dữ liệu tham chiếu độc lập, số lượt lặp, kết quả đầy đủ; không tự tạo RMSE/độ chính xác lâm sàng |
| P06 | Báo cáo LaTeX | TemplateDATN.zip đã đọc trong phiên, chưa nhập repo | Giữ khung, viết nội dung đủ căn cứ; danh mục/hình thức sau | Nguồn mẫu cho agent, thông tin bìa thật và PDF biên dịch được |
| P07 | Căn cứ tiêu chuẩn/độ đúng | Đã kiểm scope IEEE2700/1293, BoschDS000-08, paperIEEE có optical reference, GUM/NIST; [quy tắc nguồn](VALIDATION_REFERENCE_POLICY.md) | Phạm vi nguồn đã đọc và kế hoạch tham chiếu, phân loại pilot/engineering | Toàn văn nếu gán điều khoản; tham chiếu/bất định/dữ liệu chấm độc lập; chưa tuyên bố tuân thủ IEEE |

## Cách sử dụng nguồn và hình

- Các báo cáo riêng là snapshot của mốc đó. Dòng “bước tiếp” hoặc “chưa làm” trong
  biên bản cũ không phủ định kết quả mới hơn trong STATUS/TEST_LOG.
- Code cho biết cách làm; bằng chứng thực nghiệm phải dẫn đúng biên bản và phạm vi.
  Phần lý thuyết cần tài liệu hãng/paper gốc đã kiểm, không lấy lời chat làm tài liệu khoa học.
- Khi chưa có bộ raw/figure gốc, tạo TODO cho hình đo thật; không dùng hình mô phỏng
  rồi đổi nhãn thành kết quả thực nghiệm. Biểu đồ mới từ mô phỏng phải có chữ SYNTHETIC.
- Không đưa raw, liên kết file riêng tư, boot/session hoặc dữ liệu nhạy cảm mới lên Git.
  Không đổi ngưỡng QC, bỏ mẫu hoặc fit lại bias trên đoạn chấm để làm kết quả đẹp.
- Các tuyên bố ADC completeness, yaw tuyệt đối, đồng bộ 8 node, GUI latency chuẩn,
  reliability dài hạn và độ chính xác đường cong thật vẫn chưa được chứng minh.

### B5.1 — bài hai CS / bốn cặp

CODE + HOST: firmware và logger đã kiểm bằng hai chip giả lập độc lập. V3 chọn
hai node trong sơ đồ CS 4/8/6/7/15/16/17/18. GPIO8 thay GPIO5 của N1 sau đối chứng;
đã xác nhận GPIO8 thu thật cùng GPIO7 trong cặp 13. Không đổi E-B5.0
về kiểm riêng tám module. USER LOG 17/12: Upload `esp32s3_spi_pair` thành công,
không chứng minh sensor đã đọc được. **Cặp 02 đã đo thật và đạt đọc, bias tĩnh**:
[12.108 bản ghi được đối chiếu](evidence/B5_1_SPI_PAIR_02_STATIC_REVIEW.md).
Lượt giữ yên chưa thực hiện xoay riêng. [Lượt chuyển động dd9775df](evidence/B5_1_SPI_PAIR_02_MOTION_REVIEW.md)
có 12.107 bản ghi; hai gyro phản ứng khi xoay chung bo, chưa thực hiện xoay riêng. Cả hai
report gốc là `review`. [Đối chiếu ZIP](evidence/B5_1_SPI_PAIRS_13_46_57_REVIEW.md): cặp 13/46/57 đạt đọc ở UART 250000,
35.975 bản ghi. 13/57 đạt bias tĩnh; lượt đầu 46 có chuyển động. Lượt đo lại
46 có 11.973 mẫu và cả hai đạt bias.
Tất cả xoay chung bo, chưa đánh giá cách ly hoặc độ đúng góc.
Xem [trạng thái từng cặp](STATUS.md), [cách đo](SPI_PAIR_PILOT.md) và [nhật ký](TEST_LOG.md).
Cả bốn cặp có đạt sau này vẫn chưa phải dữ liệu tám module cùng phiên hay đồng bộ ADC.

### B5.2 — tiền kiểm trên phần cứng và phần mềm thu tám node

**Log người dùng:** 8/8 CS qua khởi tạo khi gắn đủ tám; đo 3V3–GND trên bo
không thấy sụt áp lúc tiền kiểm (người dùng xác nhận, chưa đo dưới tải thu).
**CODE + HOST:** [SPI8 v1](SPI_EIGHT_PILOT.md) và logger có CRC chạy thử với
tám chip mô phỏng, thuộc bộ 154 host tests. Chưa có upload/capture hệ tám node
thật, số đo nguồn dưới tải, đồng bộ ADC, bias cùng phiên hoặc độ đúng đường cong.
Xem [TEST_LOG](TEST_LOG.md) để lấy phạm vi đầy đủ.

Bổ sung 19/12: lượt B5.2 chưa thu được START, report/CSV đều không có mẫu.
Log Build xác nhận lỗi trùng tên TX, đã sửa/host 154 tests PASS. Chưa có
build/upload thật thành công sau sửa; không viết B5.2 đã đo tám luồng.

## Bảng báo cáo chuẩn bị 24/12/2026

Xem [REPORT_TABLES](REPORT_TABLES.md): 19 bảng theo evidence đã ghi, bao gồm thử riêng/cặp/8 node trên bo/TX buffer, 2 bảng mô phỏng MEKF, và khung cho kiểm dải cuối, bias, heading, nhóm frame, góc, shape, phục hồi, S01–S14. Nguồn từng bảng và trường JSON ghi rõ. Bảng này không thay đổi kết luận hoặc trạng thái phép đo. Đọc [STATUS](STATUS.md) và [TEST_LOG](TEST_LOG.md) cập nhật trước khi sử dụng; dòng lịch sử B5.2 chưa có START bên trên thuộc lượt cũ, không phủ định các lượt đo 30 s sau đó. Chưa có bộ kết quả dải cuối hoàn chỉnh, không dùng số bo trắng hoặc synthetic để điền bảng thật.
