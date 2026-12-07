# B4.6.1 — tính hướng offline từ bộ dữ liệu CRC một node

## Bước này làm gì?

Dùng bốn file đã thu của recovery_resume_01, đối chiếu binary/CSV/sự kiện/metadata,
sau đó lấy raw N0 để tính quaternion và roll/pitch/yaw. Không mở COM, không điều
khiển ESP32, không nạp firmware và không cần đo lại. N1…N7 vẫn OFFLINE.

Mong muốn: toàn bộ5933mẫu được xử lý, xuất CSV/summary/đồ thị, chạy lại cùng bộ
file và tham số cho cùng kết quả. Đây là kiểm tích hợp và tính tái lập, chưa là
kiểm độ đúng góc vì bộ file không có mốc góc độc lập.

## Nhánh và cập nhật trên máy

Nhánh mới feat/b4-6-attitude-crc bắt đầu từ mốc319b897 của feat/b4-5-recovery.
PR #1 vẫn là bản nháp riêng của B4.5; bước này không sửa nhánh đó hoặc gộp main.

Trong folder repo, khi không có sửa đổi local chưa commit:

```powershell
git status --short
git fetch origin
git switch --track origin/feat/b4-6-attitude-crc
```

Lệnh switch trên dùng lần đầu. Nếu đã có nhánh local cùng tên:

```powershell
git switch feat/b4-6-attitude-crc
git pull --ff-only origin feat/b4-6-attitude-crc
```

Nếu status liệt kê file code đang sửa hoặc switch/pull báo lỗi, giữ file và gửi
output; không reset --hard hoặc xóa file để bỏ qua. data/ bị Git bỏ qua nên đổi
nhánh không tự tải bộ file đo về máy khác; giữ nguyên bộ file trong data/.

## Cài và chạy

```powershell
py -m pip install -r requirements_attitude.txt
py attitude_crc.py data/recovery_resume_01.csv --out data/attitude_resume_01
```

requirements_attitude.txt chỉ thêm NumPy/Matplotlib cho phân tích PC.
requirements.txt, firmware, Bosch driver, range/ODR/baud và logger không đổi.

Đặt đủ bốn file cùng thư mục và cùng stem:
- recovery_resume_01.csv
- recovery_resume_01.serial.bin
- recovery_resume_01.events.jsonl
- recovery_resume_01.metadata.json

Script yêu cầu phiên complete/duration và kiểm đủ bốn file bằng bộ đối chiếu độc
lập. Không nhận một bộ file cancelled/failed/partial để báo kết quả hoàn chỉnh.
Không dùng Python -O vì bộ kiểm đối chiếu dùng assertions.

Nếu data/attitude_resume_01 đã có, dùng tên mới, ví dụ data/attitude_resume_02.
Script không ghi đè hoặc xóa kết quả cũ. Dữ liệu gốc không thay đổi.
--no-plot chỉ là tùy chọn cho môi trường headless cần CSV/summary.

## File đầu ra

| File | Đọc để biết gì? |
|---|---|
| attitude.csv | Một dòngN0/mẫu: quaternion, góc, gyro-only, accel tilt và các chỉ báo |
| attitude_summary.json | Số mẫu, thông số, hash nguồn, kết quả cuối và giới hạn |
| attitude_comparison.png | Đồ thị roll/pitch/yaw theo thời gian |
| transport_review.json | Kết quả đối chiếu độc lập trước khi tính hướng |

Mở PNG trực tiếp trong VSCode hoặc trình xem ảnh. Kết quả mới nằm trong data/ nên
không tự lên Git. Khi cần kiểm trên máy bạn, gửi summary và PNG trước; chỉ gửi thêm
CSV đầu ra nếu khác kết quả hoặc cần điều tra. Không cần gửi lại bốn file gốc y hệt.

## Đọc đồ thị

- Đường gyro-only: vẫn đã trừ bias của phiên, nhưng không dùng accel để hiệu chỉnh hướng.
- Đường gravity-aided: cùng gyro và bias, cộng phản hồi theo hướng trọng lực.
- Đường accel tilt: tham chiếu gần tĩnh, nhiễu và nhạy với gia tốc chuyển động.

Roll/pitch ban đầu không tự bằng0: script khởi tạo từ hướng trọng lực đo được ở
mẫu đầu. Chỉ yaw khởi đầu bằng0 theo quy ước. Không recenter, ép góc phẳng, reset yaw,
fit bias mới, nội suy thời gian hoặc nối qua khoảng mất dữ liệu.
Timestamp dùng MCU t_read_us, không dùng lúc PC nhận USB. Sensor counter chưa là
ADC timestamp đã được kiểm chứng.

## Thuật toán và nguồn

attitude_core.py giữ nguyên các hàm toán của baseline estimate_attitude.py trong
bundle BMI270_AngleReference_XY trước repo. Đã đối chiếu bitwise quaternion/Euler
trên dữ liệu nghiêng gyro cũ; không tái yêu cầu người dùng đo lại.
Hamilton[w,x,y,z], sensor→world, world+Zup, Rz(yaw)Ry(pitch)Rx(roll).
Raw gyro được đổi đơn vị và trừ bias một lần, không trừ thêm vào cột đãcorrected.
Giữ kp=2/s như baseline, phản hồi tỷ lệ theo trọng lực, không có integral bias fit.

Tham khảo khái niệm: Mahony et al., DOI10.1109/TAC.2008.923738
(https://researchportalplus.anu.edu.au/en/publications/nonlinear-complementary-filters-on-the-special-orthogonal-group/).
Bản pilot này không triển khai toàn bộ observer của bài báo; chưa là Kalman/EKF.

## Kiểm đã làm và giới hạn

- 45 host tests đạt trong môi trường có g++, gồm 9 bài mới cho dấu trục/tư thế, quay body 3D,
  dt không đều, unwrapyaw, gravityfeedback, dữ liệu lỗi và adapter/mockCRC.
- Chạy lại resume cho CSV vàsummary giống từng byte; đối chiếu baseline cũ bitwise.
- Đã tạo PNG headless, không phải kiểm GUI Windows hoặc một phép đo góc mới.
- Normgate0,9…1,1g chỉ là heuristic, không chứng minh đứng yên hoặc loại mọi gia tốc.
- Yaw sáu trục chưa có heading tuyệt đối; có thể trôi. Euler có kỳ dị gần pitch±90°.
- Không chứng minh accuracy góc, latency live, ADC completeness,8SPI hoặc curve thật.

Kiểm tùy chọn: py -m unittest discover -s tests -v. Không cóg++ thì một số bài
mockC++ sẽ skip; không cần cài compiler chỉ để chạy phân tích offline.

Cập nhật: người dùng đã chạy offline và gửiảnh. B4.6.2 codeviewerCRC đã có,
xem [hướng dẫn live](RUN_LIVE_ATTITUDE_CRC.md); host/headless đãkiểm, livevậtlý
còn chờ. Firmware không đổi; capturePC có optionalhooks/stop phục vụviewer.
Hàng SPI về sẽ kiểm bus riêng theo pinout thật.
