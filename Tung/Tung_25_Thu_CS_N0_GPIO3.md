# Tung — thử N0 CS GPIO3

**31/12/2026 — hướng dẫn lịch sử.** Tùng đã sửa dây N0 và cải thiện gá. Giữ nguyên CS và firmware hoạt động, chưa có lý do thử chân khác. Xem [quy trình hiện hành](Tung_24_Demo_3D_realtime_fast.md) và [checklist hai ngày](Tung_26_Checklist_2_ngay.md). Cần log mới của cấu hình sau sửa.

**Mục đích:** khoanh vùng lỗi init_failed lặp lại ở N0. Không đổi cảm biến, vị trí cơ khí hoặc hiệu chuẩn. Phương án thử, chưa chốt GPIO3 cho hệ cuối.

| Node | N0 | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---|---|---|---|---|---|---|---|
| CS GPIO | 3 | 8 | 6 | 7 | 15 | 16 | 17 | 18 |

Giữ MISO GPIO10, MOSI GPIO11, SCK GPIO12, 3V3/GND chung. Chân **GPIO3/IO3** theo chữ in trên board (không phải chân thứ ba của header). GPIO3 là strap chọn JTAG khi cấu hình eFuse tương ứng; không đổi eFuse. Nếu boot/COM bất thường, dừng và quay lại CS4. [Tài liệu hãng](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/jtag-debugging/configure-other-jtag.html).

## 1. Đổi dây và nạp

Đóng Monitor, rút USB và ngắt mọi nguồn ngoài. Chuyển đầu CS của N0 từ GPIO4 sang GPIO3 đang trống, giữ dây khác nguyên. Cắm USB:

```powershell
git switch main
git pull --ff-only
pio run -e esp32s3_spi_eight_session_cs3 -t upload --upload-port COM5
```

Nếu PowerShell không nhận pio:

```powershell
& "$env:USERPROFILE\.platformio\penv\Scripts\pio.exe" run -e esp32s3_spi_eight_session_cs3 -t upload --upload-port COM5
```

## 2. Kiểm riêng N0, 30 giây

```powershell
$stamp = Get-Date -Format yyyyMMdd_HHmmss
py capture_spi_eight.py --port COM5 --node 0 --n0-cs3 --out "data/check_n0_cs3_$stamp"
```

Mong đợi CS GPIO3, DANG GHI 30 s, report status complete, run_end reason duration, N0 khoảng 3000 mẫu, transport gates true. Bảy node khác không thu là đúng. Nếu OK, rút USB/cấp lại (ngắt nguồn ngoài nếu có), lặp lệnh hai lần với stamp mới. Nếu FAIL giữ đủ file, không đánh giá map firmware từ report init_failed chưa có START. Không kết luận ổn định chỉ vì một lần PASS.

## 3. Nếu 3 lần qua, kiểm chung 8 node

```powershell
$stamp = Get-Date -Format yyyyMMdd_HHmmss
py capture_spi_eight.py --port COM5 --n0-cs3 --out "data/harness_cs3_$stamp"
```

Gửi serial.bin, samples.csv, report.json các lượt mới. RUN8 đủ 8 PASS chỉ xác nhận thu trong phiên, không phải độ chính xác hoặc ổn định dài hạn.

## 4. Sau khi ổn định, demo nhanh

Chỉ dùng snapshot nếu vẫn cùng module/ID/hướng gá và layout đúng thực tế. Giữ yên 130s đầu, sau đó chuyển nhẹ nếu dải mềm, không ép tấm cứng. Bias được fit/verify mới. Lệnh:

```powershell
py spi8_workflow.py run --port COM5 --mode demo --align-time --fast-gui --layout manual_angle_config/layout.json --bundled-accel-cal --n0-cs3 --same-physical-nodes --out data/spi8_fast_demo_cs3_01
```

Mount live cũng hỗ trợ `--n0-cs3 --same-physical-nodes`; check_spi_mount.py và capture_spi_eight.py dùng `--n0-cs3`. Angle manual cần thêm xác nhận cùng module, nhưng đang hoãn kiểm góc định lượng. Không dùng bài cal gia tốc mới hoặc PAIR baseline khi dây vẫn CS3; quay về CS4 nếu cần những bài baseline (đổi dây khi tắt nguồn, nạp env `esp32s3_spi_eight_session`, bỏ cờ `--n0-cs3`). 

**Đã làm:** code và 220/220 host tests PASS, 0 skip, gồm mock firmware GPIO3 MOUNT8 & RUN8. **Chưa làm:** ESP32 cross-build/upload, cold boot, N0 physical PASS, harness GPIO3, GUI thực. Không đổi các dữ liệu đã đo trước.
