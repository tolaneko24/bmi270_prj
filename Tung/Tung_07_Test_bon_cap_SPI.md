# Tung — kiểm bốn cặp SPI và lấy bias cùng lúc

**Bắt đầu N0 + N2 (`--pair 02`).** Bài này kiểm hai module có đọc đúng qua hai chân CS và khi xoay một module, tín hiệu thay đổi ở đúng node. Cùng lượt đo, Python lấy bias gyro riêng cho từng node, rồi kiểm trên đoạn tĩnh mới.

**Trạng thái:** cả bốn cặp đạt đọc SPI và bias tĩnh; cặp 46 đạt ở lượt đo lại.
Bạn đã có đủ dây; làm tiếp [tiền kiểm tám node](Tung_08_Probe_tam_node.md). Các lượt xoay chung bo cho tín hiệu quay ở cả hai node;
chưa thử xoay riêng. Xem [trạng thái và bằng chứng](../docs/STATUS.md).

## 1. Cập nhật và đấu hai module

Trong Terminal ở gốc repo:

```powershell
Get-Item .\platformio.ini
git status --short
git fetch origin
git switch feat/b5-0-spi-one
git pull --ff-only
git log -1 --oneline
```

Nếu `Get-Item` không thấy `platformio.ini`, vào đúng thư mục gốc repo rồi chạy lại. Nếu Git báo xung đột hoặc từ chối cập nhật, giữ thay đổi local và gửi lỗi.

Rút USB trước khi gắn/thay dây. Có thể chia năm đường chung trên breadboard; mỗi CS đi một dây riêng. Đặt hai module riêng trên bàn để xoay một cái mà không kéo cái còn lại.

Dùng chung **3V3, GND, ADD/MISO → GPIO10, SDA/MOSI → GPIO11, SCL/SCLK → GPIO12**.
Mỗi module có **một dây CS riêng**. Các chân CS nằm trên đầu J1 của DevKit,
đọc **số GPIO in cạnh chân** thay vì đếm vị trí từ đầu hàng.

| Cặp | CS node đầu | CS node sau |
|---|---|---|
| 02 | N0 → **GPIO4** | N2 → **GPIO6** |
| 13 | N1 → **GPIO8** | N3 → GPIO7 |
| 46 | N4 → GPIO15 | N6 → GPIO17 |
| 57 | N5 → GPIO16 | N7 → GPIO18 |

Đây là các cặp của **firmware V3 mới**. Riêng N1 chuyển từ GPIO5 sang **GPIO8**;
các node khác giữ chân cũ. Ký hiệu
`02` là cặp **N0 và N2**, không phải một node tên N02. Cần pull, build và nạp V3
một lần trước khi dùng bộ lệnh mới. Pair V3 hiện dùng UART 250000; firmware Pair V3 cũ
460800 và logger mới không đọc lẫn được.
Bài một module `esp32s3_spi_one` vẫn dùng GPIO13. Dùng polling, để trống ô
INT1 và cả hàng phụ SCX/SDX/INT2; không đưa dây SPI chính sang hàng phụ.
Giữ chân INT1 dễ tiếp cận để thử khi cần. [Giải thích tên chân](../docs/HARDWARE_BOM.md#dây-vật-tư-và-gá).
Khi cắm lại USB, có thể đo 3,3 V ngay trên hai module trước khi chạy; đừng chạm dây trong pha tĩnh.

## 2. Build và nạp một lần, rồi ghi cặp đầu tiên

Đóng Serial Monitor. Dùng PowerShell ở gốc repo. Nếu PowerShell chưa nhận lệnh
`pio`, khối dưới thêm đường dẫn cài mặc định của PlatformIO vào phiên Terminal
hiện tại. Nếu vẫn không nhận, mở **PlatformIO → New Terminal** trong VS Code.

```powershell
if (-not (Get-Command pio -ErrorAction SilentlyContinue)) {
    $env:Path = "$env:USERPROFILE\.platformio\penv\Scripts;$env:Path"
}
pio --version
pio device list
```

Xem cổng của ESP32 trong danh sách; ví dụ dưới dùng **COM5**. Nếu khác, sửa
`COM5` ở dòng đầu. Dùng lại biến `$port` trong cùng cửa sổ Terminal. Chạy
Build trước, chờ `SUCCESS` rồi mới chạy Upload; chờ `SUCCESS` lần nữa.

```powershell
$port = 'COM5'
pio run -e esp32s3_spi_pair
pio run -e esp32s3_spi_pair -t upload --upload-port $port
py -m pip install -r .\requirements.txt
```

Nếu muốn dùng nút trong VS Code, chọn đúng env **esp32s3_spi_pair** và thay hai
lệnh `pio run` bằng **Build** rồi **Upload**. Không mở Serial Monitor trong lúc
logger đang giữ cổng.

```powershell
py .\capture_spi_pair.py --port $port --pair 02 --out .\data\spi_pair_02_01
```

Đợi hướng dẫn trên terminal. **3 giây chuẩn bị → BIAS 20 giây → VERIFY 20 giây**: giữ yên **cả hai**. Khi hiện **XOAY N0**, chỉ xoay N0 qua lại nhẹ vài lần trong 10 giây, rồi làm tương tự với **XOAY N2**. Dừng xoay khi chuyển pha. Đây là kiểm đúng kênh, không cần kê góc H/L. Đợi dòng **SAVED** rồi rút USB trước khi thay sang cặp khác.

Hai lượt cặp 02 đã được đối chiếu: lượt tĩnh giữ yên hai module, lượt có chuyển
động là xoay chung bo nên cả hai cùng phản ứng như mong đợi; hai report gốc vẫn `review`. Khi tách được hai module,
chạy lại với `--out .\data\spi_pair_02_03` (hoặc một thư mục mới). Nếu chưa tách
được, vẫn có thể lấy dữ liệu đọc/bias các cặp khác; giữ trạng thái chưa thử xoay.

Các cặp chạy độc lập: có thể làm **46 và 57** trong lúc xử lý 13. Dùng chung firmware và ba dây SPI; rút USB để thay module/CS theo bảng. Probe đúng hai chân của cặp trước. Nếu cả hai `OK`, chạy đo cặp đó. Nếu chưa xoay riêng vì gắn chung bo, báo `review` vẫn có thể dùng cho kiểm đọc và bias khi các gate tương ứng đạt. Nếu một probe `FAIL` hoặc phiên đo bị lỗi, giữ log và kiểm lại cặp đó.

```powershell
py .\capture_spi_pair.py --port $port --pair 13 --out .\data\spi_pair_13_01
py .\capture_spi_pair.py --port $port --pair 46 --out .\data\spi_pair_46_01
py .\capture_spi_pair.py --port $port --pair 57 --out .\data\spi_pair_57_01
```

**Rút USB, thay đúng cặp module và cắm CS đúng chân giữa hai lệnh.** Chỉ chạy lệnh của cặp đã đấu. Nếu thử lại, đổi hậu tố `_01` thành `_02`. Tên lệnh không tự xác nhận module vật lý nào được cắm. Nếu cổng đổi sau khi cắm lại, chạy `pio device list` và đặt lại `$port`.

## 3. Kết quả mong muốn và file cần gửi

- `read_gate`: cả hai được nhận diện/cấu hình, đọc đều trong cả bốn pha, số thứ tự khớp.
- `static_bias_gate` theo node: tính bias ở đoạn BIAS, trừ nó ở đoạn VERIFY và kiểm phần dư. Kết quả là bias sơ bộ của phiên; không ghi vào chip.
- `isolation_gate` theo node: gyro của module được yêu cầu xoay tăng rõ, module còn lại vẫn yên.

Xem tóm tắt kết quả của cặp đầu và nén file gửi lại:

```powershell
Get-Content .\data\spi_pair_02_01\report.json -Raw
Compress-Archive -LiteralPath .\data\spi_pair_02_01 -DestinationPath .\spi_pair_02_01.zip
```

Gửi nguyên thư mục cặp đo gồm **`report.json`, `samples.csv`, `serial.txt`** và báo nếu đã xoay nhầm, lỏng dây hoặc đổi module so với nhãn. Có thể gộp bốn thư mục vào một ZIP. Mình sẽ đối chiếu file và cập nhật Git. Có dòng `SAVED` nghĩa là đã lưu, còn kết quả bài đo nằm trong `report.json`. Bốn cặp đạt chỉ cho phép chuyển sang kiểm tích hợp nhiều node; chưa chứng minh tám node đã chạy cùng lúc.

### Kiểm CS trước khi chạy bài cặp

Chỉ dùng **một module đã biết hoạt động**, ví dụ N0. Rút USB để thay dây;
giữ nguyên nguồn 3V3/GND, MISO10/MOSI11/SCK12 và cắm CS của N0 vào
**GPIO8** để thử đường mới của N1. Tháo các module khác khi chẩn đoán;
không nối hai module vào cùng một đường CS.

Pull nhánh kỹ thuật và nạp bản `esp32s3_spi_pair` có lệnh `PROBE`. Đóng
Serial Monitor trước khi nạp. Sau khi Upload báo thành công, mở monitor
**250000 baud** (đổi COM nếu cần):

```powershell
git fetch origin
git switch feat/b5-0-spi-one
git pull --ff-only
pio device list
pio run -e esp32s3_spi_pair -t upload --upload-port COM5
pio device monitor --port COM5 --baud 250000 --echo --eol LF
```

Trong **Serial Monitor**, gõ `PROBE,8` rồi Enter. `CS_PROBE,GPIO8,OK` nghĩa
là module đã qua khởi tạo và kiểm cấu hình trên đường CS mới. Nếu báo `FAIL`,
đọc dòng `F,init,...` hoặc readback ngay trên. Có thể thử GPIO7 riêng bằng
`PROBE,7` sau khi rút USB và đổi chỉ dây CS. GPIO5 đã bỏ khỏi mapping,
nên bản mới sẽ trả `INVALID_GPIO` nếu gõ `PROBE,5`.
Thoát monitor trước khi dùng lại logger Python.

Sau khi đổi sơ đồ chân hoặc thay dây, **probe trước rồi mới chạy đo cặp**:

- Nếu mới cắm N1 + N3: gõ `PROBE,8` và `PROBE,7`, mỗi lệnh một dòng.
  Có thể kiểm cả hai bằng một lệnh PowerShell ở dưới. Chỉ chạy `--pair 13`
  sau khi có `CS_PROBE,GPIO8,OK` và `CS_PROBE,GPIO7,OK`.
- Nếu đã cắm đủ tám module đúng CS: gõ `PROBE,ALL` một lần. Firmware kiểm
  cả tám đường, tiếp tục ngay cả khi một đường lỗi, rồi báo tổng
  `CS_PROBE_SUMMARY,OK=8,FAIL=0` nếu đạt hết. Chân chưa cắm module có thể
  báo FAIL, nên nếu chỉ đấu một cặp thì dùng hai probe riêng.

Nếu dùng Python thay Monitor, đóng Monitor để nhả COM5. Cặp 13 dùng:

```powershell
py -c "import serial,time; s=serial.Serial('COM5',250000,timeout=6); time.sleep(2); s.reset_input_buffer(); s.write(b'\nPROBE,8\nPROBE,7\n'); s.flush(); print(s.read(2048).decode('ascii','replace')); s.close()"
```

Khi đã cắm đủ tám module, thay phần `b'\nPROBE,8\nPROBE,7\n'` bằng
`b'\nPROBE,ALL\n'` và chạy một lượt. Probe chỉ xác nhận module khởi tạo
và đọc lại cấu hình qua từng CS. Nó không ghi CSV, không đo bias hoặc chuyển
động và không xác nhận thu tám luồng đồng thời.

### Probe cặp 46 và 57 trước khi đo

Không cần chờ kết quả cặp 13 hoặc nạp lại giữa hai cặp nếu bo đã có bản
250000 baud hỗ trợ `PROBE`. Rút USB trước khi thay cặp, giữ nguyên GPIO10/11/12
và nguồn/GND. Đóng Serial Monitor trước khi chạy các lệnh Python.

**46:** CS N4 → GPIO15, CS N6 → GPIO17. Chạy dòng đầu, đợi cả hai probe
`OK` rồi mới chạy dòng đo:

```powershell
py -c "import serial,time; s=serial.Serial('COM5',250000,timeout=6); time.sleep(2); s.reset_input_buffer(); s.write(b'\nPROBE,15\nPROBE,17\n'); s.flush(); print(s.read(2048).decode('ascii','replace')); s.close()"
py .\capture_spi_pair.py --port COM5 --pair 46 --out .\data\spi_pair_46_01
```

**57:** CS N5 → GPIO16, CS N7 → GPIO18. Đổi cặp khi đã rút USB. Chạy từng dòng:

```powershell
py -c "import serial,time; s=serial.Serial('COM5',250000,timeout=6); time.sleep(2); s.reset_input_buffer(); s.write(b'\nPROBE,16\nPROBE,18\n'); s.flush(); print(s.read(2048).decode('ascii','replace')); s.close()"
py .\capture_spi_pair.py --port COM5 --pair 57 --out .\data\spi_pair_57_01
```

Nếu tên thư mục đã tồn tại, đổi sang hậu tố lượt tiếp theo để giữ file cũ.
Dùng `PROBE,ALL` khi đã gắn đủ tám module; với hai cặp rời, chỉ thử các
chân đang cắm để tránh báo FAIL do không có module.

### Lệnh đo lại bias cặp 46 (đã đạt ở lượt 02)

CS N4 → GPIO15, N6 → GPIO17. Đặt bo nằm yên **trước** khi mở logger; trong
lượt chỉ kiểm bias có thể giữ yên cho đến `SAVED`, kể cả lúc máy nhắc xoay.
Kiểm `static_bias_gate` của N4/N6; report vẫn có thể ghi `review` vì chưa xoay riêng.

```powershell
py .\capture_spi_pair.py --port COM5 --pair 46 --out .\data\spi_pair_46_02
```
