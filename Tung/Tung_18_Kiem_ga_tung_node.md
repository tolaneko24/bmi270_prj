# Tung — kiểm hộp fomex ngay khi làm xong từng node (21/12/2026)

**Kết quả bạn gửi 21/12:** trước/sau đều tĩnh PASS, cả sáu trục True.
Góc biểu kiến 179,36° và 179,55° phù hợp PCB gần úp (−Z hướng lên), không
phải sai số góc 179°. Nhìn dòng cuối `KẾT QUẢ: PASS` để quyết định chuyển node;
chưa xác nhận kết quả tổng và tên node của lượt này. Giữ file theo đúng node.
Nếu bạn thực sự gá −Z lên, báo hướng đó trước bài cơ khí/layout: phần chấm gá
hiện giả định +Z lên; cần cập nhật phép đổi hệ trục nếu giữ cách gá này.

**21/12 — cập nhật:** bạn quyết định hàn lại header dài hướng lên trên cho dễ làm gá.
Các mô tả header hướng xuống bên dưới giữ như phương án cũ. Sau hàn từng module,
kiểm mối hàn/không chập khi đã tắt nguồn, trước khi dán hộp. Dùng cùng firmware
esp32s3_spi_eight_session (MOUNT8), thêm chế độ kiểm riêng sau hàn:

```powershell
git pull --ff-only
$pio = "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe"
& $pio run -e esp32s3_spi_eight_session -t upload --upload-port COM5
py .\check_spi_mount.py --port COM5 --node 7 --electrical-only --out .\data\resolder_N7_01
```
Nếu đã nạp session có MOUNT8 ở eb0aea9, chỉ pull Python, không cần upload lại.
N7 CS GPIO18. Thay node/CS đúng bảng ở dưới khi đổi module; tắt USB trước khi
tháo/hàn/đổi dây. Enter bắt đầu; 0–12s giữ yên, 12–16s nghiêng quanh X,
16–20s nghiêng quanh Y, 20–25s quay Z và đặt yên, 25–30s giữ yên.
Theo thông báo màn hình, không giật dây. PASS khi transport đạt, tĩnh ổn,
cả sáu trục có phản ứng. RETEST_STATIC/MOTION cần thực hiện lại đúng thao tác,
không tự kết luận hỏng. FAIL_TRANSPORT kiểm mối hàn, nguồn, dây/CS. Lưu toàn bộ
raw và electrical_report.json, không ghi đè. Sau đó làm gá và chạy lại chế độ
mặc định (không --electrical-only) để kiểm cơ khí. Đây là sàng lọc chức năng,
không phải hiệu chuẩn góc hoặc phát hiện mọi hư hỏng tiềm ẩn.

**Mục đích:** sàng lọc một hộp: đọc điện/SPI có ổn, PCB có nằm gần ngang khi đáy
hộp nằm ngang, có thay đổi hướng khi tác động dây nhẹ không.
Không cần nối cả tám node. Có thể kiểm N0 vừa làm xong rồi nhân bản tiếp nếu đạt.
Đây là kiểm chức năng, không đo độ cao hộp, không chứng minh chính xác góc.

## Chuẩn bị và nạp một lần
- Đầu header dài hướng xuống; hai thanh fomex đỡ mép PCB; đầu Dupont đủ khoảng trống,
  không cấn đáy/nắp; dây ra bên hông và có neo dây. Đáy hộp phẳng.
- Dùng mặt phẳng ngang đã kiểm độc lập (thước thủy hoặc công cụ level đã kiểm).
  Nếu chưa có, vẫn đo được độ ổn định khi kéo/thả dây, nhưng không kết luận
  nghiêng tuyệt đối. Không lấy giá trị IMU đang kiểm làm chuẩn ngang.
- Chỉ cấp 3V3, GND chung; tắt USB trước khi cắm/rút module hay dây.
  SPI: MISO10, MOSI11, SCK12. CS đúng mapping cuối:

| Node | CS GPIO |
|---|---:|
| N0 | 4 |
| N1 | 8 |
| N2 | 6 |
| N3 | 7 |
| N4 | 15 |
| N5 | 16 |
| N6 | 17 |
| N7 | 18 |

Nạp firmware session mới **một lần**, dùng cho cả 8 hộp và cả bài 60s/10 phút tiếp theo.
Các CS ngoài node đang kiểm giữ HIGH, không cần nối bảy module còn lại.
Đóng Monitor, mở PowerShell trong repo:
```powershell
git status --short
git fetch origin
git switch feat/b5-0-spi-one
git pull --ff-only
$pio = "$env:USERPROFILE\.platformio\penv\Scripts\platformio.exe"
$port = 'COM5'
py -m pip install -r requirements.txt
& $pio run -e esp32s3_spi_eight_session -t upload --upload-port $port
```

## Kiểm một hộp, 30 giây
Ví dụ đang làm N0:
```powershell
py .\check_spi_mount.py --port $port --node 0 --out .\data\mount_N0_01
```
Nếu có số đo thực từ đáy tiếp xúc tới mặt trên PCB, có thể thêm `--height-mm`
với trị số mm thực đo, chỉ lưu tham khảo, không tự suy chiều cao từ IMU.
Trả lời YES nếu đã kiểm mặt phẳng ngang; Enter nếu chưa. Sau đó Enter để bắt đầu.
Chờ cửa sổ lệnh nhắc từng pha theo timestamp MCU, không tự canh đồng hồ.

| Thời gian | Bạn làm gì |
|---|---|
| 0–5s | Đặt đáy hộp trên mặt bàn, mặt +Z sensor lên; giữ yên |
| 5–12s | Đo trước — không chạm hộp/dây |
| 12–16s | Giữ đáy hộp cố định, nhẹ nhàng làm chùng/đưa dây ngoài neo ra tư thế có lực kéo nhỏ |
| 16–20s | Giữ dây ở đúng tư thế đó, giữ hộp yên |
| 20–24s | Thả dây nhẹ, không để hộp trượt hoặc nhấc |
| 24–30s | Giữ yên, đo sau |

Không giật dây, không đẩy vào PCB, không tháo đầu cắm đang có điện.
Pha giữ dây kiểm chức năng nhẹ, không phải phép thử lực cơ học có chuẩn.
Cuối lượt trả lời YES nếu đáy hộp đã giữ yên và đủ thao tác. Xác nhận bằng mắt
trục dọc đúng dấu, PCB chắc và đầu cắm không cấn đáy/nắp (YES/NO; Enter nếu chưa kiểm).

## Đọc kết quả

| Kết quả | Ý nghĩa và việc cần làm |
|---|---|
| PASS | Đọc ổn; nghiêng biểu kiến ≤2° ở các pha; đổi hướng gravity khi giữ/thả dây ≤0,5°; có xác nhận mặt ngang và cơ khí. Giữ hộp, chuyển node kế. |
| CHECK_TILT | Nghiêng biểu kiến >2° tới5°. Kiểm xem PCB có song song đáy; có thể do lệch offset accel hoặc mặt tham chiếu. Chỉ kê/chỉnh nếu xác nhận lỗi gá. |
| CHECK_TILT_HIGH | Nghiêng biểu kiến >5°. Kiểm mặt chuẩn, offset và độ nghiêng PCB; nếu xác nhận gá lệch thì chỉnh trước khi vào hệ 8. |
| ADJUST_MOUNT | Hướng thay đổi quá0,5° trong cửa sổ giữ dây/sau thả, hoặc nhìn thấy trục/gá chưa chắc. Kiểm neo/chặn/gá; chỉnh phần lỗi, chưa cần bỏ cả hộp. |
| RETEST | Đáy bị dịch, thao tác chưa đủ, dữ liệu pha chưa tĩnh/đủ. Đo lại đúng cách. |
| CHECK_REFERENCE / CHECK_VISUAL | Còn thiếu mốc mặt ngang hoặc kiểm trục/giữ PCB. Không kết luận cần làm lại chỉ từ mục này. |
| FAIL_TRANSPORT | Kiểm CS/nguồn/cáp/COM/firmware, không đồng nghĩa hộp bị nghiêng hay hỏng. |

Hai mốc 2° và 0,5° là ngưỡng sàng lọc kỹ thuật đề xuất của đồ án, 5° là mức
cần rà soát nghiêng lớn. Không phải chuẩn Bosch/IEEE hay accuracy đã kiểm chuẩn.
Gia tốc kế có offset; apparent tilt là góc vector trọng lực biểu kiến so với +Z
của sensor, gồm cả độ nghiêng mặt bàn, sai lệch accel và góc gá. Bù bias gyro
không sửa nguyên nhân này. Nếu cần phân biệt, đo chênh cao hai điểm trên mặt PCB
so với đáy và khoảng cách dọc mặt, hoặc đối chiếu với module đo trước gá trên cùng mốc.
Đặc biệt, quay ngang quanh phương thẳng đứng không thể đánh giá bằng gravity tĩnh.
Đánh dấu trục +X/+Y bằng mắt; kiểm thẳng hướng N0→N7. Chênh hộp vài mm không
tự động làm FAIL; đo lại tâm và chiều cao thực tế.

## Làm node kế tiếp
Tắt USB khi đấu node khác. Không cần nạp lại. Ví dụ N1 đã cắm CS GPIO8:
```powershell
py .\check_spi_mount.py --port $port --node 1 --out .\data\mount_N1_01
```
Lần đo lại dùng _02, không ghi đè. Mỗi node giữ serial.bin, samples.csv,
report.json, mount_report.json. Gửi ZIP cả lượt FAIL/PASS khi cần review:
```powershell
Compress-Archive -Path .\data\mount_N0_01 -DestinationPath .\data\mount_N0_01.zip
```
Khi đủ tám hộp, chạy bài harness 30s, rồi các bài trong
[Tung_16](Tung_16_Chay_tuan_tu_he_8_node.md). Không cần nạp lại firmware session mới,
lệnh RUN8/PROF8 tự chọn đủ cả tám. Nếu dùng bản 30s lịch sử chưa có MOUNT8,
phải upload session mới để kiểm từng hộp.
