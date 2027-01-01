# Làm việc trong dự án Tung

**01/01/2027 — Tùng yêu cầu chẩn đoán INIT chi tiết tất cả node (CODE/HOST).** Tùng báo lỗi đi theo cụm dây N0 khi đổi chéo N0/N1, chưa audit raw. Thêm DIAG8 độc lập, đi qua đúng trình tự Bosch cũ, nhận byte CHIP_ID thứ hai, mã API configure/readback và các điều kiện đọc lại; vẫn báo từng N0..N7 khi có INIT lỗi. Không đổi CS3 hoặc SPI/IMU, MEKF/CF, gate, giao thức thu hoặc kết quả cũ. Phải pull và nạp env CS3 cập nhật để chạy `check_spi8_init_detail.py`; kiểm 5s cũ vẫn dùng được. Chưa thử bo thật, không kết luận dây cụ thể. [Hướng dẫn chạy](Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — thử CS N0 GPIO3 (USER DECISION / CODE-HOST):** Theo yêu cầu Tung, thử riêng N0 CS GPIO3 thay GPIO4 đang `init_failed`; không thay module, ID, dây khác, cấu hình IMU, MEKF/CF, gate hay raw lịch sử. Mapping thử 3/8/6/7/15/16/17/18; MISO10/MOSI11/SCK12. Build `esp32s3_spi_eight_session_cs3` và chọn `--n0-cs3` khi capture/mount/angle/workflow (CS4 mặc định và CS9 dự phòng giữ nguyên). GPIO3 là strapping cho JTAG (xem [Espressif](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/jtag-debugging/configure-other-jtag.html)); không sửa eFuse. Tắt nguồn rồi chuyển dây, kiểm 3 lần MOUNT8 N0 sau các cold boot, rồi RUN8 30 s đủ 8; chưa có số liệu thật hoặc ESP32 build/upload. Chỉ khi cùng bộ module/ID/gá/hướng mới khai `--same-physical-nodes` để tái dùng offset hiệu chuẩn CS4; bias vẫn fit/verify trong phiên. 220 host tests PASS, 0 skip; CS3 MOUNT8 N0 và RUN8, ID khác nhau, kiểm map và binary/CSV/report replay; không chứng minh ổn định vật lý. Kết quả init_failed trước START chỉ ghi map mà host yêu cầu, không xác thực firmware. Chưa kết luận GPIO4 hỏng; nếu thử CS3 không ổn, quay lại dây và firmware CS4. Hướng dẫn ở Tung/Tung_25_Thu_CS_N0_GPIO3.md.

**30/12 — Tung chốt ưu tiên phát triển demo (USER DECISION):** tạm hoãn đối chứng góc thủ công ±X/±Y và nghiệm thu S09/S12 định lượng đến khi có chuẩn ngoài phù hợp. Giữ nguyên các raw, mốc và verdict PARTIAL/FAIL; không kết luận MEKF accuracy bằng dữ liệu thước thiếu chuẩn. Không yêu cầu lặp −X ngay. Ưu tiên đường cong 3D realtime và ổn định: GUI live cũ 68/60s (1,13Hz), replay 2.296/2.296 frame @38,27Hz (không phải live); bổ sung Tk canvas `--fast-gui` trên cùng pipeline/RUN8/MEKF/CF, giữ gate freshness và render ≥20/s, không nới QC. `--bundled-accel-cal` dùng đúng snapshot offset-only đã xác minh nếu cùng bộ module/ID/hướng gá; layout thật vẫn phải khai đúng. HOST: 219/219 tests PASS, 0 skip (6 test mới); 2.296 frame thật của replay cũ qua projection/freshness, không test GUI màn hình thật/ESP32 mới, chưa đo Hz hoặc latency end-to-end. Mục tiêu tiếp giữ N0 cố định, thẳng→C/S/3D nhẹ trên dải mềm gá chắc (nếu còn tấm cứng chỉ demo tấm thẳng, không ép cong); xem [hướng dẫn](Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — −X phiên 02 (AUDITED / RAW QC FAIL, saturation):** 480.738 mẫu/600,000650s, 59.210 gói CRC/seq đúng, raw/CSV/report/hash khớp, END đầy đủ; no_saturated_rows false (9 hàng tại t202,909–203,052s; N1/N3/N4/N5/N7, 7 gyro Y và 2 accel Z raw chạm +32767). Không có MEKF/CF score vì replay chuẩn từ chối source FAIL. Chẩn đoán riêng FIT/VERIFY tĩnh 8/8 đạt, residual max0,003201°/s. Mốc thước 0/−13/−23°, accel offset-only mean X −0,534/−14,892/−23,701°; 0 và −13 đủ stillness, RMSE accel chẩn đoán 0,637/1,908°; −23 N4 gyro SD0,15227>0,15 (loại mốc nếu chấm). Không ghi thành MEKF/accuracy PASS hoặc fit k. Chưa rõ nguyên nhân xung, không có 0° cuối/đủ 3 mức âm. Đo lại −X chuyển chậm/chống trượt và không chạm khi giữ; giữ toàn bộ raw FAIL. [Bằng chứng](docs/evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — mount-static 60 s (AUDITED / TRANSPORT PASS):** 48.074 records/60,000650 s, 5.925 CRC/seq đúng, END đầy đủ, 7/7 gate PASS; N0 đọc 6.083 records, 8/8 98,97–101,54 Hz, max gap 13,289 ms, 0 gap >15 ms/saturation. Sau t5 mean tilt 0,150–0,691°, SD cửa sổ 0,005–0,017°, max tilt 0,704° N4; max pair N2/N4 1,147°. N7 19 MOVE t4,61–16,00 s do gyro SD>0,15°/s (max 0,416); từ 16,26–59,97 s cả 8 LEVEL liên tục. Offset-only, không MEKF/zero/k; ngưỡng thao tác, chưa accuracy hoặc nghiệm thu gá. Kiểm neo dây N7/7 khoảng chuẩn, tiếp tục ±X/Y; A/B và 3 reboot vẫn mở. Không đổi code/firmware. [Bằng chứng](docs/evidence/B5_4_MOUNT_STATIC_60S_REVIEW.md).

**30/12 — mount-live thật (AUDITED / DIAGNOSTIC, OPERATOR_STOP):** 71.287 mẫu/88,970515 s; 8.776 gói hoàn chỉnh CRC/seq đúng, 1 byte COBS dở khi dừng, không END; 8/8 node 98,97–101,54 reads/s (N0 9.020 mẫu, hồi phục đọc); max gap 13,298 ms, 0 gap >15 ms/saturation. Raw failed do cancelled by operator, không transport PASS. 14 bảng cuối t=85,27–88,71 s đều 8/8 LEVEL; mean tilt 0,274–0,680°, max 0,688° N4; max pair ở bảng cuối 1,119° N2/N4. N7 MOVE tại ~83,68–85,01 s. Offset-only, không MEKF/zero/k; chưa có chuẩn ngang/ảnh gá/khoảng cách mới và A/B đồng điều kiện; chưa nghiệm thu cơ khí/góc/độ trễ. N0 init_failed trước đó, Tung báo dây lỏng; chưa xác định dây nào, không kết luận GPIO4 hỏng. Bước kế giữ yên 60 s trên mặt chuẩn, kiểm dây/7 khoảng, lặp 3 lần khởi động, sau đó ±X/Y. [Bằng chứng](docs/evidence/B5_4_MOUNT_LIVE_01_REVIEW.md).

**30/12 — công cụ chỉnh gá realtime (CODE/HOST tại mốc triển khai ban đầu).** `spi8_mount_live.py` dùng RUN8 CS4 hiện có, offset-only đã PASS, không MEKF/zero/FIT130s; gyro raw kiểm stillness 1,5s, bảng terminal nominal 4Hz, X/Y/tilt/dN0 và max pair tilt khi đủ 8 node tĩnh. Target mặc định 1° chỉ là mục tiêu thao tác, không phải acceptance. MOVE/STALE/GAP không coi là số tĩnh đạt; lưu raw/Mount CSV và metadata, Ctrl+C lưu session dừng sớm không transport PASS. 7 test mới và toàn bộ 213 tests PASS/0 skip (local host). Replay raw thật phiên 420s trước qua decoder callback báo N6 tilt≈4,08° (X−3,80°,Y−1,50°) và N5/N7 MOVE lúc t≈312,5s; raw/hash khớp, không phải đo sau sửa gá hay live mới. Gá/neo dây A/B vẫn chưa thực hiện; tắt điện trước khi chỉnh dây/PCB, dùng mặt tựa phẳng, giữ dây có độ chùng. Firmware/filter/offset không đổi. [Hướng dẫn](docs/SPI8_MOUNT_LIVE.md).

**30/12 — cập nhật mục tiêu theo yêu cầu Tung; nguyên nhân nghiêng do dây/gá là USER-REPORTED, chưa kiểm chứng A/B.** Tung quan sát khi dải 8 node được cố định trên tấm phẳng cứng, dây nối kéo/đẩy module khiến từng mặt PCB không hoàn toàn đồng phẳng. Điều này có thể giải thích góc 0° lệch (N6 −3,791°) và rung N5/N7; chưa chứng minh là nguyên nhân duy nhất. Ưu tiên kiểm tra mặt PCB, cố định từng node và neo dây có độ chùng/giảm lực kéo, xác nhận lại thứ tự/hướng gá và 7 khoảng tâm node; đối chiếu lại mốc phẳng + nghiêng trước/sau với cùng góc thước. Không sửa raw, zero tùy tiện, thay offset/k/Q/R hay nới stillness để làm đẹp số. Giữ phiên cũ PARTIAL; chưa có raw mới tại thời điểm đó. Không tháo/chỉnh kết nối khi đang cấp nguồn. Checklist 30/12 chính thức (14 mục user yêu cầu và các gate còn mở): [docs/STATUS.md](docs/STATUS.md). Không đánh dấu mục kế hoạch là PASS; bắt đầu cơ khí/neo dây và unit test/kiểm rigid trước, sau đó Allan/adaptive/soft và người khi được duyệt.

**30/12 — phiên góc X tự chọn vật lý 1 (AUDITED / PARTIAL).** Raw 5 tệp/hash khớp, replay 336.533 lượt/420,001661s 8 node, transport và processing PASS, FIT/VERIFY 8/8 residual max0,035770°/s; 11.097/11.097 frame hợp lệ @38,266Hz replay. Mốc 0° đủ QC (MEKF RMSE1,725°, max3,791° N6; CF 1,727°/3,795°); mốc +11,7° nhập có dấu nhầm: Tung xác nhận nâng cạnh phải nhìn N0→N7, nên tham chiếu chẩn đoán −11,7°, thước chia 1°, tổng uncertainty chưa rõ. Mốc nghiêng **FAIL stillness N5/N7** (gyro SD 0,167/0,299°/s >0,15), không tính RMSE chính thức; góc MEKF trung bình −14,786°, delta trung bình −13,718° (chẩn đoán, không S09 PASS). Giữ nguyên raw/marker, không nới gate. N6 lệch phẳng cần kiểm gá. Tiếp tục ±X/±Y nhiều mức, 0° đầu/cuối, lặp độc lập; rồi động/shape chuẩn cứng trước mô mềm. CLI bổ sung lời nhắc dấu theo cạnh kê, 17 targeted host tests PASS; firmware/filter không đổi. [Bằng chứng](docs/evidence/B5_4_ANGLE_X_MANUAL_01_REVIEW.md).

**28/12 — QUY ƯỚC GIT DO TUNG XÁC NHẬN.** Nhánh làm việc kỹ thuật chính thức là `main`; đã fast-forward toàn bộ `feat/b5-0-spi-one` vào `main` (mốc kỹ thuật `1b570f8`). Sau mỗi thay đổi kỹ thuật, agent kiểm thử, cập nhật tiến độ/bằng chứng, commit và push trực tiếp `main` trong phạm vi công việc, không hỏi xác nhận từng lần. Nhánh kỹ thuật cũ giữ nguyên làm dự phòng, không dùng để phát triển tiếp. Nhánh `docs/report-latex` giữ nguyên và độc lập: việc sửa báo cáo giao agent báo cáo qua nội dung bàn giao, không tự đồng bộ mã báo cáo. Không force-push, xóa nhánh hay ghi đè raw. Các tham chiếu nhánh kỹ thuật cũ phía dưới là lịch sử; tra HEAD `main` cho công việc mới.

**27/12 — CHỐT: N0 giữ CS GPIO4.** Tung xác nhận lỗi do dây lỏng và đã sửa (USER-REPORTED); chưa nhận dữ liệu harness sau sửa, nên chưa đánh dấu kiểm phục hồi PASS. Không có căn cứ kết luận GPIO4 hỏng. Không triển khai phương án CS9; giữ môi trường `esp32s3_spi_eight_session`, mapping N0..N7 = 4,8,6,7,15,16,17,18 và MISO10/MOSI11/SCK12. Bản CS9 chỉ là dự phòng lịch sử, không dùng cờ `--n0-cs9`. Nếu firmware chuẩn vẫn đang nạp thì không cần nạp lại. Giữ hiệu chuẩn sáu mặt PASS nếu cùng module/ID/hướng gá. Chạy harness30 vào thư mục mới, PASS thì tiếp tục angle-x record-only + replay; chưa có kết quả góc/hình. Giữ nguyên các phiên FAIL trước sửa và kết quả PASS lịch sử.

**Lịch sử 27/12 — user báo N0 FAIL, N1 PASS khi MOUNT8 (chưa nhận raw/điện áp); thử chuyển CS N0 GPIO4→GPIO9. CODE/HOST, chưa nạp/thử thật.** GPIO9 trước là SCL I2C cũ và không nằm trong mapping SPI hiện tại; phải xác nhận chân trống. Bản `esp32s3_spi_eight_session_cs9` là môi trường riêng, không đổi default/CS cũ; MISO10/MOSI11/SCK12, N1..N7 giữ nguyên. Logger/workflow nhận `--n0-cs9` tường minh, START bắt buộc khớp mapping, replay tự kiểm pin từ report/raw metadata; giữ dữ liệu GPIO4 cũ. Cal cũ chỉ dùng khi cùng module/ID/hướng gá và xác nhận `--same-physical-nodes`; không thay số hoặc sửa file cal. 197/198 host tests qua ở lần chạy toàn bộ (fail do assertion danh sách env cũ), cập nhật assertion và chạy lại cả 11 test SPI-one đều PASS; host giả lập CS9 kiểm định đúng mapping, reject hai chiều, audit replay và không sửa dữ liệu cũ. Chưa build/nạp trên ESP32 thực. Tắt nguồn khi chuyển dây; chạy riêng N0 bằng --n0-cs9 rồi harness30, chỉ tiếp angle khi cả hai pass. Nếu vẫn FAIL không khẳng định chân GPIO4 hỏng, kiểm module/dây; giữ bản cũ để rollback. [Hướng dẫn](Tung/Tung_24_Doi_CS_N0_GPIO9.md).

**27/12 — harness_recheck_04 FAIL N0 (USER TERMINAL, chưa audit raw).** 30s harness cũng nhận END reason=init_failed, node0, duration0, counts8=0; loại trừ giả thuyết chỉ do lịch góc 324s nhưng chưa khoanh được init/config/readback. Không lặp đo dài hoặc reflash. Cô lập logic bằng session firmware hiện tại: `py .\capture_spi_eight.py --port COM5 --node 0 --out .\data\debug_N0_01`, rồi `--node 1 --out .\data\debug_N1_01` (giữ cả dải kết nối, chỉ CS đã chọn được kích hoạt). Đo VCC-GND N0 khi cấp nguồn; nếu N0 fail/N1 pass ưu tiên đường CS4/nguồn/module N0; nếu cả hai fail kiểm bus/nguồn chung; nếu cả hai pass kiểm tương tác 8 node. Cô lập vật lý hoặc thử dây/module tốt khi đã tắt nguồn nếu cần; chưa có kết quả. Giữ cal/demo PASS lịch sử, không nhận kết quả góc. Raw của lần angle_x_final_02 trước đã audit; lượt harness này chỉ log user.

**27/12 — angle_x_final_02 FAIL khởi tạo N0 (AUDITED).** Lệnh yêu cầu đúng 324 s, transition20, record-only. 4 file upload khớp hash raw; serial.bin 46 byte là duy nhất END packet CRC hợp lệ (seq0, reason=init_failed, node0, duration0, counts đều 0); CSV chỉ header, report và workflow FAIL. N0 CS GPIO4, đây là lần lặp lỗi init lúc demo_03 trước đó; chưa có dữ liệu điểm góc, không đánh giá MEKF/cal/gá hoặc nới ngưỡng. `initialize()` gộp init/config/readback nên chưa biết nguyên nhân hoặc xác nhận dây lỏng. Tắt USB, đo nguồn N0/kiểm CS4/MISO10/MOSI11/SCK12 và tiếp xúc; giữ session firmware; chạy harness30 riêng thư mục mới, PASS mới đo angle_x_final_03. Nếu còn FAIL khoanh vùng nguồn/dây/node trước khi thay cấu hình; giữ dữ liệu cũ. [Bằng chứng](docs/evidence/B5_4_ANGLE_X_INIT_FAIL_02.md).

**27/12 — chuẩn bị đối chứng góc/hình, CODE/HOST; chưa đo thật.** Tung có tấm cứng khoảng 79–80 × 39,5–40 cm, không thể chuyển tư thế trong 5 s. Đã thêm `--transition-seconds 20` cho angle-x/angle-y/shape; 20 s chuyển, 7 s giữ, cửa sổ chấm 22–26,5 s trong mỗi slot, giữ nguyên ngưỡng và số pose. Angle 324 s/axis, shape 243 s; replay tự đọc lịch lưu trong workflow và từ chối lịch khác. Mặc định cũ 5 s vẫn giữ. 197 host tests PASS, không nạp firmware. Bắt đầu angle-x: kê ngang tấm trên cạnh dọc X chung; thước đo L dọc mặt tấm giữa A–B, H = chênh cao hai điểm cùng mặt. Ở L≈40 cm, mốc 15/30/45 cần H≈10,35/20/28,28 cm, chỉ là mục tiêu kê; ghi H/L thực, dấu theo trục chung, không nhập góc danh nghĩa thay tham chiếu. Cần uncertainty độc lập; chưa có số H/L từng pose. Giữ phiếu demo live FAIL GUI/replay PASS như đã audit. [Hướng dẫn](Tung/Tung_23_Ngay_cuoi_demo_va_doi_chung.md).

**27/12 — demo dải thật: LIVE FAIL riêng GUI; REPLAY PASS (AUDITED).** 152.236 lượt/190,000652 s, 98,972–101,542 lượt/s/node, p95 gap tối đa 11,290 ms, max 13,449 ms; gyro FIT/VERIFY 8/8, residual lớn nhất 0,004541°/s. 2296/2296 frame đường cong hợp lệ, 38,270 Hz; GUI chỉ 68 frame/60s (1,133/s; 1,150Hz giữa lần vẽ đầu-cuối) nên chưa đạt 20Hz. SLERP bracket max13,290ms, raw-group 5ms vẫn không đạt. Replay binary/CSV/report khớp, toàn bộ analysis và 2296 curve/100156 orientation tái tạo khớp sai số số thực nhỏ. Layout đã khai báo 7×64mm, +Y. Tung xác nhận thấy dựng đường cong hoạt động. [Bằng chứng](docs/evidence/B5_4_SPI8_LIVE_DEMO_REVIEW.md). Giữ FAIL live, không đo lại demo/cal, chưa kết luận độ đúng góc/hình/latency. Bước tiếp đối chứng góc/hình tham chiếu độc lập, record-only + replay. Tối ưu GUI 20Hz để sau phần thực nghiệm; identity trên dải cuối và MCU MEKF chưa thực hiện.

**27/12 — manual accel-cal PASS (AUDITED), 8/8 node.** 12/12 mặt FIT/VERIFY độc lập được chọn, tổng 288.455 lượt/360,014860 s. FIT −Z lần đầu FAIL tĩnh ở N0/N3, đo lại PASS, giữ đủ 13 lần (312.494 lượt). Replay 12 binary/CSV/report và cả lần FAIL, SHA khớp; verdict và offset khớp, norm sai khác số thực tối đa 2,22e−16. Toàn bộ gate transport và cal của 12 mặt PASS. RMSE thành phần gia tốc VERIFY gộp 8×6×3: 0,024561→0,022426 g, giảm 8,69%; 7/8 node giảm, N0 tăng nhẹ 0,032336→0,032919 g; max residual component 0,097112 g N0 <0,10; max norm error 0,012300 g N4 <0,05; max |offset| 0,017004 g. Không tuyên bố độ đúng góc hay chuẩn phòng lab. [Bằng chứng](docs/evidence/B5_3_ACCEL_CAL_MANUAL_01_REVIEW.md). Không đo lại cal. Bước tiếp: đo 7 khoảng tâm chip, layout +Y N0→N7/+Z lên, demo --align-time --accel-cal data/spi8_accel_cal_manual_01/workflow.json. Giữ dải phẳng yên 130s đầu, rồi theo cue C/S/3D. Nếu live GUI fail, giữ raw và replay; chưa nghiệm thu demo/đối chứng. Identity vẫn hoãn; MCU MEKF và Hermite để sau.

**27/12 — endurance600 PASS (AUDITED); accel-cal_01 FAIL (AUDITED).** Dải thật thu 480.763 lượt/600,000663 s, 98,975–101,545 lượt/s, p95 gap tối đa 11,289 ms, max13,481 ms; CRC/sequence/count/rail/zero-counter PASS, không có số DMM mới. Cal365 thu đúng 292.460 lượt/365,000648 s, tất cả gate transport PASS, nhưng 7/12 cửa sổ mặt FAIL ở cả 8 node: FIT +X,−X,−Y,−Z; VERIFY +X,−Y,−Z; VERIFY +X 0/8 đúng hướng do còn xoay từ −X sang +X ngay trong cửa sổ; các mặt khác đạt hướng nhưng rung/chuyển tư thế. N0 VERIFY +X: t202–214 s trung bình [−0,503;0,474;0,221] g, tới cuối pha mới đúng +X. FIT −X có đỉnh gyro norm N0 274,1°/s trong cửa sổ; FIT −Z t172–176 vẫn đang xoay. Chưa áp dụng offset; giữ nguyên FAIL. [Bằng chứng](docs/evidence/B5_3_ENDURANCE_AND_ACCEL_CAL_01_REVIEW.md). Bước tiếp: **manual cal** bằng `py .\\spi8_cal_manual.py --port COM5 --out .\\data\\spi8_accel_cal_manual_01` (mỗi mặt 30s, ENTER sau khi kê xong, chỉ đo lại mặt FAIL, 12 mặt FIT/VERIFY độc lập). Giữ cửa sổ 17–29s và mọi gate nguyên bản; nguồn raw riêng mỗi lần, không nạp firmware. Khi PASS dùng workflow.json manual cho --accel-cal, layout → demo/đối chứng. Chưa có kết quả manual thật. Identity vẫn hoãn.

**27/12 — hoãn identity106 trên dải cuối (CHƯA THỰC HIỆN):** Tung báo 8 node đã cố định trên cùng dải vải, khi lắc N0 các node còn lại cũng rung. Gate xoay riêng từng node giả định 7 node khác gần như đứng yên nên không phù hợp thao tác hiện tại; không tháo gá, không đổi ngưỡng, không đánh dấu PASS. Probe 8 CS, kiểm 1 node/cặp và audit harness30/static60 đã xác nhận transport và mapping logic ở các giai đoạn; chưa chứng minh đối ứng vật lý từng node trên dải cuối qua chuyển động riêng. Do còn một ngày, chuyển ngay endurance600 → accel-cal365 → layout → demo/đối chứng. Bài identity để sau hoặc dùng gá cô lập/quan sát độc lập thích hợp. Agent báo cáo ghi rõ giới hạn, không suy ra kết quả chưa đo.

**27/12 — static60_01 PASS (AUDITED), còn 1 ngày theo Tung.** 48.077 lượt/60,000652 s, 98,977–101,545 lượt/s/node, p95 gap lớn nhất 11,290 ms, max 13,290 ms, CRC/sequence/count/rail/zero-counter gates PASS. Replay raw và CSV khớp byte, timing analysis trùng. Dải thật ổn ở 60 s; chưa có điện áp mới của phiên này. [Review](docs/evidence/B5_3_SPI8_STATIC60_01_REVIEW.md). Chạy identity106 → endurance600 → accel-cal365 → layout → demo/góc/hình. Nếu một bài FAIL, lưu bằng chứng và ghi rõ chưa đạt; không lặp các bài đã PASS. Hướng dẫn gấp: [Tung_23](Tung/Tung_23_Ngay_cuoi_demo_va_doi_chung.md). Tập trung bản PC, MEKF + complementary, góc/hình tham chiếu trước; MCU MEKF, Hermite, mag, PCB/mobile chỉ mở rộng.

**27/12 — CODE/HOST: căn thời gian ước lượng hướng.** Tùy chọn `--align-time` dùng SLERP (shortest arc) hai quaternion liên tiếp của mỗi node tại cùng mốc MCU đọc, trễ có chủ đích 15 ms; không ngoại suy, bracket ≤25 ms, tuổi nguồn ≤50 ms. Lưu mốc read gốc và cặp thời điểm cho từng node, raw-group 5 ms vẫn được báo riêng, không đổi gate raw hoặc khẳng định ADC sync. Raw 60 s: 5245 nhóm N0 đủ 8, p95 8,915 ms, max 9,724 ms; kiểm khả thi chỉ timestamp (quaternion đơn vị giả) 2261/2261, max bracket13,290 ms/age27,572 ms. SYNTHETIC full demo 190 s 152.000 lượt, 2372/2372 frame, 39,53 frame/s, raw spread8,75 ms, aligned bracket10 ms; không phải đo MEKF/góc/hình hay latency thật. Sau hiệu chuẩn cần demo thực với flag, nếu PC lag dùng record-only+replay, vẫn giữ raw. Không nhập số mô phỏng vào bảng kết quả thật.

**27/12 — B5.3 harness_02: PASS (AUDITED), dây/gá cuối.** 24.039 lượt đọc/30,000662 s, 8/8 node 98,977–101,542 lượt/s, p95 gap tối đa 11,292 ms, max gap 13,273 ms, CRC/sequence/count hợp lệ, không rail/zero-counter. N7 VCC–GND trong lúc thu **3,319 V** (user-reported DMM; đạt mục tiêu thiết kế 3,20–3,40 V, chưa đo ripple). [Bằng chứng](docs/evidence/B5_3_SPI8_HARNESS_02_REVIEW.md). Lỗi harness_01 không nguồn đã qua khi cấp đúng nguồn; không cần đổi firmware/GPIO. Bước tiếp: session firmware đã nạp thì giữ nguyên, static60 → identity → endurance600 → accel-cal → layout; chỉ tiếp khi PASS từng bài. Read-time spread nhóm đủ 8 node p95 8,931 ms, max 9,697 ms; không đạt mục tiêu 5 ms, chưa nghiệm thu đồng bộ/dựng curve. Trước demo cần xử lý căn thời gian trên PC có kiểm chứng, giữ nguyên gate 5 ms cho raw group; không tự nới hoặc gọi ADC sync. Các mục trước đây là lịch sử.

**27/12 — báo cáo:** Tung xác nhận bố cục 5 chương (mở đầu, lý thuyết, phần cứng/firmware, thuật toán, thực nghiệm/đánh giá). Tung tự chỉnh template nếu cần; agent báo cáo thực hiện theo bố cục mới và giữ quy tắc trình bày. Không thay đổi trạng thái phép đo hay firmware.

**27/12 — bổ sung theo đề xuất của Tung (CODE/HOST):** Chốt phạm vi bắt buộc: thu tám BMI270 ổn định, gyro bias + accel offset sáu mặt + hướng gá, Complementary và MEKF trên PC, N0-relative yaw (mốc neutral đã xác nhận), tích phân hình thang, đối chứng bằng góc/hình độc lập. Chuyển MEKF lên ESP32 và Hermite là mở rộng nếu còn thời gian sau các bài thật; mag, PCB riêng và mobile để phát triển sau. Mã mới `accel-cal` 365 s gồm hai vòng sáu mặt FIT/VERIFY độc lập, bù offset g cho cả hai bộ lọc khi truyền `--accel-cal`. Thêm thống kê read-time window theo N0 từ CSV, scan firmware profile khi có, không nhận là ADC sync/loss. [Cách đo](Tung/Tung_22_Hieu_chuan_accel_sau_mat.md). Chưa thực hiện trên dải thật; B5.3 harness vẫn là bước đầu. Chỉ dùng calibration PASS của cùng module/CS/range. Nếu không có gá sáu mặt, ghi chưa thực hiện, không tự bịa offset. Tung xác nhận bố cục năm chương; giữ các quy tắc trình bày của template.

**27/12 — dải thật đã lắp xong (user-reported):** 8 node và dây, đế fomex/keo nến/dây vải khó co giãn/Velcro, khoảng cách 6,5 ± 0,1 cm; ESP32 3,30 V, node cuối 3,25 V. Xem [as-built](docs/evidence/B5_3_FINAL_HARNESS_AS_BUILT.md). Chưa có dữ liệu harness cuối hoặc đo DMM khi đang thu; signed mount +Z lên/+Y hướng N0→N7 đã được xác nhận. Ưu tiên Tung_16 bước 1, không yêu cầu lắp lại vì tài liệu cũ. Không ghi PASS transport hay cơ khí/độ đúng từ xác nhận lắp ráp.

**27/12 — ưu tiên hiện hành:** user xác nhận N0 ở khung chậu sau khi dán cố định; không đổi NodeID/CS hoặc đảo dấu trục tùy tiện. N0→N7 là chiều từ chậu lên đầu dải, mốc S2–C7 phải xác nhận vật lý. Xem [Tung_21](Tung/Tung_21_Yaw_khung_chau_N0.md), [đối chiếu nguồn](docs/DOI_CHIEU_NGUON_VA_CHIEU_DAI.md). Demo có cả đường cong tương đối khung chậu và bản fixture gốc. Yaw-demo: chỉ cho phép xác nhận mốc neutral qua replay; không tự zero khi tĩnh hoặc coi nó là yaw tuyệt đối. Giữ một SPI bus, 100 Hz, không mag, PCB module; Madgwick/Hermite/chain constraint/MCU EKF chưa triển khai trong workflow này. Không đánh dấu hoàn thành phần cứng chỉ vì user đã dán; tiếp tục Tung_16 và thu bằng chứng thực. Nếu mặt −Z của sensor lên, xác nhận signed mount trước layout, không nhập bừa +Z.

**21/12 — update after user decision:** re-solder header long pins UP
for easier enclosures (not yet confirmed done). Before mounting, run
check_spi_mount.py --electrical-only with MOUNT8 session; raw/response gates and
static windows. Same firmware as eb0aea9, no reflash if already loaded.
Do not infer re-soldered nodes healthy before real results. See Tung_18.

**21/12 — user wants screen each foam enclosure immediately:** use
[Tung_18](Tung/Tung_18_Kiem_ga_tung_node.md), [technical description](docs/SPI8_MOUNT_SCREEN.md).
MOUNT8 in extended session firmware selects one actual CS; all other CS HIGH.
30s before/loaded/after, explicit physical-reference/retention confirmations.
This precedes harness30 in Tung_16; one case PASS permits next box. Apparent tilt
includes accel offset/plane slope; don't order rebuild just from a high raw tilt.
No angle/height/yaw accuracy claim. No real finished-box results yet.

**20/12 — current operator handoff:** user wants all following software prepared while
assembling, with local PASS allowed to proceed without waiting. Read
[Tung_16](Tung/Tung_16_Chay_tuan_tu_he_8_node.md) and [Tung_17](Tung/Tung_17_Debug_va_backup_SPI8.md);
[technical workflow](docs/SPI8_FINAL_WORKFLOW.md). Latest physical evidence is B5.2.2
TX buffer 30 s, now historical board baseline. New session env (30–600 s), identity,
static60/endurance600, continuous fit/verify+EKF and common frame curve, offline replay,
reference scoring and debug are code/host prepared. 168 host tests passed; additional
152,000 generated records/190 s full replay validated, not physical data.
User still needs harness 30 s, extended build/upload, all real tests, actual layout,
reference and voltage evidence. No MCU EKF, calibrated latency or final performance
acceptance yet. Do not ask user to await agent between PASS steps; on FAIL request
only useful raw/log/physical context. Always save observed outcomes/hashes to Git.
Legacy30/pair env and exact rollback worktree available. Do not use old next-step
instructions below to repeat timing on breadboard; historical sections retained.

**Hiện hành 20/12:** đã audit spi8_txbuf_01:24.038 records/30,000663 s,
98,97–101,54 reads/s/node,max gap13,297 ms,0 gap >15 ms,CRC/seq đúng.
Serial.write mean42,67 µs/max 50 µs (trước5395/9417µs). Chốt tối ưu UART trên bo trắng.
Bước kế [Tung_15](Tung/Tung_15_Tach_node_va_kiem_day_cuoi.md): dải/gá/dây thật,
kiểm tĩnh30 s cùng firmware, đo nguồn và7 khoảng. Chưa có ảnh/số đo/dữ liệu dải cuối.
Kiểm60 s/10 phút chưa làm; script hiện cố định30 s, không giao --seconds chưa có.
Không gọi cadence này là ADC sync/completeness hoặc angle accuracy.

User yêu cầu chỉ hỏi dữ kiện ảnh hưởng trực tiếp đến cách làm/chẩn đoán,
không hỏi nhiều thông số không hữu ích. Khi nói “bước tiếp” tự làm task đã chốt.
**Hiện hành 20/12:** timing đã audit, UARTwrite chiếm 46,37%window. Code thử2048 byte
TX buffer đã kiểm159 host tests, chưa có upload/capture thật. Đọc
[Tung_14](Tung/Tung_14_Thu_TX_buffer_UART.md) và
[review](docs/evidence/B5_2_1_SPI8_TIMING_REVIEW.md).
Số metric là28, không 29. Không tự nhận đã đạt 100 Hz hoặc đổi QC.

User yêu cầu nói “bước tiếp” là tự làm phần đã chốt, không chờ nhắc lại.
Hiện đã chuẩn bị profiling B5.2.1 và kiểm host 158 tests; chưa upload/thu trên bo.
Đọc [Tung_13](Tung/Tung_13_Do_thoi_gian_SPI_UART.md), [SPI8_TIMING_PROFILE](docs/SPI8_TIMING_PROFILE.md).
Chạy control và --profile trên cùng firmware/dây; audit đủ file trước khi kết luận
UART/SPI là nguyên nhân. Không thay QC, không đổi INT1/baud dựa trên giả thuyết.

**Quyết định cập nhật của người dùng:** mạch tự thiết kế chưa debug nên hiện
không sử dụng được; dùng ESP32-S3 DevKit và module BMI270 cho bản demo. Mạch
riêng để phát triển sau, người dùng tự trao đổi với GVHD, không đặt việc đó
thành điều kiện chặn tiến độ hiện tại. Hệ hiện tại không có từ kế; từ kế và
ứng dụng điện thoại để mở rộng. Giữ chuyển EKF lên ESP32 ở cuối lộ trình sau
khi bản PC chạy đúng với tám node thật; chưa có triển khai hoặc đo tài nguyên MCU.

Bàn giao task kế: [NEXT_TIMING_HANDOFF](docs/NEXT_TIMING_HANDOFF.md). Chỉ tài liệu được cập nhật ở lượt này; chưa có firmware profiling mới.

User19/12 báo còn một tuần và yêu cầu spec có số. Đọc
[Tung_10](Tung/Tung_10_Checklist_7_ngay_cuoi.md), [SYSTEM_REQUIREMENTS](docs/SYSTEM_REQUIREMENTS.md).
Spec v1 là đề xuấtthiết kế, không phải chuẩn/chứng nhận hay số đã đạt. Lịch19–25/12 tạm tính;
không nới code gate hoặc ghiPASS vì lập plan. Chốt timing trong ngày 1, ưu tiên tích hợp8thật,
viếtbáo cáosong song và giữmốc đóng băng. Không tựbỏ yêu cầuEKF/8 node/curve 3D.

## Bắt đầu

Đọc README.md → docs/STATUS.md → docs/KNOWN_ISSUES.md → các mục liên quan trong
docs/TEST_LOG.md. Chỉ mở docs/archive khi cần chi tiết lịch sử.
Agent báo cáo đọc docs/REPORT_LATEX_GUIDE.md trước, rồi docs/REPORT_HANDOFF.md
và docs/REPORT_EVIDENCE_MATRIX.md. Dùng chỉ dẫn của thầy như quy tắc viết và rà;
không đưa lời dặn hay ví dụ của mẫu LaTeX vào PDF. Khi Tung gửi bản tự viết,
chỉ rõ vị trí, điều lệch chuẩn và cách sửa theo hướng dẫn; dùng bằng chứng
ở HEAD nhánh kỹ thuật trước khi kết luận.
BOM hiện hành ở docs/HARDWARE_BOM.md. Báo cáo làm trong report/ trên nhánh riêng,
không sửa code/QC hoặc tự đổi trạng thái kiểm kỹ thuật.
STATUS là bàn giao hiện hành trong repo; các tệp archive giữ trạng thái tại lúc lưu,
không được dùng dòng “chưa làm” cũ để phủ định bằng chứng mới.
Nhánh kỹ thuật hiện hành: `main` (từ 28/12); lịch sử B4.8–B5.6 từng dùng `feat/b5-0-spi-one` từ docs head2127a57.
Bước hiện tại: kiểm nhịp đọc SPI/poll/UART sau lượt tám node thật; xem
[Tung_01](Tung/Tung_01_Hien_tai_va_buoc_tiep.md). Env thu tám node chọn rõ
esp32s3_spi_eight (src/spi_eight.cpp + capture_spi_eight.py). Bài cặp vẫn mặc định
esp32s3_spi_pair. Dùng chung MISO10/MOSI11/SCK12,
CS cố định theo N0…N7: GPIO4/8/6/7/15/16/17/18, ở J1; N1 chuyển sang GPIO8 sau đối chứng GPIO5/7. Firmware V3 giữ
sáu CS ngoài cặp ở mức HIGH; bài cặp có code + host test, người dùng đã gửi
log Upload thành công 17/12. Cả bốn cặp đã đạt đọc/bias, 46 đạt khi đo lại;
log PROBE,ALL đạt 8/8 khi đủ tám module gắn chung. User đo 3V3–GND trên bo không thấy
sụt áp ở tiền kiểm. B5.2 đã đối chiếu ba file thu tám node thật: 21.946 records/30,006652s,
không CRC/sequence lỗi; user tự sửa Reason::TX. Capture lỗi trước giữ trong lịch sử.
Nhịp đọc 89,47–93,06/s, gap tới26 ms; bước kế đo thời gian SPI/poll/UART rồi tối ưu
có đối chứng, trước bias/verify tám node cùng phiên. Chưa có số đo nguồn khi thu. Không suy đồng bộ ADC từ timestamp đọc MCU.
Firmware một node vẫn chọn env esp32s3_spi_one (src/main.cpp + capture_spi_one.py),
đã kiểm riêng N0…N7 trên v2 (24 file), và N0 có bias sơ bộ cùng boot. Riêng N7 ở
lượt một node được gán theo thư mục và xác nhận user do log lưu node_id 3; không
sửa nguồn. I²C chỉ còn trong lịch sử (2127a5768230b6bf90e18765c4b6a6a5c214a26f).
Sau khi đổi mapping/dây, probe từng CS trước bài cặp; dùng `PROBE,ALL` nếu đủ
8 module. Không ghi kết quả probe thành đã thu 8 node đồng thời.
Đọc docs/STATUS.md cho trạng thái từng cặp, docs/SPI_PAIR_PILOT.md cho cách chấm.
Quyết định hiện hành: dùng polling STATUS trước; INT1 chỉ thử khi phép đo cho
thấy polling không đáp ứng. Chưa đấu INT1 hoặc hàng phụ SCX/SDX/INT2.
Lộ trình hiện hành từ 11/12 ở docs/ROADMAP_2026_12.md; nguồn/ý nghĩa tham số và
cách hướng dẫn/chấm bài ở docs/VALIDATION_REFERENCE_POLICY.md.
Từ12/12 có **Tung/** dành riêng cho người dùng: đọc Tung/README.md.
Từ17/12, lưu câu hỏi và lời giải thích kỹ thuật liên quan đến đồ án vào
Tung/Hoi_dap_do_an/ theo chủ đề; cập nhật mục lục khi thêm chủ đề. Ghi phiên bản
áp dụng nếu cần và tách câu hỏi lý thuyết khỏi bằng chứng phép đo. Giữ tên
Tung + nội dung, tiếng Việt, file ngắn theo nhu cầu; không chép nhật ký/chi tiết
agent sang đó. Khi tiến độ/vật tư/cách chạy đổi, tự cập nhật file đọc cho Tung
cùng hồ sơ kỹ thuật, index luôn trỏ bước hiện hành; không để hai nơi lệch trạng thái.

## Phạm vi đã chốt

- Hệ cuối: 8 BMI270 thật qua SPI + ESP32-S3 N16R8, đường cong3D bề mặt.
- Ngày 11/12 user xác nhận đã có đủ **8 BMI270 hỗ trợ SPI**, bìa **fomex** và
  ESP32-S3 N16R8; dây AWG đang chờ. Đây là USER-REPORTED nhận vật tư, chưa kiểm
  SPI/nguồn/GPIO. Runtime đã kiểm trước đó vẫn là một I²C N0, bảy OFFLINE.
  Đã có link/ảnh BMI270 V1.3; đối chiếu nhãn trên hàng thật trước khi đấu.
  Ngày12/12 user xác nhận có Dupont và đồng hồ; hàng mới đúng nhãn chân đã gửi,
  header đã hàn. Đã báo 3,3 V trên tám module; đã đọc N0 trên v1, chưa kiểm đủ tải.
  Ngày 13/12 user báo đã đặt ống co nhiệt, sau đó xác nhận đã đặt vật tư cho bó dây
  dọc dãy node; chưa xác nhận đã nhận. Tiếp tục N0 bằng Dupont sẵn có.
  Mục dây trong BOM/Tung_05 mô tả trục chung, nhánh ngắn và CS
  riêng; đề xuất chưa lắp/kiểm. Do không có vỏ 7P, user chọn vỏ 2P cho VCC/GND
  và 5P cho nhóm SPI, bỏ trống khoang INT1; chưa xác nhận độ khít hai vỏ thực tế.
  Nguồn dự kiến 3V3 từ DevKit; chưa kiểm đủ tải. Dây: 26 AWG đỏ/đen, 28 AWG
  một màu trắng + giấy/băng màu và chữ ở hai đầu (thay phương án vàng/trắng trước).
  Đế thử ưu tiên fomex sẵn có, chống xoay/neo dây, thử 1 trước khi nhân đủ 8;
  PETG chỉ dự phòng, không bắt buộc mua/in. Chưa đo độ dày/kích thước gá.
  User dự kiến miếng dán y tế không gel, chưa rõ mã/số mặt keo;
  không coi điện cực hoặc nút bấm là gá chống xoay, không khẳng định hơn Velcro.
  Chiều dài để sau theo yêu cầu người dùng; không hỏi lại link hoặc ép chốt chiều dài ngay.
- B4.4V2 và bốn tình huống B4.5 đã kiểm đủfile: Ctrl+C/reset/rútUSB/chạy phiên mới.
  Resume5933N0/60 s,CRC/read/tx0, session/boot/bias mới; chỉ manualreconnect.
  STOPackCtrl+C/stale-timeout thực/reliability dài hạn chưa kiểm. Xem docs/STATUS.md.
  PR #1 là draft B4.5. B4.6.1 offline CRC đã có trên feat/b4-6-attitude-crc;
  Offline đã có ảnh từ PC người dùng. B4.6.2 liveCRC đã có code/56hosttests,
  live_crc_01 thật đã kiểm đủ6file:5933N0,0 CRC/read/tx,live-batchkhớp;
  user xác nhậnGUIcậpnhật/lưuxong. Xem docs/evidence/B4_6_LIVE_CRC_01_REPORT.md.
  Firmware V2 không đổi; capturePC chỉ thêm observerhooks/stop tùy chọn.
- Quaternions baseline Hamilton[w,x,y,z], sensor→world; W+Z lên. Sensor orientation
  không tự cho vị trí; cần heading/mounting/common frame và khoảng cách.
- Bo gá hình chữ nhật: khi bài đo cần H/L, hỏi lại H, L, trục quay và mốc kê thực tế.
  Không tự lấy lại 16,2/10,8/5,8/5,9cm cho phép đo mới. Bài CRC không cần H/L.

## Giữ tính tái lập

- Phân biệt reported / host-mock / dữ liệu thật đã kiểm độc lập; không biến simulation
  hoặc một sensor nhân bản thành hệ8thật. Không khẳng định internal ADC loss bằng seq.
- Bias lấy theo node/phiên, verify bằng đoạn mới, không fit lại trên đoạn chấm để ép0.
- Review chỉ cho phép nhãn cũ ở ready/idle/info trước OPEN; sau OPEN phải đúngsession.
  Sensorcounter24bit tính delta modulo, t_read/boot/sequence vẫn kiểm riêng.
- Không thay metadata/kích thước của bản ghi cũ để làm kết quả gần chuẩn hơn.
- Giữ raw binary và các tệp gốc bất biến. Lưu raw ở data/hoặc nguồn ngoài; commit báo cáo,
  hash và vị trí bằng chứng. Không đưa dữ liệu lớn vào Git bằng git add -f để bỏ qua ignore.
- Source Bosch trong lib giữ nguyên cùng giấy phép/hash. Mọi thay đổi dependency,
  platform, config hoặc format cần có lý do và ghi vào docs.
- EKF offline B4.8 đã có ở feat/b4-8-ekf; đọc docs/EKF_MODEL.md và
  docs/RUN_EKF_COMPARISON.md. Constrained MEKF sáu trục, không phải ba Kalman góc.
  Gain chiếu vào hướng quan sát được; causal residual bias không phải refit cả đoạn.
  Dữ liệu thật chưa có angletruth, không mặc định EKF cải thiện yaw.
  Baseline toán đã chuyển từ bundle BMI270_AngleReference_XY vào
  attitude_core.py, bitwise parity đã kiểm. attitude_crc.py là offlineadapter;
  live_attitude_crc.py/attitude_live.py là viewerCRC mới; host/headless đãkiểm,
  Windowscapture+math đãđối chiếu; GUI là userreported, chưa latencychuẩn.
  Không nâng mộtrunPASS thành angle accuracy/8 SPI.

## Thực hiện và báo kết quả

- Quy tắc user chốt12/12: bước chỉ mới được giao/hướng dẫn mà chưa có file report
  hoặc lời xác nhận đã làm thì ghi **chưa thực hiện**. Không suy đã làm từ việc
  user hỏi tiếp, nhận mã, nhận checklist hoặc agent chạy test. Phân biệt rõ:
  code đã chuẩn bị / host test đã chạy / user đã thao tác / raw đã kiểm độc lập.
  Xác nhận thao tác không tự chứng minh PASS hoặc thay audit file. Áp dụng cả
  bước cũ chưa xác nhận và bước mới; không xóa bằng chứng thật đã có.
- Giải thích mục đích, thao tác, kết quả mong muốn trước bước đo; cuối bước giải đáp.
- Hướng dẫn bài thử/HTML từ con số 0 nhưng ngắn: kiểm gì → chuẩn bị → thao tác/lệnh
  và thông báo bắt đầu/kết thúc → đọc trục/đơn vị/màu/số → nguồn/điều kiện chấm → lưu/gửi/bước kế.
  Không bắt người dùng tự đoán đang ở pha nào hoặc tự timing khi chưa có thông báo.
  Hướng dẫn Windows ghi đầy đủ lệnh từ đúng thư mục repo: cập nhật nhánh, kiểm
  cổng/chuẩn bị môi trường, build/upload nếu có, chạy từng bài và tìm/gói kết quả.
  Nếu từng gặp `pio` không nằm trong PATH, kèm đường xử lý trong PowerShell.
- User yêu cầu agent tự cập nhật thông tin/kết quả mới vào STATUS/TEST_LOG/BOM và
  handoff/ma trận liên quan, commit/push nhánh làm việc trong phiên mà không cần nhắc lại.
  User nhắc lại 15/12: sau mỗi bước, nêu rõ việc đã làm và việc chưa làm cả trong
  câu trả lời lẫn Git. Đánh dấu mỗi hạng mục: **chưa thực hiện**, **code/host**,
  **người dùng xác nhận thao tác**, hoặc **đã đối chiếu bằng chứng** kèm verdict
  riêng. Khi có file đo, ghi phiên/cặp/module, firmware hoặc commit, thao tác,
  file/hash/vị trí lưu, kết luận và việc kế. Nếu thiếu dữ kiện thì ghi thiếu;
  không bắt người dùng dựng lại lịch sử đã có trong Git.
  Không suy thành quyền tự merge/publish, thay raw hoặc tác vụ giám sát nền.
- User làm rõ12/12: **không bắt buộc chuẩn IEEE**; cần căn cứ kiểm chứng, không tự
  đặt ngưỡng rồi nhận kết quả đúng. Dùng tiêu chuẩn khi phù hợp, datasheet/API hãng,
  paper gốc và tham chiếu đo độc lập/bất định. IEEE2700 mới đọc phạm vi công khai; chưa toàn văn,
  không gán điều khoản/tuân thủ. Ngưỡng pilot/hồi quy/Q/R engineering phải ghi đúng loại.
  Đo thật cần tham chiếu độc lập và bất định; không dùng cùng IMU/bộ dựng để tự tạo truth.
- HTML và chữ trên biểu đồ EKF mặc định tiếng Việt theo yêu cầu người dùng;
  dùng ekf_report_vi.py cho trình bày, giữ tên trường CSV/JSON và toán/QC ổn định.
- Nếu giao code sửa cho người dùng, giao full project/chỉ rõ branch và commit dùng,
  không yêu cầu chắp vài dòng vào nhiều ZIP không rõ nguồn.
- Không yêu cầu đo lại X/Y đã đạt sơ bộ nếu không có thay đổi hoặc câu hỏi kiểm chứng mới.
- Kiểm phù hợp thay đổi: `py -m unittest discover -s tests -v` cho codec/session/firmware
  logic. Bài dùng g++ chạy actual main với mocks, không phải ESP32 build/flash.
- Ba env SPI ở gốc repo chọn nguồn tách biệt. Test SPI compile sketch
  với mô phỏng host; test CRC phát lại vector host của I²C V2 trong tests/fixtures.
  Kiểm host không thay ESP32 build/flash hoặc dữ liệu bo thật.
- Ghi PASS/FAIL/skip và phạm vi. Không nới ngưỡng QC chỉ để PASS.
- Sau bằng chứng mới, cập nhật STATUS + TEST_LOG; lỗi mới thêm KNOWN_ISSUES, link dữ liệu/hash.

## Git

main giữ mốc có mức kiểm rõ ràng; sửa tính năng trên feat/... hoặc fix/....
B4.5 ở feat/b4-5-recovery/PR#1draft; B4.6 ở feat/b4-6-attitude-crc dựa trên319b897.
B4.7 ở feat/b4-7-curve-pipeline từ8cdfaac, không thayB4.6/PR#1/main.
B4.8 ở feat/b4-8-ekf từe6f6c87; đã có BOM/bàn giao trước đó, không đổi nhánh cũ.
B5.0 ở feat/b5-0-spi-one từ2127a57; pilot ASCII riêng, không CRC/bias/AHRS.
SPI **một node B5.0 v2** dùng MISO10/MOSI11/SCK12/CS13, mode 0/1 MHz, UART115200.
SPI **bài cặp B5.1 V3** dùng cặp 02/13/46/57, giữ CS theo node, xem include/spi_node_pins.h;
chưa xác nhận nguồn/bus hoặc hệ tám node thật.
Không merge/forcepush khi chưa được giao. Từ 28/12, SPI làm trực tiếp trên `main` theo xác nhận của Tung; nhánh cũ chỉ dự phòng.
Không trộn thay đổi kiến trúc thư mục với sửa thuật toán mà không cần thiết.
Không sửa lại lịch sử/force push hoặc công bố repo khi người dùng chưa yêu cầu.
Chỉ commit/merge trong phạm vi được giao và mô tả đúng phần đã kiểm.


## Mốc B4.7 hiện hành

curve_geometry.py phục hồi nguyên baselineB5; curve_pipeline.py kiểm hợpđồnghướng
vàđổi q_WB*q_BS*q_SC trước dựng hình. Chưa có 8 SPI hoặc calibration thật.
12scene/174frameSYNTHETIC, kiểm NodeVM; mộtN0 đãaudit phảiINSUFFICIENT_NODES,
points=[] thiếuN1…N7. Không gán kíchthước/gá/heading giả vàoMEASURED.
88 host tests đạt; người dùng đã xem hết HTML và xác nhận ổn, hai summary khớp tham chiếu.
Đây là xác nhận giao diện từ người dùng và đối chiếu summary; chưa kiểm chứng 8 node thật.
B4.7.2 đã thêm attitude8.py + simulate_attitude8.py, cùng nhánh B4.7, chỉ SYNTHETIC.
Mỗi node có bias/quaternion/read-clock riêng; dùng lại attitude_core không sửa.
Mất mẫu chặn node; restart cần epoch mới và căn chỉnh ngoài mới. Đổi nguồn/boot/
session/frame sequence/time chặn toàn bank; không tự nối dữ liệu qua khoảng mất mẫu.
104 host tests đạt, không skip. Bản preview B4.7.2 mới chờ người dùng xác nhận.
Xem docs/RUN_SYNTHETIC_AHRS8.md. Không chuyển dữ liệu một I²C thật thành 8 node.
Các ngưỡng 0,5°/3 mm chỉ là kiểm hồi quy mô phỏng. Mô hình rời rạc, không có
gia tốc tịnh tiến/nhiệt/xô dịch da. Baseline B4.7.2 không có EKF;
EKF offline/bank SYNTHETIC riêng đã có ở B4.8. Chưa adapter 8 SPI thật.
Khi chuẩn bị SPI, dùng pinout quan sát trong docs/HARDWARE_BOM.md; còn cần kiểm
bước chân, nguồn/VDDIO thật, ngân sách tải và GPIO/CS trước khi lắp đủ tám node.
Xem docs/NEXT_SPI_CHECKLIST.md. Chưa cần lặp đo X/Y hoặc nạp firmware.
Điểm bắt đầu SPI mới ở Tung/Tung_06_Test_tung_module_SPI.md; chỉ nạp khi user
thực hiện bài này. Những dòng không cần nạp ở lịch sử B4 không áp dụng cho đổi bus.


## Yêu cầu EKF đã chốt — 09/12/2026

Người dùng yêu cầu có Kalman trong đồ án. Triển khai và đánh giá EKF sáu trục
là hạng mục bắt buộc; không tự đổi lại thành tùy chọn. Mã offline đã có từ B4.8,
129 host tests đạt (104 cũ + 25 mới), không skip. Sáu ca giải tích 2.001 mẫu/ca,
121 frame raw8 qua codec/EKF/curve; mất node chặn curve. Hai bộ một I²C cũ
đã chạy qua adapter đủ file, mỗi bộ 5.933 N0, originals bất biến. Không đưa góc/
bias/hash hoặc raw đo riêng mới lên Git. Đây là hồi quy/phân tích offline, chưa
live EKF, latency, covariance consistency hoặc 8 SPI thật; không gọi đồ án hoàn tất.
Giữ complementary làm baseline để so sánh; EKF triển khai trên PC trước, không
mặc định chuyển tính toán lên ESP32. Đọc docs/PLAN_EKF.md trước bước bộ lọc.
Không ghi EKF đã hoàn thành chỉ từ kế hoạch hoặc 104 tests của baseline cũ.

## Yêu cầu báo cáo bổ sung — 24/12/2026

Tung yêu cầu viết đầy đủ lý thuyết từ IMU đến MEKF và đường cong 3D; giữ phương trình chính, giả thiết, định nghĩa biến, ý nghĩa và giới hạn ở thân bài, đưa chứng minh dài vào phụ lục. Xem [yêu cầu nội dung và checklist theo chương](docs/REPORT_CONTENT_REQUIREMENTS.md), [19 bảng Chương 5 có truy vết](docs/REPORT_TABLES.md), [khối LaTeX](docs/report_templates/RESULTS_TABLES.tex), [prompt giao agent](Tung/Tung_20_Prompt_agent_bao_cao.md). Giữ kết quả thật, mô phỏng và mục chưa đo riêng biệt; không tự đặt số hoặc thay cờ PASS. Agent báo cáo làm trên docs/report-latex và tra HEAD nhánh kỹ thuật; không sửa firmware/đo thật. Khối bảng đã kiểm cấu trúc, chưa biên dịch PDF do thiếu LaTeX format/packages ở môi trường hiện tại; agent báo cáo cần compile và rà bản PDF khi tích hợp.
