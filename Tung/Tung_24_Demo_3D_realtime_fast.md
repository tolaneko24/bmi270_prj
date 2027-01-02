# Demo 8 BMI270 trên bàn thử và kiểm tra sau thu

## Gá cứng 240 giây · Lịch mới từ 02/01/2027

Tùng xác nhận còn căn tấm khi [phiên 203047](../docs/evidence/SPI8_LIVE_HOLD_02_20270102.md) đã vào khoảng chấm cuối. Lịch mới có đếm ngược trên GUI và terminal. Không cần nạp lại firmware SPI8 session CS3. Chuẩn bị chỗ tựa gần đứng, đánh dấu hai cạnh khi đặt ngang và chừa độ chùng cho dây. Đóng Serial Monitor, mở PowerShell ở gốc repo trên main.

```powershell
git pull --ff-only origin main
$run = "data/rigid_long_$(Get-Date -Format yyyyMMdd_HHmmss)"
py spi8_workflow.py run --mode demo --port COM5 --n0-cs3 --layout data/layout_01.json --align-time --fast-gui --rigid-long --shock-preview --hold-bias-after-verify --out $run
```

| Giây từ START | Thao tác | Khoảng chấm tĩnh |
|---|---|---|
| 0–140 | Ngang, +Z lên, giữ nguyên qua FIT và VERIFY đến khi báo DỰNG | 132–138 |
| 140–170 | Dựng từ từ, N0 dưới N7 trên, tựa chắc trước khi hết đếm ngược | |
| 170–190 | Giữ gần đứng, tránh chạm vào tấm và dây | 178–187 |
| 190–220 | Hạ, căn đúng hai vạch, buông tay trước giây 220 | |
| 220–240 | Giữ nguyên đến SAVED, không căn lại | 232–238 |

Sau SAVED, nếu đúng cùng gá, mốc và hướng, chạy hai lệnh dưới đây. Nếu chưa đúng mốc thì bỏ `--return-flat` và ghi chú khi gửi. Nếu demo lỗi vẫn giữ ZIP gốc.

```powershell
py kiem_tra_demo_bmi270.py $run --return-flat --out "${run}_qc.json"
Compress-Archive -Path $run -DestinationPath "$run.zip"
```

Gửi ZIP thư mục đo. Công cụ tự đọc lịch từ workflow.json, in số node đủ tĩnh từng khoảng và có chấm được hồi vị hay không. Xem cả `eligible=True` ở ba khoảng và `return=True`. PASS demo riêng vẫn chưa chứng minh độ tĩnh. Chỉ so độ lặp lại giữa các bản ghi độc lập cùng lịch, cùng gá và cùng chế độ bias. Lịch 190 s bên dưới vẫn dùng được. [Phạm vi kiểm thử trên PC](../docs/evidence/SPI8_RIGID_LONG_20270102.md).


## Lịch 190 giây · Thử giữ bias dư trên GUI realtime

Đây là chế độ tùy chọn của demo 190 giây. Cờ `--hold-bias-after-verify` dùng cùng công thức với [thử nghiệm ngoại tuyến](../docs/evidence/SPI8_BIAS_STUDY_20270102.md). Bỏ cờ khi chạy `run` để dùng MEKF liên tục như cũ. Không cần nạp lại firmware CS3. [Tiến độ kiểm tra và giới hạn](../docs/evidence/SPI8_LIVE_BIAS_20270102.md).

### 1. Đo một phiên độc lập

Đóng Serial Monitor, giữ nguyên tám node trên tấm cứng và mốc đặt ngang. Đỡ dây ở hai đầu, kê sẵn điểm tựa đứng. Mở PowerShell tại gốc repo. Dùng COM5 và layout đã đo nếu đúng bộ hiện tại.

```powershell
git pull --ff-only origin main
$run = "data/rigid_hold_$(Get-Date -Format yyyyMMdd_HHmmss)"
py spi8_workflow.py run --mode demo --port COM5 --n0-cs3 --layout data/layout_01.json --align-time --fast-gui --rigid-cues --shock-preview --hold-bias-after-verify --out $run
```

Nếu thiếu thư viện trên máy mới, dùng `py -m pip install -r requirements.txt numpy`. Kiểm tra cổng bằng `py -m serial.tools.list_ports`. Nếu lệnh pull báo lỗi, kiểm tra nhánh hiện tại và thay đổi cục bộ, không xóa công việc đang làm.

| Giây từ lúc bắt đầu thu | Thao tác |
|---|---|
| 0–140 | Nằm ngang, +Z lên, giữ đúng mốc, không chạm vào tấm. Chờ báo VERIFY đạt 8/8 và tới lệnh dựng. |
| 140–150 | Dựng cả tấm chậm, N0 dưới, N7 trên. Hoàn tất trước khi kết thúc khoảng này. |
| 150–165 | Tựa tấm gần đứng, cố định chắc, tránh chỉnh tay hoặc dây trong 153–162 s. |
| 165–180 | Hạ về ngang đúng dấu và hướng ban đầu. |
| 180–190 | Buông tay và giữ tĩnh đến SAVED. |

Thanh tiêu đề hiển thị “Giữ bias dư sau VERIFY”. Sau khi đủ tám node, terminal báo “Đã giữ bias dư MEKF”. Đường xanh lục dùng MEKF thử nghiệm và nét đứt dùng CF. Tọa độ gắn N0 nên khi quay cả tấm, đường có thể trông gần như đứng yên. Nếu có bão hòa, xem trước chỉ phục vụ quan sát, QC vẫn FAIL.

### 2. Kiểm tra và gửi dữ liệu

```powershell
$wf = Get-Content "$run/workflow.json" -Raw | ConvertFrom-Json
$wf.status
$wf.bias_policy
$wf.gates.residual_bias_held
Compress-Archive -Path $run -DestinationPath "$run.zip"
```

Gửi ZIP gồm workflow.json, report.json, serial.bin, samples.csv, orientation.csv và curve.jsonl, kể cả lượt lỗi. Báo rõ có về đúng gá, mốc và hướng hay không. `hold_after_verify` cho biết chế độ đã chọn. Chỉ khi `residual_bias_held` là true mới xác nhận đủ tám bias đã được giữ. Vẫn phải xem các tiêu chí còn lại.

### 3. Đối chiếu trên PC nếu cần

Không cần đo lần thứ hai để có đường MEKF gốc. Hai lệnh sau chỉ dùng khi đã về cùng mốc và hướng. Bỏ `--return-flat` nếu chưa chắc. Tệp kết quả cần tên mới.

```powershell
py kiem_tra_demo_bmi270.py $run --rigid 132 138 153 162 183 189 --return-flat --out "${run}_qc.json"
py spi8_bias_study.py $run --return-flat --workers 4 --out "${run}_study.json"
```

Trong tệp QC, `MEKF_N0` là bộ lọc đã dùng trong phiên, kiểm trường `bias_policy`. Trong tệp nghiên cứu, `methods.MEKF` luôn là MEKF liên tục, `methods.hold_after_verify` là biến thể mới. Công cụ đối chiếu đúng nhánh đã ghi và CF tại cùng mốc. Chỉ nghiên cứu các demo gốc đủ dữ liệu, đủ khung, có căn thời gian và không dùng offset gia tốc tùy chọn. Phiên mới phải được báo riêng trước khi gộp. Không gộp các chế độ khác nhau trong thống kê QC thông thường.

### 4. Phát lại

Replay demo kế thừa cách xử lý bias của nguồn. Với nguồn cũ chưa có trường này, mặc định là liên tục. Có thể thêm `--hold-bias-after-verify` vào lệnh replay nguồn cũ để thử và lưu vào thư mục mới. Giữ cờ căn thời gian như khi thu.

```powershell
py spi8_workflow.py replay --mode demo --source $run --layout data/layout_01.json --align-time --out "${run}_replay"
```

Chế độ giữ bias chỉ hỗ trợ `demo` có xử lý. Không kết hợp với `--record-only`. Các thử nghiệm góc, yaw-demo, harness và hiệu chuẩn giữ nguyên.

## 01/01/2027 · Làm mượt hình và tiếp tục xem khi gyro bão hòa

Dùng PowerShell ở gốc repo với CS3, COM5 và layout đã xác nhận. Thay đúng đường dẫn nếu đã lưu layout tên khác. Chỉ đổi phần mềm PC. Đóng ứng dụng đang giữ COM. Giữ nguyên firmware, dây và layout nếu gá không thay đổi.

```powershell
git pull --ff-only origin main
$run = "data/demo_shock_$(Get-Date -Format yyyyMMdd_HHmmss)"
py spi8_workflow.py run --mode demo --port COM5 --n0-cs3 --layout data/layout_01.json --align-time --fast-gui --shock-preview --out $run
py spi8_workflow.py diagnose --source $run
```

- 0–130 s để thẳng nằm ngang, +Z lên, giữ yên qua FIT/VERIFY. 130–140 s tiếp tục giữ trên gá. 140–170 s uốn chậm C/S, giữ N0 cố định. Chỉ thử 3D nhẹ nếu đủ thời gian. Từ 170 s đỡ trọng lượng dải trước khi rút hộp, hạ từ từ về đúng gá trước 183 s và giữ tới SAVED. Không thả dải hoặc cố gây bão hòa.
- Với cờ trên, đường MEKF và CF chỉ được làm mượt trên màn hình bằng trung bình mũ theo thời gian MCU, hằng số 80 ms. Hình có thể trễ và giảm biên độ khi chuyển nhanh. Bỏ cờ để dùng giao diện cũ. CSV và JSONL chính thức không làm mượt.
- Nếu chạm biên sau giây 130, hệ thống ẩn đường cong tới khi hết chạm biên 300 ms và có đủ mẫu để căn thời gian. Từ đó tới hết phiên chỉ hiển thị ước lượng từ bản sao bộ lọc dùng số đọc đã bị giới hạn. Hướng có thể sai. Không tự zero, không thay dữ liệu gốc, không nối qua lỗi mất dữ liệu. Phép đo vẫn FAIL. Cần phiên sạch để chấm hồi vị và độ chính xác.
- Xem `analysis.shock_preview.events` trong workflow.json khi có bão hòa. Số khung tạo cho xem trước và số thực sự vẽ ghi riêng, không cộng vào QC. Gửi cả thư mục gồm 6 file kể cả khi FAIL. Replay chuẩn chặn raw FAIL như cũ.

[Biên bản thử nghiệm](../docs/evidence/SPI8_CS3_SHOCK_20270101.md).

## 01/01/2027 · Chẩn đoán chi tiết tất cả node

Khi harness báo `init_failed`, dùng công cụ mới để xem byte CHIP_ID thực tế và API bị lỗi. Cần nạp lại firmware **đúng env CS3**, nếu đang nối N0 GPIO3; không thay dây hoặc GPIO để chạy công cụ.

Đóng Serial Monitor và chương trình đang giữ COM5. Trong PowerShell ở gốc repo:

```powershell
git pull --ff-only origin main
pio run -e esp32s3_spi_eight_session_cs3 -t upload --upload-port COM5
py check_spi8_init_detail.py --port COM5 --n0-cs3 --out "data/init_diag_$(Get-Date -Format yyyyMMdd_HHmmss)"
```

Nếu pio chưa có trong PATH, dùng Terminal PlatformIO hoặc tác vụ Upload của đúng env trên. Không đổi sang env GPIO4/9 khi dây đang ở GPIO3. Công cụ chỉ khởi tạo, không chạy 5 s lấy mẫu; vẫn giữ `check_spi8_init.py` ở mục sau cho bước kiểm đọc ngắn.

Mỗi dòng N0..N7 có CS GPIO, CHIP_ID lần đọc thứ hai (0x24 mới đúng), init_rc của Bosch, load status, CHIP_ID/INTERNAL_STATUS/ERR/PWR_CTRL đọc lại và PASS/FAIL; khi lỗi báo cụ thể API hoặc các điều kiện readback không khớp. `--` = chưa đọc hoặc không có giá trị xác nhận. Ví dụ **minh họa, không phải số đo**: 0xFF và -3 là CHIP_ID không đúng; 0x24 và -9 nghĩa là ID đúng nhưng driver báo lỗi nạp cấu hình. Thiếu gói/CRC/nonce/CS map hoặc END không đủ 8 node là FAIL giao tiếp, không suy diễn kết quả cho node chưa có. Gửi `report.json` và `serial.bin` trong thư mục mới. Không xem INIT PASS là chứng cứ lấy mẫu ổn định; khi đủ 8 PASS, kiểm đọc 5 s và harness30.


## 01/01/2027 · Kiểm nhanh khi harness lỗi khởi tạo

Giữ nguyên firmware đang nạp, với CS3 dùng cờ `--n0-cs3`. Đóng Serial Monitor. Chạy từ gốc repo sau khi pull.

```powershell
py check_spi8_init.py --port COM5 --n0-cs3 --node 0 --out "data/init_N0_$(Get-Date -Format yyyyMMdd_HHmmss)"
py check_spi8_init.py --port COM5 --n0-cs3 --out "data/init_all_$(Get-Date -Format yyyyMMdd_HHmmss)"
```

Bỏ `--node` để quét riêng lần lượt N0 đến N7. Công cụ dùng MOUNT8 (30 s) sẵn có và gửi STOP khi đã đọc đến mốc 5 s MCU. Thời gian khởi tạo và chờ UART được tính thêm. INIT PASS nghĩa là đã nhận START khớp nonce, thời lượng lệnh và mapping; READ 5s PASS cần END stopped, đủ khoảng thời gian, mẫu, rate và các kiểm tra truyền của bài ngắn. INIT FAIL ghi khi END init_failed hợp lệ trước START. INIT UNKNOWN khi thiếu phản hồi/không xác thực được START. Chương trình tiếp tục nếu node báo init_failed hợp lệ, dừng quét khi phiên UART không kết thúc tin cậy.

Đọc `summary.json` và `N*/init_check.json`. Mỗi thư mục node giữ cả serial.bin, samples.csv, report.json. Report 30 s vẫn có status failed với END stopped vì chủ động dừng sớm. Kết luận riêng của bài 5 s nằm ở init_check.json. Không dùng bài ngắn thay harness30 hoặc mount30; chưa kiểm phần cứng với công cụ mới.

**Việc đầu tiên ngày 31/12/2026** — Giữ nguyên dây N0, CS và firmware đang làm việc. Xác nhận cổng, CS, thứ tự N0→N7 rồi chạy harness 30 s. Tùng đã sửa dây và cải thiện gá. Các bước thử đổi GPIO ngày 30/12 là lịch sử. Chưa có log nghiệm thu cấu hình sau sửa.

## 1. Chuẩn bị một lần trong PowerShell ở gốc repo

Đóng Serial Monitor, kiểm tra cổng trong Device Manager. COM5 là cổng từng dùng. Nếu máy báo cổng khác, nhập đúng cổng đó. Chỉ khai GPIO hiện đang nối và đúng firmware đã nạp. Nếu chưa biết, xem lại dây khi tắt nguồn và bản nạp, đừng đoán. Các cờ chỉ chọn sơ đồ host để kiểm START. Không đổi chân theo ví dụ.

```powershell
py -m pip install -r requirements_attitude.txt
py -c "import numpy, serial, tkinter, matplotlib"
git rev-parse HEAD
git status --short
$port = Read-Host "Nhap cong COM thuc te, vi du COM5"
if ($port -notmatch '^COM[0-9]+$') { throw 'Can xac nhan cong COM' }
$pin = Read-Host "GPIO CS N0 dang noi va khop firmware"
switch ($pin) {
    '4' { $cs = @() }
    '3' { $cs = @('--n0-cs3') }
    '9' { $cs = @('--n0-cs9') }
    default { throw 'Dung lai de xac nhan mapping hien tai' }
}
$cal = @()
$batch = Get-Date -Format yyyyMMdd_HHmmss
$layout = "data/layout_$batch.json"
$harness = "data/harness_$batch"
$flexRuns = @()
py spi8_workflow.py run --mode harness --port $port @cs --out $harness
if ($LASTEXITCODE -ne 0) { throw 'Giu log harness va kiem tra truoc khi do dai' }
```

Kiểm đủ N0…N7, END do hết thời gian, CRC/sequence, số mẫu, không bão hòa, 95–105 lượt/s/node, p95 gap ≤15 ms, max ≤25 ms, bộ đếm sensor không lặp. Nếu FAIL, giữ cả thư mục, xem `py spi8_workflow.py diagnose --source $harness`. Chưa cần đổi GPIO. Nếu đo nguồn, ghi VCC–GND ở node xa khi chạy, mục tiêu 3,20–3,40 V. Kiểm reset 10 phút cần phiên riêng `--mode endurance`.

Đặt trên mặt phẳng cứng, +Z lên. Đo bảy khoảng dọc dải giữa tâm các chip, mm, thước chia ≤1 mm. Ghi trục có dấu của từng module dọc N0→N7, chụp gá, N0 và neo dây. Khai số thực, chỉ xác nhận YES khi đúng.

```powershell
py spi8_workflow.py layout --out $layout
if ($LASTEXITCODE -ne 0) { throw 'Can kiem tra layout' }
```

Bản cũ khai 7 × 64 mm, +Y. Không tự dùng lại. Mặc định trên chưa nạp offset cũ. Nếu đã xác nhận đúng tám module, ID, hướng gá, cấu hình và snapshot hiệu chuẩn tương ứng, có thể đặt `$cal = @('--bundled-accel-cal','--same-physical-nodes')` trước lượt đầu. Nếu cần hiệu chuẩn khác, dùng hồ sơ hợp lệ đúng bộ đó. Giữ cùng lựa chọn trong nhóm. Luôn FIT/VERIFY gyro mới từng lượt. Ghi cả khi không dùng offset.

## 2. Ngày 1 — ba lần khởi động độc lập

Tắt rồi bật lại thiết bị giữa các lượt, chờ cổng xuất hiện, kiểm lại COM. Dùng cùng gá, dây, máy, phần mềm, bố trí và thao tác. Chạy từng khối dưới đây một lần cho mỗi lượt. Tạo tên mới khi chạy lại. Cửa sổ Tk hiển thị hệ N0, MEKF xanh lá và CF xanh lam nét đứt. Kéo chuột để xoay góc nhìn. Không đóng GUI trước SAVED.

```powershell
$run = "data/demo_$(Get-Date -Format yyyyMMdd_HHmmss)"
$flexRuns += $run
py spi8_workflow.py run --mode demo --port $port @cs @cal --layout $layout --align-time --fast-gui --out $run
```

| Giây từ START | Dải mềm trên bàn |
|---|---|
| 0–5 | Nằm ngang, thẳng, +Z lên, N0→N7 cùng hướng đã khai |
| 5–65, 65–125, 125–130 | FIT, VERIFY, chờ báo chuyển. Giữ yên cả ba đoạn |
| 130–140 | Giữ thẳng trên gá. Xác nhận thực tế trong [132, 138) |
| 140–180 | Neo N0, uốn chậm C, S, rồi 3D nhẹ. Đánh dấu giây bắt đầu và kết thúc mỗi lần chuyển và giữ yên. Cố định vật nặng tránh trượt |
| 180–190 | Trở lại đúng gá trước 183 s, giữ đến SAVED. Xác nhận [183, 189) |

Nếu dải chỉ có thể gá cứng, chuyển sang bài 4, không ép cong PCB. Nếu khởi tạo hoặc raw lỗi, giữ nguyên FAIL và xem `py spi8_workflow.py diagnose --source $run`. Với raw đầy đủ, kể cả khi GUI FAIL, chạy tiếp hai lệnh.

```powershell
py spi8_workflow.py replay --mode demo --align-time --layout $layout --source $run --out "${run}_replay"
py kiem_tra_demo_bmi270.py $run "${run}_replay" --n0-deg 1 --out "${run}_qc.json"
```

Replay tự đọc mapping và hiệu chuẩn gốc. Không truyền thêm offset. Nếu di chuyển thư mục, dùng `py kiem_tra_demo_bmi270.py "${run}_replay" --raw $run`. HTML tùy chọn qua `py spi8_workflow.py view --source "${run}_replay" --out "${run}_replay/demo.html"`. Không ghi đè đầu ra. Cùng SHA-256 serial.bin chỉ tính một lần. Trạng thái replay không thay thế kết luận của lần thu.

## 3. Hồi vị, độ lặp lại và pha thật

Chỉ dùng `--return-flat` khi đúng cùng tư thế thẳng và gá trong **cả hai** cửa sổ nêu trên. Chỉ dùng `--same-setup` khi cùng cấu hình và quy trình. Đối chiếu danh sách trước khi chạy. Nếu khởi động lại PowerShell, khai lại `$flexRuns` bằng các đường dẫn đã lưu. Không gộp bài gá cứng vào nhóm dải mềm.

```powershell
$flexRuns
py kiem_tra_demo_bmi270.py @flexRuns --return-flat --same-setup --out "data/lap_$batch.json"
```

Số liệu hồi vị cần workflow PASS, raw khớp, đủ 8 node, FIT/VERIFY và hai cửa sổ đủ tĩnh, đủ khung. Có thể phân tích riêng thư mục replay hợp lệ nếu live hỏng GUI, luôn ghi cả FAIL gốc. Mỗi cửa sổ giữ nên dài ít nhất 6 s. Giữ điều kiện tĩnh của `spi8_angle_manual.stillness`, tối thiểu 570 mẫu, span ≥5,8 s và gap ≤25 ms. Kiểm thêm ≥95 lượt/s và span ≥ độ dài cửa sổ trừ 0,2 s. Thiếu điều kiện thì xem `return_note`, không thay null bằng 0.

Hồi vị tính dịch chuyển giữa hai vị trí trung bình của mỗi node, RMS N1–N7, dao động RMS N7 từng cửa sổ, đơn vị mm. Hai raw riêng đủ để mô tả trung bình và độ lệch chuẩn mẫu của dịch chuyển N7 và RMS từng node quanh trung bình các lượt. S14 vẫn cần ít nhất ba lần khởi động độc lập. Công cụ không suy ra việc tắt nguồn từ hash.

Mốc dưới đây chỉ minh họa cú pháp. Thay bằng giây thực từ START, giữ riêng từng phiên. Nếu không ghi được mốc, bỏ tùy chọn. Không suy ra cả 60 s đều đang uốn.

```powershell
py kiem_tra_demo_bmi270.py $run --motion 140 148 --hold C 150 158 --motion 158 165 --hold S 166 174 --out "${run}_pha.json"
```

## 4. Ngày 2 — gá thẳng cứng, ngang → gần đứng → ngang

Giữ cả tám node cùng một tấm. Nếu hình gá hoặc khoảng tâm thay đổi, lập layout đúng cho bài riêng. Cờ `--rigid-cues` chỉ đổi lời nhắc sau giây 130. Khởi tạo phẳng +Z, không khởi tạo lại quaternion. 130–140 s nằm ngang, 140–150 s dựng chậm, 150–165 s giữ gần đứng, 165–180 s hạ, 180–190 s giữ ngang. Ghi mốc thật. Chỉ dùng các số dưới nếu đã thực hiện đúng từng cửa sổ. Nếu hai đầu không trở về đúng cùng gá, bỏ `--return-flat`.

```powershell
$rig = "data/rigid_$(Get-Date -Format yyyyMMdd_HHmmss)"
py spi8_workflow.py run --mode demo --rigid-cues --port $port @cs @cal --layout $layout --align-time --fast-gui --out $rig
py kiem_tra_demo_bmi270.py $rig --rigid 132 138 153 162 183 189 --motion 140 150 --motion 165 180 --return-flat --n0-deg 1 --out "${rig}_qc.json"
```

Xem `rigid.changes`, `static_holds` và góc nâng dây cung ở hệ chung. Chiều dài N0–N7 và khoảng cách vuông góc lớn nhất từ N1–N6 tới đường thẳng N0–N7 lý tưởng không đổi khi chỉ quay cứng. Khung dây cung suy biến được đếm, loại đồng thời ở cả bốn đường và chặn nhận xét đạt cho cửa sổ đó. Ba cửa sổ tĩnh chưa chứng minh đã đứng đúng góc. Hệ N0 có thể trông gần như bất động khi cả gá quay.

`--n0-deg 1` chỉ thử sai lệch giả định +1° quanh từng trục Y, Z cục bộ. Xem dịch chuyển N7 do đổi hệ quy chiếu, do đổi tiếp tuyến đầu và do cả hai. Giữ tiếp tuyến N1…N7, kiểm điều kiện góc kề, không sửa dữ liệu hay bù vào số đo. Nếu cần thực nghiệm, đo riêng N0 với gá hoặc mốc ngoài và ảnh độc lập.

## 5. Chuẩn tọa độ độc lập

Với thẳng, C rồi S, cố định tư thế ít nhất 6 s mỗi lần. Đánh dấu tâm N0…N7, gốc N0, trục và chiều dương trước khi so. Ảnh chụp vuông góc với thước cùng mặt phẳng chỉ đo được hai trục. Ghi bất định chuẩn, nguồn ảnh, mã gá và mốc giữ thực. Không căn khớp bằng đầu ra bộ lọc. Nếu dùng `--hold C 150 158` thì phải đúng mốc của phiên đang chấm.

```powershell
$ref = "${run}_ref_C.json"
py kiem_tra_demo_bmi270.py $run --hold C 150 158 --make-reference $ref --out "${run}_truoc_chuan.json"
```

Điền tệp mẫu bằng phép đo độc lập. Giữ nguyên `serial_sha256`, `hold`, `hold_s`. Ghi `description`, `uncertainty_mm`, `unit` bằng `mm`, `frame` bằng `world` hoặc `N0` đúng theo chuẩn. Với `source_type=planar_photo` dùng `axes=XY`, `XZ` hoặc `YZ`. Với `external_coordinates` có thể dùng `XYZ` nếu đo được cả ba trục. `points_mm` là tám hàng theo N0…N7, mỗi hàng đúng số trục và đúng thứ tự, hàng N0 toàn 0. Chỉ đặt `independent_reference_confirmed` thành `true` khi nguồn thật độc lập.

```powershell
py kiem_tra_demo_bmi270.py $run --hold C 150 158 --reference $ref --out "${run}_doi_chieu_C.json"
```

Báo sai lệch có dấu của tọa độ trung bình trừ chuẩn, chuẩn Euclid theo node, RMSE qua 8 node, max, N7 và RMSE theo thời gian. Lặp ≥3 lần đặt lại mỗi hình. S12 quy định RMSE ≤25 mm, bất định chuẩn ≤5 mm. Một ảnh phẳng không chứng minh độ đúng 3D. Khi chưa có chuẩn, để trống. Không dùng dữ liệu cơ thể người trong đợt kiểm này.

## 6. Đọc kết quả và gửi lại

- `workflow.json` gốc lưu verdict. Kiểm `analysis.valid_per_requested_demo_second` ≥20 Hz, tối thiểu hai frame, khớp số đếm, `first_valid_frame_gap_s`, `last_valid_frame_gap_s`, `max_valid_frame_gap_s` gồm hai biên ≤0,150 s. Thời gian ở mốc MCU, SLERP dùng target trễ 15 ms đúng một lần. Bracket ≤25 ms, tuổi nguồn ≤50 ms. Ghi riêng spread đọc thô 5 ms. Không xác nhận đồng bộ ADC.
- `gui.rendered_per_demo_second` ≥20 trên 60 s, tức ≥1.200 frame khác nhau. Xem `gui.distinct_render_interval_ms_p95` và `distinct_render_interval_ms_max` theo đồng hồ host, trống nếu dưới hai lần vẽ. Tk báo thêm `read_clock_lag_ms_p95` và `read_clock_lag_ms_max` theo mốc đọc MCU. Đây là các chỉ số riêng. `latency_measured=false`. Mục tiêu p95 đọc đến hiển thị ≤150 ms vẫn cần ghép đồng hồ MCU–host và ghi sự kiện vẽ thích hợp.
- JSON QC có `raw_audit`, `curve_coverage`, `gravity.by_phase`, `gravity.phase_totals`. Xem số đủ điều kiện, chấp nhận, từ chối theo nguyên nhân và tỷ lệ từng node. Loại khởi tạo. NIS, innovation_deg, acc_norm_g có số giá trị, median và p95. Thiếu cột CSV cũ trả null. NIS có thể trống khi bị loại sớm. Không dùng riêng phân bố đã chọn lọc để kết luận tối ưu.
- `MEKF_CF_difference` đo chênh lệch trên cùng frame trong hệ chung và hệ N0. `return_by_frame` và `reference_comparison` trả null khi chưa đủ căn cứ. Chênh giữa bộ lọc không xác định bộ nào đúng hơn. Mã thoát 0 của công cụ QC chỉ báo đọc được hồ sơ. Xem cả `status`, `failed_gates`, `raw_audit.checked` và `eligible_for_window_checks`.
- Gửi thư mục harness và từng lượt kể cả FAIL. Giữ nguyên **serial.bin, samples.csv, report.json, workflow.json, orientation.csv, curve.jsonl** nếu có, kèm layout, JSON QC, đầu ra replay trong thư mục riêng, mã bản vá, cổng và CS, lựa chọn offset, ảnh gá, mốc thao tác và xác nhận cùng gá hoặc lý do thiếu. Gửi thêm chuẩn, ảnh thước, video GUI hoặc ghi chú khựng, điện áp và reset nếu có. Không đổi tên các tệp bên trong.
- Xem [checklist](Tung_26_Checklist_2_ngay.md), [kết quả kiểm PC](../docs/evidence/B5_4_DEMO_QC_20261231.md) và [bàn giao báo cáo](../docs/REPORT_HANDOFF.md).

## Phụ lục lịch sử ngày 30/12

Các lệnh thử CS và layout dưới đây thuộc cấu hình cũ. Dùng các mục 1–6 ở trên cho lần đo mới.

**30/12 — trước khi demo: [Thử riêng CS N0 GPIO3](Tung_25_Thu_CS_N0_GPIO3.md).** N0 đang FAIL tại CS4; lần này dùng env `esp32s3_spi_eight_session_cs3` và cờ `--n0-cs3`. Chưa có dữ liệu thật, giữ CS4 làm dự phòng. Nếu kiểm 3 lần khởi động và đủ tám node ổn, chạy demo theo lệnh CS3 trong hướng dẫn.

Tung chốt tạm hoãn kiểm chứng góc X/Y bằng thước thủ công vì bất định tham chiếu, trượt vật nặng và cơ khí gá. Không hủy các yêu cầu nghiệm thu định lượng; giữ dữ liệu FAIL/PARTIAL, không fit theo góc thước hoặc suy thuật toán đã chính xác. Ưu tiên demo 3D, ổn định và tốc độ hiển thị, lặp về tư thế trung tính, mô mềm nhân tạo; Adaptive MEKF/Allan nghiên cứu theo bằng chứng. An toàn và phê duyệt trước mọi thử nghiệm người.

### Lý do thay GUI

Demo thật ngày 27/12: raw 152.236 lượt/190s; replay processing PASS 2.296/2.296 frame hợp lệ ~38,27Hz; GUI Matplotlib live 68 frame/60s (~1,13Hz), live FAIL. Không coi replay rate là live rendering. `--fast-gui` mới chỉ thay trình chiếu bằng Tk canvas 3D orthographic orbit, không thay thu raw, firmware, SPI/CS, geometry/integrator, bias, offset, MEKF, CF, SLERP hoặc acceptance. Tùy chọn Matplotlib cũ còn dùng được. Không làm phẳng cơ học hoặc fit vị trí để hình đẹp.

Tk dùng canvas nhẹ, MEKF xanh, CF xanh lam nét đứt, N0…N7, hệ N0-local, kéo chuột xoay 3D và đặt lại camera. Từ chối frame không hợp lệ, thiếu 8 điểm, không hữu hạn, lag read-clock >150ms hoặc host mailbox age >0,5s, xóa đường cong cũ. Đếm distinct frame cập nhật canvas (update_idletasks), không đếm tick/camera redraw. Báo `gui.backend`, `gui.distinct_rendered_frames`, `gui.rendered_per_demo_second`, p95/max lag read-clock MCU; vẫn gate ≥20/s. Không đo physical screen present hoặc sensing-to-display latency, `latency_measured=false`. Lag read-clock chỉ t_eval đến timestamp đọc mới nhất nhận được, không sync ADC.

### Lệnh cũ trước khi sửa dây

```powershell
git pull
py -m pip install -r requirements_attitude.txt
py spi8_workflow.py run --port COM5 --mode demo --align-time --fast-gui --layout manual_angle_config/layout.json --bundled-accel-cal --out data/spi8_fast_demo_01
```

Chỉ dùng layout 7×64mm, tangent +Y sensor theo +X chung, +Z lên nếu vẫn đúng cấu hình thực tế. Nếu đổi 7 khoảng/hướng thì đo layout lại và xác minh cùng module/ID (nếu thay module cần hiệu chuẩn tương ứng); không tự dùng metadata cũ. Flag `--bundled-accel-cal` chỉ áp dụng snapshot PASS (hash nguồn 39210348f010cf9ae99259a8f851bd01653580fd46807760bbf15d4aea0acc89, snapshot 15e21f45ddc49c0ecddf9022485a116d620af23834c45f4d86acc5dd8ed5e97d). Nếu Python thiếu Tk kiểm `py -m tkinter`; không đổi firmware. Không combine fast GUI với --no-gui/--record-only.

- 0–130s: phẳng, đứng yên, đợi FIT/VERIFY; nếu terminal báo chờ VERIFY thì tiếp tục đứng yên.
- 130–140s: dải thẳng, N0 cố định. 
- 140–180s: uốn nhẹ C→S→3D, giữ N0 ổn định và dây có độ chùng; mỗi dáng giữ vài s. Chỉ làm nếu gá/dải linh hoạt phù hợp, không ép uốn PCB/tấm cứng/dây, cố định vật nặng độc lập để không trượt/rơi. Nếu còn gá cứng chỉ demo tấm thẳng và thay tư thế chậm; N0-local có thể giữ đường thẳng khi cả tấm quay cùng nhau, không phải lỗi. Không gọi đó là kiểm chứng C/S. 
- 180–190s: trở lại thẳng, giữ yên tới SAVED. Không đóng GUI/Ctrl+C khi chưa kết thúc.
- Gửi workflow.json, report.json, curve.jsonl trước; giữ serial.bin, samples.csv, orientation.csv nguyên vẹn để audit đầy đủ. Nếu FAIL GUI nhưng raw complete/protocol và pha thao tác hợp lệ, replay raw không cần đo lại.
```powershell
py spi8_workflow.py replay --mode demo --align-time --layout manual_angle_config/layout.json --source data/spi8_fast_demo_01 --out data/spi8_fast_demo_01_replay
py spi8_workflow.py view --source data/spi8_fast_demo_01_replay --out data/spi8_fast_demo_01_replay/demo.html
```
Replay lấy cal từ workflow nguồn; không dùng --bundled-accel-cal ở replay. Giữ thư mục riêng, không ghi đè.

### Kết quả kiểm host cũ

6 bài mới: projection, orbit, dimension/nonfinite, stale/failed/malformed frame, mới/duplicate/camera redraw/clear stale bằng mock, snapshot provenance. Full unit tests 219 PASS / 0 skip (43,568s tại host). 2.296 frame hợp lệ từ demo thật 27/12 (replay đã audit) qua drawable+project cả MEKF và CF, finite/in viewport; chưa test actual Tk paint hoặc timing trên Windows/ESP32. CLI exact flags preflight với run_live mock đúng layout/offset/CS/skew, Tk headless trả lỗi rõ ràng chưa mở màn hình; môi trường host không có pyserial/desktop nên không kiểm capture live hoặc đo tốc độ thực. Không tuyên bố GUI đã đạt 20Hz. 
