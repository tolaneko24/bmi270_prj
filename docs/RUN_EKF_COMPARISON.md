# B4.8 — so sánh gyro-only / complementary / EKF

**Mục đích:** chạy cùng dữ liệu/thời gian/khởi tạo qua ba bộ ước lượng; xem EKF
học bias còn dư, khi nào bỏ đo accel và khi nào vẫn sai. Kết quả mong đợi là bộ
so sánh tái lập có cả trường hợp thành công lẫn thất bại, không chỉ một hình đẹp.

Mốc này làm offline trên PC. Không cần cắm COM, đổi dây, nạp firmware hoặc đo lại X/Y.
Giữ nguyên script live một node và complementary cũ. EKF chưa là backend live.
Nhánh đầy đủ `feat/b4-8-ekf`, dựa trên B4.7 head `e6f6c87` gồm cả BOM/bàn giao báo cáo.

## 1. Lấy code và chạy mô phỏng

Mở Terminal ở root repo; kiểm `git status` và giữ/commit thay đổi của bạn trước
khi chuyển nhánh. Nếu Git báo conflict/untracked bị đè thì dừng và gửi thông báo,
không dùng reset --hard. Lần đầu lấy nhánh:

```powershell
git fetch origin
git switch --track origin/feat/b4-8-ekf
py -m pip install -r requirements_attitude.txt
py compare_filters.py demo --out data/ekf_demo_01
```

Nếu đã có nhánh local, dùng `git switch feat/b4-8-ekf` rồi `git pull --ff-only`.
Lệnh chạy xong in status complete, mode SYNTHETIC, backend
`mekf6_gravity_constrained_v1` và dòng SAVED.
Mở `data/ekf_demo_01/comparison.html` bằng trình duyệt. HTML chứa ảnh sẵn, không
cần server/CDN/COM; lưu trong data, không phải %TEMP%. Không dùng thư mục đã tồn tại;
lượt sau đổi thành `ekf_demo_02` để giữ kết quả cũ.

### Cập nhật bản tiếng Việt

Theo yêu cầu người dùng, HTML và chữ trên biểu đồ EKF mặc định dùng tiếng Việt:
tên bài thử, mục đích/cần quan sát, chú giải, đơn vị, bảng kết quả, lý do bỏ accel,
bias còn dư, cấu hình và giới hạn. Thuật ngữ roll/pitch/yaw/Complementary/EKF vẫn
được kèm bên cạnh lời giải thích. Số liệu và tên trường CSV/JSON không đổi.

HTML/PNG đã sinh trước đó không tự thay khi pull Git. Nếu đã ở nhánh EKF, cập nhật
và sinh bản mới bằng cùng dữ liệu mô phỏng (không cần đo lại):

```powershell
git switch feat/b4-8-ekf
git pull --ff-only
py compare_filters.py demo --out data/ekf_demo_vi_01
```

Mở `data/ekf_demo_vi_01/comparison.html`. Nếu thư mục đó đã có thì đổi hậu tố 02;
không xóa/ghi đè kết quả cũ. Khi Git báo có thay đổi local hoặc xung đột, giữ nguyên
công việc và xử lý trước khi pull, không dùng reset --hard.

Với bản ghi thật, chạy lại lệnh capture ở mục 3 với bộ bốn file cũ và một thư mục
đầu ra mới, ví dụ `data/ekf_live_vi_01`; không cần kết nối mạch.

## 2. Xem gì và mong đợi gì?

| Ca | Đầu vào/mục đích | Mong đợi trong bản tham chiếu |
|---|---|---|
| static_residual_bias | Đứng yên, có bias còn dư | EKF học bias hai hướng nghiêng; yaw vẫn trôi |
| static_noise | Nhiễu độc lập có seed | So độ rung; không coi đây là mô hình nhiễu BMI270 đã đo |
| smooth_rotation_irregular_dt | Quay 3D giải tích, đọc 8/12 ms | Ba bộ dùng đúng dt; có góc chuẩn để tính lỗi mô phỏng |
| horizontal_acceleration_pulse | Tịnh tiến 0,35 g, norm vẫn qua gate | NIS bỏ 200 cập nhật accel; chỉ norm gate là chưa đủ |
| slow_false_gravity | Tịnh tiến chậm tạo hướng đo sai, norm=1 g | EKF bị đánh lừa và có RMSE nghiêng lớn hơn complementary |
| yaw_bias_unobservable | Bias song song trọng lực, board đứng yên | Cả ba đều trôi yaw; EKF không kéo yaw về 0 |

Biểu đồ: ba hàng đầu là roll/pitch/yaw, hàng cuối là bias **còn dư** ước lượng bởi
EKF, không phải thay cho bias vật lý 60 s đã lấy. Nét đứt đen là chuẩn chỉ của mô phỏng.
Các chỉ số có cả geodesic quaternion 3D và tilt-only; không chọn mỗi chỉ số có lợi.

## 3. Tái sử dụng dữ liệu một I²C đã lưu

Đặt đủ bốn file gốc cùng stem trong data: `.csv`, `.serial.bin`, `.events.jsonl`,
`.metadata.json`. Đây là bản complete/duration CRC mới, không phải CSV static ASCII cũ.
Ví dụ có sẵn bộ recovery_resume_01 hoặc live_crc_01:

```powershell
py compare_filters.py capture data/recovery_resume_01.csv --out data/ekf_resume_01
py compare_filters.py capture data/live_crc_01.csv --out data/ekf_live_01
```

Chạy từng lệnh khi có đúng bộ file. Không cần đo mới nếu đủ originals.
Nếu file nằm chỗ khác, đổi đường dẫn đầu vào; không sửa metadata để được nhận.
Adapter kiểm đủ bốn file, raw/bias đúng một lần và MCU time rồi mới tạo kết quả;
capture fail/reset/rút USB hoặc bị sửa không được coi là phép thử góc hoàn chỉnh.
Không dùng `py -O`.

Dữ liệu thật không có nét truth, không xuất angular RMSE. `temporal_euler_std_deg`
chỉ là độ biến thiên trong đoạn: trên đoạn chuyển động không gọi nó là noise.
Không mặc định góc cuối phải bằng đầu. Yaw EKF có thể khác nhiều baseline trong
chuyển động; chưa có chuẩn ngoài để chấm độ đúng. Giữ complementary để đối chiếu.

## File đầu ra

- `comparison.html`: trang tiếng Việt, ảnh nhúng sẵn, bảng số liệu và giải thích;
  có các mục mở rộng cho lý do gate, bias còn dư và cấu hình. JSON gốc tải bằng liên kết riêng.
- `summary.json`: mode/backend/tham số/metrics/reasons; capture giữ danh tính file
  đầu vào để truy vết riêng, không đẩy lên Git bản summary có dữ liệu đo riêng.
- Mỗi ca demo có CSV + PNG; capture có `filter_comparison.csv/.png` và
  `transport_review.json`. CSV lưu q, góc ba backend, bias/P EKF, NIS và lý do gate.
- Demo có thống kê encode/decode → tám EKF riêng → curve: 121 frame OK, rồi mất
  N3 phải INSUFFICIENT_NODES/0 điểm. Chỉ smoke test bằng calibration/gá/heading
  mô phỏng đã biết; không là hiệu chuẩn 8 node thật hoặc preview3D mới.

`--no-plot` để chạy số liệu không dựng PNG; HTML khi đó có summary, không có ảnh.
Thư mục cuối chỉ xuất hiện khi hoàn tất, từ chối ghi đè, không sửa originals.
Raw/CSV/ảnh/summary sinh ra trong data được Git ignore; cần tự giữ bản gốc và sao lưu.

## Kiểm và bước kế

`py -m unittest discover -s tests -v`: 129 tests trên môi trường đã kiểm, 0 skip.
25 bài mới kiểm công thức/quan sát được/khuyết tật mô hình/adapter/bank; 104 là baseline
cũ. Thiếu g++/Node có thể skip các bài phụ thuộc; đó không phải kiểm ESP32 thật.
Xem [mô hình](EKF_MODEL.md), [validation](validation/B4_8_EKF_VALIDATION.json).

Sau khi xem, gửi summary demo và điều chưa rõ; chưa cần capture mới. B4.7.2 preview
cũ vẫn chờ xác nhận riêng. EKF còn bước live/độ trễ/nhiễu và kiểm tích hợp SPI thật,
common heading/gá/khoảng cách trước khi kết luận hoàn thành hệ đồ án.
