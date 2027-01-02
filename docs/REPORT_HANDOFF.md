# Bàn giao cho agent báo cáo LaTeX

[02/01/2027 · Gá cứng 240 s](evidence/SPI8_RIGID_LONG_20270102.md) · Chỉ có kết quả PC cho lịch mới. Giữ riêng các lượt 190 s và 240 s.

[02/01/2027 · Phiên giữ bias dư 203047](evidence/SPI8_LIVE_HOLD_02_20270102.md) · Báo riêng demo PASS và kiểm tra tĩnh chưa đạt. Không dùng chênh lệch Y chẩn đoán làm sai số hoặc điểm hồi vị.

[02/01/2027 · Phiên giữ bias dư 200314](evidence/SPI8_LIVE_HOLD_01_20270102.md) · Đã thử giữ bias dư trên bo, phiên FAIL do mẫu N0 bất thường. Loại khỏi thống kê hồi vị và so sánh bộ lọc.

[02/01/2027 · Chế độ MEKF tùy chọn](evidence/SPI8_LIVE_BIAS_20270102.md) · Tách các kết quả phát lại và đo trực tiếp bằng live, source_sha256 và bias_policy. Chưa có số liệu GUI thực dùng giữ bias. Không chuyển mức giảm trên hai bản ghi cũ thành độ chính xác của hệ.

[02/01/2027 · Thử bias dư trên PC](evidence/SPI8_BIAS_STUDY_20270102.md) · Tách riêng phân tích thăm dò và kết quả hệ thống trực tiếp. Với hai lượt đủ tĩnh, N7 trong hệ N0 dịch trung bình 13,115 mm trên MEKF gốc, 1,206 mm trên CF, 0,715 mm khi giữ bias dư sau VERIFY và 1,223 mm khi chỉ trừ FIT. 94,55% là mức giảm dịch chuyển hồi vị trung bình của N7 so với MEKF gốc trong hệ N0 trên chính dữ liệu phát triển. Không diễn giải thành độ chính xác hay kết quả trên người.

[02/01/2027 · Ba phiên gá cứng](evidence/SPI8_CS3_RIGID_TRIPLET_20270102.md) · Hồi vị N7 trong hệ N0 của hai lượt đủ điều kiện lần lượt là 15,33 và 10,90 mm với MEKF, 2,02 và 0,39 mm với CF. Ghi rõ n = 2, chưa có chuẩn ngoài. Lượt 155252 chỉ dùng chẩn đoán.

[02/01/2027 · Gá cứng CS3 lượt 1](evidence/SPI8_CS3_RIGID_01_20270102.md) · Tùng xác nhận gá cả tám node trên cùng tấm. Độ lệch khỏi đường N0–N7 đạt đỉnh 3,10 mm khi hạ. Chưa đủ căn cứ chấm độ chính xác, hồi vị hoặc độ lặp lại.

[02/01/2027 · Demo CS3 ngang → gần đứng → ngang](evidence/SPI8_CS3_UPRIGHT_20270102.md) · Mô tả chuyển tư thế theo dữ liệu hệ chung, góc ước lượng cực đại 89,33°. Không dùng làm chuẩn góc hoặc chấm hồi vị. Giao diện gắn hệ N0 có thể ít thay đổi khi quay cả dải. Ghi rõ cố định hai đầu, Tùng quan sát phần giữa bị kéo về sau. 9,75 mm là khoảng cách ước lượng tới đường N0–N7. Chưa có chuẩn để chấm sai số.

[02/01/2027 · Demo CS3 dừng ở FIT](evidence/SPI8_CS3_FIT_FAIL_20270102.md) · Ghi nhận một lượt không đạt độ tĩnh khi khởi tạo. Không tính lượt này vào kiểm chứng ngang sang đứng, hồi vị hoặc tốc độ GUI. Giữ nguyên hai lượt PASS trước.

[02/01/2027 · Demo CS3 PASS lần hai](evidence/SPI8_CS3_PASS_02_20270102.md) · Hai lượt riêng đạt chức năng. Chưa xác nhận đủ ba lượt cùng cách gá và thao tác. Không ghi thành đạt độ lặp lại, sai số hồi vị hay đo chính xác độ cong. Khoảng vẽ tối đa 406 ms cần nêu riêng với khoảng dựng hình tối đa 31 ms.

[02/01/2027 · Demo CS3 tiếp theo](evidence/SPI8_CS3_PASS_20270102.md) **PASS chức năng demo**. Nêu riêng 38,25 khung đường cong/s và 32,42 khung vẽ/s. Khoảng vẽ lớn nhất 328 ms. Chưa chấm hồi vị do N0, N2 và N7 chưa đủ tĩnh cuối. Giữ nguyên các lượt FAIL trước. Không suy ra độ chính xác hay hiệu quả chống rung từ một lần PASS.

[Demo CS3 ngày 02/01/2027](evidence/SPI8_CS3_LIVE_20270102.md) **FAIL** dù GUI xem trước vận hành trên bàn. Giữ riêng lỗi hình học, bão hòa và tính liên tục. Không coi 855 khung xem trước là số đo hoặc bằng chứng khôi phục góc, giảm rung định lượng hay kết quả trên người.

**01/01/2027** Dùng [biên bản CS3](evidence/SPI8_CS3_SHOCK_20270101.md) cho chương thực nghiệm. Hai phiên truyền PASS. Demo FAIL do gyro bão hòa khi đến pha hồi vị dù tốc độ vẽ Tk đạt ngưỡng trung bình. Phân biệt 1.804 khung vẽ thật, 1.997 khung đường cong hợp lệ trước lỗi và 269 khung xem trước thử ngoại tuyến. Không dùng đoạn xem trước để chấm góc, hồi vị, so MEKF/CF hay tuyên bố hiệu quả trên người.

**01/01/2027 — Chẩn đoán INIT chi tiết (CODE/HOST):** Tùng báo lỗi đi theo cụm dây N0 khi đổi chéo với N1, chưa nhận raw. DIAG8 mới đọc log API Bosch và readback của từng node mà không dừng vì lỗi INIT của một node. Dùng chung trình tự khởi tạo hiện tại; thêm hai loại gói chỉ cho chế độ chẩn đoán, không đổi lệnh thu/log cũ và không thay GPIO, cấu hình IMU, MEKF/CF. CHIP_ID hợp lệ là 0x24. Chưa thử thiết bị thật; không kết luận vị trí dây hỏng hoặc nghiệm thu độ tin cậy. Gửi raw/JSON mới trước khi bổ sung kết quả chương thực nghiệm.


**01/01/2027** — Tùng báo harness_cs3_02 init_failed N0 (terminal, chưa audit raw). Thêm kiểm nhanh từng node 5 s trên PC bằng MOUNT8 và STOP sẵn có. Chỉ dùng kết quả INIT/READ trong summary.json để chẩn đoán ngắn, không coi là nghiệm thu harness 30 s, không kết luận dây hoặc GPIO hỏng. Chưa có log thật của công cụ mới.

## 31/12/2026 · Bàn giao cho người viết báo cáo

1. Chương phần cứng ghi Tùng báo đã sửa dây N0, cải thiện gá. Tên môi trường thử GPIO3 trong lịch sử không chứng minh CS hiện tại. Chỉ chốt chân và bảy khoảng tâm sau khi có layout và START mới.
2. Chương thuật toán giữ nguyên CF, MEKF, Q/R, offset, FIT và VERIFY. Bổ sung cột NIS, innovation_deg, acc_norm_g trong log PC, cách loại mẫu khởi tạo và thống kê từ chối theo lý do. SLERP căn mốc đọc, không đồng bộ ADC. Không đặt lại quaternion khi dựng, không tự trừ độ cong tự nhiên.
3. Chương thực nghiệm tách kiểm phần mềm, mô phỏng và log thật. Kết quả mới trên PC là 249 unit test và 7 bài tích hợp mô phỏng đạt, 0 lỗi hoặc bỏ qua. Một raw ngày 27/12 cho replay PASS 2.296/2.296 frame, 38,267 Hz trên toàn cửa sổ và max gap 31,210 ms kể cả biên. Giữ LIVE FAIL GUI 68/60 s. Không cộng số lượt khi cùng hash. Chưa đo latency hay Fast GUI trên máy thật.
4. Bảng mới trong biên bản có tỷ lệ từ chối 10,19% của MEKF và chênh RMS MEKF–CF tại N7. Dẫn là phân tích lại, không gán thành sai số tuyệt đối hoặc ưu thế của MEKF. Các kết quả thử N0 +1° là mô phỏng độ nhạy. Hồi vị, lặp lại, gá dựng và chuẩn ngoài vẫn để trống.
5. Lần cập nhật tiếp cần raw, layout, mốc và ảnh chuẩn, số đo GUI thật, nhóm ba lượt độc lập, cả FAIL và lý do. Tách hệ chung với hệ N0, chiếu hai trục với tọa độ 3D. Mục tiêu sau cùng là bề mặt lưng. Chưa có bằng chứng trên người hoặc xác nhận giá trị lâm sàng.

[Biên bản PC và replay](evidence/B5_4_DEMO_QC_20261231.md) · [Checklist](../Tung/Tung_26_Checklist_2_ngay.md) · [Lệnh đo](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — thử CS N0 GPIO3 (USER DECISION / CODE-HOST):** Theo yêu cầu Tung, thử riêng N0 CS GPIO3 thay GPIO4 đang `init_failed`; không thay module, ID, dây khác, cấu hình IMU, MEKF/CF, gate hay raw lịch sử. Mapping thử 3/8/6/7/15/16/17/18; MISO10/MOSI11/SCK12. Build `esp32s3_spi_eight_session_cs3` và chọn `--n0-cs3` khi capture/mount/angle/workflow (CS4 mặc định và CS9 dự phòng giữ nguyên). GPIO3 là strapping cho JTAG (xem [Espressif](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/jtag-debugging/configure-other-jtag.html)); không sửa eFuse. Tắt nguồn rồi chuyển dây, kiểm 3 lần MOUNT8 N0 sau các cold boot, rồi RUN8 30 s đủ 8; chưa có số liệu thật hoặc ESP32 build/upload. Chỉ khi cùng bộ module/ID/gá/hướng mới khai `--same-physical-nodes` để tái dùng offset hiệu chuẩn CS4; bias vẫn fit/verify trong phiên. 220 host tests PASS, 0 skip; CS3 MOUNT8 N0 và RUN8, ID khác nhau, kiểm map và binary/CSV/report replay; không chứng minh ổn định vật lý. Kết quả init_failed trước START chỉ ghi map mà host yêu cầu, không xác thực firmware. Chưa kết luận GPIO4 hỏng; nếu thử CS3 không ổn, quay lại dây và firmware CS4. Hướng dẫn ở Tung/Tung_25_Thu_CS_N0_GPIO3.md.

**30/12 — Tung chốt ưu tiên phát triển demo (USER DECISION):** tạm hoãn đối chứng góc thủ công ±X/±Y và nghiệm thu S09/S12 định lượng đến khi có chuẩn ngoài phù hợp. Giữ nguyên các raw, mốc và verdict PARTIAL/FAIL; không kết luận MEKF accuracy bằng dữ liệu thước thiếu chuẩn. Không yêu cầu lặp −X ngay. Ưu tiên đường cong 3D realtime và ổn định: GUI live cũ 68/60s (1,13Hz), replay 2.296/2.296 frame @38,27Hz (không phải live); bổ sung Tk canvas `--fast-gui` trên cùng pipeline/RUN8/MEKF/CF, giữ gate freshness và render ≥20/s, không nới QC. `--bundled-accel-cal` dùng đúng snapshot offset-only đã xác minh nếu cùng bộ module/ID/hướng gá; layout thật vẫn phải khai đúng. HOST: 219/219 tests PASS, 0 skip (6 test mới); 2.296 frame thật của replay cũ qua projection/freshness, không test GUI màn hình thật/ESP32 mới, chưa đo Hz hoặc latency end-to-end. Mục tiêu tiếp giữ N0 cố định, thẳng→C/S/3D nhẹ trên dải mềm gá chắc (nếu còn tấm cứng chỉ demo tấm thẳng, không ép cong); xem [hướng dẫn](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — bổ sung USER-REPORTED (không thay marker):** Tung gửi ảnh terminal tại chiều cao kê tương ứng mốc −23° đã đo trước, nghi đọc bằng mắt sai do không có dụng cụ chuyên dụng; 8 giá trị X trong ảnh −23,83/−24,19/−24,22/−24,02/−23,90/−23,93/−23,62/−23,74°, mean −23,93125°, range 0,60°. Không có raw/timestamp/chuẩn độc lập của ảnh, không dùng IMU làm truth, không tự sửa −23° thành −24°. Tung còn báo vật nặng khi nghiêng bị rơi/trượt về hướng ngược; khả năng tạo xung ở gá nhưng chưa xác nhận trùng t203s. Ưu tiên cố định vật nặng riêng, neo dây, chặn/trợ đỡ gá để không trượt, đo thước ngay sau khi gá ổn định và đọc vuông góc; nếu dùng H/L cần phân biệt cạnh nghiêng/chiều ngang. Giữ verdict FAIL và lặp −X. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — −X phiên 02 (AUDITED / RAW QC FAIL, saturation):** 480.738 mẫu/600,000650s, 59.210 gói CRC/seq đúng, raw/CSV/report/hash khớp, END đầy đủ; no_saturated_rows false (9 hàng tại t202,909–203,052s; N1/N3/N4/N5/N7, 7 gyro Y và 2 accel Z raw chạm +32767). Không có MEKF/CF score vì replay chuẩn từ chối source FAIL. Chẩn đoán riêng FIT/VERIFY tĩnh 8/8 đạt, residual max0,003201°/s. Mốc thước 0/−13/−23°, accel offset-only mean X −0,534/−14,892/−23,701°; 0 và −13 đủ stillness, RMSE accel chẩn đoán 0,637/1,908°; −23 N4 gyro SD0,15227>0,15 (loại mốc nếu chấm). Không ghi thành MEKF/accuracy PASS hoặc fit k. Chưa rõ nguyên nhân xung, không có 0° cuối/đủ 3 mức âm. Đo lại −X chuyển chậm/chống trượt và không chạm khi giữ; giữ toàn bộ raw FAIL. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — mount-static 60 s (AUDITED / TRANSPORT PASS):** 48.074 records/60,000650 s, 5.925 CRC/seq đúng, END đầy đủ, 7/7 gate PASS; N0 đọc 6.083 records, 8/8 98,97–101,54 Hz, max gap 13,289 ms, 0 gap >15 ms/saturation. Sau t5 mean tilt 0,150–0,691°, SD cửa sổ 0,005–0,017°, max tilt 0,704° N4; max pair N2/N4 1,147°. N7 19 MOVE t4,61–16,00 s do gyro SD>0,15°/s (max 0,416); từ 16,26–59,97 s cả 8 LEVEL liên tục. Offset-only, không MEKF/zero/k; ngưỡng thao tác, chưa accuracy hoặc nghiệm thu gá. Kiểm neo dây N7/7 khoảng chuẩn, tiếp tục ±X/Y; A/B và 3 reboot vẫn mở. Không đổi code/firmware. [Bằng chứng](evidence/B5_4_MOUNT_STATIC_60S_REVIEW.md).

**30/12 — mount-live thật (AUDITED / DIAGNOSTIC, OPERATOR_STOP):** 71.287 mẫu/88,970515 s; 8.776 gói hoàn chỉnh CRC/seq đúng, 1 byte COBS dở khi dừng, không END; 8/8 node 98,97–101,54 reads/s (N0 9.020 mẫu, hồi phục đọc); max gap 13,298 ms, 0 gap >15 ms/saturation. Raw failed do cancelled by operator, không transport PASS. 14 bảng cuối t=85,27–88,71 s đều 8/8 LEVEL; mean tilt 0,274–0,680°, max 0,688° N4; max pair ở bảng cuối 1,119° N2/N4. N7 MOVE tại ~83,68–85,01 s. Offset-only, không MEKF/zero/k; chưa có chuẩn ngang/ảnh gá/khoảng cách mới và A/B đồng điều kiện; chưa nghiệm thu cơ khí/góc/độ trễ. N0 init_failed trước đó, Tung báo dây lỏng; chưa xác định dây nào, không kết luận GPIO4 hỏng. Bước kế giữ yên 60 s trên mặt chuẩn, kiểm dây/7 khoảng, lặp 3 lần khởi động, sau đó ±X/Y. [Bằng chứng](evidence/B5_4_MOUNT_LIVE_01_REVIEW.md).

**30/12 — công cụ hỗ trợ chỉnh gá (CODE/HOST ban đầu):** 213 tests host PASS, xem [mount-live](SPI8_MOUNT_LIVE.md). Replay dữ liệu cũ xác nhận dụng cụ chỉ hiện tilt từ accel đã offset, không MEKF, không fit/zero, không phải dữ liệu thật mới/độ đúng góc. Cần đo A/B gá thực, chưa đánh dấu đạt cơ khí.

**30/12 — cập nhật phạm vi (USER-REPORTED/PLANNED):** hiện tượng dây nối kéo nghiêng module trên gá cứng do Tung quan sát, chưa kiểm chứng A/B. 14 mục kiểm thử và mục nghiên cứu bổ sung được tổng hợp tại [checklist STATUS](STATUS.md); gồm full tests, X/Y, 3D, repeat/drift/GUI, cơ khí dây/gá, Allan, adaptive, mô mềm và trên người chỉ sau thẩm định đạo đức/an toàn. Không đưa các mục chưa đo/phê duyệt thành kết quả đồ án.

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

**27/12 — định hướng do Tung đề xuất:** Chốt phạm vi bắt buộc: thu tám BMI270 ổn định, gyro bias + accel offset sáu mặt + hướng gá, Complementary và MEKF trên PC, N0-relative yaw (mốc neutral đã xác nhận), tích phân hình thang, đối chứng bằng góc/hình độc lập. Chuyển MEKF lên ESP32 và Hermite là mở rộng nếu còn thời gian sau các bài thật; mag, PCB riêng và mobile để phát triển sau. Bổ sung phương trình b_acc,j=(mean+_j+mean−_j)/2 và a_cal=a_raw/8192−b_acc, verify bằng sáu hold mới, kết quả thật chưa có. Phần timing: ODR≠read rate, scan wall-time và read-time spread nhóm N0, count window thiếu/lặp không phải mất mẫu ADC; CRC/packet seq chỉ kiểm truyền, không chứng minh đồng bộ. Q_rel=q0^{-1}⊗qi cùng world/mount frame, mốc neutral chỉ khi xác nhận vật lý. Tung đã xác nhận bố cục năm chương: Ch1/2 giữ; Ch3 phần cứng/firmware, Ch4 thuật toán, Ch5 thực nghiệm/đánh giá. Tung sẽ tự xử lý chỉnh template nếu cần. Không sửa nhánh báo cáo ở lượt kỹ thuật này. [Tung_22](../Tung/Tung_22_Hieu_chuan_accel_sau_mat.md).

**27/12 — as-built user-reported:** dải 8 BMI270 SPI đã lắp dây, gá fomex/keo nến, dây vải khó co giãn và Velcro; cách nhau 6,5 ± 0,1 cm theo báo cáo (45,5 cm danh định). N0 đầu chậu, N7 phía trên. ESP32 3,30 V, node cuối 3,25 V, chênh 50 mV; đo khi cấp nguồn, trước khi thu. [B5.3 as-built](evidence/B5_3_FINAL_HARNESS_AS_BUILT.md). Có thể ghi cấu hình mẫu và số liệu DMM do người dùng báo, chưa nhận nguồn ổn định hay nghiệm thu SPI/MEKF/curve trên dải thật. Không gọi ±1 mm là độ đúng tái tạo.

**27/12 — thay đổi đã chuẩn bị, chưa đo thật:** N0 ở khung chậu theo xác nhận người dùng, N7 ở đầu dải phía trên; tên vị trí giải phẫu chỉ được gán khi đo. Hệ tương đối R_WC,0^T R_WC,i và p_i^P = R_WC,0^T(p_i−p_0); demo giữ cả kết quả fixture cũ và hệ tương đối. MEKF là dạng error-state EKF cho hướng/bias gyro, complementary là baseline; chưa có Madgwick trong chuỗi thật. Yaw-demo: cập nhật offset đầu ra theo ba mốc neutral phẳng thẳng do người dùng xác nhận (không phải ZUPT vận tốc hoặc update covariance EKF), giữ bản không cập nhật để so sánh. Không tự nhận yaw tuyệt đối hoặc đã đạt TN4. Không mag, một SPI bus và module/DevKit là phạm vi demo; PCB riêng để sau. Hermite chưa triển khai; hình thang vẫn là tích phân tiếp tuyến, không nhầm spline nội suy. [Hướng dẫn và giới hạn](../Tung/Tung_21_Yaw_khung_chau_N0.md).

**23/12 — cơ sở lý thuyết:** [Tung_19](../Tung/Tung_19_Ly_thuyet_uoc_luong_va_dung_duong_cong_3D.md) đối chiếu code và đề cương, trình bày cơ chế đầy đủ từ IMU tới curve/đánh giá. Bản demo dùng hình thang (không nhận Hermite đã chạy), MEKF gravity-constrained trên PC, layout +Z lên hiện hành. Bản này chỉ tài liệu, không đổi code/test/kết quả.

**21/12 — log người dùng, chưa audit:** một lượt kiểm điện sau hàn, hai cửa sổ
tĩnh PASS và phản hồi cả sáu trục True, chưa rõ node/verdict tổng/raw. Không ghi
sàng lọc đủ 8 hoặc độ đúng góc. Xem TEST_LOG. Hướng gần −Z lên; nếu là hướng gá
cuối, cần khai báo phép quay gá đúng trước cơ khí/dựng đường cong.

**21/12:** user plans resolder header upward; added electrical-only
post-solder screening code/host checks, no new real acceptance. Do not claim
rework complete or passed until actual results. See Tung_18.

**21/12:** per-box screening MOUNT8 + check_spi_mount.py prepared with host
tests, no real enclosure measurements yet. Can describe functional assembly
check on external flat reference/visual axes, not claim mount angle accuracy
or actual boxes passed. See [technical procedure](SPI8_MOUNT_SCREEN.md).

**20/12 — software ready for final harness, no new experiments:** code can be
described as design/implementation: variable acquisition 30–600s, sequential
identity & timing, same-session bias/MEKF+baseline, flat-fixture and measured
arc spacing, curve group guard, replay and reference scoring. Host 168 tests;
generated 190s fixture replay only. Do NOT put generated counts/accuracy or
local gates in physical results chapter. Actual final hardware, reference data,
GUI and MCU port pending. See [workflow](SPI8_FINAL_WORKFLOW.md) and [status](STATUS.md).

**Kết quả mới20/12:** [biên bảnTXbuffer](evidence/B5_2_2_SPI8_TXBUF_REVIEW.md) đủ số liệu trước/sau để
viết phần chẩn đoán và cải tiến triển khai: UART mean5,395 ms→42,67 µs,
nhịp90,97–93,41→98,97–101,54/s,max gap 26→13,297 ms.
Chỉ phép thử 30 s, không nhận đã đo dây cuối/10 phút/angle accuracy.
Lượt này không đổi nội dung report/ hoặc chạy biên dịchLaTeX.

**Kết quả mới20/12:** đã có [timing từ tám node thật](evidence/B5_2_1_SPI8_TIMING_REVIEW.md),
control 22.061/profile 22.018records khớp; Serial.write chiếm 46,37%window.
Có thể mô tả nút thắt quan sát và phương ánTX buffer; hiệu quả phương án chưa đo,
không ghi đã đạt 100 Hz. Giữ phạm vi và hash ở biên bản.

**Quyết định cập nhật của người dùng:** mạch tự thiết kế chưa debug nên hiện
không sử dụng được; dùng ESP32-S3 DevKit và module BMI270 cho bản demo. Mạch
riêng để phát triển sau, người dùng tự trao đổi với GVHD, không đặt việc đó
thành điều kiện chặn tiến độ hiện tại. Hệ hiện tại không có từ kế; từ kế và
ứng dụng điện thoại để mở rộng. Giữ chuyển EKF lên ESP32 ở cuối lộ trình sau
khi bản PC chạy đúng với tám node thật; chưa có triển khai hoặc đo tài nguyên MCU.

Trong báo cáo trình bày phần cứng thực tế và hạn chế, không nhận PCB riêng đã chạy. Không biến hướng mở rộng từ kế/điện thoại hoặc MCU-EKF chưa làm thành tính năng đã có.

**Deadline mới:** còn một tuần theo user 19/12. Viết Chương 1–4 ngay, Chương 5 cập nhật từ dữ liệu thật;
PDFv1 trước 24/12, rà/bàn giao 25/12 (lịch tạm tính). Xem[checklist](../Tung/Tung_10_Checklist_7_ngay_cuoi.md).
Spec v1 ở[SYSTEM_REQUIREMENTS](SYSTEM_REQUIREMENTS.md) là mục tiêuđề xuất, không đượcchép thành kết quảđạt.
Phải nêu thay đổi DevKit/module so với bo tựthiết kế trong đềcương và yêu cầuGVHD nếu cònthiếu.

**Bổ sung hiện hành 19/12:** đã đối chiếu [lần thu tám node thật đầu tiên](evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md).
Có thể viết kết quả transport pilot 21.946 records/30,006652 s, 0 CRC/seq lỗi
trong file nhận. Tốc độ từng node 89,47–93,06/s và gap tới 26 ms là hạn chế
phải trình bày; chưa phải kiểm đủ mẫu ADC, đồng bộ, bias cùng phiên hay độ đúng curve.

Cập nhật 18/12: dùng [hướng dẫn mẫu LaTeX và checklist rà bài Tung tự viết](REPORT_LATEX_GUIDE.md)
từ ZIP người dùng gửi lại. Hướng dẫn của thầy và ví dụ mẫu giúp viết/rà riêng, không đưa
vào nội dung báo cáo. Theo [STATUS](STATUS.md) và [ma trận](REPORT_EVIDENCE_MATRIX.md)
ở HEAD nhánh kỹ thuật: bốn cặp đạt đọc và bias tĩnh, đã probe 8/8 CS khi
gắn chung. B5.2 thu tám luồng đã có mã và kiểm host; chưa có dữ liệu thật,
đo nguồn khi thu hoặc xoay riêng. Chỉ mô tả kết quả trong phạm vi đó.
Quy tắc user: bước chỉ được hướng dẫn mà chưa có report/file hoặc lời xác nhận
đã làm thì **chưa thực hiện**, kể cả mục cũ chưa xác nhận. Code/host không thay
thực nghiệm. Không lấp kết quả báo cáo bằng số dự kiến.

Kết quả cần căn cứ kiểm chứng/tham chiếu độc lập; không tự chọn ngưỡng để nhận
là đúng. Kiểu trích dẫn IEEE là yêu cầu riêng về trình bày trong mẫu. Bản dễ đọc cho
user ở [Tung/](../Tung/README.md); agent vẫn đọc hồ sơ nguồn ở docs/ và cập nhật
hai nơi khi trạng thái/cách làm đổi. Không dùng bản giản lược thay nguồn báo cáo.

Đây là điểm bắt đầu dành cho agent viết báo cáo. Không tự lấy tên sinh viên/trường
từ tài khoản hoặc đoán bìa.

Mẫu hiện hành **Report_DATN_Tung20261.zip** giữ ngoài Git; quy tắc áp dụng ghi ở
[REPORT_LATEX_GUIDE.md](REPORT_LATEX_GUIDE.md). Bước cập nhật này không viết hay
biên dịch báo cáo. Không mang lời dặn hoặc dữ liệu minh họa của mẫu vào nội dung.

## Đọc gì trước?

1. [Mẫu LaTeX và cách rà bài](REPORT_LATEX_GUIDE.md) → [AGENTS.md](../AGENTS.md) → [STATUS.md](STATUS.md) → [KNOWN_ISSUES.md](KNOWN_ISSUES.md).
2. [REPORT_EVIDENCE_MATRIX.md](REPORT_EVIDENCE_MATRIX.md): phần được viết ngay,
   loại bằng chứng, nguồn và điều không được suy ra.
3. [TEST_LOG.md](TEST_LOG.md), tài liệu evidence/validation được trỏ từ ma trận,
   rồi code của phần đang mô tả. Không chỉ đọc README hoặc thư mục archive.
4. [HARDWARE_BOM.md](HARDWARE_BOM.md) và [PLAN_EKF.md](PLAN_EKF.md).
5. [Lộ trình hiện hành](ROADMAP_2026_12.md) và [nguồn/kiểm chứng](VALIDATION_REFERENCE_POLICY.md).
   Tham số cần nguồn đúng phạm vi; IEEE2700 mới đọc scope công khai, chưa toàn văn.
   Không nhầm kiểu trích dẫn IEEE với chứng nhận; không gán ngưỡng pilot thành IEEE.
   Chấm góc/curve thật bằng tham chiếu độc lập và bất định, không tự tạo truth từ IMU.

Nhánh kế thừa B4.8: `feat/b4-8-ekf`, từ B4.7 head
`e6f6c87f61189ff4f6e4b3a31129efdf57af55b3`; không dùng riêng main làm trạng thái
mới nhất. B4.8 thêm EKF offline, không đổi firmware. Đọc model/run/validation B4.8.
Mốc mã B4.7.2: `8fc4a1903e87246763736f6188cd2263bb00700f`.
Mốc chốt yêu cầu EKF: `4a1f79a4183d96bc0c2250cbc3138b5c5a4bcb6d`.
Tài liệu BOM/bàn giao có thể mới hơn hai mốc đó. Khi bắt đầu và sau mỗi lần cập nhật,
ghi SHA **thực tế đã đọc** vào tài liệu báo cáo; không ghi một SHA chưa kiểm.
Mốc source của repo không tự chứng minh firmware đã nạp trên bo khớp nhị phân.

## Bản đồ phần có thể viết ngay

| Phần báo cáo | Có thể viết bây giờ | Phần phải để chờ |
|---|---|---|
| Tổng quan, mục tiêu/phạm vi | Demo đường cong 3D bề mặt, đích 8 BMI270 SPI + ESP32-S3 N16R8 | Tên đề tài/bìa chính thức nếu mẫu chưa có; không tự thêm tuyên bố chẩn đoán |
| Cơ sở lý thuyết | IMU, gyro bias, quaternion, complementary, EKF sai số nhân có ràng buộc, CRC, dựng đường từ tiếp tuyến | Trích nguồn gốc đã kiểm; không gán gain constraint riêng cho paper Solà |
| Thiết kế hệ thống | Tách firmware thu/truyền và Python/HTML xử lý; kiến trúc mục tiêu 8 SPI; BOM | GPIO/CS cuối, nguồn đủ tải, kích thước gá và sơ đồ module chưa được xác nhận |
| Triển khai đã có | Firmware I²C V2, logger/codec/session, offline/live baseline một node, curve/bank mô phỏng, EKF offline B4.8 | Driver/capture nhiều node SPI thật, live EKF, nhiễu/latency/covariance consistency |
| Thực nghiệm một node thật | B4.4, bốn tình huống B4.5, B4.6.2 theo biên bản; giới hạn rõ | Không biến độ nhất quán live/batch thành độ chính xác góc |
| Thực nghiệm phần mềm/mô phỏng | B4.7.1/B4.7.2/B4.8 tách khỏi đo phần cứng; B4.8 có sáu ca giải tích và bank 8 smoke | B4.7.2 và B4.8 chưa có xác nhận GUI người dùng; ca phát triển không phải test mù |
| Thảo luận/kết luận giai đoạn | Kết quả đã kiểm, các giới hạn và việc còn thiếu | Không kết luận hoàn tất hệ 8 SPI hoặc đạt độ đúng đường cong thật |

Không bắt đầu lại các bài X/Y hoặc yêu cầu đo mới chỉ để có hình đẹp cho báo cáo.
Các bài gá cũ chỉ là pilot; H/L cũ không dùng cho gá mới. Muốn báo cáo thêm số liệu
ngoài biên bản đã có thì cần đúng bộ dữ liệu và ngữ cảnh tương ứng.

## Task giao cho agent

**Mục tiêu:** tạo bộ báo cáo LaTeX biên dịch được theo mẫu người dùng, viết đầy đủ
những phần đã đủ căn cứ, tạo cấu trúc chờ cho phần chưa thực hiện.

1. Nhận bộ mẫu ZIP gồm tex/cls/sty/bib/hình/logo và PDF mẫu nếu có. Kiểm cấu trúc,
   engine và lệnh biên dịch; giữ quy cách của mẫu. Chưa có mẫu thì chuẩn bị đề cương,
   bảng nguồn và danh sách thiếu; không dựng một mẫu khác rồi nói đã theo mẫu.
2. Tạo nhánh `docs/report-latex` từ commit kỹ thuật/tài liệu thực tế đã đọc nếu nhánh
   chưa tồn tại. Nếu đã có, đọc lịch sử và giữ công việc sẵn có; không force-push.
3. Đặt nguồn báo cáo trong `report/`. Viết theo cấu trúc trường yêu cầu; đề cương
   dự kiến: tổng quan → lý thuyết → thiết kế → triển khai → thực nghiệm/thảo luận
   → kết luận/hướng phát triển. Không ép số trang khi chưa có yêu cầu.
4. Mỗi hình/bảng/kết luận kết quả phải ghi nguồn, phiên đo/mô phỏng và source commit.
   Dùng các loại bằng chứng trong ma trận. Có thể trích dẫn nguồn hãng/paper gốc cho
   lý thuyết nhưng phải kiểm nguồn; không bịa bib/DOI hoặc dùng repo làm nguồn lý thuyết duy nhất.
5. Phần EKF là yêu cầu bắt buộc, **offline đã triển khai/kiểm B4.8**. Đọc
   [EKF_MODEL](EKF_MODEL.md), [RUN_EKF_COMPARISON](RUN_EKF_COMPARISON.md) và
   [validation](validation/B4_8_EKF_VALIDATION.json). Viết đúng constrained MEKF,
   causal residual bias, units/gates/reset và ca false-gravity EKF kém baseline.
   Không ghi covariance đã được kiểm định, hết trôi yaw hoặc live/8 SPI đã có.
   Hai bộ một node cũ chạy lại được chỉ là tích hợp/biến thiên, không có RMSE góc thật.
   Không lấy số góc/bias/hash riêng mới từ chat để đưa lên Git.
6. Biên dịch PDF, kiểm lỗi LaTeX, trích dẫn/nhãn/hình/bảng thiếu và xem bố cục đầu ra.
   Nếu chưa thể biên dịch, ghi rõ nguyên nhân và phần chưa kiểm; không gọi PDF đã đạt.
7. Khi bên kỹ thuật có mốc mới: đọc lại STATUS/TEST_LOG và bằng chứng, cập nhật các
   đoạn bị ảnh hưởng, ghi vào nhật ký báo cáo. Không tự đổi cờ PASS của dự án.

Đầu ra cần có:

- Toàn bộ nguồn LaTeX và PDF theo mẫu khi đã nhận đủ mẫu/có thể biên dịch.
- `report/README.md`: file chính, engine, lệnh và dependencies để biên dịch.
- `report/EVIDENCE_MATRIX.md`: từng hình/bảng/kết luận → nguồn cụ thể và commit đã dùng.
- `report/TODO_REPORT.md`: thiếu dữ liệu, hình, thông tin bìa hoặc kết quả nào.
- `report/CHANGELOG.md`: mốc kỹ thuật đã cập nhật, file đã sửa, trạng thái biên dịch.

## Phân công và đồng bộ

Agent kỹ thuật giữ firmware/thu dữ liệu/thuật toán/tests và trạng thái kỹ thuật.
Agent báo cáo chỉnh `report/` trên nhánh riêng, không sửa firmware, thuật toán,
ngưỡng QC, raw hoặc dữ liệu đã ghi để làm kết quả đẹp hơn. Không tự merge vào main
hoặc nhánh kỹ thuật. Task này chưa tự tạo agent/nhánh báo cáo; mẫu đã nhận trong
phiên nhưng chưa nhập repo. Không dùng thông tin bìa/ví dụ làm thông tin sinh viên thật.

Để tìm tiến độ mới, fetch nhánh kỹ thuật và đọc các file ở đúng ref đó; nhánh báo cáo
không tự cập nhật khi nhánh kỹ thuật có commit mới. Ghi source SHA đã dùng vào từng
phiên bản báo cáo. Không cần chép toàn bộ lịch sử chat để tiếp tục.

Raw trong `data/` bị Git bỏ qua. Repo có công cụ và biên bản tổng hợp, chưa đủ mọi
bộ đo gốc để agent mới tự phân tích lại. Cần biểu đồ đo mới thì xin đúng bộ file
riêng; không nhúng liên kết ChatGPT riêng, ID file, boot/session hoặc raw vào Git.
Tài liệu kế hoạch/draft cũ chỉ dùng cho định hướng, không thay trạng thái hiện hành.

## Yêu cầu báo cáo bổ sung — 24/12/2026

Tung yêu cầu viết đầy đủ lý thuyết từ IMU đến MEKF và đường cong 3D; giữ phương trình chính, giả thiết, định nghĩa biến, ý nghĩa và giới hạn ở thân bài, đưa chứng minh dài vào phụ lục. Xem [yêu cầu nội dung và checklist theo chương](REPORT_CONTENT_REQUIREMENTS.md), [19 bảng Chương 5 có truy vết](REPORT_TABLES.md), [khối LaTeX](report_templates/RESULTS_TABLES.tex), [prompt giao agent](../Tung/Tung_20_Prompt_agent_bao_cao.md). Giữ kết quả thật, mô phỏng và mục chưa đo riêng biệt; không tự đặt số hoặc thay cờ PASS. Agent báo cáo làm trên docs/report-latex và tra HEAD nhánh kỹ thuật; không sửa firmware/đo thật. Khối bảng đã kiểm cấu trúc, chưa biên dịch PDF do thiếu LaTeX format/packages ở môi trường hiện tại; agent báo cáo cần compile và rà bản PDF khi tích hợp.
