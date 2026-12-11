# Tung — đọc HTML EKF từ đầu

## Bài này làm gì?

Đưa **cùng dữ liệu** qua ba bộ ước lượng, xem góc tính được khác nhau thế nào.
Lệnh demo dùng dữ liệu mô phỏng có góc chuẩn; **không cần cắm mạch hoặc mở COM**.

Sau khi đã pull nhánh feat/b4-8-ekf, chạy trong thư mục repo:

```powershell
py -m pip install -r requirements_attitude.txt
py compare_filters.py demo --out data/ekf_demo_vi_01
```

Nếu thư mục đó đã có, đổi hậu tố thành02. Chờ dòng **ĐÃ LƯU (SAVED)** rồi mở
`data/ekf_demo_vi_01/comparison.html`. Git không tự sửa HTML cũ: phải tạo lượt mới.

## Đọc hình theo thứ tự nào?

1. Đọc tên và mục đích bài thử ở đầu mỗi khối.
2. Ba hàng đầu là góc: **roll, pitch, yaw**, đơn vị **độ**. Trục ngang là thời gian **giây**.
3. Đọc tên ở chú giải để biết đường nào là gyro, bộ lọc bù hoặc EKF; không cần nhớ màu.
4. **Nét đứt đen** là góc chuẩn của mô phỏng. Bản ghi thật chưa có mốc ngoài sẽ không có đường này.
5. Hàng cuối là **bias còn dư EKF ước lượng**, đơn vị **°/s**, khác đơn vị góc phía trên.

Góc đang đứng yên không nhất thiết bằng0: board có thể đang nghiêng. Yaw ban đầu0
là quy ước, không phải đã đo được hướng tuyệt đối.

## Sáu bài trong HTML

| Bài | Điều cần hiểu |
|---|---|
| Đứng yên còn bias | Bias còn dư có thể làm góc trôi; EKF học được phần nào? |
| Đứng yên có nhiễu | Các đường rung thế nào so với chuẩn mô phỏng? |
| Quay3D, khoảng đọc không đều | Bộ lọc có bám chuyển động và dùng đúng thời gian không? |
| Xung gia tốc ngang | EKF có tạm bỏ accel không phù hợp không? |
| Gia tốc chậm giả trọng lực | Ca cho thấy EKF có thể bị đánh lừa và kém bộ lọc bù |
| Bias gây trôi yaw | Sáu trục không tự sửa được mọi sai lệch góc hướng |

## Những con số quan trọng

- **RMSE:** gom mức sai lệch so với tham chiếu trên cả đoạn. Nhỏ hơn nghĩa là gần
  tham chiếu hơn trong bài đó, không tự có nghĩa “đạt chuẩn”.
- **RMSE hướng3D** xét toàn bộ hướng; **RMSE nghiêng** không chấm yaw tuyệt đối.
- **Số lần bỏ accel:** có thể do kiểm tra độ lớn, hướng hoặc thống kê NIS. Bỏ cập
  nhật accel không đồng nghĩa gói truyền bị mất; EKF vẫn dự báo bằng gyro.
- **Độ lệch chuẩn theo thời gian:** mức biến thiên của đoạn. Trên đoạn chuyển động,
  không gọi nó là độ nhiễu cảm biến.

Đọc cả bài mà EKF kém. Bản mô phỏng không chứng minh tám module thật chính xác.
Xem xong, gửi **summary.json** cùng thư mục và chỗ chưa rõ; chưa cần đo thêm.
