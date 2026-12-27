# Tung — nếu bài mới FAIL: debug và bản dự phòng

**27/12 — init_failed N0 trên dải cuối:** nếu session trả END reason init_failed, duration 0/count 0, chưa thu được mẫu. Tắt USB trước khi sửa dây; kiểm N0 GPIO4, VCC/GND, SPI MISO10/MOSI11/SCK12. Kiểm riêng từng node bằng cùng firmware session, không cần thay dây ở lần đối chứng đầu:
```powershell
git switch feat/b5-0-spi-one
git pull --ff-only
py .\capture_spi_eight.py --port COM5 --node 0 --out .\data\debug_N0_01
py .\capture_spi_eight.py --port COM5 --node 1 --out .\data\debug_N1_01
```
Nằm yên; nếu init OK mỗi lượt thu 30 s. Xem report.json: status complete và run_end duration, count node chọn >0. N1 pass/N0 fail thì tập trung đường N0; cả hai fail thì kiểm bus chung, nguồn và CS, thử N7 rồi cô lập một node với dây ngắn nếu cần. MOUNT8 giữ CS các node khác HIGH, không ngắt kết nối điện bus của chúng. Không kết luận hỏng GPIO hoặc sensor trước đối chứng. Nếu cả hai pass thử lại full harness _02, lỗi tiếp xem node được báo. Giữ mọi lần fail.

**Mục đích:** không mất dữ liệu hoặc mắc kẹt phải sửa cả project khi một phép kiểm lỗi.
Luôn giữ thư mục lần FAIL, chuyển _02 khi thử lại. Lệnh đầy đủ theo Tung_16.

## 1. Đọc nhanh lý do
```powershell
py .\spi8_workflow.py diagnose --source .\data\spi8_static60_01
```
Đổi đường dẫn theo lần lỗi. Xem report.json → run_end.reason, node; workflow.json → gates.
- no SPI8 START/config mismatch: đúng COM? đã đóng Monitor? nạp đúng
  esp32s3_spi_eight_session cho >30 s? Nếu mở COM lỗi, đóng terminal đang giữ cổng.
- init_failed/readback_failed/status_error/data_error/no_data: tắt USB, check nguồn,
  đầu cắm, CS node được báo, dây SPI chung. Không đổi nhiều GPIO/baud một lúc.
- CRC/seq/tx_error: giữ baud250000; kiểm USB, đầu dây/nguồn, thử bài 30 s.
- no valid packet >2 s: PC dừng nhận và gửi STOP nếu cổng còn hoạt động.
  Không tự nối tiếp session cũ. Không cần heartbeat riêng từ mỗi BMI270.
- nhịp/interval FAIL: chạy harness (profile 30 s) để phân biệt thời gian SPI và UART:
  giữ đúng 1 MHz/TX2048. Không nới gate để đạt.
- identity FAIL: xem N nào có RMS cao; 7 node còn lại phải cố định. Kiểm nhãn/cos/neo dây.
- bias FAIL: xem fit/verify từng node trong workflow.json; giữ yên, chờ ổn nhiệt,
  chạy lại phiên mới. Không dùng bias phiên cũ sau reset.
- skew FAIL: có raw đủ nhưng thời điểm đọc nhóm lệch >5ms. Không ép qua gate.
  Gửi profile và phân bố read_span. Có replay 10 ms chỉ để xem phân tích, luôn
  strict_skew FAIL, không gọi đã đạt S06.
- GUI/queue chậm: fallback raw → replay, giữ đầy đủ timestamp. Không hạ ODR tự ý.

## 2. Backup firmware
Bản 30 s đã đo thật trên bo trắng là commit **6736346**, kết quả **3a3df64**.
Env `esp32s3_spi_eight` giữ giao thức 30 s; env session mới mở rộng thời lượng.
Từ repo hiện hành:
```powershell
$pio = "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe"
$port = 'COM5'
& $pio run -e esp32s3_spi_eight -t upload --upload-port $port
py .\spi8_workflow.py run --port $port --mode harness --out .\data\backup30_01
```
Nếu cần đúng mã lịch sử nguyên bản (không sửa thư mục hiện hành):
```powershell
git worktree add --detach ..\Tung_SPI8_backup 67363466a1c9067c11ea4464d5f48af1c1e1d69d
& $pio run -d ..\Tung_SPI8_backup -e esp32s3_spi_eight -t upload --upload-port $port
py ..\Tung_SPI8_backup\capture_spi_eight.py --port $port --profile --out .\data\backup_exact_01
```
Đây là pilot30s cũ, không có gate workflow mới. Đọc số trước khi đi tiếp.
Không reset --hard hoặc xóa branch. Sau debug phải nạp lại env session trước bài dài.

## 3. Probe từng CS/cả tám
Nếu init trên dây cuối lỗi, dùng firmware pair để khoanh vùng.
```powershell
& $pio run -e esp32s3_spi_pair -t upload --upload-port $port
py -c "import serial,time; s=serial.Serial('COM5',250000,timeout=1); time.sleep(2); s.reset_input_buffer(); s.write(b'\nPROBE,ALL\n'); s.flush(); print(s.read(4096).decode('ascii','replace')); s.close()"
```
Nếu COM khác sửa COM5 trong lệnh. Cần log OK=8 FAIL=0, sau đó nạp lại session.
Probe GPIO riêng: thay PROBE,ALL bằng PROBE,8 (ví dụ N1). Thấy GPIO fail
kiểm đầu nối, làm đối chứng với node tốt trên cùng đường dây; không đổi mapping khi chưa rõ.

## 4. Máy tính chậm: thu riêng và replay
Nếu raw của lượt GUI đã status complete, dùng ngay:
```powershell
py .\spi8_workflow.py replay --mode demo --source .\data\spi8_demo_01 --layout .\data\layout_final.json --out .\data\spi8_demo_replay_01
py .\spi8_workflow.py view --source .\data\spi8_demo_replay_01 --out .\data\spi8_demo_replay_01\Tung_Demo_3D.html
start .\data\spi8_demo_replay_01\Tung_Demo_3D.html
```
Replay kiểm lại binary/CSV/report và hash, không nạp hay nối COM.
Nếu lúc ghi GUI đã không làm được đúng chuyển động, cần lượt mới:
```powershell
py .\spi8_workflow.py run --port $port --mode demo --record-only --layout .\data\layout_final.json --out .\data\spi8_demo_raw_02
py .\spi8_workflow.py replay --mode demo --source .\data\spi8_demo_raw_02 --layout .\data\layout_final.json --out .\data\spi8_demo_replay_02
```
PENDING_REPLAY nghĩa là thu đạt raw, chưa chấm bias/curve; chỉ làm bài tiếp sau
replay PASS. Tương tự angle-x/angle-y/shape. Replay không chứng minh GUI live đạt 20 Hz.
Chỉ để debug nhóm đọc:
```powershell
py .\spi8_workflow.py replay --mode demo --source .\data\spi8_demo_raw_02 --layout .\data\layout_final.json --diagnostic-skew --out .\data\spi8_demo_skew_diag_02
```
Chỉ thay named threshold trong phân tích, không thay dữ liệu và luôn FAIL strict spec.

## 5. Kiểm khôi phục 8 node sau demo
Khi hệ dây hoạt động ổn, dùng phiên riêng. Bấm RESET ở ESP32 sau khi đã ghi vài giây,
hoặc ngắt USB ở lượt riêng (không tháo cos khi đang cấp nguồn). Cần thấy FAIL/no END,
không ghi nhầm PASS, giữ raw từng lần. Sau đó kết nối lại chạy static60 mới:
```powershell
py .\spi8_workflow.py run --port $port --mode static --out .\data\spi8_fault_reset_01
# Reset trong khi đang ghi, chờ SAVED/FAIL, cắm/đợi khởi tạo lại cho lần tiếp.
py .\spi8_workflow.py run --port $port --mode static --out .\data\spi8_fault_unplug_01
# Rút USB trong khi ghi, cắm lại; đóng Monitor và kiểm COM.
py .\spi8_workflow.py run --port $port --mode static --out .\data\spi8_recovered_01
```
Hai lần chủ động gây lỗi phải FAIL, lượt mới phải PASS. Chưa có kiểm thật tám node
cho recovery; chương trình không tự nối tiếp dữ liệu qua reset.

Khi gửi debug, nén thư mục lỗi, kèm log build/upload nếu có và ghi thao tác.
Nếu Git báo local change, chạy git status --short; không xóa thay đổi. Nếu chỉ
là sửa cũ src/spi_eight.cpp/platformio.ini và muốn giữ patch, có thể cất riêng:
```powershell
git stash push -m "Tung local firmware before update" -- src/spi_eight.cpp platformio.ini
git pull --ff-only
```
Chỉ dùng nếu biết các file này đang thay đổi; không pop patch cũ vào bản mới tùy ý.
