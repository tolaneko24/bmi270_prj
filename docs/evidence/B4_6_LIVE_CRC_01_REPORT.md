# B4.6.2 — kết quả live một BMI270 qua CRC

Đối chiếu ngày08/12/2026 (Asia/Saigon). **PASS trong phạm vi thu live một node,
lưu đủ dữ liệu đã nhận và kết quả hướng nhất quán với bản offline.**

Bản này chỉ tổng hợp. Sáu tệp đo gốc, hash, liên kết riêng tư, boot/session ID,
góc từng mẫu và đồ thị chi tiết được giữ riêng.

| Hạng mục | Kết quả |
|---|---|
| Raw/live status | complete / complete |
| N0 / raw CSV / derived CSV | 5933 /47464 /5933 |
| Duration /readspan | 60,005967s /59,996862s |
| Readrate MCU quan sát | 98,871838reads/s |
| Gói hoàn chỉnh /event | 6066 /133 |
| CRC/read/tx/reject/fragment | 0 |
| Derived rows vs raw | Khớp, không giảm mẫu theo nhịp vẽ |
| Live vs batch | Quaterniondiff≤5,1e-13; Eulerdiff≤5,1e-11deg, phù hợp precisionCSV |
| Sensor counter | Một lần wrap24bit, delta tính modulo |
| GUI | User xác nhận cập nhật khi nghiêng X/Y và báo lưu hoàn chỉnh |

Đã giải mã độc lập COBS/struct/zlib, đối chiếu toàn bộ raw/status/counter/time/unit
CSV với binary, toàn bộ eventJSONL/meta/config/biasverify/end/QC. Kiểm thêm hash và
identity/time alignment của derivedCSV, liveJSONcounts/status/laststate.
Tính lại batch từ raw và fixedsessionbias, không dùng tracker hoặc GUI để chấm
kết quả của chính chúng. Numericparity không phải accuracygóc.

GUI là xác nhận của người dùng, không có screen recording hoặc đo latency độc lập.
Dữ liệu có chuyển động và gia tốc động; không phải bộ noise tĩnh. Không quy
toàn bộ thay đổi yaw trong lượt nghiêng thành drift hoặc sai số so với chuẩn.

## Sửa bộ kiểm offline, không sửa dữ liệu đo hoặc nới QC

Hai giả định cũ của reviewer quá hẹp:
1. STOP/HELLO trướcOPEN có thể còn nhãn phiên trước khi board không reboot.
   Chỉ cho phép ready/idle/info trước OPEN; duy nhất sessionOPEN phải khớp,
   mọi event sauOPEN bắt buộc đúng phiên. Raw vẫn phải nằm giữa run_start/end.
2. Counter24bit có thể wrap trong run. Tính delta modulo2^24 và kiểm delta dương;
   không coi giảm số rawcounter là reset hoặc mất mẫu ADC. MCUtime/boot/seq vẫn
   kiểm riêng, không dùng modulo để che timestamp reset.

61hosttests qua,0skip; thêm fixture preOPEN+wrap và chống oldsession sauOPEN,
chống sửa góc kể cả khi cập nhật hashCSV, sai count và sai lastanglesummary.
Bốn file/sáu file gốc được giữ nguyên. Runtime acquisition và firmware không đổi
trong bản cập nhật review này.

## Tái lập và phạm vi còn mở

```powershell
py tools/review_live_attitude.py --input-dir data --prefix live_crc_01 --out data/live_crc_review_01 --plot
```

Chọn tên output mới nếu đã tồn tại. Cần đủ sáu file cùngstem.
Script yêu cầu bộcomplete/duration, không áp dụng để biến phiên gián đoạn thànhPASS.

Chưa có angletruth, headingyaw tuyệtđối, fullcalibration, EKF, latencyGUI chuẩn,
reliabilitydàihạn,8SPI/synchronization hoặc độđúngcurve.
ReadintervalSD≈318,462µs, mốc<200µs còn mở.

Sau hỏi đáp, bước kế đề xuất: nối đầu ra hướng nhiều node vào bộ dựng hình3D
đã mô phỏng, bằng dữ liệuSYNTHETIC có nhãn để chuẩn bị8SPI. Với dữ liệu hiện tại
chỉN0, phải báo thiếu node; không nhân bảnN0 thành8cảm biến thật.
