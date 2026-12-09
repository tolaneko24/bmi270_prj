# B4.8 — EKF sáu trục trên PC

Ngày 10/12/2026. Backend `mekf6_gravity_constrained_v1` trong
[attitude_ekf.py](../attitude_ekf.py). Đây là EKF sai số nhân quaternion với gain
trọng lực có ràng buộc; chưa tích hợp live hoặc firmware. Bộ complementary cũ giữ nguyên.

## Quy ước và trạng thái

Hamilton `q=[w,x,y,z]`, phép quay chủ động sensor S → hệ tham chiếu B;
B có +Z hướng lên, yaw ban đầu bằng 0 theo quy ước. `R(q)` biến vectơ S sang B.
Sai số quay phải/cục bộ: `q_true = q * Exp(delta_theta)`, delta_theta tính rad.
Trạng thái danh định gồm quaternion và bias gyro còn dư `b` (rad/s);
covariance 6×6 cho `[delta_theta, delta_b]`, không phải covariance bốn phần tử q.

Đầu vào gyro đã trừ **bias cố định theo phiên đúng một lần**. Core nhận deg/s rồi
đổi rad/s; b chỉ là phần bias còn dư, khởi tạo 0 và ước lượng nhân quả. Không fit lại
bias trên toàn đoạn chấm, không dùng thông tin tương lai, không ép góc cuối về 0.
Raw không đổi. Bias/verify phần cứng 60 s + 60 s vẫn giữ nguyên.

## Dự báo

`omega = radians((gyro_old + gyro_now)/2) - b`;
`q <- q * Exp(omega*dt)`, chuẩn hóa sau bước nhân. b có mô hình random walk.

Với `W=[omega]_x`, mô hình lỗi tuyến tính liên tục:

```
delta_theta_dot = -W delta_theta - delta_b - n_g
delta_b_dot     = n_b
F = [[-W, -I], [0, 0]]
Qc = diag(sigma_g² I, sigma_b² I)
Phi(dt) = [[Exp(-W dt), -dt Jr(omega dt)], [0, I]]
P_pred = Phi P Phi^T + Qd
Qd = integral_0^dt Phi(s) Qc Phi(s)^T ds
```

Phi chính xác cho omega giữ cố định trong khoảng đọc, không phải mô hình chuyển động
chính xác giữa các mẫu. Qd dùng tích phân Gauss–Legendre ba điểm với trọng số dương:
giữ đối xứng/PSD, có cả cross-covariance theta–bias; không chỉ cộng đường chéo.
Kiểm bằng nghiệm đóng khi omega=0 và tích phân dày ở trường hợp quay.

`Jr(phi)=I-(1-cos(a))/a² [phi]_x+(a-sin(a))/a³ [phi]_x²`, a=||phi||;
gần 0 dùng chuỗi Taylor. Không nhầm Jacobian trái/phải hoặc sign của bias coupling.

## Cập nhật trọng lực

`z=a/||a||`, `h=R(q)^T [0,0,1]`. Chọn E gồm hai vectơ trực chuẩn trong mặt phẳng
vuông góc h. Residual `r=E^T(z-h)`, `H=[E^T [h]_x, 0]` (2×6),
`R_meas = sigma_direction² I2`. Chỉ hai thành phần trọng lực độc lập được quan sát.

Sau norm gate và innovation-angle gate, tính `S=H P H^T+R_meas`,
`NIS=r^T solve(S,r)`; NIS vượt ngưỡng thì bỏ cập nhật accel, tiếp tục gyro dự báo.
Góc innovation chặn trường hợp z ngược h, mà residual tiếp tuyến có thể bằng 0.
Ngưỡng NIS 9,21 là heuristic theo hai bậc tự do; không chứng minh phân phối thống kê
chuẩn khi nhiễu đã lọc/có tương quan hoặc mô hình đo sai.

Gain không ràng buộc `K0=P H^T S^-1`. Đặt `T=I-h h^T` và
`K=diag(T,T) K0`: hiệu chỉnh quay và bias không được có thành phần dọc trọng lực
tức thời. Đây là lựa chọn bảo thủ để giảm việc sai số tuyến tính hóa/cross-covariance
kéo yaw bằng một phép đo chỉ có trọng lực. Nó không là EKF tối ưu không ràng buộc,
không là chứng minh consistency/observability đầy đủ; có thể học bias chậm hơn
khi quay và không loại hết yaw drift. Không đặt P heading về 0.

`delta=K r`; inject `q<-q Exp(delta_theta)`, `b<-b+delta_b`.
Covariance Joseph với **gain thực tế đã ràng buộc**:
`P_post=(I-KH)P(I-KH)^T+K R_meas K^T`.
Reset `P<-G P_post G^T`, `G=diag(Jr(delta_theta),I)`.
Đối xứng hóa và kiểm số hữu hạn/eigenvalue sau mỗi bước; lỗi số học chặn context.

## Khởi tạo, đơn vị và tham số

Tilt từ mẫu accel đầu, yaw=0; không seed bằng quaternion thật của mô phỏng.
Mẫu đầu phải gần 1 g; đây chỉ là kiểm hợp lý, người dùng vẫn cần để yên lúc bắt đầu.
P góc có phương heading dọc h, không mặc định đó là trục Z của sensor khi đã nghiêng.

| Tham số mặc định | Giá trị | Ý nghĩa |
|---|---:|---|
| sigma_g | 0,02 deg/s/√Hz | Mật độ nhiễu gyro liên tục; đổi rad trước tích phân |
| sigma_b | 0,003 deg/s/√s | Random walk bias liên tục |
| sigma_direction | 0,01 | SD hướng accel chuẩn hóa, mô hình đẳng hướng tiếp tuyến |
| SD tilt ban đầu | 2° | Covariance hai hướng vuông góc trọng lực |
| SD heading ban đầu | 45° | Bất định quy ước, không phải heading đã đo |
| SD bias còn dư ban đầu | 0,2 deg/s | P bias theo node/context |
| Norm gate | abs(norm−1) ≤ 0,1 g | Không chứng minh đứng yên |
| Innovation gate | ≤25° | Góc giữa hướng đo và h dự báo |
| NIS gate | ≤9,21 | Heuristic cho residual 2D |
| Khoảng đọc tối đa | 50 ms | Vượt/không tăng: chặn, không nội suy |

Các thông số là giả định engineering, **chưa được hiệu chuẩn từ PSD/Allan/đặc tính
nhiễu bộ lọc BMI270**. Không diễn giải covariance thành khoảng tin cậy thực đã được
kiểm định. Nhiễu rời rạc `SD_rate` không được thế thẳng vào mật độ liên tục mà bỏ qua dt.
Không tối ưu tham số để làm các đoạn chấm phẳng hơn.

## Đồng hồ, context và nhiều node

Offline nhận bộ bốn file complete/duration, kiểm độc lập binary/CSV/events/metadata
bằng adapter cũ. dt từ MCU read-begin, không phải timestamp ADC hoặc thời gian PC.
Không dùng Python -O cho reviewer. Không nối gap hoặc capture failed/reset/rút USB.

[attitude8_ekf.py](../attitude8_ekf.py) có tám core/P/bias/clock riêng, chỉ SYNTHETIC.
Mất node/seq/time/rail chặn node đó; source/boot/session/frame discontinuity chặn toàn
bank. Restart cần epoch mới; old heading/layout bị curve từ chối. Chưa có adapter SPI
thật hoặc phát hiện stale khi không nhận thêm frame (đó thuộc transport).

## Bằng chứng và giới hạn

Xem [validation](validation/B4_8_EKF_VALIDATION.json), [hướng dẫn](RUN_EKF_COMPARISON.md).
Các ca giải tích/seed cố định là ca phát triển và hồi quy, không là đánh giá mù trên
tập test chưa từng xem. Chẩn đoán đã phát hiện yaw bị kéo trong gain không ràng buộc;
ràng buộc phía trên là thay đổi thiết kế sau chẩn đoán, không phải tune bias theo raw.

- Gia tốc chậm có norm đúng 1 g vẫn có thể bị coi là trọng lực; ca đó EKF kém baseline.
- IMU sáu trục không có yaw tuyệt đối. Bias dọc trọng lực không quan sát được ở tư thế
  tĩnh; thay đổi tư thế có thể tạo thêm thông tin về các thành phần bias nhưng không
  tạo chuẩn heading tuyệt đối. Không cam kết yaw tốt hơn complementary trên dữ liệu thật.
- Dữ liệu thật hiện có không có góc chuẩn độc lập: không báo RMSE góc hoặc accuracy.
  Temporal SD trên đoạn chuyển động không phải noise sensor; góc cuối khác không tự
  chứng minh drift khi người dùng chưa đưa về đúng tư thế đầu.
- Chưa định lượng phase lag, covariance consistency, nhiệt, accel scale/misalignment,
  SPI 8 node thật hoặc lỗi đường cong so với chuẩn liên tục/cơ thể. Không sửa xô dịch da.

## Nguồn toán học

Joan Solà, *Quaternion kinematics for the error-state Kalman filter*, 2017,
[arXiv:1711.02508](https://arxiv.org/abs/1711.02508),
[PDF](https://arxiv.org/pdf/1711.02508): quy ước quaternion, lỗi cục bộ/phải,
right Jacobian (Eq.183) và injection/reset (mục 6).
Mô hình này tự triển khai bản sáu trạng thái lỗi và phép đo trọng lực ở trên;
không phải toàn bộ bộ lọc định vị 18 trạng thái trong tài liệu, và gain constraint
là lựa chọn riêng của dự án, không gán cho paper.
