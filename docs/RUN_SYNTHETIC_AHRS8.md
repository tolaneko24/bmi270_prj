# B4.7.2 — dữ liệu 6 trục → 8 hướng quay → đường cong

## Bước này làm gì?

Chạy hoàn toàn trên PC với dữ liệu mô phỏng. Không cần cắm ESP32, không mở COM,
không đổi dây và không nạp firmware. Phần cứng hiện có vẫn là **1 BMI270 I²C +
ESP32-S3 DevKitC-1 N16R8**; hệ cuối đã chốt là 8 BMI270 SPI.

B4.7.1 nhận quaternion đã có để dựng hình. B4.7.2 bổ sung phần phía trước:
**số đếm accel/gyro thô → đóng/giải mã CRC → 8 bộ lọc riêng → quaternion → đường cong**.
Mỗi node có bias, quaternion, số thứ tự lần đọc và thời gian riêng.

Kết quả mong muốn: trường hợp bình thường dựng được đường; khi một node mất dữ liệu,
đường biến mất. Khi node khởi tạo lại, hướng tham chiếu cũ bị từ chối; chỉ trường hợp
được căn chỉnh lại một cách tường minh mới dựng tiếp được.

## Chạy trên máy của bạn

Trong terminal PowerShell tại thư mục repo, cập nhật nhánh:

```powershell
git status --short
git fetch origin
git switch feat/b4-7-curve-pipeline
git pull --ff-only origin feat/b4-7-curve-pipeline
```

Nếu Git báo thay đổi cục bộ gây xung đột, giữ nguyên file và gửi thông báo để xử lý;
không chạy reset để bỏ thay đổi. Phần dữ liệu trong `data/` vẫn được Git bỏ qua.

Nếu chưa có thư viện Python cho phần tính hướng:

```powershell
py -m pip install -r requirements_attitude.txt
```

Chạy bản mô phỏng:

```powershell
py simulate_attitude8.py --out data/ahrs8_synthetic_01
Start-Process .\data\ahrs8_synthetic_01\curve8_pipeline.html
```

Nếu folder đã tồn tại, dùng hậu tố `_02`. Chương trình không ghi đè folder cũ.
Không chạy capture_crc.py hoặc live_attitude_crc.py cho bước này.

## Xem gì trong giao diện?

Chọn từng trường hợp rồi bấm **Phát các frame**, hoặc kéo thanh frame:

| Trường hợp | Điều cần quan sát |
|---|---|
| `clean` | 401 frame đều OK; đường dựng xanh bám gần đường tham chiếu xám |
| `missing_node` | Frame seq 0–29 hợp lệ; từ seq 30 mất N4, đường xanh biến mất và không tự xuất hiện lại |
| `node_read_gap` | Từ seq 30 số thứ tự đọc N2 bị gián đoạn; báo INSUFFICIENT_NODES và để trống đường dựng |
| `restart_old_heading` | N4 khởi tạo lại từ seq 30; báo CALIBRATION_EPOCH_MISMATCH vì căn chỉnh cũ không còn dùng được |
| `recalibrated_restart` | Có epoch và căn chỉnh ngoài mới **đã biết trong mô phỏng**; 51 frame seq 30–80 dựng được trở lại |

Playback cố ý chậm: 120 ms/frame để quan sát, còn bước thời gian dữ liệu mô phỏng
là 10 ms. Đây không phải phép đo tốc độ xử lý thời gian thực.

Console/summary mong muốn:

```json
{
  "pass_synthetic_pipeline": true,
  "scene_count": 5,
  "frames": 695,
  "status_counts": {
    "OK": 542,
    "INSUFFICIENT_NODES": 102,
    "CALIBRATION_EPOCH_MISMATCH": 51
  },
  "hardware_eight_node_validated": false,
  "spi_tested": false,
  "kalman_implemented": false
}
```

Đây là một phần các trường trong summary, không phải toàn bộ file. 153 frame bị
chặn là kết quả mong muốn của các tình huống lỗi, không phải 153 lỗi phần cứng.

## Các file được lưu

| File | Dùng để làm gì? |
|---|---|
| `curve8_pipeline.html` | Bạn mở để xem năm trường hợp |
| `summary.json` | Tổng hợp kiểm tra; gửi lại file này để đối chiếu |
| `orientation8_bundle.json` | Đủ frame hướng, cấu hình gá/hệ chung mô phỏng và kết quả dựng |
| `calibration_SYNTHETIC.json` | Raw hai cửa sổ fit/verify độc lập và bias của từng node |
| `<case>/raw8_SYNTHETIC.serial.bin` | Các gói mô phỏng có CRC trước khi tính hướng |
| `<case>/attitude8_SYNTHETIC.csv` | Hướng từng node theo thời gian, giữ trạng thái không hợp lệ |
| `<case>/diagnostics.jsonl` | Lý do node cập nhật hoặc bị chặn ở mỗi frame |

Tổng cộng xử lý 725 raw frame / 5.800 raw node record, xuất 695 frame hướng.
Trường hợp `recalibrated_restart` giữ thêm 30 raw frame đầu để thiết lập trạng thái
của các node còn lại; preview/CSV của trường hợp này bắt đầu từ seq 30.
Raw calibration nằm riêng, không cộng vào 5.800 record này.

Các file nằm trong `data/` trên máy bạn và **không tự lên GitHub**. Giữ folder kết quả
nếu cần tái lập; bạn chỉ cần mở HTML và gửi summary, chưa cần tự đọc mọi file chi tiết.

## Phạm vi kiểm chứng

- Dùng lại toán complementary sáu trục trong attitude_core.py; chưa có Kalman/EKF.
- Bias được fit/verify trên hai đoạn độc lập, không fit trên đoạn đang chấm.
  Mỗi đoạn dài **6 giây mô phỏng**, không phải đổi quy trình phần cứng 60 s + 60 s.
- Bộ lọc chỉ nhận raw frame có nhãn SYNTHETIC. Chưa có adapter cho phiên đo 8 SPI thật.
- Mất một mẫu/node làm node đó bị chặn cho tới lần khởi tạo tường minh với epoch mới.
  Boot/session/nguồn/frame sequence/time thay đổi làm chặn toàn bộ bank.
- Góc đầu lấy từ accel, yaw ban đầu theo quy ước; mô phỏng cung cấp căn chỉnh ngoài
  đã biết để đưa các bộ lọc về cùng hệ. Không đưa quaternion chuẩn vào trạng thái bộ lọc.
- Quỹ đạo góc và tốc độ góc được tính giải tích; accel lý tưởng chỉ chứa thành phần
  trọng lực cộng nhiễu/lượng tử hóa. Chưa mô phỏng đầy đủ gia tốc tịnh tiến, nhiệt hoặc xô dịch da/gá.
- Sai lệch mm so với **mô hình rời rạc cùng công thức hình học**, không phải độ đúng
  đường cong liên tục, độ chính xác BMI270 hay kết quả đo cơ thể.
- Mốc 0,5° / 3 mm chỉ là tiêu chí hồi quy cho demo này. Các mốc thời gian đọc vẫn
  là ví dụ kỹ thuật, chưa chứng minh đồng bộ ADC hoặc thông lượng bus SPI.
- Kiểm giao diện tự động bằng NodeVM với canvas giả lập; người dùng vẫn cần mở bản
  mới trên máy mình. Xác nhận giao diện B4.7.1 không tự áp dụng cho B4.7.2.

Sau khi xem, gửi `summary.json` và báo trường hợp nào khác bảng mong muốn.
Nếu có chỗ chưa rõ về mất mẫu, epoch hoặc căn chỉnh lại, mình giải thích trước bước tiếp.
Khi hàng SPI về: theo [NEXT_SPI_CHECKLIST.md](NEXT_SPI_CHECKLIST.md).
