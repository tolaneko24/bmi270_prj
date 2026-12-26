# Tung — xử lý yaw tương đối với khung chậu N0 (27/12/2026)

**27/12 bổ sung:** trước yaw-demo, thực hiện [Tung_22](Tung_22_Hieu_chuan_accel_sau_mat.md) và dùng calibration PASS của cùng tám node. Cả MEKF và complementary nhận cùng offset. Thêm `--accel-cal .\data\spi8_accel_cal_01\workflow.json` lúc thu; replay dùng metadata đã lưu.

**Đã chuẩn bị code PC, chưa có kết quả trên dải thật.** Không đổi firmware, chân CS hay NodeID.
Bạn xác nhận N0 ở khung chậu; N7 ở đầu phía trên. N0→N7 là chiều tiếp tuyến +X.
Nếu báo cáo liệt kê từ cổ xuống chậu thì dùng N7→N0. Chưa xác nhận N0 đúng S2,
N7 đúng C7 hay các mốc giữa. Không dùng vị trí giải phẫu giả.

## Kiểm gì và vì sao?

MEKF giữ quaternion q_WC,i và bias gyro; gravity giúp Roll/Pitch nhưng không cho
heading tuyệt đối. Khi toàn bộ dải quay chung, dùng R_Pi = R_WC,0^T R_WC,i;
p_i^P = R_WC,0^T (p_i^W − p_0^W). Như vậy gốc luôn N0 và trục đi cùng N0.
Một lần quay chung không làm thay đổi hình tương đối. Sai số yaw khác biệt từng
node vẫn còn, bao gồm sai số ở chính N0.

Khi thật sự đưa cả dải về đúng gá thẳng phẳng ban đầu, các tiếp tuyến phải cùng
hướng. Độ lệch heading của hình chiếu ngang mỗi node so với N0 được lấy trung
bình tròn; trừ độ lệch này bằng phép quay quanh trục trọng lực, không thay nghiêng,
không chỉnh bias/MEKF/covariance. Đây là cập nhật hướng đầu ra theo mốc đã biết,
không phải tự động reset khi đứng im; không phải cập nhật vận tốc bằng 0 (ZUPT).
N0 không bị sửa. Lần cập nhật có thể tạo bước nhảy trên đồ thị; offset giữ nguyên
đến mốc xác nhận tiếp theo. Không ép xoắn thật về 0 trong chuyển động.
Heading chiếu ngang không xác định khi tiếp tuyến gần thẳng đứng, trả null;
quaternion tương đối vẫn dùng được. Không phải góc xoắn giải phẫu.

## Cách chạy (sau bài demo Tung_16 PASS)

Mở PowerShell gốc repo; đóng Serial Monitor. Đã có firmware
esp32s3_spi_eight_session và layout_final.json đúng số đo/hướng thực, không nạp lại.
Nếu layout mặc định yêu cầu +Z lên nhưng module thực −Z lên, dừng để xác nhận
hướng gá có dấu; không khai nhầm +Z. Dải vẫn phải đặt được thẳng phẳng, cố định
chắc trên gá tham chiếu ban đầu (có thể dùng đường kẻ thẳng trên tấm phẳng).

```powershell
git status --short
git fetch origin
git switch feat/b5-0-spi-one
git pull --ff-only
py .\spi8_workflow.py run --port COM5 --mode yaw-demo --layout .\data\layout_final.json --accel-cal .\data\spi8_accel_cal_01\workflow.json --out .\data\yaw_raw_01 --record-only
```

Chương trình nhắc từng pha (không cần tự canh). 0–130 s giữ nguyên gá thẳng phẳng:
bias fit/verify độc lập. 130–140 giữ thẳng; 140–165 uốn nhẹ, 165–170 quay về gá,
170–180 giữ mốc 1. Lượt 2 tương tự 180–205,205–210,210–220. Lượt 3
220–245,245–250,250–260. Giữ N0 ổn định. Ghi rõ mốc nào thực sự làm đúng.
Nếu chưa kịp/trượt/không thẳng, không xác nhận mốc đó. Chờ SAVED; không rút USB trước.

Ví dụ **chỉ khi cả ba mốc thực sự đúng**:

```powershell
py .\spi8_workflow.py replay --mode yaw-demo --layout .\data\layout_final.json --source .\data\yaw_raw_01 --out .\data\yaw_result_01 --neutral-return 1 --neutral-return 2 --neutral-return 3
py .\spi8_workflow.py view --source .\data\yaw_result_01 --out .\data\yaw_result_01\Tung_Yaw.html
start .\data\yaw_result_01\Tung_Yaw.html
```

Bỏ flag của mốc không đúng (vd. chỉ 1 và 3). Không flag thì chỉ đánh giá yaw
tương đối, không sửa. Nếu đã có thư mục, dùng tên mới, không ghi đè raw.

## Cần thấy gì?

- Workflow lưu raw/CSV/report, orientation.csv không thay dữ liệu MEKF cũ.
- curve.jsonl: points_m/baseline_points_m (gốc fixture cũ),
  pelvis_points_m/pelvis_baseline_points_m (hệ N0), yaw_corrected_points_m,
  relative_heading_deg, yaw_corrected_relative_heading_deg và yaw_offsets_deg.
- HTML khi replay đã xác nhận mốc: cam là MEKF chưa cập nhật, xanh là MEKF sau cập nhật yaw.
  Khi chưa có mốc, hai đường trùng; mốc không được áp dụng không được tô thành PASS.
  Demo bình thường vẫn MEKF + complementary trong hệ N0.
- workflow.json/analysis/yaw/slots: APPLIED/NOT_APPLIED/UNCONFIRMED, thời gian,
  số nhóm, span, độ lệch trước và offset đã dùng. Chỉ chấp nhận nhóm hợp lệ,
  độ nghiêng pháp tuyến ≤5°, norm accel trong 1±0,05 g và norm gyro đã trừ bias ≤2°/s,
  heading ổn định trong ±2° quanh mean, tối thiểu 2 s liên tục và 40 nhóm,
  gap ≤150 ms; ngắt điều kiện hoặc nhóm lỗi thì bắt đầu cửa sổ mới.
  Đây là điều kiện kỹ thuật thử nghiệm, không chứng minh gá đã trở về neutral;
  người dùng phải xác nhận bằng mốc vật lý.
- PASS của replay có kiểm các mốc đã khai báo áp dụng được và hình đã hiệu chỉnh
  hợp lệ, không phải độ đúng yaw. Không có flag thì PASS không có nghĩa đã hiệu chỉnh.
  Nếu FAIL lưu cả raw và report; không tự nới gate.
- Nén hai thư mục yaw_raw_01/yaw_result_01 gửi để kiểm; nhớ lưu layout và thực tế
  mốc nào được xác nhận. Chưa có chuẩn góc yaw độc lập hoặc Allan/3h, TN4 <2°/10 phút.

Một bus và 100 Hz giữ nguyên; mag/PCB riêng để phát triển sau. Hermite và ràng
buộc cơ sinh học chưa được triển khai: có thể làm méo chuyển động thật nếu áp
ràng buộc thiếu căn cứ. Dùng kiểm góc/hình độc lập ở Tung_16 trước để chứng minh
độ đúng; không gắn kết quả demo bề mặt thành chẩn đoán cột sống.