# Trạng thái — lịch sử từ 19/12/2026

[02/01/2027 · Gá cứng 240 s](evidence/SPI8_RIGID_LONG_20270102.md) · Đã kiểm trên PC. Lượt kế tiếp dùng --rigid-long, chờ dữ liệu trên bo thật.

[02/01/2027 · Phiên giữ bias dư 203047](evidence/SPI8_LIVE_HOLD_02_20270102.md) · Demo PASS 15/15. Độ tĩnh 8/8, 0/8, 0/8. Chưa chấm hồi vị.

[02/01/2027 · Phiên giữ bias dư 200314](evidence/SPI8_LIVE_HOLD_01_20270102.md) · FAIL do một hàng N0 toàn 0 ở giây 186,091. Cần lượt hợp lệ mới.

[02/01/2027 · Chế độ MEKF tùy chọn](evidence/SPI8_LIVE_BIAS_20270102.md) · Có thể chạy demo với --hold-bias-after-verify. Mặc định vẫn cập nhật liên tục. Chờ lượt đo độc lập trên bo và GUI thật.

[02/01/2027 · Thử bias dư trên PC](evidence/SPI8_BIAS_STUDY_20270102.md) · Thử ngoại tuyến, 2/3 lượt đủ điều kiện. Dịch chuyển trung bình N7 khi hồi vị trong hệ N0 giảm từ 13,115 xuống 0,715 mm với phương án giữ bias dư sau VERIFY. Chưa thay bộ lọc khi đo. Cần thử trên dữ liệu mới.

[02/01/2027 · Ba phiên gá cứng](evidence/SPI8_CS3_RIGID_TRIPLET_20270102.md) · Ba demo PASS 14/14. Hai lượt đủ tĩnh để chấm hồi vị. Cả ba có lệch ngang ở cuối dải trong hệ N0. Chưa đủ tĩnh khi dựng.

[02/01/2027 · Gá cứng CS3 lượt 1](evidence/SPI8_CS3_RIGID_01_20270102.md) · **Demo PASS 14/14**. Cả tám node trên một tấm cứng. Đạt tĩnh đầu, còn 11,23° ở khung cuối. Chưa tính hồi vị.

[02/01/2027 · Demo CS3 ngang → gần đứng → ngang](evidence/SPI8_CS3_UPRIGHT_20270102.md) · **PASS 14/14**. FIT và VERIFY 8/8, tín hiệu cho thấy đã dựng lên rồi về ngang. Ba khoảng quy định đều chưa đủ tĩnh để kiểm gá cứng. Tùng xác nhận gá hai đầu N0, N7, để N1–N6 tự do. Giữ PASS demo và chờ bài gá cứng riêng.

[02/01/2027 · Demo CS3 dừng ở FIT](evidence/SPI8_CS3_FIT_FAIL_20270102.md) · **FAIL khi ước lượng bias**. Thu đủ 190 s, chỉ N1 đủ tĩnh. Cần bắt đầu nằm ngang +Z lên và để yên tới lệnh dựng.

[02/01/2027 · Demo CS3 PASS lần hai](evidence/SPI8_CS3_PASS_02_20270102.md) **14/14**. Hai bản raw khác nhau đạt demo. Lượt mới đủ 2.295 khung, GUI 32,28 khung/s, max khoảng vẽ 406 ms. Đủ tĩnh đầu 8/8 và cuối 0/8, chưa chấm hồi vị.

[02/01/2027 · Demo CS3 tiếp theo](evidence/SPI8_CS3_PASS_20270102.md) **PASS 14/14**. Đã đối chiếu 6 tệp, không bão hòa, 2.295/2.295 khung hợp lệ. GUI 1.945 khung đo/60 s, không dùng khung xem trước. Còn khoảng vẽ 328 ms. Chưa đủ tĩnh cuối để chấm hồi vị.

[Demo CS3 ngày 02/01/2027](evidence/SPI8_CS3_LIVE_20270102.md) **FAIL**. Đã kiểm 6 tệp. Có 22 khung hình học bị loại trước 9 lượt bão hòa gyro ở N7/N3. Xem trước hoạt động trên GUI thật, 855 khung vẽ riêng. Chưa đạt độ liên tục hoặc hồi vị.

## 01/01/2027 · CS3, rung lúc hồi vị

Đã đối chiếu [Harness 30 s và Endurance 600 s](evidence/SPI8_CS3_SHOCK_20270101.md) PASS sau khi Tùng báo nối MISO N0 trực tiếp. Demo 190 s FAIL do gyro chạm biên ở N3–N7. Tk đạt 1.804 khung/60 s nhưng thiếu 7,773 s cuối. Giữ nguyên các ngưỡng. Đã có [chế độ PC --shock-preview](../Tung/Tung_24_Demo_3D_realtime_fast.md) và kiểm trên dữ liệu cũ. Chờ thử live trên bàn, 3 lượt độc lập, hồi vị và chuẩn ngoài. Chưa kiểm trên người.

## 01/01/2027 · Chẩn đoán chi tiết INIT cả 8 node (CODE/HOST)

Tùng báo đổi chéo cụm dây N0/N1 thì lỗi đi theo cụm N0, cụm N1 khởi tạo được ở N0 (USER-REPORTED, chưa audit raw). Bổ sung lệnh idle `DIAG8` cho firmware session, gọi cùng API Bosch theo thứ tự cũ nhưng không bỏ qua các node sau khi một node INIT lỗi. Ghi hai lần đọc CHIP_ID trong driver (lần đầu không dùng xác thực, lần hai phải 0x24), mã trả về từng API configure/readback, giá trị load_status và thanh ghi đọc lại khi có. Không thêm giao dịch SPI, không đổi GPIO, tốc độ, ODR, dải đo, MEKF/CF hoặc các gate. RUN8/PROF8/MOUNT8/STOP giữ nguyên giao thức. Chỉ kết luận ở mức khởi tạo; SPI không ACK nên không xác định chính xác dây lỗi từ byte nhận được.

- [x] Chuẩn bị mã và kiểm trên mô phỏng host: node lỗi vẫn trả kết quả, kiểm tiếp đủ N0..N7. 261/261 test PASS, 0 FAIL/SKIP; chưa build/nạp ESP32.
- [ ] Tùng pull, nạp lại đúng env `esp32s3_spi_eight_session_cs3`, chạy `check_spi8_init_detail.py` và gửi report.json + serial.bin.
- [ ] Sau khi đủ tám node INIT, chạy bài 5 s và harness30; chưa có bằng chứng phần cứng mới.

[Hướng dẫn](../Tung/Tung_24_Demo_3D_realtime_fast.md#01012027--chẩn-đoán-chi-tiết-tất-cả-node).


## 01/01/2027 · Kiểm nhanh khởi tạo CS3 (CODE/HOST)

Tùng báo `harness_cs3_02` FAIL ngay lúc khởi tạo N0, END `init_failed`, 0 mẫu (terminal do Tùng cung cấp, chưa audit raw). Tùng xác nhận đang dùng CS3. Không suy ra GPIO hỏng. Bổ sung `check_spi8_init.py` gọi MOUNT8 từng node và STOP sau khoảng 5 s kể từ START đã kiểm mapping. Báo INIT riêng với READ 5s, tiếp tục nếu node trả END init_failed hợp lệ. Không nạp lại hay đổi chân. Chờ kết quả `summary.json` và log từng node trước khi quay lại harness30.

## 31/12/2026 · Tiến độ hai ngày

**Ưu tiên hiện tại** — Tùng xác nhận đã sửa dây N0 và cải thiện cơ khí. Giữ firmware và CS thực tế. Các phương án đổi chân ngày 30/12 trở về trước là lịch sử. Chưa có log mới. Chạy harness 30 s, đo lại layout và khởi động độc lập ba lượt demo 190 s.

- [x] PC trên nền eff5d62 đã ghép kiểm đầu, giữa, cuối phiên, chẩn đoán MEKF, khoảng cập nhật GUI, công cụ offline, thống kê hồi vị, ảnh hưởng N0, bài gá cứng và đối chiếu chuẩn. 249 unit test và 7 bài tích hợp mô phỏng đạt.
- [x] Đã kiểm replay 27/12. 2.296 khung hợp lệ, max gap cả hai biên 31,210 ms. Live gốc FAIL GUI. Chưa có xác nhận hai cửa sổ cùng gá.
- [ ] Chờ log mới, S11, S13, S14 và điện áp dưới tải. Kiểm cả lỗi khi có sự cố.
- [ ] Chờ gá cứng và chuẩn ngoài cho hồi vị, so CF/MEKF, S09/S12, đặt lại từng hình. Không tự zero hình dạng lưng. Mô mềm, đánh giá an toàn và duyệt phù hợp còn mở trước thử người.

[Biên bản PC và replay](evidence/B5_4_DEMO_QC_20261231.md) · [Checklist](../Tung/Tung_26_Checklist_2_ngay.md) · [Lệnh đo](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — thử CS N0 GPIO3 (USER DECISION / CODE-HOST):** Theo yêu cầu Tung, thử riêng N0 CS GPIO3 thay GPIO4 đang `init_failed`; không thay module, ID, dây khác, cấu hình IMU, MEKF/CF, gate hay raw lịch sử. Mapping thử 3/8/6/7/15/16/17/18; MISO10/MOSI11/SCK12. Build `esp32s3_spi_eight_session_cs3` và chọn `--n0-cs3` khi capture/mount/angle/workflow (CS4 mặc định và CS9 dự phòng giữ nguyên). GPIO3 là strapping cho JTAG (xem [Espressif](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/jtag-debugging/configure-other-jtag.html)); không sửa eFuse. Tắt nguồn rồi chuyển dây, kiểm 3 lần MOUNT8 N0 sau các cold boot, rồi RUN8 30 s đủ 8; chưa có số liệu thật hoặc ESP32 build/upload. Chỉ khi cùng bộ module/ID/gá/hướng mới khai `--same-physical-nodes` để tái dùng offset hiệu chuẩn CS4; bias vẫn fit/verify trong phiên. 220 host tests PASS, 0 skip; CS3 MOUNT8 N0 và RUN8, ID khác nhau, kiểm map và binary/CSV/report replay; không chứng minh ổn định vật lý. Kết quả init_failed trước START chỉ ghi map mà host yêu cầu, không xác thực firmware. Chưa kết luận GPIO4 hỏng; nếu thử CS3 không ổn, quay lại dây và firmware CS4. Hướng dẫn ở Tung/Tung_25_Thu_CS_N0_GPIO3.md.

**30/12 — N0 tái diễn init_failed (USER TERMINAL/REPORTED):** `data/check_n0_20261230_130640/report.json` được dán vào chat: MOUNT8 N0, CS GPIO4, requested 30s, 1 packet END init_failed node0, start_mcu_us null, duration0, toàn bộ counts0; chưa nhận 3 file raw để audit. Tung báo chỉ N0 FAIL, N1..N7 qua kiểm riêng (USER-REPORTED, chưa audit từng raw). Không kết luận GPIO4/chip hỏng; N0 đã có 60s và 600s đọc thật ở phiên trước, nghi tiếp xúc gián đoạn tại module/dây CS/nguồn/nhánh SPI; cũng không loại trừ tương tác bus. Tắt USB trước chỉnh dây, thay/reseat CS4 trước, kiểm nguồn/GND/MISO10/MOSI11/SCK12 tại N0, test 30s thư mục mới. Nếu vẫn FAIL, đổi chéo CS N0/N1 khi tắt điện, test lại logic N0/N1, khôi phục đúng mapping trước demo/cal. Không nạp firmware khác hoặc thay bias/offset, giữ bản ghi FAIL. Hoãn fast-demo chỉ tới khi N0 phục hồi và đủ 8 node kết nối; không cần lặp bài angle thủ công.

**30/12 — Tung chốt ưu tiên phát triển demo (USER DECISION):** tạm hoãn đối chứng góc thủ công ±X/±Y và nghiệm thu S09/S12 định lượng đến khi có chuẩn ngoài phù hợp. Giữ nguyên các raw, mốc và verdict PARTIAL/FAIL; không kết luận MEKF accuracy bằng dữ liệu thước thiếu chuẩn. Không yêu cầu lặp −X ngay. Ưu tiên đường cong 3D realtime và ổn định: GUI live cũ 68/60s (1,13Hz), replay 2.296/2.296 frame @38,27Hz (không phải live); bổ sung Tk canvas `--fast-gui` trên cùng pipeline/RUN8/MEKF/CF, giữ gate freshness và render ≥20/s, không nới QC. `--bundled-accel-cal` dùng đúng snapshot offset-only đã xác minh nếu cùng bộ module/ID/hướng gá; layout thật vẫn phải khai đúng. HOST: 219/219 tests PASS, 0 skip (6 test mới); 2.296 frame thật của replay cũ qua projection/freshness, không test GUI màn hình thật/ESP32 mới, chưa đo Hz hoặc latency end-to-end. Mục tiêu tiếp giữ N0 cố định, thẳng→C/S/3D nhẹ trên dải mềm gá chắc (nếu còn tấm cứng chỉ demo tấm thẳng, không ép cong); xem [hướng dẫn](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — bổ sung USER-REPORTED (không thay marker):** Tung gửi ảnh terminal tại chiều cao kê tương ứng mốc −23° đã đo trước, nghi đọc bằng mắt sai do không có dụng cụ chuyên dụng; 8 giá trị X trong ảnh −23,83/−24,19/−24,22/−24,02/−23,90/−23,93/−23,62/−23,74°, mean −23,93125°, range 0,60°. Không có raw/timestamp/chuẩn độc lập của ảnh, không dùng IMU làm truth, không tự sửa −23° thành −24°. Tung còn báo vật nặng khi nghiêng bị rơi/trượt về hướng ngược; khả năng tạo xung ở gá nhưng chưa xác nhận trùng t203s. Ưu tiên cố định vật nặng riêng, neo dây, chặn/trợ đỡ gá để không trượt, đo thước ngay sau khi gá ổn định và đọc vuông góc; nếu dùng H/L cần phân biệt cạnh nghiêng/chiều ngang. Giữ verdict FAIL và lặp −X. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — −X phiên 02 (AUDITED / RAW QC FAIL, saturation):** 480.738 mẫu/600,000650s, 59.210 gói CRC/seq đúng, raw/CSV/report/hash khớp, END đầy đủ; no_saturated_rows false (9 hàng tại t202,909–203,052s; N1/N3/N4/N5/N7, 7 gyro Y và 2 accel Z raw chạm +32767). Không có MEKF/CF score vì replay chuẩn từ chối source FAIL. Chẩn đoán riêng FIT/VERIFY tĩnh 8/8 đạt, residual max0,003201°/s. Mốc thước 0/−13/−23°, accel offset-only mean X −0,534/−14,892/−23,701°; 0 và −13 đủ stillness, RMSE accel chẩn đoán 0,637/1,908°; −23 N4 gyro SD0,15227>0,15 (loại mốc nếu chấm). Không ghi thành MEKF/accuracy PASS hoặc fit k. Chưa rõ nguyên nhân xung, không có 0° cuối/đủ 3 mức âm. Đo lại −X chuyển chậm/chống trượt và không chạm khi giữ; giữ toàn bộ raw FAIL. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — mount-static 60 s (AUDITED / TRANSPORT PASS):** 48.074 records/60,000650 s, 5.925 CRC/seq đúng, END đầy đủ, 7/7 gate PASS; N0 đọc 6.083 records, 8/8 98,97–101,54 Hz, max gap 13,289 ms, 0 gap >15 ms/saturation. Sau t5 mean tilt 0,150–0,691°, SD cửa sổ 0,005–0,017°, max tilt 0,704° N4; max pair N2/N4 1,147°. N7 19 MOVE t4,61–16,00 s do gyro SD>0,15°/s (max 0,416); từ 16,26–59,97 s cả 8 LEVEL liên tục. Offset-only, không MEKF/zero/k; ngưỡng thao tác, chưa accuracy hoặc nghiệm thu gá. Kiểm neo dây N7/7 khoảng chuẩn, tiếp tục ±X/Y; A/B và 3 reboot vẫn mở. Không đổi code/firmware. [Bằng chứng](evidence/B5_4_MOUNT_STATIC_60S_REVIEW.md).

**30/12 — mount-live thật (AUDITED / DIAGNOSTIC, OPERATOR_STOP):** 71.287 mẫu/88,970515 s; 8.776 gói hoàn chỉnh CRC/seq đúng, 1 byte COBS dở khi dừng, không END; 8/8 node 98,97–101,54 reads/s (N0 9.020 mẫu, hồi phục đọc); max gap 13,298 ms, 0 gap >15 ms/saturation. Raw failed do cancelled by operator, không transport PASS. 14 bảng cuối t=85,27–88,71 s đều 8/8 LEVEL; mean tilt 0,274–0,680°, max 0,688° N4; max pair ở bảng cuối 1,119° N2/N4. N7 MOVE tại ~83,68–85,01 s. Offset-only, không MEKF/zero/k; chưa có chuẩn ngang/ảnh gá/khoảng cách mới và A/B đồng điều kiện; chưa nghiệm thu cơ khí/góc/độ trễ. N0 init_failed trước đó, Tung báo dây lỏng; chưa xác định dây nào, không kết luận GPIO4 hỏng. Bước kế giữ yên 60 s trên mặt chuẩn, kiểm dây/7 khoảng, lặp 3 lần khởi động, sau đó ±X/Y. [Bằng chứng](evidence/B5_4_MOUNT_LIVE_01_REVIEW.md).

**30/12 — công cụ chỉnh gá realtime (CODE/HOST tại mốc triển khai ban đầu).** `spi8_mount_live.py` dùng RUN8 CS4 hiện có, offset-only đã PASS, không MEKF/zero/FIT130s; gyro raw kiểm stillness 1,5s, bảng terminal nominal 4Hz, X/Y/tilt/dN0 và max pair tilt khi đủ 8 node tĩnh. Target mặc định 1° chỉ là mục tiêu thao tác, không phải acceptance. MOVE/STALE/GAP không coi là số tĩnh đạt; lưu raw/Mount CSV và metadata, Ctrl+C lưu session dừng sớm không transport PASS. 7 test mới và toàn bộ 213 tests PASS/0 skip (local host). Replay raw thật phiên 420s trước qua decoder callback báo N6 tilt≈4,08° (X−3,80°,Y−1,50°) và N5/N7 MOVE lúc t≈312,5s; raw/hash khớp, không phải đo sau sửa gá hay live mới. Gá/neo dây A/B vẫn chưa thực hiện; tắt điện trước khi chỉnh dây/PCB, dùng mặt tựa phẳng, giữ dây có độ chùng. Firmware/filter/offset không đổi. [Hướng dẫn](SPI8_MOUNT_LIVE.md).

**30/12 — cập nhật mục tiêu theo yêu cầu Tung; nguyên nhân nghiêng do dây/gá là USER-REPORTED, chưa kiểm chứng A/B.** Tung quan sát khi dải 8 node được cố định trên tấm phẳng cứng, dây nối kéo/đẩy module khiến từng mặt PCB không hoàn toàn đồng phẳng. Điều này có thể giải thích góc 0° lệch (N6 −3,791°) và rung N5/N7; chưa chứng minh là nguyên nhân duy nhất. Ưu tiên kiểm tra mặt PCB, cố định từng node và neo dây có độ chùng/giảm lực kéo, xác nhận lại thứ tự/hướng gá và 7 khoảng tâm node; đối chiếu lại mốc phẳng + nghiêng trước/sau với cùng góc thước. Không sửa raw, zero tùy tiện, thay offset/k/Q/R hay nới stillness để làm đẹp số. Giữ phiên cũ PARTIAL; chưa có raw mới tại thời điểm đó. Không tháo/chỉnh kết nối khi đang cấp nguồn.

## Checklist kỹ thuật và thực nghiệm hiện hành — Tung xác nhận 30/12/2026

Mục tiêu: hoàn thành kiểm chứng hệ 8 BMI270 trước khi đánh giá khả năng đo trên bề mặt mềm/người. Đây là **kế hoạch**, không phải kết quả nghiệm thu. Chỉ tick khi có log/test/raw và đối chứng phù hợp. Các PASS đã kiểm độc lập trước đây (transport 30/60/600 s, offset-only, demo replay) vẫn giữ đúng phạm vi; không yêu cầu lặp lại vô cớ.

### A. Cơ khí và baseline trên gá cứng (ưu tiên hiện tại)
- [ ] **Đánh giá cơ khí, khoảng cách node và ảnh hưởng dây dẫn.** Đã có công cụ host [mount-live](SPI8_MOUNT_LIVE.md), đã audit live thật và phiên 60s transport PASS, 8/8 LEVEL liên tục 43,71s cuối; N7 MOVE đầu phiên; chưa có đối chứng A/B và 7 khoảng mới. USER-REPORTED: dây kéo/đẩy làm PCB nghiêng trên gá. Kiểm mặt PCB thực sự đồng phẳng, cố định riêng từng module, neo dây tránh lực/uốn cục bộ, ghi lại ảnh gá và 7 khoảng tâm node/thước. So sánh trước/sau trên cùng mặt chuẩn; kiểm N6, N5, N7, rồi đánh giá lại cả 8. Không thay bias/offset phần mềm do chưa tách được nguồn sai lệch.
- [x] **Chạy lại toàn bộ unit test** sau bổ sung mount-live: `py -m unittest discover -s tests -v` → 219 PASS, 0 fail/skip (host, 30/12 sau thêm fast GUI; 6 bài GUI mới, 213 cũ). Replay projection 2.296 frame cũ; chưa chạy fast GUI thật. Không thay phép nghiệm thu firmware/phần cứng.
- [ ] **Kiểm chứng góc X/Y** (TẠM HOÃN; phiên đầu 1/2 mốc đủ QC, phiên −X 02 raw FAIL do 9 saturated rows, chỉ chẩn đoán accel): ±X, ±Y với 0° đầu/cuối, ≥3 mức mỗi chiều đọc độc lập, giữ 10 s từng mốc; kiểm RMSE/max/cross-axis và từng node, lặp ≥3 lượt độc lập. Pilot thước chia 1° không tự nhận S09 PASS 7 mốc/3 lượt và bất định ≤0,5°.
- [ ] **Đánh giá độ lặp lại**: lặp cùng tư thế trong phiên, khởi động lại và lắp gá độc lập; so sánh mean/SD, RMSE giữa các lượt và ảnh hưởng remount.
- [ ] **Đánh giá độ trôi dài hạn**: giữ cố định tư thế có tham chiếu trước/sau, thu liên tục trong giới hạn phiên RUN8 (tối đa 600 s) và nếu cần thiết kế capture dài hơn không phá giới hạn counter; phân biệt roll/pitch/yaw, ghi nhiệt/môi trường/nguồn nếu đo được, drift theo thời gian và zero-return. Không suy yaw tuyệt đối từ IMU 6 trục.
- [ ] **Kiểm chứng chuyển động trên gá chuẩn cứng** (mục còn từ kế hoạch trước): quay chậm/nhanh tới góc độc lập, hồi về 0°, lặp; muốn chấm sai số động cần tham chiếu góc/thời gian đồng bộ riêng, không dùng marker tĩnh làm truth cho đoạn di chuyển.
- [ ] **Kiểm chứng hình học 3D**: gá thẳng, C/S có tọa độ 8 node đo độc lập với N0 gốc; dùng RMSE vị trí, max error, endpoint/độ dài/độ cong nếu có chuẩn tương ứng. S12 mặt phẳng ≥3 lượt, RMSE ≤25 mm với uncertainty ≤5 mm; 3D định lượng chỉ khi có tọa độ độc lập 3D, nếu không chỉ demo định tính.
- [ ] **Tối ưu GUI và đo độ trễ**: tách tốc độ xử lý replay/live khỏi số frame vẽ và latency đầu-cuối; đo live thật, S13 ≥20 frame/s và p95 latency ≤150 ms (mục tiêu engineering). Demo replay trước PASS, GUI live trước FAIL; fast-GUI mới CODE/HOST, ưu tiên chạy thật, không coi replay 38 Hz là GUI live.
- [ ] **Các gate kỹ thuật còn mở từ kế hoạch trước**: identity vật lý từng node, nguồn dưới tải bằng DMM (nếu có), raw timing spread S06/độ lệch ADC không được suy từ SLERP, 3 lần khởi động S14 không chỉnh dây/code. Ghi rõ giới hạn nếu phải hoãn.

### B. Đặc tính nhiễu, phương pháp gá và cải tiến MEKF
- [ ] **Phân tích Allan deviation**: thu stationary đủ dài có timebase kiểm tra, xác định khoảng averaging time có dữ liệu đáng tin, phân tích theo trục/node gyro (accelerometer nếu phù hợp), white noise/bias instability nếu đủ căn cứ; không nối giả các phiên hoặc suy thông số thời gian dài từ dữ liệu quá ngắn. Đề xuất Q/R từ dữ liệu thực; giữ baseline cố định làm mốc.
- [ ] **Đánh giá sai lệch do phương pháp gá**: đối chứng cùng tư thế/shape với gá cứng, các phương án neo dây/gắn khác nhau và bề mặt mềm, lặp, đo sai lệch vị trí/góc, SD, ảnh hưởng trượt/xô kéo dây — tách lỗi gá khỏi noise đo.
- [ ] **Thực nghiệm trên mô hình bề mặt mềm**: sau baseline cứng, các vật liệu/mức độ mềm có mô tả và cùng geometry tham chiếu, cùng phương pháp gá/động tác, đo độ lệch/dao động/hysteresis/độ lặp lại; không suy kết quả mô hình thành accuracy cơ thể.
- [ ] **Khảo sát Adaptive MEKF**: giữ MEKF hiện hành (cố định Q/R, gravity gating) làm baseline; khảo sát điều chỉnh R/Q có giới hạn theo tín hiệu thực, validate với động tác và mô mềm, không hứa thuật toán phát hiện/khử toàn bộ artefact mô mềm. Chỉ triển khai khi có bằng chứng và bộ dữ liệu phù hợp.
- [ ] **So sánh hiệu quả giảm nhiễu trước và sau cải tiến**: chạy baseline MEKF, complementary và phương án adaptive trên cùng raw, dùng dữ liệu độc lập để tuning và validation; đối chiếu RMSE/max error, SD khi tĩnh, drift, lag/settling, tỷ lệ gravity update/reject và frame valid; báo cả ca xấu, không chỉ độ mượt. Không thay hệ số để ép PASS.

### C. Đo trên người (chỉ sau điều kiện tiên quyết)
- [ ] **Kiểm tra an toàn và hồ sơ đạo đức**: rà an toàn cơ/điện, gá tiếp xúc da, quy trình thu dữ liệu, đồng thuận, quyền riêng tư và yêu cầu/phê duyệt của trường/đơn vị có thẩm quyền; có thể chuẩn bị hồ sơ song song, nhưng không tiến hành thử trên người khi chưa được chấp thuận thích hợp.
- [ ] **Thử nghiệm trên người sau khi được chấp thuận**: kế hoạch có tham chiếu độc lập, các đối tượng/phương pháp gá và động tác được phê duyệt; đánh giá độ lặp lại, artefact mô mềm và khác biệt giữa người. Không coi góc module gắn da là góc xương/cột sống tuyệt đối hoặc tuyên bố giá trị chẩn đoán lâm sàng khi chưa được kiểm chứng.

**Bước ngay:** chạy demo 3D realtime Fast GUI (xem [hướng dẫn](../Tung/Tung_24_Demo_3D_realtime_fast.md)); cố định vật nặng/neo dây và xác minh layout, nếu gá cứng chỉ demo thẳng. Sau đó đo repeat/zero-return, GUI live, mô mềm và nghiên cứu nhiễu/Adaptive dựa trên dữ liệu. Tạm hoãn kiểm chứng ±X/Y và S09/S12 định lượng chờ reference phù hợp; giữ S14, A/B, an toàn/đạo đức mở. Không tự tuyên bố PASS accuracy hoặc thử người khi chưa được duyệt.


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

**27/12 — B5.3 harness_02: PASS (AUDITED), dây/gá cuối.** 24.039 lượt đọc/30,000662 s, 8/8 node 98,977–101,542 lượt/s, p95 gap tối đa 11,292 ms, max gap 13,273 ms, CRC/sequence/count hợp lệ, không rail/zero-counter. N7 VCC–GND trong lúc thu **3,319 V** (user-reported DMM; đạt mục tiêu thiết kế 3,20–3,40 V, chưa đo ripple). [Bằng chứng](evidence/B5_3_SPI8_HARNESS_02_REVIEW.md). Lỗi harness_01 không nguồn đã qua khi cấp đúng nguồn; không cần đổi firmware/GPIO. Bước tiếp: session firmware đã nạp thì giữ nguyên, static60 → identity → endurance600 → accel-cal → layout; chỉ tiếp khi PASS từng bài. Read-time spread nhóm đủ 8 node p95 8,931 ms, max 9,697 ms; không đạt mục tiêu 5 ms, chưa nghiệm thu đồng bộ/dựng curve. Trước demo cần xử lý căn thời gian trên PC có kiểm chứng, giữ nguyên gate 5 ms cho raw group; không tự nới hoặc gọi ADC sync. Các mục trước đây là lịch sử.

**27/12 — cập nhật harness_01:** user xác nhận cắm sai chân nguồn, không có điện áp cấp trong lượt init_failed N0. Không cần đổi firmware/GPIO; giữ FAIL, cấp đúng nguồn và chạy lại harness_02. Chưa có kết quả retest; nguyên nhân do user báo, chưa audit.

**27/12 B5.3 — USER-REPORTED FAIL:** `data/spi8_harness_01/workflow.json` terminal: `init_failed`, N0, duration 0, all eight counts 0, raw_error null. Valid firmware END before START; no transport/rate/skew conclusion. No raw audit yet, root cause unknown. N0 CS4, MISO10/MOSI11/SCK12. New capture CLI `--node` reuses existing MOUNT8 firmware command to screen N0 vs N1/N7 with wiring unchanged; single-node test 30 s, not eight-node acceptance. Do not change GPIO, baud, ODR or run calibration until full harness passes. [Debug](../Tung/Tung_17_Debug_va_backup_SPI8.md).

**27/12 — báo cáo:** Tung xác nhận bố cục 5 chương (mở đầu, lý thuyết, phần cứng/firmware, thuật toán, thực nghiệm/đánh giá). Tung tự chỉnh template nếu cần; agent báo cáo thực hiện theo bố cục mới và giữ quy tắc trình bày. Không thay đổi trạng thái phép đo hay firmware.

**27/12 — bổ sung theo đề xuất của Tung (CODE/HOST):** Chốt phạm vi bắt buộc: thu tám BMI270 ổn định, gyro bias + accel offset sáu mặt + hướng gá, Complementary và MEKF trên PC, N0-relative yaw (mốc neutral đã xác nhận), tích phân hình thang, đối chứng bằng góc/hình độc lập. Chuyển MEKF lên ESP32 và Hermite là mở rộng nếu còn thời gian sau các bài thật; mag, PCB riêng và mobile để phát triển sau. Mã mới `accel-cal` 365 s gồm hai vòng sáu mặt FIT/VERIFY độc lập, bù offset g cho cả hai bộ lọc khi truyền `--accel-cal`. Thêm thống kê read-time window theo N0 từ CSV, scan firmware profile khi có, không nhận là ADC sync/loss. [Cách đo](../Tung/Tung_22_Hieu_chuan_accel_sau_mat.md). Chưa thực hiện trên dải thật; B5.3 harness vẫn là bước đầu.

**27/12 — USER-REPORTED, hoàn thành lắp ráp dải cuối:** 8 node/dây đã hoàn thành, đế fomex + keo nến + dây vải khó co giãn/Velcro; khoảng cách 6,5 ± 0,1 cm, tổng danh định 45,5 cm. ESP32 3,30 V, node cuối 3,25 V (chênh 0,05 V); đo khi cấp nguồn, chưa thu 8 node. [B5.3 as-built](evidence/B5_3_FINAL_HARNESS_AS_BUILT.md). Chưa có bộ capture dây cuối, số đo từng khoảng tâm chip hoặc nghiệm thu nguồn dưới tải. Chạy harness30 ngay; hướng gá đã xác nhận +Z lên, +Y sensor hướng N0→N7.

**27/12 — quyết định người dùng và CODE/HOST:** người dùng xác nhận đã dán cố định dải, N0 ở khung chậu; N7 là đầu phía trên. Chưa có xác nhận mốc giải phẫu S2/C7 hay báo cáo kiểm hoàn chỉnh. Giữ nguyên NodeID/CS và N0→N7 là chiều tiếp tuyến. Chốt một bus SPI, ODR 100 Hz, không mag, DevKit/module; PCB riêng để phát triển sau. Thêm hệ tọa độ tương đối N0 vào demo và yaw-demo; chế độ yaw-demo 260 s chỉ cập nhật offset đầu ra sau khi xác nhận từng mốc thẳng phẳng thực tế bằng replay, không sửa MEKF/bias, giữ dữ liệu so sánh. Xem [runbook yaw](../Tung/Tung_21_Yaw_khung_chau_N0.md). Kiểm host và mô phỏng, chưa kiểm thực tế hay đạt TN4. Chưa hỗ trợ layout có −Z lên; kiểm đúng pháp tuyến trước khi chạy.

**27/12 — đối chiếu lại nguồn:** [bảng đối chiếu](DOI_CHIEU_NGUON_VA_CHIEU_DAI.md) ghi rõ phần bám đề cương, thay đổi kiến trúc, yêu cầu TN chưa đạt, tham chiếu S2 (hiện code gốc N0), chỉ số Cobb-eq, mục tiêu sync và tùy chọn mag C7/S2. Đây là đề xuất kiểm/kế hoạch, không phải kết quả thực nghiệm mới hoặc thay đổi firmware/QC. Trạng thái vật lý vẫn như các mục 20–21/12 dưới đây.

**21/12 — USER-REPORTED, kiểm điện sau hàn:** một lượt không rõ node có before
179,36°/tĩnh PASS, after 179,55°/tĩnh PASS, cả 3 ACC và 3 GYRO phản hồi True;
script báo đã lưu raw/đóng COM. Lượt trước after tĩnh FAIL. Chưa nhận dòng `KẾT QUẢ`,
raw/report, tên node hoặc hash: chưa chốt PASS transport/tổng hay hoàn thành 8/8.
Hướng cảm biến gần −Z lên; độ lệch biểu kiến so với −Z khoảng 0,64°/0,45°.
Không suy ra độ nghiêng gá. Nếu lắp −Z lên, cần hỗ trợ hướng gá đó trước bài cơ khí/layout
(hiện mặc định +Z lên). Tiếp tục sàng lọc điện từng node khi kết quả tổng PASS.

**21/12 — post-solder electrical screen prepared:** user intends long
headers UP instead of down. New --electrical-only mode on existing session
firmware checks transport, static behavior, response of all six axes, writes
electrical_report.json. No new physical results or soldering completion confirmed.
Mount screen remains separate. See Tung_18.

**21/12 — code/host, tiền kiểm từng hộp (trước B5.3):**
[Tung_18](../Tung/Tung_18_Kiem_ga_tung_node.md) / [SPI8_MOUNT_SCREEN](SPI8_MOUNT_SCREEN.md).
MOUNT8 selects one real CS; verify transport, near-horizontal apparent tilt
and change while holding/releasing cable; operator confirms level plane,
base fixed and visual axes/retention. No firmware upload or finished-box
measurement confirmed. Individual PASS != final harness S06/S09/S12.

## 20/12 — B5.3–B5.6 prepared, no new physical measurement

**CODE/HOST:** [runbook](../Tung/Tung_16_Chay_tuan_tu_he_8_node.md),
[debug](../Tung/Tung_17_Debug_va_backup_SPI8.md), [technical](SPI8_FINAL_WORKFLOW.md).
168 tests passed, 0 skipped (host); full synthetic wire 152,000 records over
190 s replayed and checked against CSV/report; 2,000 valid groups, static fixture,
33.33 groups/s generated, not GUI or physical measurement. Modified CSV refused.
User asked to continue straight through PASS milestones; preserve fail folders.
- [ ] CHƯA THỰC HIỆN: harness30 profile on final wiring; actual power/spacings.
- [ ] CHƯA THỰC HIỆN: session ESP32 build/upload; raw static60 and identity8.
- [ ] CHƯA THỰC HIỆN: 10-min transport + far-node numeric DC.
- [ ] CHƯA THỰC HIỆN: measured layout/physical mounting/heading confirmation.
- [ ] CHƯA THỰC HIỆN: continuous physical 8 bias/verify, live EKF/shape, 3 restart demos.
- [ ] CHƯA THỰC HIỆN: physical angle/shape independent reference and repeated trials;
  recovery/reset/unplug of 8, display latency/calibrated clock and MCU port last.
Only B5.2.2 below has reviewed 8-node real timing after TX buffer. Local workflow PASS
is not independent accuracy or full acceptance. Historical snapshots below.

**B5.2.2 — ĐÃ ĐỐI CHIẾU:** [TX buffer 2048](evidence/B5_2_2_SPI8_TXBUF_REVIEW.md),24.038 records,
2.960 packets,28 metric,0 CRC/seq lỗi. Nhịp98,97–101,54/s,max gap13,297 ms,0 gap >15 ms.
UARTwrite mean42,67 µs/max 50 µs, giảm99,21% mean so với baseline profiling.
**Đã chốt:** xử lý chờUART trên bo trắng trong lượt 30 s.
**Chưa làm:** nghiệm thu60 s/10 phút, dây/gá cuối và nguồn dưới tải tại node xa.
[Bước hiện hành](../Tung/Tung_15_Tach_node_va_kiem_day_cuoi.md); giữ firmware 6736346.

**20/12 — đã audit control/timing:** [sáu file trong ZIP](evidence/B5_2_1_SPI8_TIMING_REVIEW.md)
khớp 22.061/22.018records, không CRC/sequence lỗi. Serial.write chiếm 46,37%
window, max 9,417 ms; sensorburst khoảng0,288 ms. Đây là nút thắt ưu tiên đã đo,
không phải bằng chứng mọi gap chỉ do UART. Số metric đúng là28; văn bản ghi 29 đã sửa.
**Code/host:** thử TX ringbuffer 2048 byte trước Serial.begin,159 tests đạt.
**Chưa thực hiện:** upload/thu thật sau thay đổi; [lệnh lượt mới](../Tung/Tung_14_Thu_TX_buffer_UART.md).
Giữ baud/pinout/config/QC. Không ghi nhịp100 Hz đã đạt.

**B5.2.1 — code/host đã có:** thêm bộ đo thời gian STATUS/sensor/node/scan,
delay/encode/UART; gửi summary sau thu, logger nhận bằng --profile.
158 host tests đạt, 0 skip; host không thay ESP32 build.
**Chưa thực hiện:** upload, hai run control/profile trên bo trắng và audit.
[Lệnh chạy](../Tung/Tung_13_Do_thoi_gian_SPI_UART.md). Chưa nhận nút thắt đã được sửa.

**Thứ tự kiểm đã làm rõ:** giữ tám module trên bo trắng cho lượt chẩn đoán timing
có đối chứng; kế đó chuyển sang dải/dây cuối và kiểm lại trước bias/căn hướng.
Có thể làm đế song song. Chưa có profiling mới hoặc xác nhận đã tách gá;
[giải thích cho Tung](../Tung/Hoi_dap_do_an/README.md).

**Quyết định cập nhật của người dùng:** mạch tự thiết kế chưa debug nên hiện
không sử dụng được; dùng ESP32-S3 DevKit và module BMI270 cho bản demo. Mạch
riêng để phát triển sau, người dùng tự trao đổi với GVHD, không đặt việc đó
thành điều kiện chặn tiến độ hiện tại. Hệ hiện tại không có từ kế; từ kế và
ứng dụng điện thoại để mở rộng. Giữ chuyển EKF lên ESP32 ở cuối lộ trình sau
khi bản PC chạy đúng với tám node thật; chưa có triển khai hoặc đo tài nguyên MCU.

**Việc kế tiếp:** chuẩn bị firmware đo thời gian SPI/poll/UART, giữ raw và so với baseline. Chưa giao người dùng đo lại cho đến khi có mã đã kiểm và lệnh chạy đầy đủ.

**Kế hoạch mới 19/12:** người dùng báo còn một tuần. Lịch làm việc tạm tính
19–25/12, ưu tiên tích hợp8 SPI thật và báo cáo viết song song. Xem
[checklist 7 ngày](../Tung/Tung_10_Checklist_7_ngay_cuoi.md) và
[spec định lượng v1](SYSTEM_REQUIREMENTS.md). Các chỉ tiêuD là đề xuất thiết kế,
chưa là yêu cầu số được GVHDphê duyệt hoặc kết quả đã đạt. Không thay gatecode trong lượt lập kếhoạch.

[Đối chiếu đề cương gốc và kích thước dải mẫu](DOI_CHIEU_NGUON_VA_CHIEU_DAI.md):
ước lượng 45,5 cm từ tâm N0 đến tâm N7; chưa đưa vào cấu hình đo thật.

## Hiện hành: B5.2 — đã thu tám SPI, cần cải thiện nhịp đọc

- [x] LOG NGƯỜI DÙNG: tám BMI270 cùng cắm; từng CS GPIO4/8/6/7/15/16/17/18 qua
  khởi tạo và đọc lại; tổng **8 OK, 0 FAIL**. Probe duyệt tuần tự.
- [x] NGƯỜI DÙNG XÁC NHẬN: đo 3V3–GND trên bo không thấy sụt áp trong tiền kiểm.
  Chưa có số điện áp dưới tải thu liên tục hoặc đo xung nguồn.
- [x] CODE + HOST: env `esp32s3_spi_eight` và logger CRC, UART 250000, thu tĩnh
  30 giây; [mô tả kiểm](SPI_EIGHT_PILOT.md).
- [x] ĐÃ ĐỐI CHIẾU LỖI: người dùng đã thử capture (0 packet/CSV chỉ header) và
  gửi log build env tám node FAILED do tên TX trùng chân TX. Đã sửa code và
  kiểm host 154 tests đạt. [Nhật ký](TEST_LOG.md).
- [x] ĐÃ ĐỐI CHIẾU: [lượt thu tám node đầu tiên](evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md),
  21.946 records/30,006652 s; binary–CSV–report khớp, không lỗi CRC/sequence.
  User sửa Reason::TX; chưa có hash source/binary của firmware thực tế.
- [ ] ĐANG MỞ: nhịp đọc 89,47–93,06/s, gap tới 26 ms, chưa đều 100 Hz.
  Bước kế là đo thời gian SPI/poll/UART và tối ưu có đối chứng trước bias tám node.
- [ ] CHƯA THỰC HIỆN: đo nguồn lúc capture, xoay riêng/xác nhận vị trí,
  bias/verify trong cùng phiên tám node, căn gá và đo độ đúng theo chuẩn ngoài.

## B5.1 — kiểm bốn cặp SPI, gộp bias và kiểm phản ứng khi xoay

- [x] USER-DECISION: dùng chân phù hợp với DevKit/module thay vì bám pinout của bo tự thiết kế trong đề cương. Chọn N0+N2, N1+N3, N4+N6 và N5+N7 để thuận tiện đi dây trên bo test.
- [x] USER-DECISION: ưu tiên polling (đọc thanh ghi STATUS qua SPI) cho bài cặp
  và hệ tám node. Giữ polling nếu đạt phép kiểm; INT1 là phương án dự phòng khi
  phép đo chỉ ra giới hạn do polling. Chưa cần dây INT1; để chân dễ tiếp cận.
- [x] CODE + HOST-VERIFIED: đã có env `esp32s3_spi_pair`, logger và bài hai CS; [chi tiết](SPI_PAIR_PILOT.md).
  Bài cặp V3 giữ MISO10/MOSI11/SCK12; bảng CS N0…N7 là GPIO4/8/6/7/15/16/17/18
  theo thứ tự node, tại đầu J1. N1 chuyển sang GPIO8 sau probe GPIO5 FAIL, GPIO7 OK.
  Đã kiểm host và thu cặp 13 qua GPIO8 trên bo thật.
  Trước khi đo cặp sau khi thay sơ đồ, probe các CS cần dùng; `PROBE,ALL`
  dành cho lúc đã gắn đủ tám module. Bốn cặp đã có dữ liệu đọc SPI thật.
- [x] USER LOG 17/12: đã pull V3 tới `c94c2f1`; PlatformIO báo Upload
  `esp32s3_spi_pair SUCCESS` sau 47,52 giây, có dòng reset RTS.
- [x] REVIEWED: UART 250000 thu được đủ ba phiên 13, 46, 57; 35.975 bản ghi
  đối chiếu Serial/CSV/report. Người dùng báo probe các chân đã thử đều OK.
  [Đối chiếu ZIP](evidence/B5_1_SPI_PAIRS_13_46_57_REVIEW.md).
- [x] USER-REPORTED 18/12: đã có đủ dây để lắp và đo tám module.

| Cặp | Đọc thật / CS | Bias và verify thật | Xoay riêng thật | Bằng chứng |
|---|---|---|---|---|
| N0 + N2 | Đạt đọc SPI cả hai lượt | Đạt bias tĩnh cả hai lượt | Cả hai phản ứng khi xoay chung bo; chưa kiểm xoay riêng | [Giữ yên 483de67d](evidence/B5_1_SPI_PAIR_02_STATIC_REVIEW.md), [xoay chung bo dd9775df](evidence/B5_1_SPI_PAIR_02_MOTION_REVIEW.md), đều `review` |
| N1 + N3 | Đạt ở GPIO8/GPIO7, 5.974 / 5.946 bản ghi | Đạt | Chưa thử riêng; cả hai phản ứng khi xoay chung | [Đối chiếu ZIP](evidence/B5_1_SPI_PAIRS_13_46_57_REVIEW.md) |
| N4 + N6 | Đạt, lượt đo lại 5.940 / 6.033 bản ghi | Đạt ở lượt đo lại | Chưa thử riêng; cả hai phản ứng khi xoay chung | [Đối chiếu ZIP và lượt đo lại](evidence/B5_1_SPI_PAIRS_13_46_57_REVIEW.md) |
| N5 + N7 | Đạt, 5.990 / 6.093 bản ghi | Đạt | Chưa thử riêng; cả hai phản ứng khi xoay chung | [Đối chiếu ZIP](evidence/B5_1_SPI_PAIRS_13_46_57_REVIEW.md) |

Bias N0 đo riêng được giữ làm mốc. Chưa có phiên thu CRC trên tám node thật,
chưa căn gá và đánh giá bằng tham chiếu ngoài.

## Bằng chứng lũy kế trước bài hai CS

- [x] USER-REPORTED: có Dupont, đồng hồ; module mới đúng nhãn chân V1.3 đã gửi và
  header đã hàn. Có8 SPI/fomex/DevKit từ trước.
- [x] USER-REPORTED: đã đặt vật tư cho bó dây, chưa xác nhận đã nhận hàng hoặc cấu hình
  chi tiết đơn. Tiếp tục N0 bằng Dupont sẵn có, không cần chờ bó dây hoàn chỉnh.
- [x] User làm rõ: bước chỉ được hướng dẫn mà chưa có file report hoặc lời xác nhận
  đã làm thì **chưa thực hiện**. Chuẩn bị code/host test không thay thao tác của user.
- [x] Nhánh `feat/b5-0-spi-one`: mốc B5.0 đã chuyển build một SPI lên gốc repo. Bỏ project
  I²C khỏi cây hiện hành, giữ qua [mốc I²C](https://github.com/tolaneko24/bmi270_prj/tree/2127a5768230b6bf90e18765c4b6a6a5c214a26f). Giữ Bosch, CRC, EKF.
  Log người dùng gửi trước khi dọn là ảnh firmware env I²C `esp32s3` cũ.
- [x] Kiểm host sau dọn project: xem [TEST_LOG](TEST_LOG.md). SPI compile sketch
  + Bosch C với emulator; CRC replay vector cũ, không build lại I²C.
- [x] [Hướng dẫn Tung_06](../Tung/Tung_06_Test_tung_module_SPI.md) và
  [hồ sơ B5.0](RUN_SPI_ONE_PILOT.md): chân MISO10/MOSI11/SCK12/CS13,
  1 MHz/mode 0, 100 Hz/±4g/±500dps, chờ3s/đo20s, ASCII UART115200 không CRC.
- [x] REVIEWED: N0 SPI v1 đạt chức năng, 2.027 mẫu trong 19,981709 s, 0 lỗi đọc,
  0 raw rail; 3 file khớp. Chân v1: MISO13/MOSI11/SCK12/CS10. [Chi tiết](TEST_LOG.md).
- [x] REVIEWED: N0 SPI v2 đạt chức năng với MISO10/MOSI11/SCK12/CS13.
  Ba file khớp: 2.027 mẫu/19,984710 s, 0 lỗi đọc, 0 raw rail. [Chi tiết](TEST_LOG.md).
- [x] USER-REPORTED: người dùng đo được 3,3 V trên cả tám module BMI270. Chỉ ghi
  số đo nguồn đã báo; chưa xác nhận khả năng cấp nguồn dưới tải khi tám node hoạt động.
- [ ] Kiểm VDDIO nội bộ, nguồn dưới tải và lắp bó dây cuối: chưa xác nhận.
- [x] REVIEWED: N1 SPI v2 đạt chức năng riêng; 3 file khớp, 1.981 mẫu/19,980710 s,
  0 lỗi đọc và 0 raw rail. [Chi tiết](TEST_LOG.md).
- [x] REVIEWED + USER-REPORTED MAPPING: đã đối chiếu đủ N0…N7 trên SPI v2,
  thử riêng từng module; 16.022 bản ghi trong tám lượt, 0 lỗi đọc và 0 raw rail.
  N4–N6 có nhãn đúng. Riêng N7 có `node_id: 3` trong file, gán theo thư mục và
  xác nhận người dùng; giữ nguyên dữ liệu. [Chi tiết](TEST_LOG.md).
- [x] REVIEWED: bias gyro sơ bộ N0 bằng hai lượt riêng v2, mỗi lượt 2.027 mẫu;
  cùng boot, dữ liệu khớp, bù trên PC giảm độ lớn sai lệch trung bình ở cả ba trục.
  [Chi tiết](TEST_LOG.md); chưa xác nhận độ ổn định qua nhiệt/khởi động lại.
- [ ] Bias N1…N7, CRC SPI, hai/tám node đồng thời, nguồn đủ tải, gá/hướng chung:
  **chưa thực hiện**. Không dùng status complete của pilot để nâng thành accuracy PASS.

**Bước tiếp:** [gắn đủ tám module và chạy PROBE,ALL](../Tung/Tung_08_Probe_tam_node.md).
Các bài xoay riêng để sau khi hai module tách gá.
Giữ ba dây bus, đổi hai dây CS đúng chân của từng cặp. Nếu chỉ đấu được một module,
[Tung_06](../Tung/Tung_06_Test_tung_module_SPI.md) là đường dự phòng để đo bias riêng;
không yêu cầu làm cả hai quy trình cho cùng node. Sau cùng đo lại bias trên hệ đã lắp.
Các mục bên dưới là mốc trước, giữ đúng phạm vi bằng chứng tại lúc ghi.

## Bản đọc riêng cho Tung và làm rõ căn cứ kết quả

- [x] User làm rõ không bắt buộc chuẩn IEEE; cần kết quả có phép kiểm/tham chiếu
  độc lập hoặc nguồn kỹ thuật có căn cứ, không tự chọn ngưỡng để nhận là đúng.
- [x] Tạo [Tung/README.md](../Tung/README.md) và năm file ngắn: tiến độ/bước tiếp,
  hiểu hệ thống, đọc HTML EKF, kiểm chứng/lưu dữ liệu, vật tư/đế fomex.
- [x] Ghi quy tắc tự đồng bộ bản đọc cho Tung với tài liệu agent sau update mới;
  đặt tên Tung + nội dung, không sao chép nhật ký kỹ thuật dài vào thư mục này.
- [ ] Trạng thái phần cứng giữ nguyên: 8 module SPI/fomex đã có; AWG chờ, chưa có
  phép thử SPI mới. Dupont/đồng hồ đã được user xác nhận12/12 theo mục hiện hành.

Lần này chỉ tạo/cập nhật tài liệu đọc, không đổi code/QC hoặc ngưỡng, không chạy
phép đo/test runtime. Các kết quả kiểm trước giữ nguyên phạm vi của chúng.

## Mốc mới: đủ tám module, chuẩn bị SPI thật

- [x] USER-REPORTED: đã nhận 8 BMI270 hỗ trợ SPI, có fomex và ESP32-S3 N16R8.
- [ ] Dây AWG đang chờ; chưa có ngày nhận. Dupont/đồng hồ đã xác nhận12/12.
- [ ] Chưa có biên bản CHIP_ID/config/raw qua SPI, nguồn đủ tải hoặc capture8 thật.
- [x] Chốt lại ưu tiên theo [ROADMAP_2026_12.md](ROADMAP_2026_12.md), lịch có điều kiện
  từ 11/12 tới cuối12/giữa01. Đế thử dùng fomex, không bắt mua PETG khi chưa cần.
- [x] Thêm [quy tắc nguồn tham số/kiểm chứng](VALIDATION_REFERENCE_POLICY.md):
  IEEE/datasheet/paper/tham chiếu ngoài tách khỏi ngưỡng pilot. Chưa tuyên bố tuân thủ IEEE.
- [x] Ghi yêu cầu tự cập nhật tài liệu/Git sau mốc mới; bài thử/HTML giải thích từ đầu,
  ngắn, có chuẩn bị/lệnh/thông báo/đơn vị/nguồn chấm và file cần gửi.
- [x] TemplateDATN.zip đã đọc trong phiên; user giữ khung LaTeX, danh mục/chỉnh hình
  thức để sau. Chưa nhập nguồn mẫu vào repo hoặc biên dịch được bản báo cáo.

Ở thời điểm mốc này, bài kế tiếp là thử N0. Xem đầu file cho trạng thái mới.
Các mục phía dưới giữ lịch sử/mức bằng chứng cũ; nhận hàng thay trạng thái
chờ module, không tự đổi status các bài SPI/accuracy thành PASS.

## Cập nhật BOM — dây một màu và phương án đế gá

- [x] Theo lựa chọn mới của người dùng, tín hiệu dùng 28 AWG **một màu trắng**;
  nhãn chữ CLK/MISO/MOSI/CSi + Ni hai đầu, giấy màu bọc băng trong. Nguồn giữ 26 AWG đỏ/đen.
- [x] [BOM](HARDWARE_BOM.md) có yêu cầu cách điện/giữ hai điểm chống xoay, neo dây;
  cập nhật 11/12 ưu tiên fomex sẵn có. PETG là phương án dự phòng, không yêu cầu mua/in.
- [x] So sánh miếng dán y tế/Velcro và phân biệt một/hai mặt keo. Người dùng mới
  dự kiến không gel; chưa có sản phẩm cụ thể. Không đánh dấu độ bám/kích ứng/độ đúng đã kiểm.
- [ ] Đo PCB/chân cắm/lỗ thật và độ dày fomex, chốt chiều cao kê, thử một đế trên bàn/mô hình.
- [ ] Chốt miếng dán theo đúng chỉ định, thử giữ/giảm kéo/chống xoay trước khi dùng đủ tám.

Chiều dài tổng dây/dải và bảy khoảng cách để sau như đã yêu cầu. Chỉ sửa tài liệu,
không thay firmware, code EKF, dữ liệu hoặc số tests. Chi tiết vật liệu/kích thước là
đề xuất mẫu thử, không phải sản phẩm đã được chứng nhận tiếp xúc da hoặc hệ đã lắp.

## Việc vừa hoàn thành và việc đang chờ — B4.8

Nhánh hiện hành `feat/b4-8-ekf`, base `e6f6c87` của B4.7. Các mốc cũ bên dưới
giữ phạm vi bằng chứng riêng; cập nhật này thay các dòng “chưa EKF” của snapshot cũ.

- [x] EKF sai số nhân quaternion sáu trục trên PC, bias còn dư nhân quả và P riêng.
  Gain trọng lực có ràng buộc; [mô hình/công thức](EKF_MODEL.md) ghi đầy đủ.
- [x] Giữ complementary/gyro-only cũ để đối chiếu cùng input/dt/khởi tạo.
- [x] Sáu ca giải tích, mỗi ca 2.001 mẫu/20 s: bias, noise, quay 3D/dt không đều,
  xung gia tốc, false-gravity chậm và bias yaw. Có cả ca EKF kém hơn baseline.
- [x] Tám EKF SYNTHETIC độc lập → guarded curve: 121 frame OK; mất N3 từ chối/0 điểm.
- [x] Hai bộ CRC cũ, mỗi bộ 5.933 N0, đủ bốn file qua reviewer độc lập và adapter;
  không sửa originals, không fit lại bias batch, không tạo chuẩn góc giả.
- [x] 129 host tests đạt, 0 skip: 104 cũ + 25 mới; Jacobian/transition/reset,
  Q/covariance, causal prefix, giới hạn yaw/false-gravity, context và atomic output.
- [x] CLI xuất HTML/PNG/CSV/JSON, cấu hình/backend, bảo vệ ghi đè;
  PNG đã render headless và xem ảnh tham chiếu. [Cách chạy](RUN_EKF_COMPARISON.md).
- [x] Người dùng cho biết đã mở HTML EKF, yêu cầu chuyển phần đọc sang tiếng Việt.
  Đã Việt hóa HTML/PNG, thêm bảng/mục đích/cần quan sát và hướng dẫn sinh lại bản mới.
  So sánh demo và hai capture cũ: toàn bộ CSV/summary JSON/review giữ nguyên từng byte;
  chạy lại 25 tests EKF liên quan đạt, 0 skip. Chưa kiểm render HTML bằng browser
  trong môi trường này vì thiếu binary Chromium; đã kiểm cấu trúc/ảnh nhúng và xem PNG.
- [ ] Chờ người dùng xác nhận bản tiếng Việt và gửi summary; chưa chấm đủ lượt chạy Windows.
- [ ] B4.7.2 preview cũ: vẫn chờ summary/xác nhận của người dùng, không tự đánh dấu.
- [ ] Định lượng latency/phase lag, mô hình nhiễu/covariance consistency và live EKF.
- [ ] SPI 1 → 2 → 8 thật, nguồn/GPIO/gá/heading/khoảng cách và kiểm chuẩn đường cong.

[Validation B4.8](validation/B4_8_EKF_VALIDATION.json). Gain không ràng buộc thử đầu
có thể kéo yaw qua covariance; đã thêm projection và regression. Ca phát triển/hồi quy
không phải đánh giá mù. EKF không giải yaw tuyệt đối/gia tốc tùy ý/xô dịch da.
Trên dữ liệu động thật, yaw có thể khác baseline; không có chuẩn ngoài để chấm accuracy.
Không thay firmware/Bosch/protocol/thu dữ liệu/QC/dependencies hoặc branch cũ.

## Đích và phần cứng

- Đã chốt với giảng viên: **8 BMI270 thật qua SPI**, demo đường cong 3D bề mặt.
- Hiện có đủ 8 BMI270 có SPI và fomex theo xác nhận 11/12; bản runtime đã kiểm vẫn
  là 1 I²C + ESP32-S3 DevKitC-1 N16R8. Chưa kiểm điện/SPI/GPIO trên bộ mới.
- [BOM](HARDWARE_BOM.md): nguồn mục tiêu 3,3 V từ DevKit; chưa kiểm đủ tải.
  Dây 26 AWG đỏ/đen, 28 AWG trắng có nhãn; chiều dài để sau, GPIO/CS chưa chốt.
- Dự kiến nộp cuối12/2026, bảo vệ giữa01/2027; ngày chính thức chưa xác nhận.
- Không tự dùng lại H/L của gá chữ nhật cho bài góc mới; CRC/recovery không cần gá.

## Mốc đã kiểm: B4.4 và bốn tình huống B4.5 đã chọn

| Bài | Kết quả | Phạm vi |
|---|---|---|
| B4.4 crc_i2c_02 | PASS 5933N0/60 s, CRC/read/tx0 trong run | Phiên thường một I²C |
| B4.5.1 Ctrl+C | PASS giữ271N0/2,72884s, cancelled | 98byteEOFfragment; chưa STOPack |
| B4.5.2 reset | PASS giữ2379N0/24,052859s, phát hiện boot mới | CSV không ghépboot;93COBSreject ởbiênreset |
| B4.5.3 rútUSB | PASS giữ5742N0/58,059849s, serialexception | 64byteEOFfragment; không đi đường stale-timeout |
| B4.5.4 mở phiên mới | PASS 5933N0/60,005948s, duration | Session/boot khác lượtUSB, bias/verify mới, không tựreconnect |

B4.5.4 readspan59,996838s,98,871877reads/s;47464CSV/133event/6066góihoànchỉnh.
0 CRC/read/tx/reject/EOFfragment ở toàn bộ bộ file hiện có. CSV/raw/event/metadata/
unit và mọi gateQC được tính/đối chiếu độc lập. N0thật, N1…N7OFFLINE.

Báo cáo: [B4.4](evidence/B4_4_CRC_I2C_02_REPORT.md),
[Ctrl+C](evidence/B4_5_CANCEL_01_REPORT.md),
[reset](evidence/B4_5_RESET_01_REPORT.md),
[USB](evidence/B4_5_UNPLUG_01_REPORT.md),
[resume và tổng kếtB4.5](evidence/B4_5_RESUME_01_REPORT.md).
Tệp đo và báo cáo chi tiết giữ riêng; Git chỉ lưu tổng hợp và công cụ.

## Repo và việc kế

Repo tolaneko24/bmi270_prj. B4.5 ở feat/b4-5-recovery/PR#1draft;
B4.6 ở feat/b4-6-attitude-crc. B4.7 ở feat/b4-7-curve-pipeline từ8cdfaac,
chưa merge main; không đẩy B4.7 vào nhánh B4.6 hoặcPR#1.
Main vẫn giữ baseline b081b186ecf203fc6f3d8fda277822be86ee975c tại lúc chốt kiểm.
B4.6.1 thêm offline Python; B4.6.2 thêm viewerPC và optionalobserver/stop trong
capture_crc.py. Firmware/Bosch/config/protocol/gates/dependencies không đổi ởB4.6.2.

1. PR#1 draft đã mở để review B4.5; chưa merge thay cho người dùng.
2. B4.6.1 đã triển khai: core giữ nguyên baseline toán cũ, adapter kiểm đủ4fileCRC,
   xử lý N0/raw/bias đúng một lần, dùng MCUreadtime, không nối gap/refit/recenter.
   45hosttests khôngskip; parity với5933mẫugyro cũ bitwise, resumeCSV/summary
   chạy lại giống từngbyte. PNGđãrender headless. Xem docs/RUN_ATTITUDE_CRC.md.
   Người dùng đã chạy offline và gửiảnh phùhợp; đây là reportedPCrun/ảnh,
   không phải đối chiếu hashCSV mới trên máy người dùng.
   B4.6.2 live_crc_01 đã kiểm đủ6file:5933N0/47464rawCSV/5933derived, duration
   60,005967s,0 CRC/read/tx/reject/fragment. Live/batch nhấtquán tới precisionCSV.
   User xác nhậnGUIcậpnhật và lưuxong. Counter24bitwrap1, handshakepreOPENcònnhãn
   cũ được phânloại đúng, mọi postOPENevent khớp. 61hosttests khôngskip.
   Không cần đo lại hoặc nạpfirmware. Xem evidence/B4_6_LIVE_CRC_01_REPORT.md.
   requirements_attitude.txt riêng cho NumPy/Matplotlib. Baseline B4.6 không phải EKF;
   backend EKF riêng được bổ sung ở B4.8.
3. SPI đã về theo xác nhận11/12; kiểm1SPI→2SPI→8 SPI theo pinout thật;
   bias/gá/heading chung và đo7 khoảngcách. Chưa kiểm điện, bước chân và GPIO/CS.
   Không tự chuyển firmware hiện tại sang SPI.

## Giới hạn giữ mở

- B4.5 chỉ bốn tình huống một lần mỗi bài. Không phải kiểm mọi lỗi/reliability dài hạn.
- Không có auto-reconnect; user cắm lại rồi chạy script mở phiên mới.
- STOPack sauCtrl+C, stale-timeout phầncứng và fsync/powerlossdurability chưa kiểm.
- ReadintervalSD≈318,462µs ởlive (resume318,613µs), mốc<200µs chưa đạt; chưa quy nguồnjitter.
- Không suy ADCcompleteness, yaw tuyệtđối, đồng bộ8 hoặc độđúngcurve từCRC PASS.
- Bias/verify chỉ có summaryCRC, không có raw để độc lập fit lại. Chưa hiệu chuẩn
  accel scale/misalignment/temp đầy đủ. X/Y trước đây chỉ pilot gá tựlàm.
- EKFoffline đã có ở B4.8, còn live EKF/latency; livecapture/math baseline đãkiểm trênfile thật,
  GUIWindows do user xác nhận, chưa có đo latency độc lập.
  Kalman không tự giải quyết xôdịch da/gá.
- B4.6 đạt tích hợp/tái lập, chưa có angletruth hoặc chứng nhận accuracygóc.
  Các kết quả góc trên file người dùng giữ riêng, không đưa đồ thị/raw/hash đo mới lên Git.


## B4.7.1 — summary đã đối chiếu, user xác nhận giao diện hoạt động

Phục hồi baseline toánB5, thêm hợpđồngorientation8 vàq_WB*q_BS*q_SC.
Gate nguồn/ID/epoch/độmới/readskew/calibration/distance; lỗi trảpoints=[] khônggiữcurve.
12scene/174frameSYNTHETIC,167OK/7từchối cóchủđích; NodeVMđạt.
Người dùng đã xem hết giao diện và xác nhận ổn; cả hai summary khớp từng trường với tham chiếu.
Giao diện do người dùng xác nhận; chưa kiểm render tự động trong trình duyệt hoặc hệ 8 node thật.
Check-one dùng đủ6filelive_crc_01 đãaudit, chọnframecuối, trảthiếuN1…N7,points0;
MEASUREDkhôngđượcmặcdịnh35cm hoặcheading/gáidentity.88hosttests khôngskip.
Chưa có 8 SPI/calibration thật. Schema frame hướng không thay protocol RAW8.
B4.7.1 hoàn tất ở phạm vi phần mềm, kiểm tra thiếu node và xác nhận giao diện; không cần lặp lại.
Bước kế: [chuẩn bị SPI](NEXT_SPI_CHECKLIST.md). Đã có link/ảnh module; cần kiểm
nguồn, bước chân thật và chốt GPIO/CS, rồi triển khai lần lượt 1 → 2 → 8 node.
Hướng gắn, hệ tham chiếu chung và 7 khoảng cách phải xác lập theo gá thực tế;
không dùng H/L bài kê cũ.

## B4.7.2 — xử lý 8 bộ raw mô phỏng trong lúc chờ SPI

Tại mốc B4.7.2 trước khi nhận hàng, chỉ có một BMI270 I²C + ESP32-S3 và người dùng
yêu cầu làm phần mềm trước. Đã thêm bộ lọc host độc lập cho 8 node, dùng lại toán baseline,
không sửa đường chạy I²C thật. Chỉ nhận SYNTHETIC; chưa có adapter dữ liệu 8 SPI thật.

- [x] Raw counts mô phỏng → gói CRC → decode → 8 bộ lọc → curve.
- [x] Bias và verify bằng hai đoạn raw riêng cho từng node; lưu đủ raw mô phỏng.
- [x] Kiểm mất N4, gián đoạn read sequence N2, restart với căn chỉnh cũ bị từ chối.
- [x] Kiểm khôi phục với epoch mới và căn chỉnh ngoài đã biết trong mô phỏng.
- [x] Kiểm đổi nguồn/boot/session/frame sequence/time chặn toàn bank.
- [x] 104 host tests đạt, không skip; 16 bài mới gồm parity từng node với batch,
  quỹ đạo góc giải tích, CRC loss, epoch và NodeVM render gate.
- [ ] Người dùng chạy B4.7.2, mở 5 trường hợp và gửi summary.
- [ ] Hàng SPI/pinout, bus thật, hiệu chuẩn/gá chung và đo 7 khoảng cách thật.

Output tham chiếu: 725 raw frame / 5.800 raw node record, 695 frame hướng để xem;
542 OK, 102 INSUFFICIENT_NODES, 51 CALIBRATION_EPOCH_MISMATCH đúng chủ đích.
30 raw frame đầu của trường hợp căn chỉnh lại được giữ làm prefix thiết lập bộ lọc,
không đưa vào 51 frame preview của trường hợp đó.

Tiếp theo trên PC: [RUN_SYNTHETIC_AHRS8.md](RUN_SYNTHETIC_AHRS8.md).
Mốc phần mềm chưa chứng minh thông lượng SPI, đồng bộ ADC, độ đúng góc/curve thật
hoặc hiệu chuẩn cơ thể. Baseline B4.7.2 không có EKF (backend mới ở B4.8);
giao diện B4.7.2 mới chỉ kiểm tự động bằng NodeVM.
Hai cửa sổ bias 6 s của mô phỏng không thay quy trình phần cứng 60 s + 60 s.
Firmware/Bosch/capture/live một node/dependencies không đổi.


## Chốt phạm vi EKF — 09/12/2026

Theo yêu cầu người dùng, triển khai và đánh giá EKF sáu trục là hạng mục bắt buộc
của đồ án. Lúc chốt 09/12 chưa có mã; B4.8 ngày 10/12 đã triển khai/kiểm offline
theo mục hiện hành đầu file. Tích hợp SPI thật và đánh giá latency vẫn chưa xong.
Giữ bộ complementary hiện có để đối chiếu trên cùng đầu vào. Làm offline trên PC
với mô phỏng có chuẩn và dữ liệu một I²C đã lưu, sau đó kiểm tích hợp nhiều node.
B4.7.2 vẫn chờ summary/xác nhận giao diện từ người dùng; chưa tự đánh dấu đạt.
Xem [kế hoạch EKF](PLAN_EKF.md). Không cần đợi hàng SPI để bắt đầu phần EKF.

## BOM và bàn giao agent báo cáo — 09/12/2026

- [x] Tổng hợp loại dây/màu, đầu cắm, phương án cấp 3V3, vật tư và các mục chưa chốt
  trong [HARDWARE_BOM.md](HARDWARE_BOM.md). Không ghi vật tư đã mua hoặc nguồn đã đạt khi chưa có bằng chứng.
- [x] Nhận diện pinout từ ảnh BMI270 V1.3: hàng chính VCC/GND/MISO/MOSI/SCLK/CS/INT1;
  đây là quan sát ảnh, không phải schematic/kiểm điện trên bo thật.
- [x] Thêm [REPORT_HANDOFF.md](REPORT_HANDOFF.md) và [REPORT_EVIDENCE_MATRIX.md](REPORT_EVIDENCE_MATRIX.md)
  để agent LaTeX biết phần đã đủ căn cứ, mức bằng chứng và phần phải chờ.
- [x] Mẫu LaTeX đã nhận/đọc trong phiên; giữ khung theo yêu cầu mới.
- [ ] Nhập nguồn mẫu vào nhánh báo cáo, khởi tạo/tiếp tục nội dung và biên dịch bản đầu.
- [x] Triển khai/đánh giá EKF offline B4.8; phần live/SPI thật còn mở theo checklist đầu file.
- [ ] Kiểm nguồn, bước chân, SPI thật và gá sau khi nhận module.

Lần cập nhật này chỉ sửa tài liệu, không chạy phép đo mới, không đổi code/firmware
và không tăng số tests. B4.7.2 vẫn chờ summary và xác nhận GUI từ người dùng.

