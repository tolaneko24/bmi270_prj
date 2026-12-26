# Tung — Lý thuyết toàn bộ hệ thống 8 BMI270 và dựng đường cong 3D

**27/12 — cập nhật triển khai:** N0 ở khung chậu theo xác nhận Tung. Xem [Tung_21](Tung_21_Yaw_khung_chau_N0.md) cho phương trình biểu diễn hệ N0 và cập nhật heading theo mốc neutral thẳng phẳng được khai báo. Code giữ MEKF/bias/covariance và phép tích phân hình thang; không khẳng định ZUPT vận tốc, absolute yaw hoặc đã đo TN4.

Ngày 23/12/2026. Đối chiếu nhánh kỹ thuật feat/b5-0-spi-one tại 4822a5b.
Tài liệu để học, viết cơ sở lý thuyết và chuẩn bị bảo vệ; không phải biên bản
thực nghiệm. Các giá trị minh họa không phải kết quả đo. Các mục nâng cao được
tách khỏi thuật toán đã có mã; xem STATUS và TEST_LOG để biết mức kiểm chứng.

## 1. Hệ thống thực sự ước lượng gì?

Mỗi node gồm một mô-đun BMI270 và gá gắn cố định vào dải theo lưng. IMU
(Inertial Measurement Unit — đơn vị đo quán tính) sáu trục gồm gia tốc kế ba
trục và con quay hồi chuyển ba trục. Nó đo hai đại lượng vectơ: gia tốc riêng
và vận tốc góc; không đo tọa độ hoặc hình dạng trực tiếp.

Giả thiết hình học: tại tám điểm dọc dải N0…N7, một trục vật lý đã biết trên
gá gần trùng tiếp tuyến đường tâm dải. Bảy khoảng chiều dài cung giữa tâm các
node đã được đo; dải ít giãn và không trượt tương đối dưới cảm biến. Sau khi
ước lượng hướng của từng node trong cùng hệ tọa độ, lấy tám tiếp tuyến đơn vị,
tích phân theo độ dài cung để thu tọa độ tám điểm tương đối. Chọn N0 làm gốc.
Đó là đường tâm dải/bề mặt lưng ước lượng, không phải vị trí đốt sống bên trong,
không phải đo chuyển động tịnh tiến tuyệt đối, cũng không phải góc Cobb X-quang.

Chuỗi xử lý: chuyển động → MEMS → raw sáu trục → SPI/ESP32 → UART/PC →
kiểm tính toàn vẹn/timing → đổi đơn vị → bù bias → ước lượng quaternion từng
node → đổi hệ gá và căn hệ chung → nhóm tám hướng gần cùng thời điểm →
tính tiếp tuyến → tích phân không gian → tám điểm/hiển thị 3D → đối chiếu chuẩn
ngoài. Bộ lọc chạy trên PC ở phiên bản hiện tại; chuyển lên ESP32 là bước sau.

## 2. Nguyên lý BMI270 và dữ liệu số

MEMS (Micro-Electro-Mechanical Systems — hệ vi cơ điện tử): gia tốc kế dùng
khối lượng thử, khi vỏ cảm biến chịu gia tốc, khối dịch chuyển tương đối với
vỏ, làm biến đổi điện dung; mạch cảm nhận và chuyển đổi số. Ở con quay MEMS,
khối được kích thích dao động; khi quay, hiệu ứng Coriolis sinh thành phần
dao động vuông góc, tỷ lệ với tốc độ góc (trong vùng làm việc). Mạch cảm nhận
tín hiệu đó. ADC (Analog-to-Digital Converter — bộ chuyển tương tự sang số)
và các khối lọc nội bộ cung cấp kết quả số sáu trục.

Ký hiệu S là hệ trục gắn vào cảm biến, W là hệ tham chiếu có +Z hướng lên.
R_WS là ma trận quay từ S sang W, g_W=(0,0,-g0), g0=9,80665 m/s² là gia tốc
trọng trường chuẩn dùng để đổi đơn vị. Gia tốc kế đo gia tốc riêng:

$$
f_S=R_{WS}^{T}(a_W-g_W)+b_a+n_a.
$$

a_W là gia tốc chuyển động của cảm biến trong W, b_a là sai lệch không,
n_a là nhiễu. Khi đứng yên, a_W xấp xỉ 0 nên f_S/g0 gần R_WS^T e_Z.
Vì vậy mặt +Z lên cho az gần +1 g; úp −Z lên cho az gần −1 g, rơi tự do lý tưởng
cho gần 0 g. Gia tốc kế đo trọng lực biểu kiến khi đứng yên, nhưng khi chuyển
động có cả gia tốc tịnh tiến/ly tâm, không thể mặc định tất cả là hướng trọng lực.

Con quay đo vectơ tốc độ góc trong S:
$$
\omega_m=\omega_S+b_g+n_g.
$$
Ở trạng thái tĩnh giá trị lý tưởng 0, thực tế có bias (sai lệch hệ thống) và
noise (nhiễu/dao động ngẫu nhiên). Gyro đo °/s hoặc rad/s, không trực tiếp đo góc.
Tích phân tốc độ theo thời gian cho thay đổi hướng. Không có magnetometer (từ kế)
trong BMI270: thiếu hướng trường từ làm tham chiếu heading.

Cấu hình code: accelerometer ±4 g, gyroscope ±500 °/s, ODR (Output Data
Rate — tần số đầu ra sensor) 100 Hz mỗi khối, đọc 16 bit có dấu (−32768…32767).
LSB (Least Significant Bit — đơn vị lượng tử nhỏ nhất), sensitivity danh nghĩa:
$$
a[g]=raw_a/8192,\quad \omega[°/s]=raw_g/65.536.
$$
Ví dụ 8192 → 1 g; 6554 → khoảng 100 °/s; đổi độ/s sang rad/s nhân pi/180.
Độ phân giải lượng tử tương ứng 0,000122 g và 0,01526 °/s. Độ phân giải không
phải độ chính xác. Range là giới hạn đo; vượt range gây clipping/saturation
(cắt đỉnh/bão hòa), mất thông tin. BMI270 dùng bộ lọc nội cấu hình normal,
performance optimized; không có Butterworth bậc 4 5 Hz riêng trong workflow
hiện hành. ODR 100 Hz tương đương chu kỳ danh nghĩa 10 ms, không chứng minh
MCU đọc đúng 100 mẫu ADC/s hoặc cả tám cảm biến cùng lấy mẫu một lúc.

## 3. Thu thập phần cứng và truyền dữ liệu

PCB (Printed Circuit Board — bo mạch in). MCU (Microcontroller Unit — vi điều
khiển) là ESP32-S3 DevKit N16R8. Một bus SPI (Serial Peripheral Interface —
giao tiếp ngoại vi nối tiếp đồng bộ) mode 0, đồng hồ 1 MHz: SCK xung, MOSI
(Master Out Slave In) dữ liệu MCU→sensor, MISO (Master In Slave Out) sensor→MCU;
CS (Chip Select — chọn chip) riêng, kéo thấp node đang nói, các CS khác cao.
SCK GPIO12, MOSI11, MISO10; CS N0…N7 lần lượt 4,8,6,7,15,16,17,18. GPIO là
General-Purpose Input/Output — chân vào/ra đa dụng. Cấp nguồn 3,3 V và GND
(ground — mass) chung. Cần đo nguồn dưới tải trên dây cuối, không chỉ đo ở
DevKit. Đấu nối đúng và bus dùng chung không tự đảm bảo đồng bộ ADC.

Khởi động Bosch SensorAPI (API — giao diện lập trình): chọn SPI/dummy read,
soft reset, nạp blob cấu hình khoảng 8 KiB, kiểm ID chip 0x24 (thanh ghi 0x00)
và trạng thái init thành công (nibble thấp INTERNAL_STATUS=1), bật và đọc lại
cấu hình accel/gyro. Dummy byte là byte đệm bắt buộc khi đọc SPI; Bosch driver
đã xử lý, callback không bỏ thêm một byte. SPI không có ACK (acknowledgement —
xác nhận) ở lớp truyền; vì thế kiểm CHIP_ID/cấu hình/data là quan trọng.

Polling = MCU hỏi thanh ghi STATUS theo vòng quét; chỉ đọc burst sáu trục
và sensor time khi cả bit data ready accel/gyro báo sẵn sàng. Không dùng INT1
(interrupt — ngắt) hiện tại. Timestamp MCU t_read lấy ngay trước đọc burst;
bộ đếm cục bộ sensor 24 bit có tick 39,0625 µs, modulo 2^24. Bộ đếm không phải
timestamp ADC có đồng hồ chung. Tính dt từ hiệu hai timestamp MCU của cùng node,
không dùng thời gian PC nhận gói, không giả định dt luôn 0,01 s.

UART (Universal Asynchronous Receiver/Transmitter — truyền nối tiếp không đồng
bộ) 250000 baud 8N1: 8 bit dữ liệu, không parity, một stop bit và một start bit,
tải lý thuyết 25000 byte/s. Từng record nhị phân 20 byte: node ID (1), sequence
node (2), offset timestamp (2), sensor time (3), sáu raw int16 (12); 800 record/s
≈16000 byte/s chưa gồm overhead. Gói gồm header session/packet sequence,
batch timestamp/count/records, CRC32 4 byte; tối đa 16 record; flush theo tuổi,
dùng START/BATCH/END, PROFILE khi đo timing.

CRC (Cyclic Redundancy Check — kiểm tra dư vòng) dùng đa thức để phát hiện lỗi
bit; sequence là số thứ tự để phát hiện gói/record thiếu hoặc đảo; session là
định danh lần thu. COBS (Consistent Overhead Byte Stuffing) mã hóa để trong gói
không có byte 0; byte 0 phân cách gói. CRC không tự sửa bit và không chứng minh
đã đọc đủ ADC. TX buffer (transmit buffer — hàng đợi truyền) 2048 byte giảm thời
gian chờ Serial.write chứ không tăng baud vật lý. PC lưu serial.bin, samples.csv
(Comma-Separated Values — bảng dữ liệu phân cách), report.json (JavaScript Object
Notation — dữ liệu có cấu trúc), kiểm counts/seq/CRC/rate/gap. Giữ raw gốc để
phát lại; lỗi/timeout/reset không nối vào phiên cũ.

Bằng chứng 30 s bo trắng đã đối chiếu: trước tối ưu 89,47–93,06 lượt đọc/s/node
ở capture đầu; sau TX buffer 98,97–101,54, 24.038 bản ghi, max gap 13,297 ms,
0 lỗi CRC/seq phát hiện. Đây là cadence đọc, không là đo độ đúng hướng, đồng
bộ phần cứng hay nghiệm thu dây dài. Các gate transport mới đề xuất 95–105/s,
p95 gap ≤15 ms, max ≤25 ms; p95 là phân vị 95%, nghĩa là khoảng 95% giá trị
không vượt mốc. Xem Tung_11 và evidence B5.2.2.

## 4. Hiệu chuẩn, bias và sai số

Bias là sai lệch không; offset trùng nghĩa trong mô hình tuyến tính đơn giản.
Scale factor là hệ số tỉ lệ; misalignment là sai hướng trục nội tại;
cross-axis là độ nhạy chéo. Nhiễu ngẫu nhiên làm số dao động; drift là sự thay
đổi sai số tích lũy theo thời gian hoặc nhiệt. Giá trị trung bình không làm hết
nhiễu, và bias không cố định tuyệt đối. Tách hiệu chuẩn nội tại khỏi hiệu chỉnh
hướng gá cảm biến → dải.

Mô hình đầy đủ có thể dùng a_cal=M_a(a_m-b_a), omega_cal=M_g(omega_m-b_g);
ma trận M hiệu chỉnh scale và độ không trực giao. Bài sáu tư thế ±X,±Y,±Z trên
gá chuẩn có thể ước lượng offset/scale, nếu chuẩn hướng tốt còn hỗ trợ hiệu
chỉnh chéo; chỉ ràng buộc norm 1g không xác định được mọi phép quay của ma
trận tổng quát. Gyro scale cần góc/vận tốc quay ngoài đã biết; bù nhiệt cần
dữ liệu nhiều nhiệt độ. Các việc này chưa hiệu chuẩn đầy đủ trong bản cuối.

Hiện áp dụng raw→đơn vị + bias gyro riêng từng node trong cùng phiên: 5 s ổn
định, 60 s fit (ước lượng), 60 s verify (kiểm độc lập), 5 s chuẩn bị, rồi 60 s
demo. Đặt dải trên chuẩn thẳng/phẳng và giữ yên. Với n mẫu:
$$
\hat b_{g,i}=\frac1n\sum_k \omega_{m,i,k},\quad
\omega_{c,i,k}=\omega_{m,i,k}-\hat b_{g,i}.
$$
Verify dùng mẫu mới, không fit lại để buộc residual (sai số còn dư) bằng 0.
Gate tĩnh kiểm norm accel gần 1g, SD (standard deviation — độ lệch chuẩn),
biến thiên gyro/acc; mục tiêu residual trung bình từng trục ≤0,05 °/s. Ví dụ
bias còn 0,05°/s trong 60 s có thể đóng góp 3° sai số tích phân. Đây là mục
tiêu kiểm kỹ thuật, không bảo đảm mọi chuyển động có sai số 3°. MEKF còn ước
lượng bias dư trực tuyến; không trừ hai lần bias ban đầu. Q/R mặc định chưa
hiệu chuẩn thống kê trên sensor.

Accel tĩnh cho roll/pitch ban đầu, không tự xác định yaw. Bài tĩnh PASS hoặc
cả sáu trục phản ứng chỉ kiểm chức năng; không chứng minh góc đúng. Nếu sensor
−Z lên thì norm vẫn gần 1g và tilt so +Z gần 180°, không là lỗi điện.

## 5. Các hệ tọa độ, góc Euler và quaternion

Hệ S: ba trục x/y/z trên chip/PCB, quay cùng sensor. B: hệ tham chiếu cục bộ
của bộ lọc từng node (+Z lên, heading khởi tạo quy ước). C: hệ gá/đường cong,
C+X hướng tiếp tuyến N0→N7. W: hệ tham chiếu chung, +Z lên theo trọng lực và
+X theo hướng chuẩn dải phẳng lúc khởi tạo. Tất cả hệ thuận tay phải; dùng
chỉ số q_AB để ký hiệu phép quay biến vectơ từ B sang A.

Euler angles (góc Euler theo chuỗi Z-Y-X): roll quay X, pitch quay Y, yaw quay
Z ở biểu diễn R=Rz(yaw)Ry(pitch)Rx(roll). Euler có phụ thuộc thứ tự và gimbal
lock (mất một bậc tự do biểu diễn ở pitch ±90°); tốc độ gyro x/y/z không luôn
bằng đạo hàm trực tiếp roll/pitch/yaw. Tĩnh, nếu accel chuẩn hóa phù hợp:
$$
\phi=\operatorname{atan2}(a_y,a_z),\quad
\theta=\operatorname{atan2}(-a_x,\sqrt{a_y^2+a_z^2}).
$$
atan2 là arctangent hai đối số có phân biệt góc phần tư. Đây là roll và pitch
gần tĩnh theo quy ước code, không đo được yaw. Khi có gia tốc động, kết quả sai.

Quaternion (bộ bốn biểu diễn phép quay) Hamilton q=(w,x,y,z)=(w,v). Với trục
đơn vị u và góc alpha rad:
$$
q=(\cos(\alpha/2),\,u\sin(\alpha/2)),\quad \|q\|=1.
$$
q và −q cho cùng phép quay; bốn phần tử nhưng ràng buộc chuẩn nên ba bậc tự do.
Quat không thứ nguyên. Phép nhân Hamilton, q nghịch đảo bằng liên hợp
q*=(w,−v) khi đơn vị; quay vectơ bằng (0,v_A)=q_AB⊗(0,v_B)⊗q_AB*.
Tương đương v_A=R(q_AB)v_B. Quat nối chuỗi phép quay không giao hoán, phải
đúng chiều. Euler chỉ để giải thích/hiển thị; tích phân và dựng hình dùng quat.

## 6. Sensor fusion: tại sao cần kết hợp accel và gyro?

Sensor fusion (hợp nhất cảm biến) tận dụng gyro theo dõi nhanh, accel cung cấp
tham chiếu nghiêng dài hạn khi gần tĩnh. AHRS (Attitude and Heading Reference
System — hệ tham chiếu hướng và phương vị) là lớp thuật toán ước lượng hướng.
Hệ sáu trục chỉ có heading tương đối/quy ước; không vì tên AHRS mà đo được Bắc.

Tích phân quaternion theo thời gian: omega rad/s cục bộ sau bù, dt thực.
$$
\varphi=\omega\Delta t,\quad
\operatorname{Exp}_q(\varphi)=(\cos(\|\varphi\|/2),\;
\sin(\|\varphi\|/2)\varphi/\|\varphi\|),\quad
q_{k+1}=\operatorname{normalize}(q_k\otimes\operatorname{Exp}_q(\varphi)).
$$
Ở 0 dùng giới hạn. Code lấy trung bình gyro trước/sau trong khoảng dt, trừ
bias còn dư khi là MEKF. Tích phân gyro thuần theo dõi chuyển động nhưng drift
tích lũy. Đây là tích phân hướng theo thời gian; khác tích phân hình học theo
độ dài cung ở mục 10.

Baseline (phương pháp đối chứng) complementary — lọc bổ sung dạng quaternion:
dự báo bằng gyro, lấy h=R(q)^T e_Z là hướng lên dự báo trong sensor, z=a/||a||;
dùng phản hồi omega_eff=omega + k_p(z×h), k_p=2 s^-1, khi norm 0,9–1,1 g.
Cập nhật bằng công thức quaternion trên, code dùng accel mẫu trước cho đối
chứng. Lọc bổ sung theo ý tưởng observer trên SO(3), nhóm quay 3D; đây là
P-only (proportional — phản hồi tỉ lệ) của dự án, không phải toàn bộ thuật
toán Mahony gốc, không có integral bias riêng. Giữ đường gyro thuần để quan
sát drift. Cả ba dùng cùng raw/bias/thời gian.

## 7. MEKF: bộ lọc chính, từ Kalman đến cập nhật trọng lực

KF (Kalman Filter — bộ lọc Kalman) dự báo trạng thái và bất định, hiệu chỉnh
bằng phép đo theo mô hình tuyến tính và giả thiết nhiễu; cộng thông tin từ
quá khứ theo xác suất. Với mô hình tuyến tính Gaussian và giả thiết đúng,
KF cho ước lượng bình phương sai số tối thiểu. EKF (Extended Kalman Filter —
Kalman mở rộng) tuyến tính hóa mô hình phi tuyến quanh ước lượng. ESKF
(Error-State Kalman Filter — bộ lọc trạng thái sai số) làm việc trên sai số
nhỏ quanh trạng thái danh định. MEKF (Multiplicative EKF — EKF sai số nhân)
dùng nhân quaternion để hiệu chỉnh hướng, không cộng bốn phần tử tùy ý.
Mã attitude_ekf.py là MEKF 6 trạng thái sai số có gain trọng lực ràng buộc.

Danh định gồm q và b (gyro bias dư, rad/s). Sai số x=(delta_theta,delta_b)
gồm 3 rad sai hướng và 3 rad/s sai bias; q_true=q⊗Exp_q(delta_theta).
P 6×6 là covariance (ma trận hiệp phương sai), đường chéo là phương sai,
ngoài đường chéo mô tả tương quan. P không tự trở thành độ chính xác thật.
Q mô tả bất định tiến trình; R_meas mô tả nhiễu đo. Không nhầm R_meas với
ma trận quay R(q). Mỗi node có q, b, P riêng.

Dự báo: omega = radians((gyro_c trước + gyro_c hiện tại)/2)−b.
Bias mô hình random walk (bước ngẫu nhiên). Ma trận [v]_x biểu diễn phép
tích chéo: [v]_x u = v×u. Mô hình lỗi cục bộ liên tục:
$$
\dot{\delta\theta}=-[\omega]_\times\delta\theta-\delta b-n_g,\qquad
\dot{\delta b}=n_b,\qquad
F=\begin{bmatrix}-[\omega]_\times&-I\\0&0\end{bmatrix}.
$$
I là ma trận đơn vị, n là nhiễu. Phi là ma trận chuyển trạng thái trên dt:
$$
\Phi=\begin{bmatrix}\exp(-[\omega]_\times\Delta t)&-\Delta t J_r(\omega\Delta t)\\0&I\end{bmatrix},
\quad P^-=\Phi P\Phi^T+Q_d.
$$
J_r (right Jacobian — Jacobian phải) ánh xạ sai số quay nhỏ trong tọa độ cục bộ:
J_r(v)=I−(1−cos a)/a² [v]_x + (a−sin a)/a³ [v]_x², a=||v||; giới hạn Taylor
gần 0. Q_d là tích phân Phi(s)Q_c Phi(s)^T từ 0 đến dt; Q_c=diag(sigma_g² I,
sigma_b² I). Code cầu phương Gauss–Legendre 3 điểm (tích phân số bằng ba điểm
và trọng số), có tương quan góc/bias. Giả thiết tốc độ giữ cố định trên dt.
Dự báo q bằng Exp_q; chuẩn hóa.

Cập nhật: đo z=a/||a||, dự báo h=R(q^-)^T e_Z. Chuẩn hóa chỉ dùng hướng,
không coi norm như hướng. E là ma trận 3×2 gồm hai vectơ đơn vị vuông góc h;
phép đo hướng trọng lực chỉ có 2 bậc tự do. Innovation (sai lệch phép đo so
dự báo) r=E^T(z−h). Jacobian (ma trận đạo hàm riêng) của phép đo:
$$
H=[E^T[h]_\times\quad 0],\ 
S=HP^-H^T+R_{meas},\ 
K_0=P^-H^TS^{-1}.
$$
S là covariance innovation và K là Kalman gain — trọng số hiệu chỉnh theo
độ bất định của dự báo và đo. NIS (Normalized Innovation Squared — bình
phương innovation chuẩn hóa) = r^T S^{-1}r.

Ba cổng loại phép đo accel:
1. |norm−1|≤0,1 g;
2. góc giữa z và h ≤25°;
3. NIS≤9,21 (heuristic gần phân vị 99% chi-square 2 bậc tự do nếu mô hình đúng).
Nếu trượt gate, chỉ tiếp tục dự báo gyro; không ép accel đúng. Gia tốc động
chậm vẫn có thể lọt qua cả ba gate, nên bộ lọc không bảo đảm loại mọi sai số.

Heading không quan sát từ trọng lực. Dự án dùng T=I−hh^T và K=diag(T,T)K0
để không hiệu chỉnh quay/bias dọc hướng trọng lực tức thời; đây là lựa chọn
bảo thủ riêng, không gán cho Solà hoặc tuyên bố là tối ưu mọi chuyển động.
$$
\Delta x=Kr,\quad q^+=q^-\otimes \operatorname{Exp}_q(\Delta\theta),\quad
b^+=b^-+\Delta b.
$$
P cập nhật dạng Joseph với gain thực tế K:
$$
P^+=(I-KH)P^-(I-KH)^T+KR_{meas}K^T.
$$
Reset covariance G=diag(J_r(delta_theta), I), P ← G P^+ G^T; đối xứng hóa,
kiểm hữu hạn/giá trị riêng. Không reset hướng về zero sau mỗi lần đo.
Nếu dt≤0 hoặc >50 ms, chặn context, không nối qua gap (khoảng mất dữ liệu).

Các tham số kỹ thuật mặc định: sigma_g=0,02 °/s/√Hz (mật độ nhiễu gyro),
sigma_b=0,003 °/s/√s (mật độ random walk bias), sigma_direction=0,01
(SD hướng chuẩn hóa), bất định tilt ban đầu 2°, heading 45°, bias dư
0,2°/s. Chưa nhận dạng từ PSD (Power Spectral Density — mật độ phổ công suất)
hoặc Allan deviation (độ lệch Allan theo thời gian trung bình). Gate và tham
số là lựa chọn engineering chưa được chứng minh đạt chuẩn lâm sàng.

## 8. Yaw, quan sát được và giới hạn không từ kế

Observability (khả năng quan sát) là một trạng thái có thể xác định từ lịch
sử phép đo và mô hình hay không. Với R từ sensor sang W, quay toàn bộ hướng
thêm bất kỳ alpha quanh e_Z: R'=Rz(alpha)R. Khi tĩnh R'^T e_Z=R^T e_Z.
Vì đo accel không đổi nên trọng lực không phân biệt heading đó. Gyro cung cấp
thay đổi góc nhưng bias tích lũy; quay quanh trọng lực là mode không được
trọng lực sửa. Trong tư thế nghiêng, phương không quan sát là hướng h trong
sensor, không mặc định là gyro Z. Yaw Euler quanh W-Z không đồng nghĩa xoắn
quanh trục dọc cột sống ở mọi tư thế.

Căn heading chung ở tư thế ban đầu có chuẩn vật lý, dùng biến đổi tương đối
giữa node q_rel=q_i*⊗q_j. Nếu mọi node có chung sai lệch heading thì một phần
triệt tiêu khi lấy tương đối, nhưng các bias độc lập vẫn tồn tại. Quay toàn
đường quanh Z không phá hình học nội tại nếu đúng là sai lệch chung, còn drift
khác nhau làm biến dạng đường. Không tự ý gán yaw=0 mỗi lần giữ tĩnh: có thể
đang ở tư thế xoay thật. ZUPT (Zero Velocity Update — cập nhật vận tốc bằng
không) hữu ích khi thật sự biết vận tốc bằng 0; không tự tạo heading mới.
ZARU (Zero Angular Rate Update — cập nhật vận tốc góc bằng không) có thể giúp
ước lượng bias khi biết đứng yên, không khôi phục yaw tuyệt đối đã mất. Đề
cương có hướng relative yaw/ràng buộc cơ sinh học/tư thế trung tính biết trước,
từ kế; chưa triển khai toàn bộ trong workflow. Cần thêm chuẩn hướng độc lập
hoặc mốc tư thế biết hướng nếu muốn kiểm và hạn chế trôi yaw dài hạn.

## 9. Hiệu chỉnh hướng gá, căn tám hệ chung và lắp lại

Intrinsic calibration (hiệu chuẩn nội tại) khác extrinsic/mounting calibration
(hiệu chỉnh giữa sensor và gá). Ký hiệu q_SC biến hệ C sang S, q_BS là hướng
MEKF của sensor trong B, q_WB căn hệ B về W. Hướng gá chung:
$$
q_{WC}=q_{WB}\otimes q_{BS}\otimes q_{SC}.
$$
C+X khai báo là trục tiếp tuyến; layout v1 chấp nhận +X/−X/+Y/−Y của sensor,
tất cả +Z lên, các góc quay Z 0/180/90/−90°. Từ mẫu ban đầu, tính hướng chiếu
ngang của tiếp tuyến, quay q_WB quanh Z sao cho hình chiếu theo +X; accel vẫn
quyết định độ nghiêng. Phải có dải đặt thẳng/phẳng và mốc hướng vật lý thực.
Không kéo tất cả hướng 0 khi đang cong, vì như vậy xóa hình dạng thật. Mỗi
phiên định nghĩa gốc hướng lại; N0 là gốc vị trí, không mặc định node giải phẫu.

Nếu lật module, có thể định nghĩa normal n_C trong S (ví dụ −Z) và tangent t_C
(ví dụ +X). Ma trận R_SC=[t_C, n_C×t_C, n_C] nếu hai vectơ đơn vị vuông góc;
determinant (định thức) +1 bảo đảm phép quay thuận tay phải. Lật quanh X 180°
đổi dấu Y/Z, không đảo cả ba dấu. Hiện code đánh gate acc_z≥0,95g và tiếp tuyến
lệch ngang ≤5° khi khởi tạo, nên nếu thực sự gá −Z lên, **phải sửa và kiểm phép
chuyển hệ gá trước khi demo**, hoặc lắp lại hướng +Z lên. Chế độ kiểm điện vẫn
dùng được; đừng coi 179° là lỗi. Hỗ trợ normal có dấu/góc gá tổng quát chưa có.
Tĩnh một tư thế chỉ xác định tilt, không tự hiệu chỉnh lệch yaw gá.

Dán riêng từng node thay đổi vị trí, khoảng cách, hướng theo mỗi lần mặc; cần
xác định lại hình học và hiệu chỉnh tương đối. Dải vải ít giãn, dễ uốn, fomex
phẳng và chống xoay giúp giữ hình học; vẫn đo 7 khoảng dọc vật liệu, căn mốc
dải, kiểm mỗi lần lắp. Dịch ngang nhỏ không tự được bù bởi MEKF; nếu sai lệch
cố định biết trước có thể dùng mô hình gá tổng quát. Gá trượt trên da/vải và
da trượt so với xương (soft-tissue artefact — sai số mô mềm) không thể phân
biệt đơn thuần bằng hai cảm biến quán tính. Không dùng cùng IMU làm chuẩn góc
gá độc lập. Dải trên lưng có thể không bám sát khi uốn; cần quan sát thực.

## 10. Dựng hình từ tám hướng: hình học vi phân

Đặt s là arc length (độ dài cung, đơn vị m), u là thời gian. r(s,u) là đường
tâm dải tại thời điểm u. Vì tham số s theo chiều dài, vectơ tiếp tuyến đơn vị:
$$
\mathbf t(s,u)=\frac{\partial\mathbf r(s,u)}{\partial s},\quad\|\mathbf t\|=1.
$$
Tại node i, lấy t_i=R(q_WC,i)(1,0,0)^T. Raw accel/gyro không đem tích phân hai
lần để ra tọa độ. Dùng hướng và khoảng cách đã biết:
$$
s_0=0,\quad s_{i+1}=s_i+d_i,\quad \mathbf p_0=(0,0,0),\quad
\mathbf p_{i+1}=\mathbf p_i+\int_{s_i}^{s_{i+1}}\mathbf t(s,u)ds.
$$
d_i là 7 khoảng dọc vật liệu đo thật từ tâm đến tâm; không phải dây điện hay
dây cung khi uốn. Dự án dùng quy tắc hình thang (trapezoidal integration):
$$
\boxed{\mathbf p_{i+1}\approx\mathbf p_i+\frac{d_i}{2}(\mathbf t_i+\mathbf t_{i+1})}.
$$
Suy ra 8 điểm x/y/z tương đối. Không chuẩn hóa tổng hai tiếp tuyến, vì vậy
khoảng thẳng giữa điểm có thể ngắn hơn d_i, phù hợp dây cung nhưng vẫn là xấp
xỉ tích phân. Góc quá lớn giữa tiếp tuyến (≥120°) hoặc thiếu node thì từ chối
frame (khung dữ liệu), ngưỡng chức năng chưa phải giải phẫu.

Ví dụ minh họa d0=65 mm, t0=(1,0,0), t1=(cos30°,0,sin30°). p1≈
(65×(1+0,866)/2,0,65×0,5/2)=(60,65;0;16,25) mm. Khi tám t đều (1,0,0)
và d_i=65 mm, p7=(455,0,0) mm. Khoảng 65 mm là nominal (kích thước dự kiến),
phải thay bằng số đo thực. Nếu cùng sai hướng 2° trên toàn 455 mm, sai lệch
ngang cỡ 455 sin2°=15,9 mm; ví dụ ngân sách sai số, không là accuracy đã đo.

Hàm curve_geometry.reconstruct hiện thực công thức này. Live viewer nối các
điểm thành polyline (đường gấp khúc); không có nghiệm duy nhất cho mọi hình dạng
giữa tám mẫu. Độ phân giải không gian phụ thuộc khoảng cách và độ biến thiên
cong; curve nhiều chi tiết hơn lấy mẫu không được suy đáng tin. Trapezoid có
sai số một đoạn O(d³) nếu tiếp tuyến trơn đủ; sai số cộng dồn toàn tuyến.

Hai phương án nâng cao trong đề cương, chưa là code chính:
- Piecewise constant curvature (độ cong không đổi từng đoạn), giả sử tiếp
  tuyến quay đều trên cung; alpha=acos(t_i·t_j), tích phân cung tròn cho
  delta p=d*tan(alpha/2)/alpha*(t_i+t_j), giới hạn alpha=0 dùng d*t_i;
  giả thiết cung phẳng và alpha<pi. Không tự đảm bảo đúng độ cong thật.
- Cubic Hermite spline (nội suy Hermite bậc ba): với v=(s−s_i)/d_i từ 0 đến 1,
  r(v)=h00*p_i+h10*d_i*t_i+h01*p_j+h11*d_i*t_j,
  h00=2v³−3v²+1, h10=v³−2v²+v, h01=−2v³+3v², h11=v³−v².
  Khớp vị trí và đạo hàm, C¹ (liên tục vị trí và đạo hàm bậc nhất);
  không tự có C²/độ cong liên tục, không tự bảo toàn độ dài cung hoặc thêm đo
  thực. Có thể làm mượt trực quan nhưng phải nghiệm thu nếu dùng định lượng.
  Regularization (điều chuẩn, phạt cong biến thiên/quá lớn) là hướng nghiên cứu;
  không ép dữ liệu về đường mong muốn rồi dùng làm bằng chứng đúng.

## 11. Ghép thời điểm, hiển thị và chỉ số hình học

Tám sensor có ODR độc lập. Nếu tốc độ góc omega và mốc đọc lệch delta t, chênh
hướng bậc nhất cỡ omega*delta t. 30 °/s × 5 ms = 0,15°. Code chỉ ghép latest
sample thực của 8 node ở cơ hội ≥25 ms, yêu cầu spread (max t−min t)≤5 ms,
age (tuổi mẫu)≤50 ms; nếu không đạt, đợi trong cửa sổ rồi xuất invalid frame,
không nội suy bù giả hay giữ đường cũ như hiện tại. Gate ≥20 khung hợp lệ/s
trên toàn pha motion, gap frame≤150 ms. Không suy từ nhịp ghép thành latency
(độ trễ đầu-cuối) đã đo, cũng không phải đồng bộ ADC. GUI (Graphical User
Interface — giao diện đồ họa) hiển thị EKF và complementary; xuất dữ liệu
orientation/curve; record-only + replay ngoại tuyến nếu PC xử lý không kịp.

Góc thay đổi tiếp tuyến giữa node liên tiếp:
$$
\alpha_i=\arccos(\operatorname{clip}(\mathbf t_i^T\mathbf t_{i+1},-1,1)),
\quad\kappa_i\approx\alpha_i/d_i
$$
(alpha rad, kappa độ cong m^-1). Độ cong liên tục kappa=||dt/ds||.
alpha_i đã dùng guard hình học; tính kappa là giải thích/chỉ số mở rộng.
Torsion (độ xoắn hình học của đường cong) cần đạo hàm đến bậc ba, khác rotation
quanh tiếp tuyến của một frame gá; 8 điểm thưa/nhiễu khó ước lượng ổn định.
Xoắn thân thuần quanh đường tiếp tuyến có thể không thay đổi đường tâm; muốn
đo xoắn cần khai thác frame đầy đủ và có chuẩn đối chiếu.

Mặt phẳng coronal (trán, chia trước/sau), sagittal (dọc, chia trái/phải),
transverse (ngang, chia trên/dưới) cần định nghĩa hệ gắn với cơ thể/mô hình.
W+Z là hướng lên theo trọng lực, không tự là toàn bộ hệ giải phẫu khi cúi.
Để tính góc cong bề mặt một đoạn, chiếu tiếp tuyến vào mặt phẳng đã căn,
u_i=P_plane t_i/||P_plane t_i|| (chỉ khi phép chiếu đủ lớn); lấy góc giữa hai
hướng đầu-cuối được chọn theo định nghĩa, atan2 dấu nếu cần. Các chỉ số:
Cobb-equivalent (góc tương đương Cobb bề mặt), kyphosis (gù mặt phẳng dọc),
lordosis (ưỡn), ATR-equivalent (Angle of Trunk Rotation — góc xoay thân tương
đương) đều là đại lượng đại diện cần quy trình và chuẩn riêng, chưa có tính
chỉ số lâm sàng tự động trong code demo. Góc Cobb thực từ mặt tận đốt sống
trên X-quang, không thay bằng hai cảm biến trên da. Không dùng ngưỡng 10°
lâm sàng để tự chẩn đoán bằng hệ này.

## 12. Đánh giá đúng và giới hạn

Phantom = mô hình vật lý có hình dạng/góc chuẩn độc lập. Kiểm sensor riêng,
từng CS, harness cuối, nguồn dưới tải, 60 s tĩnh, identity (xoay một node riêng),
10 phút, fit/verify cùng phiên, curve demo; sau đó chuẩn ngoài đo góc
0, ±15, ±30, ±45 quanh X/Y và điểm hình thẳng/C/S. Không lấy mẫu sensor để tạo
truth rồi kiểm chính nó. Dùng thước/gá góc/ảnh hoặc mô hình có kích thước biết
và bất định mốc đo; 3 lượt tháo lắp độc lập. 3D không đồng phẳng hiện demo định
tính khi chưa có chuẩn 3D độc lập. Không dùng best-fit (tối ưu quay/dịch hậu
kiểm) để che sai lệch do căn hệ; chốt gốc/hệ trước phép đo.

RMSE (Root Mean Square Error — căn trung bình bình phương sai số):
$$
RMSE_\theta=\sqrt{\frac1M\sum_k(\theta_k-\theta_k^{ref})^2},\quad
RMSE_p=\sqrt{\frac1{8}\sum_i\|\mathbf p_i-\mathbf p_i^{ref}\|^2}.
$$
Với góc tuần hoàn lấy sai khác ngắn nhất. MAE (Mean Absolute Error — trung
bình sai số tuyệt đối), max abs error (sai số tuyệt đối lớn nhất), endpoint
error (sai số điểm cuối). Bias thống kê là trung bình hiệu tham chiếu. Accuracy
(độ đúng/gần giá trị chuẩn) khác precision (độ chụm). Repeatability (độ lặp lại)
cùng điều kiện; reproducibility (độ tái lập) khi thay điều kiện/người đo.
Lặp lại không chứng minh đúng. Nếu đủ cặp độc lập, Bland–Altman phân tích
chênh lệch giữa phương pháp và giới hạn đồng thuận (mean±1,96 SD nếu phù hợp
giả định); ICC (Intraclass Correlation Coefficient — hệ số tương quan nội lớp),
SEM (Standard Error of Measurement — sai số chuẩn của phép đo), MDC (Minimal
Detectable Change — thay đổi tối thiểu có thể phát hiện) là hướng phân tích
lặp lại khi thiết kế và cỡ mẫu cho phép, chưa có kết quả tương ứng.

Mục tiêu kỹ thuật v1: góc tĩnh RMSE≤2°, max≤5°, bất định mốc≤0,5°; RMSE 8 điểm
mô hình phẳng≤25 mm, mốc≤5 mm; 3 lượt tháo lắp; heading trôi trong 60 s≤3°;
xuất 20 Hz; độ trễ render p95≤150 ms cần căn đồng hồ riêng. Các mục tiêu là
ngân sách thử nghiệm, không phải giá trị hãng hoặc chuẩn đạt được. Nguồn,
skew, bias, drift, sensor scale/offset, nhiễu, gá/da, khoảng d, hình học hình
thang, mốc tham chiếu và độ trễ đều có thể đóng góp sai số. 0 CRC lỗi chỉ nói
gói đã nhận qua kiểm, ảnh đẹp không chứng minh accuracy.

## 13. Thực tế đã có và chưa có (mức bằng chứng)

- Đã có mã sensor API/SPI, transport nhị phân, 8 node đọc thật trên bo trắng
  và cải thiện TXbuffer được audit. Chưa có bằng chứng dây/gá cuối 60/600 s.
- Code/host: session, fit/verify, MEKF, complementary, alignment +Z-up, hình
  thang, replay, scoring và GUI đã chuẩn bị. Phiên synthetic 190 s/152000
  record là dữ liệu mô phỏng, không phải số liệu trên lưng.
- User gửi log kiểm điện sau hàn một lượt qua static và response; chưa audit
  raw/overall/định danh, không kết luận 8/8 hậu hàn.
- Chưa xác nhận EKF/curve tám node trên dải cuối, error so chuẩn ngoài, lặp
  lại gắn trên người, chẩn đoán, yaw tuyệt đối, chuyển EKF lên ESP32, app di
  động, từ kế, cơ chế sinh học hoặc spline Hermite nghiệm thu.
- Dải vải ít giãn và hiệu chỉnh góc gá có dấu là lý do thiết kế/việc kế;
  không biến thảo luận thành kết quả thực nghiệm.

## 14. Đọc code và nguồn tham khảo

| Công đoạn | Mã/tài liệu |
|---|---|
| Init, cấu hình và SPI | ../src/spi_eight.cpp, ../include/bmi270_spi_config.h, ../include/spi_port.h |
| Gói raw, CRC/time/count | ../capture_spi_eight.py, ../protocol8.py |
| Lọc đối chứng và quat | ../attitude_core.py |
| Bộ lọc MEKF | ../attitude_ekf.py; ../docs/EKF_MODEL.md |
| Bias/layout/ghép frame/chấm | ../spi8_workflow.py; ../docs/SPI8_FINAL_WORKFLOW.md |
| Tích phân tiếp tuyến | ../curve_geometry.py |
| Spec, trình tự | Tung_11_Spec_he_thong.md, Tung_16_Chay_tuan_tu_he_8_node.md |
| Bằng chứng | ../docs/STATUS.md, ../docs/TEST_LOG.md, ../docs/REPORT_EVIDENCE_MATRIX.md |

Nguồn [1] Bosch Sensortec, BMI270 datasheet BST-BMI270-DS000-08, các mục
thông số accel/gyro, SensorTime, thanh ghi và SPI.
https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.PDF
[2] Joan Solà, Quaternion kinematics for the error-state Kalman filter, 2017,
arXiv:1711.02508, https://arxiv.org/abs/1711.02508. Quy ước quaternion, lỗi
cục bộ, Jacobian, injection/reset. Gain constraint là thiết kế riêng của dự án.
[3] R. Mahony, T. Hamel, J.-M. Pflimlin, Nonlinear complementary filters on
the special orthogonal group, IEEE TAC, 2008, DOI 10.1109/TAC.2008.923738.
https://doi.org/10.1109/TAC.2008.923738. Nguồn nền tảng observer bổ sung; bản
đối chứng của dự án là P-only, không nhận triển khai đầy đủ paper.
[4] Scoliosis Research Society, Diagnosing Scoliosis,
https://etext.srs.org/patients-and-families/conditions-and-treatments/adolescents/diagnosing-scoliosis
— bối cảnh định nghĩa góc Cobb trên X-quang, không căn cứ xác nhận hệ IMU.
[5] Các nguồn project: 01_KE_HOACH_NGHIEN_CUU_10_THANG, phần 2–6;
02_DRAFT_BAI_BAO_Q2; 03_BO_THI_NGHIEM_TN1_TN10. Những yêu cầu như 200 Hz,
đồng bộ <100 µs, Butterworth, yaw constraint, Hermite, phantom chuyên dụng
là kế hoạch gốc; không ghi thành thành tích đã làm. Báo cáo dùng mã/evidence
hiện hành, phân biệt kế hoạch và nguyên mẫu DevKit.
