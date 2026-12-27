# Tung — Thử CS N0 GPIO9 (không đổi node vật lý)

**27/12 — CHỐT: N0 giữ CS GPIO4.** Tung xác nhận lỗi do dây lỏng và đã sửa (USER-REPORTED); chưa nhận dữ liệu harness sau sửa, nên chưa đánh dấu kiểm phục hồi PASS. Không có căn cứ kết luận GPIO4 hỏng. Không triển khai phương án CS9; giữ môi trường `esp32s3_spi_eight_session`, mapping N0..N7 = 4,8,6,7,15,16,17,18 và MISO10/MOSI11/SCK12. Bản CS9 chỉ là dự phòng lịch sử, không dùng cờ `--n0-cs9`. Nếu firmware chuẩn vẫn đang nạp thì không cần nạp lại. Giữ hiệu chuẩn sáu mặt PASS nếu cùng module/ID/hướng gá. Chạy harness30 vào thư mục mới, PASS thì tiếp tục angle-x record-only + replay; chưa có kết quả góc/hình. Giữ nguyên các phiên FAIL trước sửa và kết quả PASS lịch sử.

**Các thao tác CS9 dưới đây chỉ lưu dự phòng, không thực hiện theo quyết định hiện tại.**

N0 fail/N1 pass khi đọc riêng theo user, chưa có raw/DMM. Chỉ đổi chân CS để khoanh vùng, chưa khẳng định GPIO4 hỏng. Giữ module, nhãn, gá, khoảng cách, dây khác; kiểm GPIO9 trống. N0 GPIO9, N1 GPIO8, N2 GPIO6, N3 GPIO7, N4 GPIO15, N5 GPIO16, N6 GPIO17, N7 GPIO18. MISO10/MOSI11/SCK12.

1. Rút USB, chuyển riêng đầu CS N0 từ GPIO4 sang GPIO9, cấp nguồn. Đóng monitor.
2. Pull và chọn môi trường mới (không lấy default PAIR).
```powershell
git pull --ff-only
& "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe" run -e esp32s3_spi_eight_session_cs9 -t upload --upload-port COM5
```
Nếu executable không có, Project Tasks trong PlatformIO chọn esp32s3_spi_eight_session_cs9 > Upload.

3. Đo riêng N0 30s bằng bản mới. Giữ nguyên tám node kết nối.
```powershell
py .\capture_spi_eight.py --port COM5 --node 0 --n0-cs9 --out .\data\debug_N0_cs9_01
```
Kỳ vọng status complete và N0 có samples; N1–N7 không đo trong lệnh này. Nếu FAIL, gửi report, kiểm VCC-GND N0 và đường CS, dây/chân/module; đừng lặp bài dài.
4. Nếu complete, kiểm đầy đủ tám node (profile/transport).
```powershell
py .\spi8_workflow.py run --port COM5 --mode harness --n0-cs9 --out .\data\harness_cs9_01
```
5. Nếu PASS và xác nhận chỉ đổi dây CS, cùng 8 module vật lý/ID/hướng gá, tiếp tục đo góc. Không sửa file calibration cũ. Flag xác nhận dựa trên thực tế, không dùng nếu đã đổi module hoặc gá lại khác hướng.
```powershell
py .\spi8_workflow.py run --port COM5 --mode angle-x --n0-cs9 --same-physical-nodes --transition-seconds 20 --align-time --layout .\data\layout_final.json --accel-cal .\data\spi8_accel_cal_manual_01\workflow.json --out .\data\angle_x_cs9_01 --record-only
py .\spi8_workflow.py replay --mode angle-x --align-time --layout .\data\layout_final.json --source .\data\angle_x_cs9_01 --out .\data\angle_x_cs9_replay_01
```
Replay tự đọc CS từ workflow và kiểm report/raw START. Tất cả bài tiếp theo dùng --n0-cs9 khi run với cấu hình này; replay tự nhận. Bản mặc định GPIO4 vẫn đọc các phiên cũ, không sửa bằng chứng trước.
Rollback: tắt nguồn, trả dây CS về GPIO4, nạp esp32s3_spi_eight_session, bỏ --n0-cs9, dùng thư mục mới.
