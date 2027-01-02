# Nhật ký kiểm — đọc trước khi yêu cầu đo lại

[02/01/2027 · Gá cứng 240 s](evidence/SPI8_RIGID_LONG_20270102.md) · 294 PASS, 0 FAIL, 0 SKIP. Mô phỏng 240 s đạt, kiểm lại 203047 giữ nguyên kết quả.

[02/01/2027 · Phiên giữ bias dư 203047](evidence/SPI8_LIVE_HOLD_02_20270102.md) · Dữ liệu nhị phân khớp, 2.294 khung hợp lệ. Phát lại khớp MEKF giữ bias và CF. Hai khoảng còn chuyển động.

[02/01/2027 · Phiên giữ bias dư 200314](evidence/SPI8_LIVE_HOLD_01_20270102.md) · Giải mã lại khớp CSV và báo cáo. FIT/VERIFY 8/8, truyền đạt, xử lý dừng do Zero acceleration vector. Độ tĩnh ngang–đứng–ngang đạt 8/8, 0/8, 7/8.

## 02/01/2027 · MEKF giữ bias dư sau VERIFY trên luồng demo

[Nội dung thay đổi và kết quả](evidence/SPI8_LIVE_BIAS_20270102.md) · [Chạy trên máy đo](../Tung/Tung_24_Demo_3D_realtime_fast.md). Nền ec7446c.

- `python -m unittest discover -s tests -v` đạt 286 PASS, 0 FAIL, 0 ERROR, 0 SKIP. Đã gồm 11 bài mới trong test_spi8_live_bias.py. Luồng thu và giao diện dùng đối tượng mô phỏng, không đo hiệu năng GUI thật.
- Tích hợp mô phỏng 7 PASS, 0 FAIL, 0 SKIP. Chạy tools/check_spi8_workflow.py cho demo, yaw-demo và demo --rigid, mỗi kịch bản có và không --align-time. Chạy thêm tools/check_spi8_accel_cal.py.
- Phát lại 4 PASS, 0 FAIL, 0 SKIP. Dùng spi8_workflow.py replay --mode demo --align-time cùng layout nguồn. Bật --hold-bias-after-verify cho 155252, 155616 và 155941. Giữ mặc định cho 155941 để kiểm hồi quy. QC tách chế độ, không chấm hồi vị 155252. Đã kiểm định hướng, độ dịch chuyển và nhãn HTML. Chưa đo lượt độc lập với chế độ mới.

## 02/01/2027 · Thử giữ bias dư ngoại tuyến

[Đánh giá và lệnh chạy](evidence/SPI8_BIAS_STUDY_20270102.md) · [JSON chi tiết](evidence/SPI8_BIAS_STUDY_20270102.json). Nền 0881e5e. Chạy trên PC, không dùng COM. Chưa thử nghiệm trực tiếp phương án mới.

- `python -m unittest discover -s tests -v` trên Python 3.12.16 đạt 275 PASS, 0 FAIL, 0 ERROR, 0 SKIP. Đã gồm 8 test mới trong test_spi8_bias_study.py.
- 7 bài tích hợp mô phỏng đạt 7 PASS, 0 FAIL, 0 SKIP. Chạy tools/check_spi8_workflow.py cho demo, yaw-demo và demo --rigid, mỗi bài với và không có --align-time, sau đó kiểm cả tools/check_spi8_accel_cal.py. Đây là kiểm luồng gốc trên máy tính.
- Chạy spi8_bias_study.py trên ba thư mục rigid_20270102_155252, 155616 và 155941 với --workers 8 --return-flat --same-setup. Cả ba phát lại thành công. Đối chiếu lại hash của 18 tệp. Khớp hình gốc tại 6.884 mốc, chấm hồi vị hai lượt. Không coi replay là đo GUI.
- Đã sửa lỗi tổng hợp khác tên trường sample_origin và thêm ca hồi quy. Từ chối chuỗi thiếu lịch sử trước giây 125, không ghi đè đầu ra hoặc ghi vào thư mục nguồn. Không thay đổi bộ lọc trực tiếp, Q/R hoặc cổng kiểm tra.


[02/01/2027 · Ba phiên gá cứng](evidence/SPI8_CS3_RIGID_TRIPLET_20270102.md) · Đối chiếu 18 tệp, 3 raw riêng. Chạy lại MEKF 24 chuỗi, đối chiếu 300.457 quaternion và kiểm bias dư. Chỉ cập nhật chứng cứ, không thay mã hoặc chạy lại unit test.

[02/01/2027 · Gá cứng CS3 lượt 1](evidence/SPI8_CS3_RIGID_01_20270102.md) · Đã kiểm 6 tệp bằng kiem_tra_demo_bmi270.py và raw_checks. Ba khoảng quy định đủ tĩnh lần lượt 8/8, 0/8 và 0/8. Chỉ cập nhật tài liệu, không chạy lại unit test.

[02/01/2027 · Demo CS3 ngang → gần đứng → ngang](evidence/SPI8_CS3_UPRIGHT_20270102.md) · Kiểm offline 6 tệp bằng kiem_tra_demo_bmi270.py và raw_checks. Đạt truyền, 2.295/2.295 khung hợp lệ. GUI trực tiếp theo log trung bình 32,83 khung/s. Chỉ cập nhật tài liệu, không chạy lại unit test. Đã kiểm lại SHA-256 tệp đường cong và tính khoảng cách từng node. N3 hoặc N4 lệch lớn nhất trong 841/842 khung từ 154 đến trước 176 s.

[02/01/2027 · Demo CS3 dừng ở FIT](evidence/SPI8_CS3_FIT_FAIL_20270102.md) · Giải mã lại serial, đối chiếu report và 152.233 mẫu. Tính lại FIT khớp 8/8, 7 node vượt ngưỡng gyro. Kiểm riêng tư thế đầu cho thấy 8/8 không đạt. Chỉ kiểm bản ghi, không chạy lại bộ unit test.

[02/01/2027 · Demo CS3 PASS lần hai](evidence/SPI8_CS3_PASS_02_20270102.md) **Đã kiểm 6 tệp**. Chạy công cụ kiểm offline và raw_checks cho hai cửa sổ riêng. Raw audit đạt, không có mẫu bão hòa. Lượt mới chưa đủ tĩnh cuối. Chỉ cập nhật tài liệu, không chạy lại unit test.

[02/01/2027 · Demo CS3 tiếp theo](evidence/SPI8_CS3_PASS_20270102.md) **Đã kiểm bằng chứng**. Chạy `py kiem_tra_demo_bmi270.py <thu_muc> --out <qc.json> --n0-deg 1` và kiểm riêng cửa sổ tĩnh trên raw. Demo đạt, hồi vị chưa đủ điều kiện. Không dùng --return-flat. Chỉ cập nhật tài liệu, không chạy lại unit test.

[Demo CS3 ngày 02/01/2027](evidence/SPI8_CS3_LIVE_20270102.md) **Đã đối chiếu bằng chứng**. Kiểm hash, giải mã binary, kiểm CSV/report, tái tính điều kiện góc của 1.379 khung. Khớp 22 khung bị loại. Tách 1.204 khung GUI đo và 855 khung GUI xem trước. Chỉ cập nhật tài liệu, không chạy lại unit test hay thay code.

## 01/01/2027 · Giảm rung khi xem demo (PC)

Trên nền main `8e6d28f` thêm cờ `--shock-preview` cho live demo Fast GUI có căn thời gian. Không sửa thông số, thuật toán MEKF/CF, firmware hoặc ngưỡng QC.

- `python -m unittest discover -s tests -p test_spi8_shock_preview.py -v` đạt 6/6. Kiểm cờ, chế độ mặc định, bão hòa trước chuyển động, nhiều xung, gap, tách bộ lọc, dữ liệu đo, GUI giả lập, xóa hình cũ và làm mượt.
- `python -m unittest discover -s tests -v` đạt 267 PASS, 0 FAIL, 0 ERROR, 0 SKIP. Sáu bài trên đã tính trong 267.
- [Bằng chứng và SHA-256](evidence/SPI8_CS3_SHOCK_20270101.md). Kiểm riêng đầu vào thật qua capture/RecordedPort và Analyzer trên PC, không qua đường replay chuẩn vốn chặn nguồn FAIL. Khớp 93.941 dòng định hướng và 1.997 khung trước lỗi về số lượng, nhãn và thứ tự. Giá trị số chênh tuyệt đối lớn nhất 1,45e−8 trong CSV và 1,22e−12 trong JSONL (làm tròn lên), không đồng nhất từng byte. Sau lỗi chỉ tạo khung xem trước. Chưa đo live hoặc độ trễ thực của tùy chọn mới.

## 01/01/2027 · INIT chi tiết 8 node (CODE/HOST)

Nền main `f3f0da254d5c484605f7a8fc958c5aae3e2f16bc`. Bổ sung DIAG8/INIT_DIAG/DIAG_END cho session, không thay trình tự và cấu hình sensor; ghi nhận CHIP_ID thật của lần đọc thứ hai trong Bosch driver, trạng thái và mã API từng bước. Host kiểm CRC/nonce/sequence/map và chỉ báo hoàn tất khi nhận đủ 8 gói node + DIAG_END. Không dùng kết quả mô phỏng làm số đo thật.

- `python -m unittest discover -s tests -p test_spi_eight.py -k diag -v` — 5 PASS, 0 FAIL, 0 SKIP. Sketch thật + Bosch API với SPI/UART emulated: N0 ID 0xFF, N1 ID 0x00 cùng -3, N2 driver config load -9, N3 readback ID không khớp, N4..N7 PASS; tất cả 8 node PASS; sai map/nonce, thiếu/CRC/gói lặp không PASS; chạy RUN8 tiếp sau DIAG8; giải mã lỗi configure và giá trị chưa đọc.
- `python -m unittest discover -s tests -v` — **261 PASS, 0 FAIL, 0 ERROR, 0 SKIP** (5 ca mới đã nằm trong tổng, 48,545 s). Biên dịch sketch C++ host với Bosch C thật cho bốn biến thể SPI8; không phải build PlatformIO dành cho ESP32.

Chưa có PlatformIO/ESP32 build, upload hoặc COM thật trong phiên này. Chờ `report.json` + `serial.bin` sau nạp env CS3; giữ kết quả thực nghiệm trước nguyên vẹn.

## 01/01/2027 · Kiểm nhanh từng node 5 s (CODE/HOST)

Tùng báo harness_cs3_02 trả END init_failed N0, không có mẫu, chưa audit raw. Giữ firmware CS3 hiện tại. Công cụ `check_spi8_init.py` gửi MOUNT8 cho node được chọn và STOP tại bản ghi đầu từ mốc 5 s MCU. Tách kết quả INIT và READ 5s, giữ report.json của lệnh 30 s. Không có thay đổi firmware hoặc GPIO. Không dùng STOP làm điều kiện PASS của harness đầy đủ.

- `python -m unittest discover -s tests -p "test_check_spi8_init.py" -v` — 6 PASS, 0 FAIL, 0 SKIP.
- `python -m unittest discover -s tests -p "test_spi_eight.py" -k quick_mount -v` — 1 PASS, 0 FAIL, 0 SKIP. Sketch CS3 với SPI/UART emulated, sử dụng STOP đã có.
- `python -m unittest discover -s tests -v` — 256 PASS, 0 FAIL, 0 SKIP (7 ca mới đã nằm trong 256).

Chưa thử trên COM thật. Nhận `summary.json`, `init_check.json` và raw từng node để khoanh vùng N0 trước khi chạy harness 30 s.

## 31/12/2026 · Kiểm bản vá host trên nền eff5d62

Thư mục làm việc cục bộ trên main, HEAD `eff5d62b6bce90302f60c3df5f266131b32c0d8f`. Đã đọc và kiểm `git apply --check` trước khi ghép bản vá, giữ nguyên firmware, cấu hình và thuật toán. Python 3.12.16, NumPy 2.3.5, Linux. Không có pyserial trên host này. Không có ca offline nào phải bỏ qua. Đã kiểm cách phân tích tham số lệnh bằng mock `run_live`, chưa chạy PowerShell, COM hay GUI thật.

| Bộ kiểm thực thi | PASS | FAIL | ERROR | SKIP |
|---|---:|---:|---:|---:|
| Unit test toàn repo | 249 | 0 | 0 | 0 |
| Trong đó test_spi8_demo_qc | 12 | 0 | 0 | 0 |
| Trong đó test_kiem_tra_demo_bmi270 | 17 | 0 | 0 | 0 |
| Tích hợp mô phỏng độc lập | 7 | 0 | 0 | 0 |

Hai dòng “trong đó” đã tính vào 249. `check_curve8_preview.cjs` chạy qua unittest với Node. Tích hợp gồm demo, yaw-demo và gá cứng mỗi bài có/không SLERP, cộng kiểm hiệu chuẩn sáu mặt. Thử sửa hỏng CSV trên bản sao tổng hợp bị từ chối như dự kiến. Lệnh tương đương từ gốc repo, dùng thư mục trống mới cho mỗi lần.

```powershell
git rev-parse HEAD
git status --short
py -m unittest discover -s tests -p "test_spi8_demo_qc.py" -v
py -m unittest discover -s tests -p "test_kiem_tra_demo_bmi270.py" -v
py -m unittest discover -s tests -v
$test = "data/host_$(Get-Date -Format yyyyMMdd_HHmmss)"
New-Item -ItemType Directory -Path $test -ErrorAction Stop
py tools/check_spi8_workflow.py --out "$test/demo"
py tools/check_spi8_workflow.py --align-time --out "$test/aligned"
py tools/check_spi8_workflow.py --mode yaw-demo --out "$test/yaw"
py tools/check_spi8_workflow.py --mode yaw-demo --align-time --out "$test/yaw_aligned"
py tools/check_spi8_workflow.py --rigid --out "$test/rigid"
py tools/check_spi8_workflow.py --rigid --align-time --out "$test/rigid_aligned"
py tools/check_spi8_accel_cal.py --out "$test/accel"
git diff --check
git diff --stat
git status --short
```

Kiểm riêng bản ghi thật 27/12 bằng `spi8_workflow.py replay --mode demo --align-time`, rồi `kiem_tra_demo_bmi270.py` trên replay và live cùng SHA với `--n0-deg 1`. Kiểm hash trước/sau, khớp 27 cột cũ và 2.296 dòng curve với replay cũ. Live FAIL GUI giữ nguyên. Đây là một nguồn lịch sử duy nhất, không cộng vào số lần thu hay ca mô phỏng. Chưa kiểm cấu hình sau sửa dây.

[Biên bản PC và replay](evidence/B5_4_DEMO_QC_20261231.md) · [Checklist](../Tung/Tung_26_Checklist_2_ngay.md) · [Lệnh đo](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — thử CS N0 GPIO3 (USER DECISION / CODE-HOST):** Theo yêu cầu Tung, thử riêng N0 CS GPIO3 thay GPIO4 đang `init_failed`; không thay module, ID, dây khác, cấu hình IMU, MEKF/CF, gate hay raw lịch sử. Mapping thử 3/8/6/7/15/16/17/18; MISO10/MOSI11/SCK12. Build `esp32s3_spi_eight_session_cs3` và chọn `--n0-cs3` khi capture/mount/angle/workflow (CS4 mặc định và CS9 dự phòng giữ nguyên). GPIO3 là strapping cho JTAG (xem [Espressif](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/jtag-debugging/configure-other-jtag.html)); không sửa eFuse. Tắt nguồn rồi chuyển dây, kiểm 3 lần MOUNT8 N0 sau các cold boot, rồi RUN8 30 s đủ 8; chưa có số liệu thật hoặc ESP32 build/upload. Chỉ khi cùng bộ module/ID/gá/hướng mới khai `--same-physical-nodes` để tái dùng offset hiệu chuẩn CS4; bias vẫn fit/verify trong phiên. 220 host tests PASS, 0 skip; CS3 MOUNT8 N0 và RUN8, ID khác nhau, kiểm map và binary/CSV/report replay; không chứng minh ổn định vật lý. Kết quả init_failed trước START chỉ ghi map mà host yêu cầu, không xác thực firmware. Chưa kết luận GPIO4 hỏng; nếu thử CS3 không ổn, quay lại dây và firmware CS4. Hướng dẫn ở Tung/Tung_25_Thu_CS_N0_GPIO3.md.

**30/12 — N0 tái diễn init_failed (USER TERMINAL/REPORTED):** `data/check_n0_20261230_130640/report.json` được dán vào chat: MOUNT8 N0, CS GPIO4, requested 30s, 1 packet END init_failed node0, start_mcu_us null, duration0, toàn bộ counts0; chưa nhận 3 file raw để audit. Tung báo chỉ N0 FAIL, N1..N7 qua kiểm riêng (USER-REPORTED, chưa audit từng raw). Không kết luận GPIO4/chip hỏng; N0 đã có 60s và 600s đọc thật ở phiên trước, nghi tiếp xúc gián đoạn tại module/dây CS/nguồn/nhánh SPI; cũng không loại trừ tương tác bus. Tắt USB trước chỉnh dây, thay/reseat CS4 trước, kiểm nguồn/GND/MISO10/MOSI11/SCK12 tại N0, test 30s thư mục mới. Nếu vẫn FAIL, đổi chéo CS N0/N1 khi tắt điện, test lại logic N0/N1, khôi phục đúng mapping trước demo/cal. Không nạp firmware khác hoặc thay bias/offset, giữ bản ghi FAIL. Hoãn fast-demo chỉ tới khi N0 phục hồi và đủ 8 node kết nối; không cần lặp bài angle thủ công.

**30/12 — Tung chốt ưu tiên phát triển demo (USER DECISION):** tạm hoãn đối chứng góc thủ công ±X/±Y và nghiệm thu S09/S12 định lượng đến khi có chuẩn ngoài phù hợp. Giữ nguyên các raw, mốc và verdict PARTIAL/FAIL; không kết luận MEKF accuracy bằng dữ liệu thước thiếu chuẩn. Không yêu cầu lặp −X ngay. Ưu tiên đường cong 3D realtime và ổn định: GUI live cũ 68/60s (1,13Hz), replay 2.296/2.296 frame @38,27Hz (không phải live); bổ sung Tk canvas `--fast-gui` trên cùng pipeline/RUN8/MEKF/CF, giữ gate freshness và render ≥20/s, không nới QC. `--bundled-accel-cal` dùng đúng snapshot offset-only đã xác minh nếu cùng bộ module/ID/hướng gá; layout thật vẫn phải khai đúng. HOST: 219/219 tests PASS, 0 skip (6 test mới); 2.296 frame thật của replay cũ qua projection/freshness, không test GUI màn hình thật/ESP32 mới, chưa đo Hz hoặc latency end-to-end. Mục tiêu tiếp giữ N0 cố định, thẳng→C/S/3D nhẹ trên dải mềm gá chắc (nếu còn tấm cứng chỉ demo tấm thẳng, không ép cong); xem [hướng dẫn](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — bổ sung USER-REPORTED (không thay marker):** Tung gửi ảnh terminal tại chiều cao kê tương ứng mốc −23° đã đo trước, nghi đọc bằng mắt sai do không có dụng cụ chuyên dụng; 8 giá trị X trong ảnh −23,83/−24,19/−24,22/−24,02/−23,90/−23,93/−23,62/−23,74°, mean −23,93125°, range 0,60°. Không có raw/timestamp/chuẩn độc lập của ảnh, không dùng IMU làm truth, không tự sửa −23° thành −24°. Tung còn báo vật nặng khi nghiêng bị rơi/trượt về hướng ngược; khả năng tạo xung ở gá nhưng chưa xác nhận trùng t203s. Ưu tiên cố định vật nặng riêng, neo dây, chặn/trợ đỡ gá để không trượt, đo thước ngay sau khi gá ổn định và đọc vuông góc; nếu dùng H/L cần phân biệt cạnh nghiêng/chiều ngang. Giữ verdict FAIL và lặp −X. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — −X phiên 02 (AUDITED / RAW QC FAIL, saturation):** 480.738 mẫu/600,000650s, 59.210 gói CRC/seq đúng, raw/CSV/report/hash khớp, END đầy đủ; no_saturated_rows false (9 hàng tại t202,909–203,052s; N1/N3/N4/N5/N7, 7 gyro Y và 2 accel Z raw chạm +32767). Không có MEKF/CF score vì replay chuẩn từ chối source FAIL. Chẩn đoán riêng FIT/VERIFY tĩnh 8/8 đạt, residual max0,003201°/s. Mốc thước 0/−13/−23°, accel offset-only mean X −0,534/−14,892/−23,701°; 0 và −13 đủ stillness, RMSE accel chẩn đoán 0,637/1,908°; −23 N4 gyro SD0,15227>0,15 (loại mốc nếu chấm). Không ghi thành MEKF/accuracy PASS hoặc fit k. Chưa rõ nguyên nhân xung, không có 0° cuối/đủ 3 mức âm. Đo lại −X chuyển chậm/chống trượt và không chạm khi giữ; giữ toàn bộ raw FAIL. [Bằng chứng](evidence/B5_4_ANGLE_X_NEG_02_REVIEW.md).

**30/12 — mount-static 60 s (AUDITED / TRANSPORT PASS):** 48.074 records/60,000650 s, 5.925 CRC/seq đúng, END đầy đủ, 7/7 gate PASS; N0 đọc 6.083 records, 8/8 98,97–101,54 Hz, max gap 13,289 ms, 0 gap >15 ms/saturation. Sau t5 mean tilt 0,150–0,691°, SD cửa sổ 0,005–0,017°, max tilt 0,704° N4; max pair N2/N4 1,147°. N7 19 MOVE t4,61–16,00 s do gyro SD>0,15°/s (max 0,416); từ 16,26–59,97 s cả 8 LEVEL liên tục. Offset-only, không MEKF/zero/k; ngưỡng thao tác, chưa accuracy hoặc nghiệm thu gá. Kiểm neo dây N7/7 khoảng chuẩn, tiếp tục ±X/Y; A/B và 3 reboot vẫn mở. Không đổi code/firmware. [Bằng chứng](evidence/B5_4_MOUNT_STATIC_60S_REVIEW.md).

**30/12 — mount-live thật (AUDITED / DIAGNOSTIC, OPERATOR_STOP):** 71.287 mẫu/88,970515 s; 8.776 gói hoàn chỉnh CRC/seq đúng, 1 byte COBS dở khi dừng, không END; 8/8 node 98,97–101,54 reads/s (N0 9.020 mẫu, hồi phục đọc); max gap 13,298 ms, 0 gap >15 ms/saturation. Raw failed do cancelled by operator, không transport PASS. 14 bảng cuối t=85,27–88,71 s đều 8/8 LEVEL; mean tilt 0,274–0,680°, max 0,688° N4; max pair ở bảng cuối 1,119° N2/N4. N7 MOVE tại ~83,68–85,01 s. Offset-only, không MEKF/zero/k; chưa có chuẩn ngang/ảnh gá/khoảng cách mới và A/B đồng điều kiện; chưa nghiệm thu cơ khí/góc/độ trễ. N0 init_failed trước đó, Tung báo dây lỏng; chưa xác định dây nào, không kết luận GPIO4 hỏng. Bước kế giữ yên 60 s trên mặt chuẩn, kiểm dây/7 khoảng, lặp 3 lần khởi động, sau đó ±X/Y. [Bằng chứng](evidence/B5_4_MOUNT_LIVE_01_REVIEW.md).

**30/12 — công cụ chỉnh gá realtime (CODE/HOST tại mốc triển khai ban đầu).** `spi8_mount_live.py` dùng RUN8 CS4 hiện có, offset-only đã PASS, không MEKF/zero/FIT130s; gyro raw kiểm stillness 1,5s, bảng terminal nominal 4Hz, X/Y/tilt/dN0 và max pair tilt khi đủ 8 node tĩnh. Target mặc định 1° chỉ là mục tiêu thao tác, không phải acceptance. MOVE/STALE/GAP không coi là số tĩnh đạt; lưu raw/Mount CSV và metadata, Ctrl+C lưu session dừng sớm không transport PASS. 7 test mới và toàn bộ 213 tests PASS/0 skip (local host). Replay raw thật phiên 420s trước qua decoder callback báo N6 tilt≈4,08° (X−3,80°,Y−1,50°) và N5/N7 MOVE lúc t≈312,5s; raw/hash khớp, không phải đo sau sửa gá hay live mới. Gá/neo dây A/B vẫn chưa thực hiện; tắt điện trước khi chỉnh dây/PCB, dùng mặt tựa phẳng, giữ dây có độ chùng. Firmware/filter/offset không đổi. [Hướng dẫn](SPI8_MOUNT_LIVE.md).

**30/12 — cập nhật mục tiêu theo yêu cầu Tung; nguyên nhân nghiêng do dây/gá là USER-REPORTED, chưa kiểm chứng A/B.** Tung quan sát khi dải 8 node được cố định trên tấm phẳng cứng, dây nối kéo/đẩy module khiến từng mặt PCB không hoàn toàn đồng phẳng. Điều này có thể giải thích góc 0° lệch (N6 −3,791°) và rung N5/N7; chưa chứng minh là nguyên nhân duy nhất. Ưu tiên kiểm tra mặt PCB, cố định từng node và neo dây có độ chùng/giảm lực kéo, xác nhận lại thứ tự/hướng gá và 7 khoảng tâm node; đối chiếu lại mốc phẳng + nghiêng trước/sau với cùng góc thước. Không sửa raw, zero tùy tiện, thay offset/k/Q/R hay nới stillness để làm đẹp số. Giữ phiên cũ PARTIAL; chưa có raw mới tại thời điểm đó. Không tháo/chỉnh kết nối khi đang cấp nguồn. User bổ sung 14 mục tiêu nghiên cứu/kiểm thử vào [STATUS](STATUS.md); đây là quyết định lộ trình, chưa có kết quả đo sau chỉnh gá hoặc chạy test mới trong lượt này.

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

## 27/12 — B5.3 static60 audit và time alignment
**27/12 — static60_01 PASS (AUDITED), còn 1 ngày theo Tung.** 48.077 lượt/60,000652 s, 98,977–101,545 lượt/s/node, p95 gap lớn nhất 11,290 ms, max 13,290 ms, CRC/sequence/count/rail/zero-counter gates PASS. Replay raw và CSV khớp byte, timing analysis trùng. Dải thật ổn ở 60 s; chưa có điện áp mới của phiên này. [Review](evidence/B5_3_SPI8_STATIC60_01_REVIEW.md). Chạy identity106 → endurance600 → accel-cal365 → layout → demo/góc/hình. Nếu một bài FAIL, lưu bằng chứng và ghi rõ chưa đạt; không lặp các bài đã PASS. Hướng dẫn gấp: [Tung_23](../Tung/Tung_23_Ngay_cuoi_demo_va_doi_chung.md). Tập trung bản PC, MEKF + complementary, góc/hình tham chiếu trước; MCU MEKF, Hermite, mag, PCB/mobile chỉ mở rộng.

**27/12 — CODE/HOST: căn thời gian ước lượng hướng.** Tùy chọn `--align-time` dùng SLERP (shortest arc) hai quaternion liên tiếp của mỗi node tại cùng mốc MCU đọc, trễ có chủ đích 15 ms; không ngoại suy, bracket ≤25 ms, tuổi nguồn ≤50 ms. Lưu mốc read gốc và cặp thời điểm cho từng node, raw-group 5 ms vẫn được báo riêng, không đổi gate raw hoặc khẳng định ADC sync. Raw 60 s: 5245 nhóm N0 đủ 8, p95 8,915 ms, max 9,724 ms; kiểm khả thi chỉ timestamp (quaternion đơn vị giả) 2261/2261, max bracket13,290 ms/age27,572 ms. SYNTHETIC full demo 190 s 152.000 lượt, 2372/2372 frame, 39,53 frame/s, raw spread8,75 ms, aligned bracket10 ms; không phải đo MEKF/góc/hình hay latency thật. Sau hiệu chuẩn cần demo thực với flag, nếu PC lag dùng record-only+replay, vẫn giữ raw. Không nhập số mô phỏng vào bảng kết quả thật.

## 27/12 — B5.3 harness_02 PASS: dải cuối
**27/12 — B5.3 harness_02: PASS (AUDITED), dây/gá cuối.** 24.039 lượt đọc/30,000662 s, 8/8 node 98,977–101,542 lượt/s, p95 gap tối đa 11,292 ms, max gap 13,273 ms, CRC/sequence/count hợp lệ, không rail/zero-counter. N7 VCC–GND trong lúc thu **3,319 V** (user-reported DMM; đạt mục tiêu thiết kế 3,20–3,40 V, chưa đo ripple). [Bằng chứng](evidence/B5_3_SPI8_HARNESS_02_REVIEW.md). Lỗi harness_01 không nguồn đã qua khi cấp đúng nguồn; không cần đổi firmware/GPIO. Bước tiếp: session firmware đã nạp thì giữ nguyên, static60 → identity → endurance600 → accel-cal → layout; chỉ tiếp khi PASS từng bài. Read-time spread nhóm đủ 8 node p95 8,931 ms, max 9,697 ms; không đạt mục tiêu 5 ms, chưa nghiệm thu đồng bộ/dựng curve. Trước demo cần xử lý căn thời gian trên PC có kiểm chứng, giữ nguyên gate 5 ms cho raw group; không tự nới hoặc gọi ADC sync. Các mục trước đây là lịch sử.
Replay raw/CSV SHA-256 khớp byte; report semantic khớp (chênh float norm tối đa 4,3e−15), 7 host tests PASS sau sửa tolerance chỉ cho trường mean_accel_norm_g. Chưa kiểm bias, góc, kết quả MEKF hoặc độ bền 10 phút.

## 27/12 — follow-up harness_01
User xác nhận đã cắm sai chân nguồn nên không có điện áp cấp khi thử. Đây là nguyên nhân do người dùng xác định, chưa có lượt thu lại. Không kết luận lỗi firmware, GPIO hay module; cấp đúng 3V3/GND, kiểm điện áp rồi chạy harness_02.

## 27/12 — B5.3 harness_01 failed initialization (user terminal)
`run_end={duration_us:0,reason:"init_failed",node:0,counts:[0,0,0,0,0,0,0,0]}`; raw_transport/rate/p95/max FAIL, no_zero_sensor_counter_delta true because no samples; raw_error null, processing_complete true. Firmware END indicates failure before START; init routine can fail Bosch init, config or readback; it does not expose exact substep. Not CRC, rate, sync or calibration evidence. User has assembled dải and previously measured 3.25 V last node before capture. Preserve raw directory; test same session firmware MOUNT8 N0, N1 individually (power off before rewiring). Expose existing capture mount_node via CLI `--node` for static transport only, 30 s no profile. CLI help/invalid mode checked; existing 15 SPI8 host tests PASS (including MOUNT8 isolation and return to full acquisition). No firmware change; root cause unresolved. No raw/CSV/report audit yet.

## 27/12 — accel six-face calibration and read timing (CODE/HOST)

User requested actual read-rate/scan/spread/loss reporting, per-node gyro/accel and mounting
calibration, two-PC-filter/curve validation; MCU MEKF and Hermite extensions, magnetometer/PCB/mobile later.
Added accel-cal 365 s, offset-only from six FIT holds, six separate VERIFY holds; physical axes
and stillness checks, calibration saved with source hashes and same CS mapping, and correction
applied to both filters. Read timing uses disjoint N0-anchor windows and firmware scan profile.
Failed transport stops on first fault; no exact count of missing/duplicate packets on failed captures,
and no ADC sync claim. Baseline suite 184 PASS; 5 new focused tests PASS (including nonzero offsets,
wrong/moving/missing/failed-verify face, explicit provenance and timing groups).
SYNTHETIC ONLY full capture/replay: 292,000 records/365 s, 8/8 fit/verify PASS,
36,499 complete read windows with 2,100 us spread generated. Verified that marked synthetic
calibration is refused for physical use. No sensor evidence, no new firmware, no acceptance on real rig.
B5.3 harness first. See Tung_22. Report keeps approved four chapters; map proposed five content groups.

## 27/12 — dải cuối đã lắp (USER-REPORTED)
Tung báo đủ 8 node + dây, keo nến/fomex, dây vải khó co giãn, Velcro, spacing 6,5 ± 0,1 cm, ESP32 3,30 V và node cuối 3,25 V. Chênh 50 mV; đo khi cấp nguồn, chưa thu dữ liệu. [B5.3 as-built](evidence/B5_3_FINAL_HARNESS_AS_BUILT.md). Không có raw/report dây cuối, chưa thực hiện harness30 trong hồ sơ. Không ghi PASS. Cả 8 +Z lên/+Y sensor dọc N0→N7; cần 7 khoảng tâm chip đo thực trước layout.

## 27/12 — N0 pelvic reference and neutral yaw replay (CODE/HOST)

User confirms strip glued, N0 at pelvis; no new raw/full physical report. Keep IDs/CS,
one SPI/100 Hz, no mag, module/DevKit. Added pelvis_yaw.py, N0-local demo view,
yaw-demo 260 s with three explicitly confirmed returns, original outputs retained.
Host suite 184 tests PASS, 0 skipped; focused 11 tests passed after last gate/label edits.
Full generated static SPI8 wire replay 208,000 records, 4,334 valid groups, all three
neutral windows applied, synthetic PASS, altered CSV refused. This generated trace
has zero heading drift after bias; independent-offset/nonzero correction, common
rotation invariance, unconfirmed/nonflat/moving/gap rejection verified in unit tests.
No actual final harness, yaw drift correction in physical system, TN4 acceptance,
independent heading truth or firmware change. See Tung_21 for method and commands.

## 21/12 — log điện sau hàn do người dùng cung cấp (chưa audit)

Node, thư mục và firmware hash chưa rõ. Lượt đầu before 178,09° tĩnh PASS,
after 178,44° tĩnh FAIL; người dùng hỏi về rung tay. Lượt mới: `ĐÃ LƯU RAW; đã đóng COM.`
- Before: 179,36°, tĩnh PASS.
- After: 179,55°, tĩnh PASS.
- ACC X/Y/Z: [True, True, True]; GYRO X/Y/Z: [True, True, True].

Các gate tĩnh/phản hồi được báo đạt. Chưa có dòng KẾT QUẢ, raw/report để xác nhận
transport, verdict tổng và định danh node. 180° gần hướng −Z lên; điện-only không
chấm góc nghiêng. Chưa nhận tám kết quả, chưa kiểm gá, chưa nghiệm thu góc.
Lưu file gốc và gửi báo cáo theo node; nếu kết quả tổng PASS, chuyển module tiếp theo.

**21/12 — post-solder electrical check:** reused MOUNT8, added host-only
`--electrical-only` in check_spi_mount.py. Focused 8 tests PASS (5 existing
mount, 3 added electrical), including insufficient rotation/one missing gyro
axis, bad static or failed transport. No firmware change or upload; physical data pending.

## 21/12 — prep single-enclosure mounting screen

User is fabricating enclosures (headers downward), wants per-node evaluation
before making others. Extended env MOUNT8 selects one final logical CS, no
other sensor initialized/read; normal RUN8 resets all eight after a MOUNT8 in
same boot. 30s single-node CRC/raw and score windows before/held/after.
Runbook Tung_18; thresholds are functional engineering screening; reference
plane and visual axis/retention remain operator checks. 
Host: 176 tests PASS, 0 skipped; added 3 cross-language firmware/logger tests
(selected only with seven absent, wrong node/bad init/legacy rejection, return to
full8) and 5 numerical/decision tests (tilt, loaded/residual shift, noisy/missing
window, unknown level/visual, transport). Single-node mock raw through scoring
also checked; no physical hardware upload, angle calibration or box acceptance.

## 20/12 — B5.3–B5.6 software preparation ahead of harness

User requested autonomous local PASS progression and backup, while physical
strip/harness being built. New session env supports explicit 30–600 s requests,
legacy30 env retained; same original Bosch/API/config, 16bit count overflow guard,
raw recorder 2s silence watchdog. Workflow runner strict read-rate/gap, timed
identity, continuous 60s fit+60s verify, PC MEKF+complementary+gyro, measured layout
declaration, valid-group curve, reference scoring, replay/HTML/debug/summary.
Tests: python -m unittest discover -s tests -v: **168 passed, 0 skipped**.
Includes 60/600s host real sketch + Bosch simulated SPI, limit/no data/CRC,
identity false case, bias mismatch, known 30deg rotation/mount directions,
skew rejection and independent reference scoring. One separate generated wire
190s/152,000 records with static +Z and fixed biases was fully decoded and replayed:
2,000 valid curve frames, 33.333/s, max span2100us; generated timings not physical
evidence. Original binary/CSV/report audit reproduced; corrupted CSV refused.
No ESP32 cross-build/upload, real new test, GUI latency or hardware acceptance.
See SPI8_FINAL_WORKFLOW.md and Tung_16/17. Keep raw outside Git.

## 20/12/2026 — TXbuffer cải thiện rõ trên phần cứng; chuyển sang gá/dây cuối

[Đủ ba file](evidence/B5_2_2_SPI8_TXBUF_REVIEW.md) khớp 24.038 records/30,000663 s,2.960 packet,28 metric;
CRC/seq đúng và không rail/counter delta 0. Nhịp98,97–101,54/s,max gap13,297 ms,
0 gap >15 ms ở cả8. Mean Serial.write5,395 ms→0,042672ms,max 9,417 ms→0,050ms.
Mean giảm 99,21%,records tăng 9,17% so với profiling trước.
Chốt thử tối ưu UART trong phạm vi30 s trên bo trắng, không ép chạy thêm để đẹp số.
Spec95–105/s được đáp ứng ở phiên30 s, chưa đủ điều kiện nghiệm thu60 s/10 phút.
Bước kế: dải/gá/dây cuối, kiểm nguồn và mapping/timing, sau đó bias/căn hướng.
Không có mã/QC đổi trong lượt audit, không cần lặp hosttests.

## 20/12/2026 — audit timing và chuẩn bị thử UART TX ringbuffer

[Biên bản](evidence/B5_2_1_SPI8_TIMING_REVIEW.md): hai bộ đủ raw/CSV/report,
control 22.061records, profile 22.018records, CRC/seq đúng. Chờ Serial.write 13,914815 s
trong 30,010040 s window (46,37%), max 9,417 ms. Profile có28 metric đúng schema;
29 trong hướng dẫn cũ là lỗi đếm văn bản, không thiếu gói.
Đã đối chiếu mã HardwareSerial chính thức tag2.0.17 và thử request2048 byte TX buffer
trước begin; không đổi baud/delay/SPI/ODR/QC.159 host tests PASS,0 skip; có kiểm
đúng thứ tự cấu hình buffer trước begin và từ chối thu nếu setter không chấp nhận.
Host không đo lợi ích throughput thật. Chưa có ESP32 upload/capture bảnTX buffer mới.
Nguồn ZIP và hash nằm trong biên bản; không đẩy raw lênGit.

## B5.2.1 — chuẩn bị bài đo timing, chưa có dữ liệu phần cứng mới

Giữ source/config Bosch, pinout, SPI 1 MHz/ODR 100 Hz/UART 250000 và gate pilot.
Thêm PROF8 và PROFILE type 4 chỉ khi yêu cầu; summary 29 metric sau khi dừng mẫu,
không log mỗi mẫu. RUN8 vẫn có dữ liệu thường; parser cũ từ chối type 4.
158 host tests PASS,0 skip; thêm4 ca: profiling actual sketch/Bosch, chờ UART 4 ms
giả lập, tương thích thường/profile và summary sai/trùng/thiếu.
[Chi tiết](SPI8_TIMING_PROFILE.md). Chưa build/upload ESP32, chưa có control/profile
thật hoặc nguyên nhân được xác nhận. Người dùng được giao hai lượt 30 s để đối
chứng observer effect và giữ file trước khi sửa nút thắt. Không chạy lại test
riêng từng module vì không có câu hỏi kiểm đó.

## Cập nhật phạm vi theo người dùng — sau bản spec v1

**Quyết định cập nhật của người dùng:** mạch tự thiết kế chưa debug nên hiện
không sử dụng được; dùng ESP32-S3 DevKit và module BMI270 cho bản demo. Mạch
riêng để phát triển sau, người dùng tự trao đổi với GVHD, không đặt việc đó
thành điều kiện chặn tiến độ hiện tại. Hệ hiện tại không có từ kế; từ kế và
ứng dụng điện thoại để mở rộng. Giữ chuyển EKF lên ESP32 ở cuối lộ trình sau
khi bản PC chạy đúng với tám node thật; chưa có triển khai hoặc đo tài nguyên MCU.

Đã lập [bàn giao timing](NEXT_TIMING_HANDOFF.md) và bản đọc cho Tung.
Lượt này chỉ cập nhật quyết định/tài liệu; chưa sửa firmware, chạy profiling,
đo lại bo hoặc triển khai EKF trên MCU. Giữ nguyên bằng chứng phiên tám node
21.946 records, 89–93 reads/s và gap tới 26 ms.

## 19/12/2026 — kế hoạch một tuần và spec định lượng đề xuất

User báo còn một tuần; lập lịch làm việc 19–25/12 (chưa có hạn nộp chính thức),
[checklist](../Tung/Tung_10_Checklist_7_ngay_cuoi.md) và [spec v1](SYSTEM_REQUIREMENTS.md).
Spec nêu số/căn cứ/cách chấm, tách thông số hãng với mục tiêu engineering.
Chưa có chấp thuận của GVHD cho các chỉ tiêu số đề xuất; không gán chuẩn IEEE.
Không sửa code, dữ liệu, cấu hình hoặc gate kiểm; không có phép đo mới hoặc test
runtime trong lượt lập kế hoạch này. Tốc độ đã đo vẫn 89–93/s và hạn chế đã nêu.

## 19/12/2026 — đối chiếu lần thu tám SPI đầu tiên

[Đủ ba file](evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md) khớp 21.946 bản ghi,
2.564 packet, 30,006652 s, không CRC/sequence lỗi trong file nhận. Đạt gate
transport pilot. Tốc độ từng node 89,47–93,06 reads/s; gap tối đa 24,988–26 ms,
19,49–29,56% gap >15 ms. Chưa đạt kiểm nhịp đều 100 Hz và chưa biết số mẫu ADC
bị bỏ lỡ. N5 norm trung bình 0,98429 g cần giữ để đánh giá scale/bias.
User sửa mã theo Reason::TX; không có source/binary hash bo thật.
Bước kế: xác định thời gian đọc SPI/polling/gửi UART rồi tối ưu có đối chứng,
chưa chuyển INT1 hoặc coi đây là hiệu chuẩn/bias tám node.

## 19/12/2026 — sửa lỗi biên dịch TX trong B5.2

- Log PlatformIO người dùng xác nhận env esp32s3_spi_eight FAILED:
  dòng 213 `reference to 'TX' is ambiguous`, xung đột enum Reason với
  `static const uint8_t TX = 43` của variant esp32s3, Arduino 2.0.17.
- Tái hiện trên host bằng cách thêm hằng TX toàn cục vào Arduino stub:
  bản trước lỗi đúng dòng 213. Đổi tên mã lỗi nội bộ TX → TX_ERROR, vẫn giữ
  giá trị wire 5; không đổi GPIO, baud, schema, ngưỡng hoặc thuật toán.
- Host sau sửa: 154 tests PASS, 0 skip. Các bài SPI compile với stub chứa TX.
  Đây là kiểm hồi quy host, chưa phải build Xtensa/upload thật thành công.
- Lượt capture trước đó: đã đối chiếu report status failed/packets 0 và CSV
  chỉ có header; người dùng báo serial.bin trống, chưa có file bin để đối chiếu.
  Report SHA256: 720f692fa93245b198af5e54f379c106a88b8bfe3f05b1e109bc4002e559e13c.
  CSV SHA256: 0a7ebe9e08ddd33af445ddbb607c24648199b026b2066b32763d21f731c5a53c.
  Nguồn: hai tệp đính kèm lượt spi8_static_01; không đưa raw lên Git.
  Chưa có START nên chưa chấm bus/tám cảm biến hoặc tốc độ. Lỗi build cho thấy
  chưa thể xác nhận firmware tám node đã được nạp; không tự kết luận là lỗi phần cứng.
- Bước kế: pull, build/upload env tám node, chỉ chạy capture thư mục mới sau
  SUCCESS. Chưa có upload/capture thành công sau sửa.

## 18/12/2026 — Probe đủ tám CS đạt trên bo; chuẩn bị thu B5.2

- **Log người dùng:** tám module cùng cắm; `CS_PROBE_SUMMARY,OK=8,FAIL=0`.
  GPIO4/8/6/7/15/16/17/18 đều OK, mỗi readback `36,1,0,1` (CHIP_ID 0x24,
  trạng thái init có mã 1, ERR 0, kiểm tra cấu hình OK). Trường slot 0 được dùng
  lại ở mỗi probe; dòng GPIO cho biết CS thực tế. [Bước tiền kiểm](../Tung/Tung_08_Probe_tam_node.md).
- **Người dùng xác nhận:** 3V3–GND không thấy sụt áp trên bo lúc tiền kiểm,
  chưa có số đo min/max, vị trí module xa nhất hoặc giá trị khi thu kéo dài.
- **Code/host:** thêm env và logger [SPI8 v1](SPI_EIGHT_PILOT.md) để thu CRC
  30 s; 154 bài kiểm host đạt, 0 skip (gồm bốn bài mới). Sketch thật + Bosch C được chạy bằng mô phỏng tám chip; không phải build
  Xtensa, nạp ESP32, kiểm nguồn hay tốc độ UART thật.
- **Chưa thực hiện:** thu tám node thật, nghiệm thu nguồn khi thu, thử xoay
  riêng và bias tám node cùng phiên. [Lệnh đo](../Tung/Tung_09_Thu_tam_node_SPI.md).

## 18/12/2026 — Bias cặp 46 đạt khi đo lại; đủ dây cho tám node

[Lượt đo lại](evidence/B5_1_SPI_PAIRS_13_46_57_REVIEW.md) có 11.973 mẫu khớp
ba file. Dư bias tuyệt đối lớn nhất N4/N6 lần lượt 0,00262/0,00297 °/s; cả hai
đạt. Cả bốn cặp đã có đọc và bias tĩnh đạt theo từng phiên. Người dùng báo
đủ dây. Chưa có report probe đủ tám hoặc dữ liệu thu tám node.

## 18/12/2026 — Thu thật các cặp 13, 46 và 57 ở 250000 baud

[Đối chiếu ZIP](evidence/B5_1_SPI_PAIRS_13_46_57_REVIEW.md) `check_pair.zip`: 35.975 bản ghi khớp log/CSV/report, cả ba đạt đọc.
13 chạy qua GPIO8/GPIO7; 13 và 57 đạt bias tĩnh. Cặp 46 có gyro tăng trong
giây đầu BIAS, dư Z sau bù vượt ngưỡng; đo lại bias. Người dùng xác nhận
xoay cả bo nên chỉ chấm phản ứng chung, chưa xoay riêng. Chưa thu tám node
đồng thời.

## 18/12/2026 — Chuyển CS của N1 sang GPIO8

[Log đối chứng](evidence/B5_1_SPI_PAIR_13_INIT_FAILURE.md): GPIO7 đọc được mã
0x24, GPIO5 trả `F,init,0,-3` và `CS_PROBE,GPIO5,FAIL`. Đổi CS N1 từ GPIO5
sang GPIO8 trong firmware và logger; các GPIO khác và UART 250000 giữ nguyên.
Đã thêm `PROBE,ALL` để kiểm các CS một lượt, tiếp tục sau lỗi riêng lẻ.
150 bài kiểm host đạt. Chưa có log GPIO8/PROBE,ALL hoặc bản ghi cặp 13 theo sơ đồ mới.

## 18/12/2026 — Probe GPIO7 thành công ở UART 250000

[Log người dùng](evidence/B5_1_SPI_PAIR_13_INIT_FAILURE.md) có readback `0x24`
và `CS_PROBE,GPIO7,OK`. Chỉ xác nhận probe một module, chưa đo thông lượng thu
cặp. Bước đối chứng dùng cùng bộ dây và `PROBE,5` trước khi cân nhắc đổi CS.

## 18/12/2026 — Hạ baud UART cho bài hai node

Theo yêu cầu người dùng, firmware `esp32s3_spi_pair`, Serial Monitor và logger
đổi từ 460800 xuống 250000. Không đổi baud Upload, SPI clock, ODR, mapping CS
hay logic `PROBE`. Đã qua 148 bài kiểm host. Giữ nguyên các log phần cứng ở bản cũ; chưa thử trên bo ở
250000 và không suy đủ băng thông cho tám node.

## 18/12/2026 — Thêm probe một GPIO CS

Người dùng muốn đối chứng GPIO7. Đã thêm lệnh `PROBE,<GPIO>` để khởi tạo một
module qua GPIO đã nằm trong bảng CS mà không cần khởi tạo slot khác. Kết quả
host kiểm GPIO5/7, lỗi ID và từ chối GPIO ngoài bảng; 148 bài kiểm host đạt. Chưa thử probe trên
phần cứng; sơ đồ CS và logger V3 giữ nguyên.

## 18/12/2026 — GPIO5 thử lại vẫn dừng slot 0

[Phiên 9075dc4c](evidence/B5_1_SPI_PAIR_13_INIT_FAILURE.md) vẫn lỗi `-3` khi
khởi tạo slot 0, sau đối chứng qua được slot 0 trên GPIO4. Ưu tiên kiểm đường
nối CS GPIO5; chưa kết luận hỏng vi điều khiển, chưa sửa firmware.

## 18/12/2026 — Đối chứng GPIO4 qua slot 0

[Phiên 95de23c0](evidence/B5_1_SPI_PAIR_13_INIT_FAILURE.md) đọc ID 0x24 và
khởi tạo slot 0 (GPIO4) thành công, lỗi chuyển sang slot 1. Đây là lượt
khoanh lỗi, không có mẫu. So với các lượt GPIO5 dừng ở slot 0, cần ưu tiên
kiểm dây và tiếp xúc GPIO5; chưa kết luận GPIO5 hỏng.

## 18/12/2026 — Lượt 9ad2911d vẫn dừng slot 0 qua GPIO5

[Bộ file mới của cặp 13](evidence/B5_1_SPI_PAIR_13_INIT_FAILURE.md) có đúng V3,
`init_failed`, mã `-3` và 0 mẫu. Chưa có kết quả đối chứng GPIO4 trong lượt
chẩn đoán hiện tại. Chỉ đổi CS sang GPIO4, giữ các dây khác khi so sánh.

## 18/12/2026 — Lỗi slot 0 cặp 13 lặp lại

[Hai lượt thử lại](evidence/B5_1_SPI_PAIR_13_INIT_FAILURE.md) đều khớp file và
dừng với `-3` ở slot 0/GPIO5, không tới N3. Người dùng xác nhận đã thử thay
N1 bằng N0 từng hoạt động. Bước khoanh lỗi: chỉ cắm N0, so CS GPIO5 và GPIO4,
giữ nguyên nguồn/GND/bus SPI. Chưa quy lỗi cho module hay chân ESP32.

## 18/12/2026 — Cặp 13 dừng ở khởi tạo N1

[Phiên 5e674711](evidence/B5_1_SPI_PAIR_13_INIT_FAILURE.md): ba file khớp, đúng V3,
`init_failed` ở slot 0 với mã `-3`; dừng trước khi thử N3 và chưa có mẫu.
Kiểm lại đường đấu N1 → GPIO5 và lưu lượt mới. Chưa kết luận module lỗi.

## 17/12/2026 — Cặp 02 phản ứng khi xoay chung bo

[Phiên dd9775df](evidence/B5_1_SPI_PAIR_02_MOTION_REVIEW.md): đối chiếu ba file,
12.107 bản ghi. Hai node đạt đọc và bias tĩnh. Gia tốc khi đứng yên xấp xỉ 1 g;
gyro hai node tăng khi xoay cả bo (người dùng xác nhận). Hai pha này kiểm được
phản ứng khi xoay chung; bài xoay riêng chưa thực hiện, giữ report gốc `review`.
Không dùng để xác thực nguồn gốc linh kiện hoặc đo độ chính xác tuyệt đối.

## 17/12/2026 — Cặp 02 đạt đọc và bias tĩnh; chưa thử xoay riêng

[Đối chiếu phiên 483de67d](evidence/B5_1_SPI_PAIR_02_STATIC_REVIEW.md): ba file khớp,
12.108 bản ghi, seq liên tục, hai readback đạt. Bias tĩnh đạt cho cả hai node.
Người dùng giữ yên cả hai module trên cùng bo trong hai pha xoay, nên giữ nguyên
`review` và không đánh dấu đạt cách ly động. Chưa đổi firmware.

## 17/12/2026 — Upload bài hai node từ máy người dùng

Log Git của người dùng đã fast-forward lên `c94c2f1`. Log PlatformIO sau đó
báo `Hard resetting via RTS pin...` và `esp32s3_spi_pair SUCCESS`, 47,52 s.
Xác nhận mốc Upload theo log người dùng; chưa có log SPI hoặc report đo cặp.


## B5.1 V3 — bốn cặp thuận tiện cho dây bo test

- USER-DECISION: đổi sang N0+N2, N1+N3, N4+N6, N5+N7. CS theo từng node,
  bus chung, polling và các phép kiểm bias/đọc/xoay giữ nguyên.
- CODE + HOST: lệnh chứa hai mã node, firmware xác nhận ID/GPIO, CSV và hướng
  dẫn xoay dùng đúng nhãn. Kiểm bằng emulator bốn cặp, từ chối lệnh V2/cặp không
  hỗ trợ, và chạy logger giả lập cặp 13 để đối chiếu đủ hai ID CSV.
  147 bài kiểm host đạt, trong đó 18 bài nhóm SPI.
- **Chưa thực hiện:** build và nạp V3 lên ESP32 hoặc đo cặp thật. Không có file đo mới.
  Bắt đầu [cặp 02](../Tung/Tung_07_Test_bon_cap_SPI.md).


## 15/12/2026 — quyết định polling trước, INT1 dự phòng

USER-DECISION: ưu tiên polling cho cặp và hệ tám node, giữ nếu phép đo đạt;
nếu điểm nghẽn là phát hiện mẫu bằng polling, thử INT1 và so số đo trước khi mở
rộng. Ghi chú riêng tên chân in ở hàng phụ của module V1.3 và tên chân trên IC.
Cập nhật tài liệu; không đổi firmware, không thử phần cứng trong bước này.


## 15/12/2026 — B5.1 V2, CS theo thứ tự đầu J1

- USER-DECISION: ưu tiên đi dây cho đủ tám module, không cần giữ GPIO13/14 cho
  N0/N1. CS N0…N7 = GPIO4/5/6/7/15/16/17/18; MISO10/MOSI11/SCK12 giữ nguyên.
- CODE + HOST: chọn CS theo node trong lệnh PAIR; kiểm bốn cặp với bảng GPIO
  được kiểm độc lập trong emulator, đảm bảo các CS khác ở HIGH. Logger kiểm
  số GPIO và từ chối phiên V1 hoặc sai chân. 145 test host đạt, trong đó 16 test nhóm SPI.
- **Chưa thực hiện:** build/nạp ESP32 với V2, thử bốn cặp trên phần cứng, hoặc
  thu tám node trong cùng phiên. Giữ nguyên các kết quả một module cũ.


## 15/12/2026 — B5.1, gộp kiểm hai CS và bias theo cặp

- USER-DECISION: bốn cặp N0+N1, N2+N3, N4+N5, N6+N7 chung quy trình; chọn GPIO
  phù hợp với DevKit/module; ghi riêng bước đã làm, chưa làm và mức bằng chứng.
- CODE + HOST: thêm firmware/logging hai CS. Chuỗi đo có 3 s chờ, 20 s bias,
  20 s verify độc lập, 10 s xoay từng node. Kiểm riêng hai trạng thái đọc/bias
  và phản ứng của từng node dưới tác động. Ngưỡng pilot ở [hồ sơ bài cặp](SPI_PAIR_PILOT.md).
- Hồi quy host: 144 test/0 skip, trong đó 15 test nhóm SPI; bốn nhãn cặp đi qua
  firmware thật biên dịch với Bosch C và hai chip giả lập. Có ca một CS lỗi chip/
  mất dữ liệu, chèn reset, thiếu dòng và hai module cùng chuyển động.
- ESP32 build **chưa thực hiện**: toolchain PlatformIO/ESP32 không có trong môi
  trường agent. Chưa nạp hoặc chạy bất kỳ cặp nào thật. Không có file đo mới.
  N0 đã có bias từ lượt riêng bên dưới; chưa có bias N1…N7 hoặc đo tám node cùng lúc.
  Bước người dùng tiếp theo: [N0+N1](../Tung/Tung_07_Test_bon_cap_SPI.md).

## 14/12/2026 — bias gyro sơ bộ N0, fit và check riêng

Đối chiếu đủ sáu file: hai lượt N0 SPI v2, mỗi lượt 2.027 mẫu trong gần 20 s,
cùng boot và hai cửa sổ không chồng nhau (cách nhau khoảng 9,03 s).
Serial khớp CSV từng trường; số thứ tự liên tục, không lỗi đọc hoặc chạm rail,
cấu hình/vòng ghi đầy đủ và báo cáo khớp khi tính lại.

Lấy trung bình gyro ba trục của lượt sớm hơn, đổi đơn vị bằng 65,536 counts/(°/s).
Trừ vector đó trên các mẫu lượt muộn hơn; không ước lượng lại từ lượt check.
Kết quả: độ lớn sai lệch trung bình giảm trên cả ba trục trong lượt độc lập.
Fit có xung ngắn khoảng 7,4 s đồng thời accel dao động; không kết luận nguyên
nhân. Kiểm độ nhạy khi bỏ riêng cửa sổ 7,30–7,50 s cho thay đổi estimate nhỏ.
Kết quả chính vẫn dùng trọn lượt fit, không sửa file gốc hoặc xóa mẫu.

Đây là kiểm sơ bộ cùng phiên, không dùng để kết luận độ chính xác góc, nhiễu
chuẩn, bias qua nhiệt hoặc sau khi lắp/gá lại. Thông số bù riêng từng trục và
file gốc giữ ngoài Git. N1…N7 chưa làm bias; tiếp tục từng node hai lượt riêng.

## 14/12/2026 — hoàn tất kiểm riêng N0…N7 trên SPI v2

Đã đọc ba file mỗi thư mục (24 file tổng). ZIP mang tên `spi_N7_v2_01.zip`
chứa đủ N0…N7. N0 và N1 trùng từng byte với bộ v2 đã xem trước, không tính
thêm lượt. Tám luồng seri và mẫu khác nhau. Tất cả dùng marker SPI v2 và chân
MISO10/MOSI11/SCK12/CS13, CHIP_ID 0x24; cấu hình khớp trước/sau. CSV khớp
từng trường với serial; số thứ tự liên tục, timestamp tăng, 0 lỗi đọc,
0 raw rail, kết thúc đúng lý do thời lượng; tổng **16.022 bản ghi**.

| Module theo thư mục | node_id gốc | Mẫu | Khoảng đọc (s) | Lần đọc/s | Nguồn nhãn |
|---|---:|---:|---:|---:|---|
| N0 | 0 | 2027 | 19.984710 | 101.378 | Nhãn file khớp thư mục |
| N1 | 1 | 1981 | 19.980710 | 99.096 | Nhãn file khớp thư mục |
| N2 | 2 | 2007 | 19.982710 | 100.387 | Nhãn file khớp thư mục |
| N3 | 3 | 1991 | 19.984710 | 99.576 | Nhãn file khớp thư mục |
| N4 | 4 | 1979 | 19.987710 | 98.961 | Nhãn file khớp thư mục |
| N5 | 5 | 1996 | 19.982710 | 99.836 | Nhãn file khớp thư mục |
| N6 | 6 | 2011 | 19.987710 | 100.562 | Nhãn file khớp thư mục |
| N7 | 3 | 2030 | 19.980712 | 101.548 | Gán N7 theo thư mục và xác nhận người dùng. |

Người dùng xác nhận đã thay đúng module theo tên thư mục N4–N7. Dữ liệu thực
tế cho thấy N4–N6 cũng được ghi đúng nhãn; chỉ N7 lưu `node_id: 3`. N7 không
tự định danh bằng CHIP_ID và không gộp với N3; chỉ đối chiếu chức năng theo
ánh xạ người dùng xác nhận. Không sửa file gốc, không đưa ZIP lên Git.
Không cần đo lại cho mốc kiểm chức năng nếu ánh xạ đã xác nhận; nếu bài sau
cần dữ liệu có nhãn N7 nội bộ chính xác, ghi lượt mới `--node 7`.

Đây là tám lượt **riêng rẽ**, không chứng minh SPI nhiều node, đủ mẫu ADC,
tính toàn vẹn bit (pilot không CRC) hay độ chính xác góc. N0 có xung gyro
đã ghi chú ở lượt cũ, không dùng cả lượt để chấm nhiễu tĩnh. Tiếp theo chuẩn
bị thử N0 và N1 chung bus với hai CS riêng và kiểm xoay riêng từng module.

## 14/12/2026 — kiểm N1 riêng bằng SPI v2

**Đạt chức năng một module.** Nhãn log N1, firmware v2, MISO10/MOSI11/SCK12/CS13.
CHIP_ID 0x24, cấu hình đầu/cuối khớp; 1.981 dòng sáu trục khớp từng trường giữa
serial và CSV, seq liên tục. Báo cáo kết thúc `duration`/`complete`, 0 lỗi đọc,
0 raw rail. Tính độc lập từ hai timestamp MCU: **19,980710 s** và
`(1981−1)/19,980710 ≈ 99,096` lần đọc/s; khớp báo cáo. Ngưỡng thời gian của
lượt là 20 s sau 3 s chờ, không khóa số mẫu đúng 2.000. Đây là khoảng mẫu đầu
tới mẫu cuối theo MCU; bộ file không có đo độc lập thời gian đồng hồ máy tính.

Độ lớn gia tốc trung bình 1,00371 g. Pilot ASCII không CRC; không chấm bias,
nhiễu tĩnh, ADC completeness hoặc độ chính xác góc. N0 và N1 được thử riêng,
chưa ghép hai module. Giữ file gốc ngoài Git; bước kế là N2, cùng dây v2.

## 14/12/2026 — đối chiếu ba file N0 SPI v2 trên mạch thật

**Đạt chức năng một module trên sơ đồ v2:** MISO10/MOSI11/SCK12/CS13,
marker `bmi270_spi_one_pilot_v2`. Đây là bộ file khác lượt v1 bên dưới.

- CHIP_ID 0x24, init message 1, ERR_REG 0; cấu hình đầu/cuối khớp v2.
- `serial.txt` và CSV khớp từng trường của 2.027 mẫu sáu trục; seq 1–2.027 liên tục,
  node/boot khớp, timestamp MCU tăng, không lỗi đọc/reset ghi nhận, 0 raw rail.
- Lý do kết thúc `duration`, `status: complete`; đối chiếu với JSON và tự tính lại
  span 19,984710 s, nhịp đọc 101,377503 lần/s, trung vị khoảng đọc 10 ms.
- Độ lớn gia tốc trung bình 0,98929 g. Các cụm gyro trong khoảng 0,74–3,84 s,
  đỉnh độ lớn 54,52 °/s quanh giây 1,17. Chưa xác định nguyên nhân; không dùng
  cả lượt làm dữ liệu tĩnh sạch để hiệu chuẩn bias hay chấm nhiễu.

Seq là thứ tự bản ghi, 101,38 lần/s là nhịp đọc MCU với ODR cài 100 Hz.
Pilot ASCII không CRC và không xác nhận đầy đủ mẫu ADC, độ chính xác góc hoặc
nhiều node đồng thời. Chỉ ghi tổng hợp, không đưa ba file gốc lên Git.
Kế tiếp thay riêng N1 trên dây/firmware v2 và thu `--node 1`.

## 14/12/2026 — đối chiếu ba file N0 SPI v1 trên mạch thật

**Đạt kiểm chức năng một module.** Bộ `serial.txt`, `samples.csv` và
`report.json` báo firmware `bmi270_spi_one_pilot_v1`, chân cũ
MISO13/MOSI11/SCK12/CS10. Bộ ghi bằng v1 không xác nhận sơ đồ mới của v2.

- CHIP_ID 0x24, init message 1, ERR_REG 0; khởi tạo và cấu hình báo khớp trước/sau đo.
- Giải mã độc lập các dòng serial: 2.027 mẫu 6 trục khớp từng trường với CSV,
  seq 1–2.027 liên tục, node/boot khớp; không có reset/lỗi trong log.
- Kết thúc bình thường theo thời lượng; số ghi, thời gian đọc, các trung bình
  và bộ đếm cuối khớp khi tính lại. Span 19,981709 s, 101,392729 lần đọc/s.
  Khoảng đọc trung vị 10.000 µs; 0 lỗi đọc, 0 giá trị raw chạm rail.
- Độ lớn gia tốc trung bình 0,98900 g. Có xung gyro ngắn trong 0,44 s đầu
  (đỉnh độ lớn khoảng 9,04 °/s); chưa rõ nguyên nhân. Lượt đủ cho kiểm chức
  năng, không dùng làm lượt tĩnh sạch để hiệu chuẩn bias hoặc chấm nhiễu.

~101,39 lần đọc/s là nhịp quan sát tại MCU với ODR cấu hình 100 Hz, không
phải phép xác nhận nhịp ADC. Không CRC, không suy toàn vẹn bit/ADC, độ chính xác
góc hoặc tám node hoạt động. Ba file gốc giữ riêng; chỉ ghi tổng hợp ở đây.
Bước kế: cùng N0, nạp v2 và ghi thư mục mới trước khi chuyển N1.

## Đổi thứ tự dây N0 — SPI v2

Theo thứ tự hàng module do người dùng xác nhận, đổi sang MISO10/MOSI11/SCK12/CS13
trên DevKit J1 để giảm bắt chéo dây. Dây nguồn giữ nguyên; INT1 không dùng.
Firmware và script đều chọn marker v2, từ chối ghi nếu còn chạy v1 hoặc cấu hình
GPIO không khớp. `OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -v`:
**140 đạt, 0 skip**, gồm bài mới từ chối v1 hoặc chân không khớp trước `STATIC`.
Lời xác nhận nạp trước đó chỉ áp dụng cho v1. Chưa build/nạp ESP32 v2 hoặc có bộ file đo N0.

## Người dùng xác nhận đã nạp SPI v1, chưa có dữ liệu N0

Người dùng báo đã nạp xong firmware hiện tại. Ghi nhận USER-REPORTED; chưa có log
nạp để đối chiếu hay mẫu SPI thật. Bước tiếp là ghi 20 giây với `capture_spi_one.py`
và kiểm `serial.txt`, `samples.csv`, `report.json` trước khi thử N1.

## 13/12/2026 — dọn project để Build ở gốc luôn chọn SPI

Người dùng cho phép bỏ firmware I²C khỏi cây nhánh SPI để tránh build nhầm.
Log Windows trước đổi đã tạo ảnh của env `esp32s3` cũ; chưa xác nhận nạp
hoặc build SPI thật. Gốc repo hiện chỉ có env `esp32s3_spi_one`, mã SPI và
lớp SPI không đổi byte; thư viện Bosch và xử lý CRC/EKF giữ nguyên. Nhánh
`feat/b4-8-ekf`, mốc 2127a57 và lịch sử chứa đầy đủ firmware I²C/host runner.

`OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -v`: **139 đạt,
0 skip**. Các bài SPI tiếp tục biên dịch sketch + Bosch C trên host. Bốn nhóm
kiểm CRC/live/review phát lại bảy luồng host I²C V2 đã đóng băng để giữ kiểm
hồi quy nhưng không còn biên dịch firmware I²C trong nhánh hiện hành. Xem
[nguồn fixture](../tests/fixtures/I2C_V2_HOST_TRACES.md). Chưa build/nạp SPI
ESP32 tại lần dọn này; chưa có mẫu thật N0.


## 12/12/2026 — B5.0 đo nguồn module (USER-REPORTED)

Người dùng báo đo được 3,3 V trên cả tám BMI270. Cập nhật hoàn thành bước đo
nguồn theo xác nhận; chưa ghi nhận cấu hình tải đồng thời, VDDIO, build/nạp hoặc
capture SPI. Kế tiếp: đấu riêng N0 và ghi 20 giây theo Tung_06.

## 12/12/2026 — B5.0 code/host, chưa có phép đo SPI thật

User xác nhận có Dupont + đồng hồ; nhãn chân module trùng ảnh và header đã hàn.
Đồng thời chốt quy tắc: phần chỉ được giao/hướng dẫn mà chưa gửi report/file hoặc
xác nhận đã làm thì **chưa thực hiện**. Code/host test của agent ghi riêng; không tự
đánh dấu thao tác của user hoặc PASS vật lý từ kế hoạch.

Triển khai pilot riêng `spi_one_pilot/` + `capture_spi_one.py`, nhánh
feat/b5-0-spi-one từ2127a57. Không thay root I²C/Bosch/CRC/filter. Mode0/1MHz,
GPIO10–13, UART115200, cấu hình100 Hz/±4g/±500dps, chờ3s/ghi20s, không CRC/bias/AHRS.
Giữ raw ASCII/CSV/report; kiểm readback đầu/cuối, ID/init/error, boot/node/seq/time,
kết thúc/count, từ chối ghi đè; giữ failed prefix.

Kiểm: `OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -v`:
**139 đạt,0 skip** (129 cũ+10 mới). Host g++ biên dịch actual sketch, liên kết
actual vendored Bosch C; chip/SPI/register/UART/clock là giả lập. Kiểm dummy-byte
không bỏ hai lần, CS, init/config, sai CHIP_ID, mất/no-data/STOP, busylabel,
parser thiếu/lặp/sai node/reset/source/config, bảo vệ output và hash vendor.
Chưa có toolchain PlatformIO/ESP32 trong môi trường; **không có ESP32 build/flash**.
Validation: [B5_0_SPI_ONE_HOST_VALIDATION.json](validation/B5_0_SPI_ONE_HOST_VALIDATION.json).

**N0…N7: chưa thực hiện bài SPI thật.** Nhãn từng module, nạp/chạy và đế fomex
mẫu chưa có report/xác nhận. Số đo nguồn đã cập nhật ở mục trên. Bước kế: bài N0 ở
[Tung_06](../Tung/Tung_06_Test_tung_module_SPI.md), gửi3file + VCC; review rồi N1…N7.
Complete của pilot chỉ hoàn tất ghi chức năng; chưa chấm accuracy/bias/8node/ADC.

## Quy ước bằng chứng

- **Reported:** người dùng xác nhận, chưa đủ raw đối chiếu.
- **Host/mock:** kiểm phần mềm; không là dữ liệu đo bo thật.
- **Reviewed hardware run:** đủ tệp người dùng thu, được giải mã/đối chiếu độc lập.
- PASS luôn gắn phạm vi, không đồng nghĩa đồ án hoàn thành.

## Những phần nền đã làm trước repo

| Phần | Trạng thái | Giới hạn / hành động |
|---|---|---|
| Khởi tạo/nạp BMI270,6trục/đơn vị | Đã chạy trên1I²C | Giữ Bosch core/config baseline |
| Xác định±X/Y/Z | Người dùng đã xác nhận | Chưa bộ hiệu chuẩn định lượng6mặt |
| Bias60 s + verify60 s độc lập | Đã chạy theo phiên | Không dùng bias hằng cho module/boot mới |
| Static60 s và bản ghi10 phút | Đã phân tích | Phút đầu10 phút có userchạm; không coi toàn bộ là static sạch |
| Gyro/tiltX-Y, quaternion/replay/live1node | Chức năng pilot đã chạy | Chưa yaw tuyệt đối/latency chuẩn/angle accuracy đầy đủ |
| GócX repeat03/04/05 | Đã đánh giá3lượt sơ bộ | Gá cũL16,2/H5,9; mean21,6835°,SD0,3947°; không tự dùng lại kích thước |
| GócY01/02/04 | Đã đánh giá3lượt sơ bộ | Gá cũL10,8/H5,9; mean33,9880°,SD0,8867°;Y03rơi, chỉchẩnđoán |
| B5môphỏng8node | User đã xem hết chức năng | Synthetic thẳng/C/S/3D, không thay8node thật |
| B4.3protocoldemo | User gửi PASS đúngcounts | Synthetic:200clean;195acceptedfaults,1CRC,1oversized,1EOF,1N3invalid |

Chi tiết/source links cũ trong [archive](archive/LO_TRINH_TUNG_CHECKLIST_v1_32.md).
Không yêu cầu lặp lại X/Y hoặc sáu tư thế cầm tay chỉ vì đổi chỗ lưu code.

## B4.4 V1 — lỗi thật đã xử lý

User build/nạp/chạy V1: bias/verify đi qua; chỉ1gói rồi no_data, start128828612,
end128837016µs (chỉ8404µs), CRC/read/tx0theolog. Chưa đủ4fileV1 để kiểm byte độc lập.
Đã tái hiện với mockI²Ccóthờigian: loop-startnow cũ hơn last_fresh làm uint64underflow.
V2 dùng nowUs sauI/O+guard. Giữ QC, không tăng timeout để che lỗi.
Xem [chi tiết sửa](archive/V2_TIMEOUT_FIX.md).

## B4.4 V2 — reviewed hardware run crc_i2c_02

- 07/12/2026, đủ CSV/serial.bin/metadata/events.jsonl; nguồn/hashes trong evidence.
- 5933rawN0 +41531OFFLINE rows=47464CSV;134events/6067acceptedpackets.
- Mọi raw/status/counter/time/unit và event payload khớp binary; frame0…5932/read1…5933.
- run_endduration60,000962s; readspan59,991852s;98,880095reads/s;0read/tx/CRC trong run.
- 93COBSreject đều trướcREADY; không là lỗi của đoạn ghi60 s.
- Mean gyro raw đoạn thứ ba sau trừ bias[-.003158,-.007119,+.001178]deg/s;
  không fit lại. Calibrationraw không log nên chỉ kiểm được summaryCRC của bias/verify.
- Normmean1,008798920g, cótransientngắn; chưa noise-lab/angletruth.
- **PASS một phiên thường**, chưa fault/recovery/lâu dài. SDreadinterval320,233µs còn mở.

## Host/software

- V2:18raw-protocol+18live/session/actualmain-mock tests đã qua trước starter.
- Regression I²C mock150µs status/750µs data: V1tái hiện1frame/no_data;
  V2mock60 s6000record/span59,9902s/duration; genuine starvation vẫn timeout>1s.
- Kiểm sau tổ chức thư mục sẽ ghi ở docs/validation/REPO_LAYOUT_VALIDATION.json.
  Source firmware/runtime được giữ nguyên; chỉ điều chỉnh đường dẫn test/demo.
- Host g++ với realBoschheaders nhưng mockArduino/Wire/Boschcalls không thay ESP32 build/flash.

## Chờ thực hiện

- [x] B4.5.1 Ctrl+C/lưu prefix, recovery_cancel_01, reviewed hardware capture.
- [x] B4.5.2 reset: phát hiện boot mới, giữ prefix, không ghép boot vào CSV.
- [x] B4.5.3 mấtUSB: serialexception/lưu prefix trong lượt thử ngắtUSB.
- [x] B4.5.4 phiên mới sau cắm lại:5933N0/60 s, duration/transportQCđạt.
- [ ] SPI1→2→8, nguồn/dây/CS/mapping và thông lượng thực.
- [ ] Heading/gá chung,7 khoảng cách, curve thật có chuẩn đối chiếu.
- [ ] EKF offline so baseline trên cùng raw và chuẩn, tách tuning/test.

Sau mỗi lần thử thêm mục có: mục đích → cấu hình/commit → thao tác → dữ liệu/hash →
kết quả → giới hạn → bước tiếp. Không chỉ ghi “PASS” thiếu bằng chứng.

## B4.5.1 — recovery_cancel_01, 07/12/2026

- Mục đích: Ctrl+C trong recording phải giữ dữ liệu đã nhận, không báo complete.
- Baseline repo đọc trực tiếp b081b186ecf203fc6f3d8fda277822be86ee975c,
  firmware markerV2/configI²CnhưB4.4. File capture không nhúng buildcommit;
  không coi marker là chứng cứ nhị phân firmware khớp tuyệt đối sourcecommit.
- Thao tác: filename/notes và operator_interrupt phù hợp bài chủ động hủy;
  đủ4file gốc. Không có video/thời điểm bấm phím để khẳng định walltime.
- Đối chiếu độc lập COBS/struct/zlib bằng tools/analyze_cancel_run.py,
  dùng independent decoder tools/analyze_crc_run.py, không import live logger/decoder.
- 271N0,1897OFFLINE,2168CSV,132event,403completedpacketsCRCđạt;
  frame0…270/read1…271; không ghép boot hoặc phiên khác.
- Readspan2,72884s/98,94314reads/s; SD323,929µs. Không cần lặp bài vì ngắn hơn
  hướng dẫn chờ khoảng10s: đã có dữ liệu trong recording và hủy đúng.
- CSVraw/status/counter/time/unit và132event JSONL khớp binary; metadata config,
  bias/verify/run_start/partial_capture/decoder totals khớp. Không railraw.
- Bias và verify được kiểm qua các summary có CRC; không công bố số đo từng trục ở repo.
- PASS lưu prefix và phân biệt cancelled/operator_interrupt. Không run_end/QCcomplete.
  EOFfragment98byte được giữ ởserial.bin, truncated_eof=1, không làCRCerrorgóihoànchỉnh.
- Giới hạn: không xác nhận STOPack, mọi framephátrađềuđượclưu, fsync/powerlossdurability,
  reset/ngắt/reconnect/ADCcompleteness/8node. phase=recording là pha cuối trướchủy.
- [Báo cáo tổng hợp](evidence/B4_5_CANCEL_01_REPORT.md). Báo cáo chi tiết, hash và
  nguồn dữ liệu giữ riêng; không đưa liên kết riêng tư hoặc tệp đo lên GitHub.
- Bước tiếp: B4.5.2 recovery_reset_01 theo [hướng dẫn](RUN_RECOVERY.md).


## B4.5.2 — reset trong recording, 07/12/2026

- Mục đích: phát hiện ESP32 reset và không ghép boot mới vào CSV phiên cũ.
- V2/config I²C giữ nguyên. Repo trước cập nhật ở eabec5a; capture không nhúng buildcommit.
- Đủ4file và console failed/device reset-source change trongrecording.
- Đối chiếu độc lập:2379N0/19032CSV;2512góihoànchỉnh(133event),0 CRCerror.
- Frame/readseq liên tục, CSVraw/status/counter/time/unit khớpbinary; metadata và
  toàn bộJSONLevent khớp. READY mới có bootkhác, seq0, MCUclockkhởiđộnglại;
  không có bản ghi bootmới trongCSV.
- 93COBSreject đều ởbiên sauframecũcuối và trướcREADYmới;0reject trongprefixđo,
  EOFfragment0. Không coi chúng là93mẫu ADCmất hoặc93CRCerror.
- Giữ24,052859s dữliệu; không phải phiên60 scomplete, chưa chứng minh mọiframephát
  đãnhậnđủ hoặc latency từnhấnnútđếnpháthiện. Summarybias/verifyđạt, rawhaiđoạnkhônglog.
- PASS phát hiện reset/lưu prefix/boot isolation. Không nâng thành mấtUSB/reconnectPASS.
- Công cụ tools/analyze_reset_run.py dùng independent decode/require. Từ chối ba
  bản sao giảcomplete, sửaCSVboot và sửabytebinary; hashnguồngiữnguyên.
- [Báo cáo tổng hợp](evidence/B4_5_RESET_01_REPORT.md); chi tiết/hash giữ riêng.
- Bước tiếp B4.5.3 recovery_unplug_01, sau đó B4.5.4 phiênmớithànhcông.

## B4.5.3 — serial disconnect trong bài rútUSB, 07/12/2026

- Baseline repo trước cập nhật 1ce13ca, V2/logger/config giữ nguyên.
- Đủ4file và console failed/GetOverlappedResult-PermissionError, phase recording.
- Đối chiếu độc lập5742N0/45936CSV, readspan58,059849s,98,88073reads/s.
  5874góihoànchỉnh gồm132event,0 CRCerror/rejectedblock;64byteEOFfragment.
- CSVraw/status/counter/time/unit vàJSONL/meta/config/biasverify/partial_capture
  khớp. Mộtboot, frame/readseq liên tục, không run_end/falsecomplete.
- PASS xử lý serialexception và giữ prefix trong bài ngắtUSB đãhướngdẫn;
  chuỗi lỗi không tự chứng minh duy nhất rútUSB hoặc thiếuquyềnadmin.
- tools/analyze_cancel_run.py thêm --kind unplug, defaultcancel không đổi.
  Hai bộcancel/reset cũ vẫn đạt; ba bản sao giảcomplete/sửaCSVunit/sửabytebinary
  bị từchối. Tệp gốc giữ nguyên. Chi tiết/hash giữ riêng.
- Giới hạn: không chấm timeoutstale thực vì lượt này đi đườngserialexception,
  không fullstream/latency/fsync/autoreconnect/ADCcompleteness/8SPIclaim.
- [Báo cáo tổng hợp](evidence/B4_5_UNPLUG_01_REPORT.md).
- Bước kế B4.5.4 recovery_resume_01, freshbias/verify và ghi60 s khônggiánđoạn.

## B4.5.4 — phiên mới sau cắm lại, review08/12/2026

- Mục đích: mở phiên mới sau ngắtUSB, freshbias/verify và ghi60 s bình thường.
- V2/configI²Cgiữ nguyên; repo trước cập nhật7ec539c, không có buildcommit nhúngtrongcapture.
- Đủ4file:5933N0/47464CSV/133event/6066góihoànchỉnh. Session/bootkhác lượtUSB,
  bias summarykhác, createdtime sau; không dùng lại phiên/biascũ.
- Duration60,005948s, readspan59,996838s,98,871877reads/s; SD318,613µs.
- Mọi raw/status/counter/time/unit CSV, eventJSONL/meta/decoder/run_endcounts khớp
  binary. Tính lại mọi gateQCđạt. 0 CRC/read/tx/reject/EOFfragment; N1…N7OFFLINE.
- Eventlog bắtđầu1 thayvì0, không giảđịnh READYđầuđãđượclog; sequence quan sát
  liên tục. Côngcụ thêm --prefix, defaultcrc02giữ. Tăng kiểm summariesbias/verify.
- Baselinecrc02/cancel/reset/unplug vẫn qua. Ba bản sao sửa run_endcount/CSVunit/
  binarybyte bịtừchối, tệp gốcgiữnguyên.
- PASS manualresume. Bốn bàiB4.5đãchọnđềuđạt; không nâng thành auto-reconnect,
  stale-timeoutphầncứng/reliabilitydàihạn/ADC/8SPIaccuracyclaim.
- [Tổng kết](evidence/B4_5_RESUME_01_REPORT.md). Báo cáo chi tiết giữ riêng.
- Bước kế [reviewPR](B4_5_REVIEW.md), rồi B4.6 attitudeoffline trên rawCRC cósẵn.

## B4.6.1 — baseline attitude offline trên CRC, 08/12/2026

- Nhánh feat/b4-6-attitude-crc từ319b897, tách khỏi PR#1 B4.5.
- Trích nguyên các hàm multiply/from_euler/up_in_body/advance/to_euler/estimate
  từ BMI270_AngleReference_XY/estimate_attitude.py; bỏ CLI/loaderASCII cũ.
  PipelineCRC mới kiểm đủ4file và chỉ lấy N0 raw, trừ sessionbias đúngmộtlần.
- MCU read time là nguồn dt; không refit bias/recenter/yaw reset/resample/gap bridge.
- Kiểm bitwise q/Euler với5933mẫugyro-nghiêng cũ; không yêu cầu đo mới.
- Chạy resume5933mẫu; quaternion chuẩn hóa, PNGrender headless; cùngCSV/summary
  lặp lại giốngtừngbyte. Kết quả góc/hash đo/đồthị giữ riêng, không commit.
- 45 host tests qua, 0 skip: 36 cũ + 9 mới. Oracle analytic cho roll/pitch có dấu, quaternion
  exponential khi dt không đều, unwrapyaw450°, gravityfeedback, input lỗi;
  adapter thử trên fixture actualmain-mock, doublebias/determinism/integrityguards.
- Sửa đónghandleCSV trong independentreviewer để tránh ResourceWarning/Windowslock;
  không thay gate hoặc runtime acquisition.
- [Biên bản kiểm](validation/B4_6_OFFLINE_VALIDATION.json).
- Chưa Windows GUI/liveCRC/EKF/newhardware/independent angle accuracy.
- Bước kế user chạy theo [hướng dẫn](RUN_ATTITUDE_CRC.md), xem PNG rồi B4.6.2live.


## B4.6.1 — người dùng xác nhận PC đã xuất ảnh

User gửi ảnh đồ thị đúng bố cục và xu hướng baseline. Ghi reportedPCrun/ảnh,
không tuyên bố đã hash/đối chiếu CSV hoặc summary mới từ PC user.

## B4.6.2 — code liveCRC và kiểmhost,08/12/2026

- Trên cùng feat/b4-6-attitude-crc, basecf71ac4. Không đổi firmware/driver/bus/config,
  packetlayout/QCgate/dependency. capturePC thêm callbacksauvalidation và stop_event.
- Worker ghi raw/filter/derived, GUI mainthread chỉ vẽ snapshot cógiớihạn;
 6000framefixture vẫn được lưu đủ khi mailbox chỉgiữ3000điểm.
- Progressbias/verify, counterLIVE/cuesX-Y, khối3D/đồthị, stale>1s giữ hìnhcuối.
- Operatorstop/close là cancelled, không complete; reset/CRC/stale/IOerror vẫnfail.
- Tracker vs offline trên resume đãcó: qdiff≤2,3e-16, Eulerdiff≤5,1e-13deg.
  Đây là numericparity, không angle accuracy.
- 56 host tests, 0 skip, 0 ResourceWarning; 45 cũ + 11 mới. Có end-to-end worker với
 serialfixturecomplete/readerror/openerror, không là USB thật.
- HeadlessGUIrender/cuestest đạt, chưa GUIWindows hoặc physicallive.
- [Biên bản](validation/B4_6_LIVE_HOST_VALIDATION.json).
- Chờ user [chạy live_crc_01](RUN_LIVE_ATTITUDE_CRC.md), gửi sáu file vàconsole.


## B4.6.2 — live_crc_01 reviewed hardware capture,08/12/2026

- Đủ6file user cung cấp; user xác nhận GUI cậpnhật khi nghiêngX/Y và lưuxong.
- 5933 N0/47464 raw CSV/5933 derived,133 event/6066 packet; duration60,005967s,
 readspan59,996862s,98,871838reads/s.0 CRC/read/tx/reject/fragment.
- Đối chiếu độc lập binary/CSV/events/meta/units/QC, derivedhash/count/IDs/times.
  Batch từ raw+fixedbias khớp mọi quaternion/Euler/norm/gyro-only đãlưu tới precisionCSV.
- TrướcOPEN có2eventidle/info nhãn cũ; sauOPENtấtcảkhớp phiênmới.
  Rawcounter24bitwrap1; sửa reviewer, không sửa measurement/meta hoặcgate.
- 61 host tests,0 skip:56 cũ+5 mới cho wrap/preOPEN/postOPENfail và audit6file.
- File có chuyểnđộng/gia tốcđộng, không dùng đánhnoise tĩnh hoặc angle accuracy.
  Yaw thayđổi không có mốc ngoài, không tự gọi toàn bộ làdrift.
- [Báo cáo](evidence/B4_6_LIVE_CRC_01_REPORT.md). Hash/đồthị/chi tiết giữ riêng.
- Chốt chức năng capture/live math một node; GUI là reporteduser, chưa latencychuẩn.
- Sau hỏi đáp: chuẩn bị nối hướng nhiều node vào3D bằngSYNTHETIC cónhãn;
  realcurve cần đủnode/mount/heading/khoảngcách thật. Hệcuối8SPI giữ nguyên.


## B4.7.1 — orientation8 → curve,08/12/2026

- Nhánh feat/b4-7-curve-pipeline từ8cdfaac, giữ B4.6/main nguyên.
- Phục hồi nguyên curve_geometry.py và14bài toánB5; thêm12bài pipeline+1NodeVM.
  Tổng88tests/0 skip. Sửa đổi không chạm acquisition/firmware/Bosch/dependency.
-12scene/174frameSYNTHETIC,167OK/7reject cóchủđích. Truth giải tích tách khỏi
 tíchphân; qWB/qSCnoncommuting đúngthứtự; dữliệu cũ/thiếunode/epoch/mixedsource
 không vẽcurve. Gásai cócờready vẫncóthểvẽsai: không chứng minh physicalcalibration.
- Dùng6filelive_crc_01 đãaudit đểkiểm mộtframecuốiMEASURED: thiếuN1…N7/points0.
  Không nhân bảnN0, không cấp7 khoảngcách hoặcheadinggágiả.
- NodeVM DOM/canvasstub kiểm174synthetic+1measured rendergate; không browser thật.
- [Biên bản](validation/B4_7_PIPELINE_VALIDATION.json).
- Bước user: RUN_CURVE8_PIPELINE.md, mởpreviewSYNTHETIC vàone-node, gửisummary/ảnh
  nếu khácmongmuốn. Chưa đánh dấu userGUIBrowserPASS/8SPIphysicalPASS.


## B4.7.1 — người dùng xác nhận giao diện, 08/12/2026

- Đọc hai summary và so sánh toàn bộ trường với tham chiếu: khớp.
- SYNTHETIC: 12 scene / 174 frame, 167 OK và 7 lần từ chối có chủ đích đúng số lượng.
- MEASURED một node: 1 frame được chọn, INSUFFICIENT_NODES đúng; hardware_eight_node_validated=false.
- Người dùng xác nhận đã xem hết và ổn. Đây là xác nhận từ người dùng, chưa kiểm render tự động trong trình duyệt.
- Hoàn tất phạm vi phần mềm và kiểm tra thiếu node; chưa kiểm chứng 8 SPI, hiệu chuẩn hoặc độ đúng đường cong.
- [Biên bản](evidence/B4_7_USER_PREVIEW_CONFIRMATION.md).
- Bước kế: [chuẩn bị SPI](NEXT_SPI_CHECKLIST.md), chờ link/mã/pinout để chốt GPIO và nguồn.

## B4.7.2 — raw mô phỏng → 8 bộ lọc độc lập → curve, 08/12/2026

- Thêm attitude8.py, simulate_attitude8.py và hướng dẫn trong cùng nhánh B4.7.
  Không sửa firmware, Bosch, capture/live một node, math core hoặc dependencies.
- Dùng quỹ đạo RPY giải tích; body rates kiểm độc lập qua R^T dR/dt.
  Gia tốc chỉ chứa trọng lực cộng nhiễu/lượng tử hóa; không mô phỏng tịnh tiến/nhiệt/da.
- Fit/verify bias độc lập trên 600 + 600 mẫu/node; lưu raw cả hai cửa sổ.
  Đây là 6 s + 6 s mô phỏng, không đổi quy trình phần cứng 60 s + 60 s.
- 725 raw frame / 5.800 raw node record qua codec CRC; 695 frame hướng được xuất.
  Trường hợp căn chỉnh lại giữ 30 raw frame prefix để thiết lập trạng thái bộ lọc.
- Năm trường hợp: clean 401 OK; mất N4 và gap N2 mỗi loại 30 OK + 51 bị chặn;
  restart/căn chỉnh cũ 30 OK + 51 epoch mismatch; căn chỉnh mới 51 OK.
  Tổng 542 OK / 102 INSUFFICIENT_NODES / 51 CALIBRATION_EPOCH_MISMATCH.
- Node lỗi bị chặn riêng, node khác vẫn cập nhật; restart phải đổi epoch. Đổi nguồn,
  boot, session, frame sequence hoặc thời gian chặn toàn bank, không tự nối khoảng mất.
- 104 host tests đạt, 0 skip: 88 bài cũ + 16 bài mới. Sau cập nhật chú thích preview,
  chạy lại đủ 16 bài mới đạt. NodeVM kiểm toàn bộ 695 frame với canvas giả lập.
- Chưa kiểm 8 SPI thật, ADC synchronization, angle/curve accuracy, Kalman/EKF hoặc
  giao diện mới trên máy người dùng. Phần cứng hiện vẫn 1 BMI270 I²C + ESP32-S3 N16R8.
- [Biên bản tự động](validation/B4_7_2_AHRS8_VALIDATION.json).
- Việc tiếp: người dùng chạy [RUN_SYNTHETIC_AHRS8.md](RUN_SYNTHETIC_AHRS8.md),
  xem 5 trường hợp và gửi summary; không nạp firmware hoặc đo lại X/Y.


## Chốt yêu cầu triển khai EKF — 09/12/2026

- Người dùng yêu cầu đồ án có Kalman; chốt triển khai và đánh giá EKF sáu trục.
- Đây là cập nhật yêu cầu/lộ trình, chưa thay thuật toán hoặc firmware.
- Giữ complementary baseline; EKF làm trên PC trước, kiểm offline rồi đa node.
- Chưa có kết quả EKF. 104 host tests thuộc bản trước, không phải kiểm EKF.
- Chỉ sửa tài liệu trong lần cập nhật này; không chạy lại kiểm thử runtime.
- [Kế hoạch và điều kiện hoàn tất](PLAN_EKF.md).

## Tổng hợp BOM và bàn giao báo cáo — 09/12/2026

- Người dùng cung cấp link/ảnh bo ghi BMI270 V1.3, hàng chính 7 chân và hàng phụ 3 chân;
  chưa có xác nhận nhận hàng hoặc kiểm điện. Pinout quan sát đủ nhóm SPI chính.
- Chốt dây 26 AWG đỏ/đen, 28 AWG vàng/trắng; nhãn hai đầu, CS0…CS7 riêng.
  Chiều dài để sau theo yêu cầu, không hỏi lại link sản phẩm đã có.
- Chọn nguồn mục tiêu 3V3 từ DevKit, cần kiểm từng bước 1 → 2 → 8 và điện áp nội bộ;
  chưa xác nhận đủ tải. Header/Dupont dự kiến 2,54 mm cần đo bo thật.
- Thêm [HARDWARE_BOM](HARDWARE_BOM.md), [REPORT_HANDOFF](REPORT_HANDOFF.md)
  và [REPORT_EVIDENCE_MATRIX](REPORT_EVIDENCE_MATRIX.md); cập nhật các điểm vào README/AGENTS/STATUS.
- Chỉ sửa tài liệu; không đo mới, không đổi code/tests/firmware/raw. Không gán 104 tests cũ
  thành kiểm BOM, EKF hoặc 8 SPI. Kiểm đường dẫn nội bộ và phạm vi thay đổi tài liệu.
- B4.7.2 vẫn chờ user summary/GUI; EKF bắt buộc chưa triển khai; mẫu LaTeX chưa nhận.

## B4.8 — constrained MEKF sáu trục offline, 10/12/2026

- Nhánh mới feat/b4-8-ekf, từ e6f6c87 của B4.7 (gồm BOM/bàn giao báo cáo).
- Thêm attitude_ekf.py: quaternion danh định + bias còn dư, covariance lỗi 6×6;
  Phi frozen-rate, Qd tích phân có cross term, residual trọng lực 2D, norm/angle/NIS
  gates, gain projection, Joseph/reset và latch dữ liệu/time không hợp lệ.
- Chẩn đoán gain không ràng buộc thấy yaw bị kéo qua covariance. Bản cuối chiếu
  hiệu chỉnh quay/bias vào mặt phẳng vuông góc h. Đây là quyết định thiết kế sau
  chẩn đoán; không tune fixed bias/cấu hình theo raw. Chưa chứng minh consistency.
- Giữ complementary/gyro-only nguyên trạng. compare_filters.py dùng cùng t/input/
  khởi tạo; xuất CSV/PNG/HTML/JSON nguyên tử, từ chối ghi đè và -O với capture.
- Sáu ca giải tích mỗi ca 2.001 mẫu/20 s, seed cố định; có bias, noise, quay 3D,
  dt 8/12 ms, xung tịnh tiến, false-gravity chậm và yaw unobservable.
  Ca false-gravity: RMSE nghiêng EKF khoảng 7,089°, complementary 6,402° — EKF kém.
  Chỉ là số mô phỏng; không phải threshold/sai số thật. Không định lượng phase lag.
- Tám EKF/P/bias/clock riêng trong attitude8_ekf.py; synthetic raw qua codec → bank →
  curve: 121 OK, mất N3 trả INSUFFICIENT_NODES/0 điểm. Calibration/heading/gá mô phỏng
  được biết trước; không chứng minh hiệu chuẩn hoặc dựng curve thật.
- Hai bộ một node CRC trước đó, mỗi bộ 5.933 N0, được reviewer độc lập kiểm lại đủ
  bốn file rồi chạy ba backend. Tám originals hash trước/sau khớp, không sửa dữ liệu.
  Không có góc chuẩn ngoài; không báo RMSE/accuracy thật. Chi tiết số góc/bias/hash
  và hình đo riêng không đưa lên Git. Không khẳng định yaw EKF luôn tốt hơn baseline.
- Full suite: 129 tests đạt, 0 fail/skip (104 cũ +25 mới), g++/Node có sẵn trên host.
  Kiểm sai phân H/Phi/Jr reset, Q nghiệm đóng/tích phân, covariance PSD, causal prefix,
  guard mô hình/yaw, bias trừ một lần, node/global faults, raw tamper và output atomic.
- PNG render headless đã xem; HTML chứa ảnh nhúng/summary, chưa user-confirmed Windows.
  B4.7.2 preview cũ vẫn chờ. Không nạp firmware, không COM, không đổi firmware/Bosch/
  capture/QC/protocol/dependencies. Chưa kiểm live EKF/8 SPI/nhiệt/da/độ đúng thật.
- [Mô hình](EKF_MODEL.md), [hướng dẫn](RUN_EKF_COMPARISON.md),
  [validation](validation/B4_8_EKF_VALIDATION.json).

## B4.8 — Việt hóa HTML/biểu đồ EKF, 10/12/2026

- Người dùng đã mở HTML EKF và yêu cầu bản tiếng Việt để đọc nhanh hơn.
- Thêm ekf_report_vi.py: tên/mục đích bài thử, bảng so sánh ba bộ lọc, giải thích
  RMSE, bias/gate/NIS, cấu hình và giới hạn. Trang lang=vi, chữ UTF-8, ảnh nhúng,
  không yêu cầu mạng. Bản ghi thật không có bảng RMSE/góc chuẩn giả.
- compare_filters.py đổi tiêu đề/chú giải/nhãn trục PNG và thông báo mở kết quả;
  core, tham số, raw, schema/tên trường và cách tính số liệu giữ nguyên.
- Chạy lại 25 bài EKF hiện có: PASS, 0 skip; không thêm test chỉ để khớp lời dịch.
  Tổng suite trước vẫn 129, không ghi là đã chạy lại cả 129 trong lần giao diện này.
- Sinh sáu PNG/demo HTML và hai capture cũ. So với bản trước: summary.json,
  CSV của sáu ca và summary/CSV/review hai capture khớp từng byte.
- Kiểm HTML bằng parser: lang, liên kết nội trang/tệp, ảnh PNG base64 hợp lệ,
  phân biệt mô phỏng/thiếu góc chuẩn và trường hợp --no-plot. Đã xem PNG tiếng Việt.
  Thử Chromium headless nhưng binary không có; chưa xác nhận layout trong browser
  hoặc Windows. Không dùng kiểm parser/PNG thay bằng chứng tương tác trình duyệt.
- Cập nhật hướng dẫn pull/sinh lại thư mục mới. HTML cũ không tự đổi theo Git;
  không cần nạp firmware, cắm COM hoặc đo lại. Giữ các nhánh cũ/main nguyên trạng.

## BOM — đế gá, miếng dán và dây một màu, 10/12/2026

- Người dùng chọn mua dây tín hiệu chỉ một màu trắng, đánh dấu giấy màu. BOM thay
  phương án vàng/trắng; giữ nguồn đỏ/đen, bổ sung chữ CLK/MISO/MOSI/CSi + NodeID ở
  hai đầu và bọc nhãn chống bong. Không chốt thêm số mét hoặc chiều dài bus.
- Bổ sung đề xuất đế PETG thấp/cách điện, hai điểm giữ chống xoay và neo dây;
  nền khoảng 1,5 mm, mép chừa 2–3 mm chỉ là gợi ý cho mẫu thử, chưa phải CAD đã đo.
  Kê phải đủ tránh chân hàn/đầu cắm nhô; thử một đế trước khi làm đủ tám và dự phòng.
- Người dùng nghĩ miếng dán không gel, chưa đưa mã/link; chưa xác nhận loại hoặc độ
  bám. Phân biệt vật tư cố định thiết bị với điện cực ECG/EMS, một/hai mặt keo;
  giữ Velcro như phương án tháo lắp trên mô hình/đai, chưa kết luận loại nào hơn.
- Nguồn hãng phân biệt băng gắn thiết bị và điện cực; nghiên cứu IMU ở gối chỉ hỗ trợ
  giới hạn mô mềm/cấu hình gá, không là số đo của hệ dự án. Các nguồn được ghi trong BOM.
- Chỉ sửa tài liệu và kiểm liên kết/tính nhất quán. Không tạo test runtime, không
  chạy lại firmware/EKF hoặc thu dữ liệu; không gọi đế/miếng dán đã được kiểm thực tế.

## Đủ8 module SPI, fomex và lộ trình có tham chiếu — 11/12/2026

- USER-REPORTED: đã nhận8 BMI270 hỗ trợ SPI, có fomex/ESP32-S3; dây AWG đang chờ.
  Chưa có kết quả kiểm điện/SPI trên hệ mới. Giữ nguyên bằng chứng một I²C cũ.
- Lộ trình mới: 1SPI → kiểm lần lượt8 →2SPI →8SPI/capture/QC thật →gá/hướng chung/
  khoảng cách →tham chiếu góc/curve độc lập →so bộ lọc/live/báo cáo. Lịch đến cuối12
  và giữa01 là kế hoạch có điều kiện dây/nguồn/thiết bị tham chiếu, không phải kết quả.
- Ưu tiên một đế fomex mẫu, chưa bắt in PETG hoặc coi tấm hiện có đã đạt độ cứng/gá.
- Ghi yêu cầu agent tự cập nhật tài liệu/Git sau mốc mới, hướng dẫn bài/HTML từ đầu
  nhưng ngắn và kỹ thuật đúng. Không phải giám sát nền hoặc quyền tự merge/publish.
- Thêm ROADMAP_2026_12.md và VALIDATION_REFERENCE_POLICY.md; tách IEEE/datasheet/
  paper/tham chiếu/engineering. IEEE2700/1293 mới đọc scope công khai, chưa toàn văn;
  không gán clause hoặc chứng nhận. BoschDS000-08 rev1.6 Mar2026 đã kiểm đơn vị/ID;
  giữ revision/metadata dữ liệu cũ. Bài IEEEICORR dùng optical reference là ví dụ
  phương pháp, không lấy số lỗi bài làm chuẩn đạt cho hệ này. GUM cho bất định,
  NIST cho phân vị NIS theo giả thiết; không gán chúng là IEEE.
- Các mốc0,05°/s, SD200µs, age20ms/skew5ms,0,5°/3mm mô phỏng và defaults EKF
  được phân loại lại đúng ý nghĩa, không thay runtime/gate hay tính lại raw để ép PASS.
- TemplateDATN.zip đã đọc trong phiên, user giữ khung LaTeX, danh mục/hình thức sau;
  chưa nhập nguồn mẫu vào repo, chưa có bản báo cáo PDF đã biên dịch.
- Lần cập nhật này chỉ sửa tài liệu, kiểm đường dẫn/tính nhất quán và phạm vi diff;
  không chạy runtime tests/flash/đo, không thay129 tests lịch sử hoặc tạo SPI PASS giả.

## Bản đọc riêng cho Tung — 12/12/2026

- User làm rõ không bắt buộc chuẩn IEEE; trọng tâm là căn cứ độc lập, không tự đặt
  ngưỡng rồi coi kết quả đúng. Cập nhật chỉ dẫn agent và chính sách kiểm chứng;
  giữ phân biệt QC vận hành với đánh giá accuracy, không đổi gate/runtime/raw.
- Thêm Tung/README.md và năm file Tung_01…05 theo nhu cầu: tiến độ/bước tiếp,
  hiểu hệ thống, đọc HTML EKF, kiểm chứng/lưu file, vật tư/đế. Tiếng Việt, ngắn,
  không sao chép lịch sử/log kỹ thuật. Giữ trạng thái chưa kiểm SPI thật.
- Ghi yêu cầu tự đồng bộ thư mục đọc cho Tung với tài liệu agent khi có update mới.
  Mã/bảng dữ liệu/nguồn kỹ thuật không bị di chuyển hoặc xóa để tổ chức lại tài liệu.
- Chỉ sửa Markdown và kiểm tên/đường dẫn/tính nhất quán, không chạy tests runtime
  hoặc đo mới. Các bộ file đo gốc vẫn lưu riêng theo quy tắc cũ.

