# Lỗi và giới hạn hiện tại

[02/01/2027 · Gá cứng 240 s](evidence/SPI8_RIGID_LONG_20270102.md) · Tùng xác nhận vẫn căn tấm khi vào khoảng chấm cuối ở 203047. Đã thêm thời gian chuyển. Chưa kiểm lại trên bo.

[02/01/2027 · Phiên giữ bias dư 203047](evidence/SPI8_LIVE_HOLD_02_20270102.md) · Không tái hiện mẫu N0 toàn 0. Quanh giây 183,32 còn xoay quanh Z, chưa đủ 6 giây tĩnh cuối.

[02/01/2027 · Phiên giữ bias dư 200314](evidence/SPI8_LIVE_HOLD_01_20270102.md) · Một hàng có bộ đếm và sáu trục bằng 0 vẫn qua kiểm tra truyền. N0 đọc lại bình thường sau 2 ms. Chưa xác định nguyên nhân vật lý.

[02/01/2027 · Chế độ MEKF tùy chọn](evidence/SPI8_LIVE_BIAS_20270102.md) · Chưa đánh giá giữ bias khi nhiệt độ hoặc bias thật thay đổi. Chưa có dữ liệu GUI mới. Không gộp hai chính sách bias vào cùng nhóm QC và không suy ra yaw tuyệt đối.

[02/01/2027 · Thử bias dư trên PC](evidence/SPI8_BIAS_STUDY_20270102.md) · Giữ bias dư sau VERIFY giảm trôi Y ở cuối hai lượt đủ tĩnh. Độ lệch lớn nhất khi chuyển động chưa giảm nhất quán. Còn rủi ro khi bias thực thay đổi theo thời gian. Chưa xử lý yaw tuyệt đối.

[02/01/2027 · Ba phiên gá cứng](evidence/SPI8_CS3_RIGID_TRIPLET_20270102.md) · Sau hạ, yaw các node trôi khác nhau khi MEKF trừ bias dư Z dù gyro sau FIT gần 0. N7 dịch về Y âm ngay trong curve.jsonl. Chưa xác định hết nguyên nhân trong pha chuyển động.

[02/01/2027 · Gá cứng CS3 lượt 1](evidence/SPI8_CS3_RIGID_01_20270102.md) · Dùng lời nhắc flexible, hạ muộn. Khi gần đứng ở 166–181 s, gyro N0 và N7 còn vượt ngưỡng tĩnh. Lần sau dùng --rigid-cues và tựa tấm chắc chắn.

[02/01/2027 · Demo CS3 ngang → gần đứng → ngang](evidence/SPI8_CS3_UPRIGHT_20270102.md) · N5 trôi hướng 2,554° trong VERIFY, vẫn dưới 3°. Khoảng vẽ GUI tối đa 437 ms. Chưa đủ tĩnh ở cả ba khoảng kiểm gá cứng.

[02/01/2027 · Demo CS3 dừng ở FIT](evidence/SPI8_CS3_FIT_FAIL_20270102.md) · Dải gần đứng ngay khi bắt đầu. Dao động gyro làm dừng phân tích ở giây 65. Xem trước chống rung chưa thể hoạt động trước khi khởi tạo.

[02/01/2027 · Demo CS3 PASS lần hai](evidence/SPI8_CS3_PASS_02_20270102.md) · Lần vẽ cách nhau tối đa 406 ms dù đầu ra 3D liên tục. N7 Y đạt 54,32°/s ở giây 184,42 khi cần giữ yên. Chưa có điều kiện chấm hồi vị.

[02/01/2027 · Demo CS3 tiếp theo](evidence/SPI8_CS3_PASS_20270102.md) đạt tốc độ vẽ trung bình nhưng có khoảng 328 ms giữa hai lần vẽ. Khoảng lớn nhất giữa các khung 3D là 30,230 ms. Cần phân biệt hai đại lượng. Chờ kiểm cửa sổ cuối sau khi hạ dải sớm hơn.

[Demo CS3 ngày 02/01/2027](evidence/SPI8_CS3_LIVE_20270102.md) có khoảng trống 595,046 ms do ngưỡng hình học ở N4–N5, kèm N6–N7 ở một phần khung. Sau đó gyro Y N7 và N3 bão hòa. Chưa thể quy toàn bộ lỗi cho một lần xê dịch gần cuối.

## 01/01/2027 · Gyro chạm biên khi hồi vị

[Demo CS3](evidence/SPI8_CS3_SHOCK_20270101.md) có 13 hàng bão hòa tại giây 182 và 186. Dữ liệu truyền đủ. Chưa xác định chính xác tác động cơ học. Bắt đầu hạ dải sớm, đỡ trọng lượng trước khi rút hộp kê. `--shock-preview` chỉ hỗ trợ quan sát, có trễ do làm mượt và có thể tích lũy sai số hướng sau khi bão hòa. Đánh giá định lượng vẫn cần lượt không bão hòa.

## 01/01/2027 · INIT N0, CS3

Tùng báo lỗi đi theo cụm dây N0 khi đổi chéo sang N1; cụm dây N1 cắm N0 khởi tạo được. Đây là quan sát người dùng, chưa có raw, chưa xác định dây nào. `init_failed` của RUN8/MOUNT8 gộp driver, configure và readback. Chế độ DIAG8 mới tách mã trả về và các byte nhận thực tế cho đủ 8 node, không sửa hành vi dừng sớm của các phiên thu. CHIP_ID 0x00/0xFF/khác 0x24 không tự chứng minh đứt/lỏng dây MISO, MOSI, CS, SCK hoặc mất nguồn; 0x24 cũng chưa bảo đảm nạp cấu hình thành công. Nạp lại env CS3 để sử dụng DIAG8; chưa đo thật, không đổi chân hoặc tháo dây khi cấp nguồn.


## 31/12/2026 · Giới hạn sau cập nhật

- **N0** — Tùng báo đã sửa dây và cải thiện gá. Chưa có log sau sửa. Không xác định GPIO4 hỏng, không chuyển CS theo hướng dẫn cũ. Giữ chân và firmware đang chạy.
- **Hiển thị** — Live 27/12 chỉ 68 frame/60 s, FAIL. Đã bổ sung p95/max khoảng hai lần vẽ khác frame. Replay, tốc độ sinh khung, lag read-clock và khoảng vẽ không đo p95 đọc đến hiển thị. Chưa kiểm Fast GUI live, chưa đạt đủ S13.
- **Kiểm sau thu** — Công cụ mới dùng demo 190 s. Log cũ không có đủ hash đầu ra và cột chẩn đoán. Khi cần, phát lại riêng với layout và hiệu chuẩn nguồn. Thiếu raw, lỗi, thiếu cửa sổ, thiếu node hoặc chuyển động trong cửa sổ tĩnh sẽ chặn hồi vị. Cần mốc thao tác thực để tách pha.
- **Hình học** — N0 làm gốc, sai hướng N0 có thể ảnh hưởng cả hệ trục và tiếp tuyến đầu. Chưa có sai lệch N0 thật, chuẩn đứng, tọa độ độc lập, thử lặp ba lượt hoặc chuẩn cơ thể. Không fit bằng số đo thước cũ. Tiếp tục gá cứng, thẳng/C/S, rồi mô hình mềm. Không tự zero lưng. Nếu 60 s thiếu thời gian chuyển, ghi mức thiếu trước khi cân nhắc đổi lịch.

[Biên bản PC và replay](evidence/B5_4_DEMO_QC_20261231.md) · [Checklist](../Tung/Tung_26_Checklist_2_ngay.md) · [Lệnh đo](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — thử CS N0 GPIO3 (USER DECISION / CODE-HOST):** Theo yêu cầu Tung, thử riêng N0 CS GPIO3 thay GPIO4 đang `init_failed`; không thay module, ID, dây khác, cấu hình IMU, MEKF/CF, gate hay raw lịch sử. Mapping thử 3/8/6/7/15/16/17/18; MISO10/MOSI11/SCK12. Build `esp32s3_spi_eight_session_cs3` và chọn `--n0-cs3` khi capture/mount/angle/workflow (CS4 mặc định và CS9 dự phòng giữ nguyên). GPIO3 là strapping cho JTAG (xem [Espressif](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/jtag-debugging/configure-other-jtag.html)); không sửa eFuse. Tắt nguồn rồi chuyển dây, kiểm 3 lần MOUNT8 N0 sau các cold boot, rồi RUN8 30 s đủ 8; chưa có số liệu thật hoặc ESP32 build/upload. Chỉ khi cùng bộ module/ID/gá/hướng mới khai `--same-physical-nodes` để tái dùng offset hiệu chuẩn CS4; bias vẫn fit/verify trong phiên. 220 host tests PASS, 0 skip; CS3 MOUNT8 N0 và RUN8, ID khác nhau, kiểm map và binary/CSV/report replay; không chứng minh ổn định vật lý. Kết quả init_failed trước START chỉ ghi map mà host yêu cầu, không xác thực firmware. Chưa kết luận GPIO4 hỏng; nếu thử CS3 không ổn, quay lại dây và firmware CS4. Hướng dẫn ở Tung/Tung_25_Thu_CS_N0_GPIO3.md.

**30/12 — N0 tái diễn init_failed (USER TERMINAL/REPORTED):** `data/check_n0_20261230_130640/report.json` được dán vào chat: MOUNT8 N0, CS GPIO4, requested 30s, 1 packet END init_failed node0, start_mcu_us null, duration0, toàn bộ counts0; chưa nhận 3 file raw để audit. Tung báo chỉ N0 FAIL, N1..N7 qua kiểm riêng (USER-REPORTED, chưa audit từng raw). Không kết luận GPIO4/chip hỏng; N0 đã có 60s và 600s đọc thật ở phiên trước, nghi tiếp xúc gián đoạn tại module/dây CS/nguồn/nhánh SPI; cũng không loại trừ tương tác bus. Tắt USB trước chỉnh dây, thay/reseat CS4 trước, kiểm nguồn/GND/MISO10/MOSI11/SCK12 tại N0, test 30s thư mục mới. Nếu vẫn FAIL, đổi chéo CS N0/N1 khi tắt điện, test lại logic N0/N1, khôi phục đúng mapping trước demo/cal. Không nạp firmware khác hoặc thay bias/offset, giữ bản ghi FAIL. Hoãn fast-demo chỉ tới khi N0 phục hồi và đủ 8 node kết nối; không cần lặp bài angle thủ công.

**30/12 — Tung chốt ưu tiên phát triển demo (USER DECISION):** tạm hoãn đối chứng góc thủ công ±X/±Y và nghiệm thu S09/S12 định lượng đến khi có chuẩn ngoài phù hợp. Giữ nguyên các raw, mốc và verdict PARTIAL/FAIL; không kết luận MEKF accuracy bằng dữ liệu thước thiếu chuẩn. Không yêu cầu lặp −X ngay. Ưu tiên đường cong 3D realtime và ổn định: GUI live cũ 68/60s (1,13Hz), replay 2.296/2.296 frame @38,27Hz (không phải live); bổ sung Tk canvas `--fast-gui` trên cùng pipeline/RUN8/MEKF/CF, giữ gate freshness và render ≥20/s, không nới QC. `--bundled-accel-cal` dùng đúng snapshot offset-only đã xác minh nếu cùng bộ module/ID/hướng gá; layout thật vẫn phải khai đúng. HOST: 219/219 tests PASS, 0 skip (6 test mới); 2.296 frame thật của replay cũ qua projection/freshness, không test GUI màn hình thật/ESP32 mới, chưa đo Hz hoặc latency end-to-end. Mục tiêu tiếp giữ N0 cố định, thẳng→C/S/3D nhẹ trên dải mềm gá chắc (nếu còn tấm cứng chỉ demo tấm thẳng, không ép cong); xem [hướng dẫn](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — bổ sung USER-REPORTED (không thay marker):** Tung gửi ảnh terminal tại chiều cao kê tương ứng mốc −23° đã đo trước, nghi đọc bằng mắt sai do không có dụng cụ chuyên dụng; 8 giá trị X trong ảnh −23,83/−24,19/−24,22/−24,02/−23,90/−23,93/−23,62/−23,74°, mean −23,93125°, range 0,60°. Không có raw/timestamp/chuẩn độc lập của ảnh, không dùng IMU làm truth, không tự sửa −23° thành −24°. Tung còn báo vật nặng khi nghiêng bị rơi/trượt về hướng ngược; khả năng tạo xung ở gá nhưng chưa xác nhận trùng t203s. Ưu tiên cố định vật nặng riêng, neo dây, chặn/trợ đỡ gá để không trượt, đo thước ngay sau khi gá ổn định và đọc vuông góc; nếu dùng H/L cần phân biệt cạnh nghiêng/chiều ngang. Giữ verdict FAIL và lặp −X. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — −X phiên 02 (AUDITED / RAW QC FAIL, saturation):** 480.738 mẫu/600,000650s, 59.210 gói CRC/seq đúng, raw/CSV/report/hash khớp, END đầy đủ; no_saturated_rows false (9 hàng tại t202,909–203,052s; N1/N3/N4/N5/N7, 7 gyro Y và 2 accel Z raw chạm +32767). Không có MEKF/CF score vì replay chuẩn từ chối source FAIL. Chẩn đoán riêng FIT/VERIFY tĩnh 8/8 đạt, residual max0,003201°/s. Mốc thước 0/−13/−23°, accel offset-only mean X −0,534/−14,892/−23,701°; 0 và −13 đủ stillness, RMSE accel chẩn đoán 0,637/1,908°; −23 N4 gyro SD0,15227>0,15 (loại mốc nếu chấm). Không ghi thành MEKF/accuracy PASS hoặc fit k. Chưa rõ nguyên nhân xung, không có 0° cuối/đủ 3 mức âm. Đo lại −X chuyển chậm/chống trượt và không chạm khi giữ; giữ toàn bộ raw FAIL. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — mount-static 60 s (AUDITED / TRANSPORT PASS):** 48.074 records/60,000650 s, 5.925 CRC/seq đúng, END đầy đủ, 7/7 gate PASS; N0 đọc 6.083 records, 8/8 98,97–101,54 Hz, max gap 13,289 ms, 0 gap >15 ms/saturation. Sau t5 mean tilt 0,150–0,691°, SD cửa sổ 0,005–0,017°, max tilt 0,704° N4; max pair N2/N4 1,147°. N7 19 MOVE t4,61–16,00 s do gyro SD>0,15°/s (max 0,416); từ 16,26–59,97 s cả 8 LEVEL liên tục. Offset-only, không MEKF/zero/k; ngưỡng thao tác, chưa accuracy hoặc nghiệm thu gá. Kiểm neo dây N7/7 khoảng chuẩn, tiếp tục ±X/Y; A/B và 3 reboot vẫn mở. Không đổi code/firmware. [Bằng chứng](evidence/B5_4_MOUNT_STATIC_60S_REVIEW.md).

**30/12 — mount-live thật (AUDITED / DIAGNOSTIC, OPERATOR_STOP):** 71.287 mẫu/88,970515 s; 8.776 gói hoàn chỉnh CRC/seq đúng, 1 byte COBS dở khi dừng, không END; 8/8 node 98,97–101,54 reads/s (N0 9.020 mẫu, hồi phục đọc); max gap 13,298 ms, 0 gap >15 ms/saturation. Raw failed do cancelled by operator, không transport PASS. 14 bảng cuối t=85,27–88,71 s đều 8/8 LEVEL; mean tilt 0,274–0,680°, max 0,688° N4; max pair ở bảng cuối 1,119° N2/N4. N7 MOVE tại ~83,68–85,01 s. Offset-only, không MEKF/zero/k; chưa có chuẩn ngang/ảnh gá/khoảng cách mới và A/B đồng điều kiện; chưa nghiệm thu cơ khí/góc/độ trễ. N0 init_failed trước đó, Tung báo dây lỏng; chưa xác định dây nào, không kết luận GPIO4 hỏng. Bước kế giữ yên 60 s trên mặt chuẩn, kiểm dây/7 khoảng, lặp 3 lần khởi động, sau đó ±X/Y. [Bằng chứng](evidence/B5_4_MOUNT_LIVE_01_REVIEW.md).

**30/12 — công cụ chỉnh gá realtime (CODE/HOST tại mốc triển khai ban đầu).** `spi8_mount_live.py` dùng RUN8 CS4 hiện có, offset-only đã PASS, không MEKF/zero/FIT130s; gyro raw kiểm stillness 1,5s, bảng terminal nominal 4Hz, X/Y/tilt/dN0 và max pair tilt khi đủ 8 node tĩnh. Target mặc định 1° chỉ là mục tiêu thao tác, không phải acceptance. MOVE/STALE/GAP không coi là số tĩnh đạt; lưu raw/Mount CSV và metadata, Ctrl+C lưu session dừng sớm không transport PASS. 7 test mới và toàn bộ 213 tests PASS/0 skip (local host). Replay raw thật phiên 420s trước qua decoder callback báo N6 tilt≈4,08° (X−3,80°,Y−1,50°) và N5/N7 MOVE lúc t≈312,5s; raw/hash khớp, không phải đo sau sửa gá hay live mới. Gá/neo dây A/B vẫn chưa thực hiện; tắt điện trước khi chỉnh dây/PCB, dùng mặt tựa phẳng, giữ dây có độ chùng. Firmware/filter/offset không đổi. [Hướng dẫn](SPI8_MOUNT_LIVE.md).

**30/12 — cập nhật mục tiêu theo yêu cầu Tung; nguyên nhân nghiêng do dây/gá là USER-REPORTED, chưa kiểm chứng A/B.** Tung quan sát khi dải 8 node được cố định trên tấm phẳng cứng, dây nối kéo/đẩy module khiến từng mặt PCB không hoàn toàn đồng phẳng. Điều này có thể giải thích góc 0° lệch (N6 −3,791°) và rung N5/N7; chưa chứng minh là nguyên nhân duy nhất. Ưu tiên kiểm tra mặt PCB, cố định từng node và neo dây có độ chùng/giảm lực kéo, xác nhận lại thứ tự/hướng gá và 7 khoảng tâm node; đối chiếu lại mốc phẳng + nghiêng trước/sau với cùng góc thước. Không sửa raw, zero tùy tiện, thay offset/k/Q/R hay nới stillness để làm đẹp số. Giữ phiên cũ PARTIAL; chưa có raw mới tại thời điểm đó. Không tháo/chỉnh kết nối khi đang cấp nguồn. Xem [checklist](STATUS.md) và [phiên góc X đầu](evidence/B5_4_ANGLE_X_MANUAL_01_REVIEW.md).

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

SPI-012 vẫn OPEN đối với raw 5ms/ADC sync. Chỉ hướng ước lượng đưa về cùng trục thời gian; chưa biết sai số thời gian lấy mẫu thật.

**27/12 — SPI-012 có bằng chứng thật:** 5 ms raw group không đủ cho demo liên tục: đánh giá khả thi offline timestamp 30 s cho ~0,93 nhóm/s tại 5 ms, diagnostic 10 ms ~38,17 nhóm/s (không phải kết quả demo/ADC sync). Cần căn thời gian quaternion về mốc chung, kiểm hai phía và tuổi dữ liệu, đo lại sai số tham chiếu. Không hạ gate raw 5 ms. Harness_01 mất nguồn do người dùng báo, retest harness_02 PASS.

**27/12 — B5.3 harness_02: PASS (AUDITED), dây/gá cuối.** 24.039 lượt đọc/30,000662 s, 8/8 node 98,977–101,542 lượt/s, p95 gap tối đa 11,292 ms, max gap 13,273 ms, CRC/sequence/count hợp lệ, không rail/zero-counter. N7 VCC–GND trong lúc thu **3,319 V** (user-reported DMM; đạt mục tiêu thiết kế 3,20–3,40 V, chưa đo ripple). [Bằng chứng](evidence/B5_3_SPI8_HARNESS_02_REVIEW.md). Lỗi harness_01 không nguồn đã qua khi cấp đúng nguồn; không cần đổi firmware/GPIO. Bước tiếp: session firmware đã nạp thì giữ nguyên, static60 → identity → endurance600 → accel-cal → layout; chỉ tiếp khi PASS từng bài. Read-time spread nhóm đủ 8 node p95 8,931 ms, max 9,697 ms; không đạt mục tiêu 5 ms, chưa nghiệm thu đồng bộ/dựng curve. Trước demo cần xử lý căn thời gian trên PC có kiểm chứng, giữ nguyên gate 5 ms cho raw group; không tự nới hoặc gọi ADC sync. Các mục trước đây là lịch sử.

**27/12 — cập nhật harness_01:** user xác nhận cắm sai chân nguồn, không có điện áp cấp trong lượt init_failed N0. Không cần đổi firmware/GPIO; giữ FAIL, cấp đúng nguồn và chạy lại harness_02. Chưa có kết quả retest; nguyên nhân do user báo, chưa audit.

**27/12 — B5.3 harness_01 (user terminal, unresolved):** init_failed at N0 before START; no samples. Could be N0 CS/power/connection, common bus contention, or config/readback; insufficient evidence to identify cause. Test N0 vs N1 via existing MOUNT8 `capture_spi_eight.py --node 0/1` (new CLI), same firmware and wiring, then controlled isolation if necessary. See Tung_17. Do not conflate false rate gates with a timing problem.

**21/12 — SPI-017 (orientation):** user reports apparent tilt near 180° in
post-solder electrical screening. Electrical-only gates do not depend on +Z up.
Mechanical mount evaluate and layout v1 currently assume sensor +Z up. If the
final mounting has −Z up, declare signed mounting normal plus tangent and implement/
verify proper rotations before using those scores. No blanket inversion of three
axes. Do not classify a −Z-up board as defective for this orientation alone.

**21/12 — per-box mount screen limits:** SPI-016: gravity tilt combines sensor
offset + base incline + mounting incline; cannot identify mechanical tilt uniquely
or detect static yaw. High tilt prompts check of external reference/physical mount.
Hand cable load not quantified; apparent shift may be whole box motion unless
base confirmed fixed. Box height manual, no inference from IMU.

**20/12 — extended workflow prepared:** 
- SPI-011: protocol v1 counts uint16; session caps at600s and returns count_limit
  before overflow. 60/600s host tested; physical upload/long run pending.
- SPI-012: group skew may exceed 5ms from independent ODR phases even if per-node
  read rate is good. Strict group rejection; diagnostic10ms explicitly fails
  strict spec. No real final harness group distribution yet.
- SPI-013: PC eight-MEKF + Matplotlib may lag. Bounded queue retains raw if
  processing overruns; use replay (binary/CSV/report audit) or record-only.
  Actual GUI rate and MCU→render latency pending; no clock sync or latency claim.
- SPI-014: initial heading depends on correctly aligned physical flat fixture,
  no magnetometer. Wrong mount/soft-tissue motion not corrected by EKF.
- SPI-015: host silence watchdog >2s after START, no auto-reconnect; STOP best effort.
  Eight-node physical fault/recovery test pending. Separate pair probe/legacy30 fallback.
[Operator debug](../Tung/Tung_17_Debug_va_backup_SPI8.md).

**SPI-009 cập nhật — xử lý trên bo trắng đã có dữ liệu:** TX buffer 2048 làm
mean UART write còn42,67 µs,max 50 µs; nhịp98,97–101,54/s,gap ≤13,297 ms.
[Biên bản](evidence/B5_2_2_SPI8_TXBUF_REVIEW.md). Không còn giữ lỗi “chưa có capture sau sửa” như trạng thái
hiện hành. Chưa kiểm dây/gá cuối,10 phút,nguồn tải hoặc deliverylatency.
N5 norm≈0,98479g giữ nguyên để đánh giá offset/scale sau.

**SPI-009 — timing đã có bằng chứng:** Serial.write mean5,395 ms,max 9,417 ms,
chiếm 46,37%window; không cộng lặp với scan. Thử TX buffer 2048 byte qua setter
trước begin của HardwareSerial (UART0); chưa có kiểm hiệu quả trên bo.
Bản thử không dành cho USB CDC; nếu macroCDC được bật, không bắt đầu thu.
SPI-010: văn bản ghi 29summary là lỗi đếm; đúng 28 (24node+4global), codec giữ nguyên.

**B5.2.1:** đã có code profiling và158 host tests, chưa có run thật.
Profiling phải dùng logger mới với --profile; parser cũ từ chối type 4.
Không chạy --profile với firmware cũ (không hiểu PROF8, sẽ chờ START rồi timeout).
Giả thuyết nghẽnUART/SPI/delay chưa được chốt.

## B5.2 — lượt thu thật đã qua kiểm transport, nhịp đọc còn mở

- SPI-006: ba file thật đã đối chiếu 21.946 records; không lỗi CRC/sequence.
  Các giới hạn upload/capture chưa xác nhận ở mốc cũ đã được cập nhật.
  [Biên bản](evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md).
- SPI-007: nhịp đọc 89,47–93,06/s và gap tới 26 ms dù ODR cấu hình 100 Hz.
  Chưa xác định nút thắt; đo thời gian SPI/poll/UART trước khi đổi kiến trúc.
  Gate 80–120/s hiện tại chỉ sàng lọc pilot, không chứng minh 100 mẫu ADC/s.
- SPI-008: N5 norm trung bình 0,98429 g; chưa hiệu chuẩn scale/offset accel.
  Không phải căn cứ đơn độc để kết luận module hỏng.

## B5.2 — lỗi build đã sửa, chờ kiểm trên ESP32

- SPI-004: log người dùng xác nhận `TX is ambiguous` ở dòng 213 trên
  esp32s3_spi_eight. Enum TX đụng hằng chân TX của Arduino. Đổi thành
  TX_ERROR, giữ wire reason 5 và thêm TX toàn cục vào stub để kiểm hồi quy.
  154 host tests đạt; build/upload ESP32 sau sửa chưa xác nhận.
- SPI-005: spi8_static_01 chưa nhận START, report 0 packet và CSV 0 hàng;
  người dùng báo binary trống. Không ghi thành hỏng tám node. Làm build/upload
  thành công trước, thu vào thư mục mới và đối chiếu lại kết quả.

## Hiện tại — B5.1

- SPI-001: tám module đã qua kiểm riêng. Firmware hai CS đã kiểm host, và log
  máy người dùng báo Upload đạt 17/12. Cặp 02 đạt đọc và bias tĩnh; chưa thực hiện bài
  xoay riêng: lượt tĩnh giữ yên, [lượt chuyển động](evidence/B5_1_SPI_PAIR_02_MOTION_REVIEW.md)
  xoay chung bo nên hai node cùng phản ứng như mong đợi. Cần thử với hai module tách rời.
- SPI-002: pilot cặp dùng ASCII ở 250000 baud (13/46/57 đã thu thật), chưa CRC. Kiểm thiếu dòng bằng seq/tổng của MCU
  không xác nhận không lỗi bit hoặc không mất mẫu bên trong IMU.
- SPI-003: ba chân SPI chung GPIO10–12; tám CS GPIO4/8/6/7/15/16/17/18 đã đưa vào bài cặp V3; GPIO8 cho N1 đã đọc được ở cặp 13. Chưa kiểm nguồn đủ tải,
  VDDIO/harness cuối. Nếu xoay kéo cả hai hoặc yếu quá, motion gate có thể không đạt
  dù cả hai đọc được; giữ file và xem bias, đọc, xoay theo từng hạng mục.
- STATE-001: hướng dẫn/code/host không thay thế thao tác thật. Xác nhận thao tác
  không tự chứng minh PASS; ghi theo loại bằng chứng.

| ID | Trạng thái | Nội dung / xử lý |
|---|---|---|
| FW-001 | Đã sửa trongV2 | V1uint64timeout sau1gói; dùng post-I/O time+guard, có regression. [Chi tiết](archive/V2_TIMEOUT_FIX.md) |
| TIM-001 | Còn mở | SDreadinterval≈319…320µs; mốc200µs là mục tiêu kỹ thuật cũ, không phải IEEE; chưa xác định nguồn jitter |
| SRC-001 | Đã phân loại ở02 | 93blockCOBSreject trướcREADY;0trong run. Giữ raw, chưa xác định chính xác nguồn byteboot |
| CTRL-001 | Giới hạn thiết kế | ESP→PCpacket CRC; commandASCII PC→ESP chưaCRC hai chiều |
| META-001 | Giới hạn | Boot/source flags không phải UID/xác thực; config/session/boot phải khớp trước chuyển đơn vị |
| TIME-001 | Giới hạn | t_read là read-begin, sensor counter chưa chứng minh ADCtimestamp hay đồng bộ8node |
| CAL-001 | Chưa làm | Accel scale/misalignment/temp chưa hiệu chuẩn đầy đủ; bias theo phiên không loại hết drift |
| AHRS-001 | Một phần | Complementary/live CRC giữ nguyên; EKF offline B4.8 đã có. Chưa live EKF/latency/angletruth, yaw sáu trục chưa chuẩn tuyệt đối |
| EKF-001 | Giới hạn mô hình | False gravity thay đổi chậm dù norm=1 g có thể qua mọi gate; EKF kém complementary trong ca mô phỏng này |
| EKF-002 | Một phần | Gain chiếu để tránh hiệu chỉnh trực tiếp quanh trọng lực; chưa chứng minh covariance consistency/observability đầy đủ hoặc yaw tốt hơn baseline trên chuyển động thật |
| EKF-003 | Chưa kiểm | Noise defaults chưa hiệu chuẩn/Allan, phase lag định lượng/live EKF/8 SPI thật chưa kiểm; covariance không phải confidence interval đã xác nhận |
| HW-001 | Đã thử riêng | Đủ tám module đã thử riêng; chưa xác nhận nguồn dưới tải và bus/tám CS thật cùng lúc |
| REF-001 | Chưa chấm accuracy thật | Chưa có chuẩn góc/curve độc lập và bất định; IEEE2700 mới đọc scope công khai, không tuyên bố tuân thủ hoặc gán ngưỡng pilot thành IEEE |
| GEO-001 | Giới hạn | Curve cần khoảng cách/hướnggá/heading chung; spline đẹp hoặcKalman không tự bù xôdịch da/gá |
| DATA-001 | Giới hạn bằng chứng | Bias/verify chỉ logsummaryCRC, không có raw hai đoạn để tính lại fit/SD |
| CANCEL-001 | Giới hạn V2 đã thấy | Ctrl+C gửi STOP rồi đóng, không chờ run_end/ack. recovery_cancel_01 giữ271frame và98byteEOFfragment; chưa chứng minh firmwareIDLE. Không tính fragment thànhCRCfailuregóihoànchỉnh hoặc số đo |

Không nới gate để ép PASS. Không làm lại phép đo cũ chỉ vì một issue chưa liên quan bài đó.
Xem [nguồn/ý nghĩa tham số](VALIDATION_REFERENCE_POLICY.md). Mốc0,05°/s, 3mm,
age/skew và noise EKF hiện tại có nguồn/phạm vi khác nhau, không phải một bộ chuẩn IEEE.
Fomex đã có nhưng chưa kiểm loại/độ dày, độ rơ, độ võng hoặc khả năng gá trên da.
B4.5.1 Ctrl+C đạt lưu prefix và báo cancelled. B4.5.2 reset đạt phát hiện boot mới,
không ghép CSV. 93 COBSreject của lượt reset nằm ở biên khởi động lại; không là
lỗi CRCtrongprefixđo. B4.5.3 mấtUSB đạt xử lýserialexception/lưu prefix,64byteEOFfragment;
B4.5.4 phiênmớisaucắmlại đã đạt; vẫn chưa xác nhận stale-timeout thực. ChuỗiPermissionError
không tự xác định vấnđềquyềnadmin/GitHub. Bốn tìnhhuống đãchọn đạt không thay
kiểm auto-reconnect/reliabilitydàihạn hoặc ADC/8SPI. Xem RUN_RECOVERY.md và TEST_LOG.md.


B4.6.1 chỉ nhận complete/duration với đủ4file và từ chối Python -O.
Normgate0,9…1,1g không chứng minh đứngyên; chưa có angletruth.
Không biến repeatability hoặc analytic/mockPASS thành accuracy thật.


B4.6.2 live_crc_01 đã kiểm đủ6file thật,GUI user xác nhận; chưa đo latencyGUI hoặc
độbềnWindows dài hạn. Không đổi nhịp100 Hz thành20Hz vì dashboardrefresh20Hz.
Dừng sớm có thể để lại parserqueue chưa thànhCSV; kiểm partial_capture riêng.
Nguồn gốc thật vẫn cần đối chiếu thiết bị; nonsyntheticflag không là xác thực.


REVIEW-001 đã sửa: reviewer cũ không chấp nhận oldlabelpreOPEN và counter24bitwrap.
Chỉ cho phép oldlabel ởready/idle/info trướcOPEN; sauOPEN vẫn chặtsession.
Modulo chỉ cho sensorcounter, không dùng để che lỗi MCUtimestamp/boot/sequence.


B4.7 pipelinehướng đã có; source/calibrationready là khai báo, không xác thực.
5msreadskew/20msage là vídụengineering, chưa chốt bằng8SPIbench.
Bộ8MEASURED chưa có7 khoảngcách/mount/headingthật nên chưa dựngcurve thật.
Giao diện đã kiểm bằng NodeVM và được người dùng xác nhận xem hết, hoạt động ổn;
chưa kiểm render tự động trong trình duyệt.
Chưa kiểm chứng 8 AHRS/SPI thật hoặc độ đúng góc/đường cong; EKF offline được bổ sung ở B4.8.
Hai summary khớp không thay việc kiểm toàn bộ bundle và hình học thực tế.

## B4.7.2 — giới hạn của bộ xử lý 8 node mô phỏng

- `attitude8.py` chỉ nhận SYNTHETIC. Chưa có adapter/capture/QC đa node thật;
  validator một I²C hiện tại không thể dùng nguyên trạng cho 8 node active.
- Dùng complementary baseline; chưa Kalman/EKF, nhiệt, xô dịch gá hoặc mô hình
  gia tốc tịnh tiến. Norm accel gần 1 g không chứng minh đứng yên.
- Căn chỉnh chung trong demo lấy từ mốc ngoài đã biết của mô phỏng. Không suy ra
  heading tuyệt đối bằng 6 trục và không tự đặt ready flags cho đo thật.
- Mất mẫu chặn node cho tới restart tường minh; đổi nguồn/boot/session hoặc lỗi
  thứ tự frame chặn toàn bank. Chưa có tự phục hồi hoặc chính sách bỏ qua mất mẫu.
- Restart chỉ đổi trạng thái bộ lọc; vẫn cần cập nhật epoch và căn chỉnh chung bên
  ngoài. Demo khôi phục dùng tham chiếu mô phỏng đã biết, chưa là quy trình hiệu chuẩn thật.
- Ngưỡng lỗi 0,5°/3 mm áp dụng riêng mô phỏng lý tưởng và hình học rời rạc.
  Chưa đánh giá bộ lọc khi có gia tốc tịnh tiến mạnh hoặc sai số đường cong liên tục.
- Giao diện B4.7.2 đã kiểm NodeVM, chưa được người dùng xác nhận trên Windows.
  Bias 6 s + verify 6 s chỉ là thời lượng mô phỏng, không đổi các bài phần cứng 60 s.


## Yêu cầu EKF — 09/12/2026

EKF là hạng mục bắt buộc đã chốt với người dùng; từ B4.8 đã có mã/so sánh offline,
129 host tests đạt, 0 skip. Xem [mô hình](EKF_MODEL.md) và [validation](validation/B4_8_EKF_VALIDATION.json).
Các câu “chưa Kalman/EKF” ở mục B4.7.2 mô tả baseline trước B4.8, không có nghĩa
bỏ hạng mục này. 104 tests là mốc baseline cũ; 25 bài B4.8 kiểm phần mới. Xem [PLAN_EKF.md](PLAN_EKF.md).
Không mặc định EKF sẽ tốt hơn trong mọi tình huống; cần đối chiếu cùng dữ liệu,
không tuyên bố hết trôi yaw hoặc bù được xô dịch da/gá chỉ nhờ Kalman.

## BOM/nguồn và báo cáo — 09/12/2026

- Nguồn 3,3 V từ DevKit là phương án đã chọn, chưa phải phép thử đủ tải. Dòng chip
  theo datasheet không bằng dòng module; cần kiểm bo DevKit/module thực và nguồn VDDIO.
- Header/Dupont 2,54 mm là dự kiến; chưa có kích thước cơ khí chuẩn. Không mua trùng
  nhóm đầu đã bấm sẵn và cả bộ tự bấm nếu không cần. Chưa chốt chiều dài dây/gá.
- Mô tả shop “VCC 3,3/5 V” không chứng minh chân tín hiệu chịu 5 V. Không có schematic
  hoặc xác nhận bộ chuyển mức của bo V1.3 chỉ từ ảnh.
- Chưa nhận mẫu LaTeX hoặc biên dịch báo cáo. Agent báo cáo phải phân biệt mã đã có,
  host/mô phỏng, dữ liệu một node đã review, GUI do user xác nhận và kế hoạch.
  Xem [BOM](HARDWARE_BOM.md), [bàn giao](REPORT_HANDOFF.md), [ma trận](REPORT_EVIDENCE_MATRIX.md).



