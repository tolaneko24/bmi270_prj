# Quy tắc nguồn tham số và kiểm chứng — cập nhật 12/12/2026

Người dùng yêu cầu kết quả có căn cứ khi bảo vệ: giải thích bài thử/HTML từ đầu,
ngắn gọn, đúng kỹ thuật; tham số/kết luận phải có căn cứ phù hợp. Làm rõ12/12:
**không bắt buộc chuẩn IEEE**; cần phép kiểm/tham chiếu có cơ sở, không tự đặt một
ngưỡng rồi coi kết quả đúng. Datasheet, paper gốc, tham chiếu đo độc lập và phân tích
bất định vẫn dùng đúng vai trò. Ngưỡng vận hành tự chọn không chứng minh accuracy.
Không tự gắn nhãn “chuẩn IEEE” cho lựa chọn thiết kế hoặc kết quả mô phỏng.

Bản đọc ngắn cho người dùng ở [Tung/](../Tung/README.md). Khi cập nhật phương pháp,
tiến độ hoặc hướng dẫn, cập nhật cả bản đó, tránh bắt người dùng đọc hồ sơ agent.

## Một tham số cần những gì?

Ghi giá trị/đơn vị, vai trò, nguồn + revision/trang/điều khoản thực sự đã đọc,
điều kiện áp dụng, cách đo/hiệu chỉnh, mức bất định và trạng thái kiểm. Tách:

| Nhóm | Dùng để làm gì? | Cách diễn đạt |
|---|---|---|
| Tiêu chuẩn | Thuật ngữ, định nghĩa và phương pháp trong đúng phạm vi | “Theo …, phiên bản …, điều khoản … đã đọc”; không suy ra ngưỡng không có trong tài liệu |
| Datasheet/API hãng | Giao tiếp, đơn vị, range/ODR, điều kiện/giới hạn của chip | Ghi min/typ/max và điều kiện; thông số chip không tự là thông số module/hệ |
| Bài báo khoa học | Mô hình/thuật toán và cách đánh giá tham khảo | Nêu thiết bị, cấu hình, dữ liệu và khác biệt; không lấy sai số báo cáo làm chuẩn đạt của hệ mình |
| Tham chiếu đo độc lập | Đối chiếu độ đúng của kết quả đo thật | Có mốc/thiết bị/quy trình và bất định; hình học tự làm có mức bằng chứng riêng |
| Lựa chọn thiết kế | ODR mục tiêu, QC pilot, thời lượng, số lượt, Q/R khởi đầu | Ghi rõ lý do/kế hoạch xác lập; không đổi tên thành tiêu chuẩn IEEE |
| Kết quả đo | Điều thực nghiệm cho thấy | Báo sai lệch, biến thiên, phạm vi và thất bại; không biến báo cáo số thành chứng nhận |

IEEE 2700-2017 [1] có phạm vi định nghĩa thông số cảm biến, gồm accel/gyro và tổ hợp.
Trang IEEE SA/Xplore công khai đã được kiểm; **chưa đọc toàn văn tiêu chuẩn**. Hiện
chỉ được dẫn phạm vi công khai, không gán công thức/điều khoản cụ thể hoặc tuyên bố
tuân thủ đầy đủ. Nếu cần tuyên bố theo điều khoản, phải đọc bản hợp lệ qua thư viện/
quyền truy cập trước. IEEE 1293-2018 [2] liên quan accelerometer đơn trục; chỉ tham khảo
phạm vi, không mặc định cả module sáu trục hoặc đường cong bề mặt được chuẩn đó chứng nhận.

Trình bày tài liệu tham khảo theo kiểu IEEE không đồng nghĩa thiết bị được chứng nhận
IEEE. Không có cơ sở trong các nguồn đã đọc để nói mọi hệ 8 IMU phải đạt 0,5° hay 3 mm.

## Sổ nguồn của tham số đang có

Không sửa hồi tố dữ liệu hoặc đổi gate để tạo PASS. Bảng này phân loại lại ý nghĩa;
runtime và các kết quả cũ giữ nguyên tới khi có thay đổi kỹ thuật được ghi nhận riêng.

| Tham số/giá trị hiện có | Loại nguồn và điều kiện | Được/không được kết luận |
|---|---|---|
| CHIP_ID 0x24 | Bosch [3], mục 5.2.1, trang in 75, DS000-08 | Kiểm giao tiếp/đúng loại chip; không định danh duy nhất N0…N7 hoặc xác thực nguồn gốc |
| Accel ±4 g, 8192 LSB/g | Bosch [3], mục 1; bảng tư thế mục 9.1 trang 144; phải đọc lại range thực | Đổi raw sang g; không tự là hiệu chuẩn scale/misalignment của module |
| Gyro ±500°/s, 65,536 LSB/(°/s) | Bosch [3], Output Signal Gyroscope, trang in 14 | Đổi đơn vị đúng range; không đồng nghĩa độ chính xác 1 LSB |
| ODR cấu hình 100 Hz | Cấu hình dự án trong các mức chip hỗ trợ [3] | Mục tiêu/cấu hình, không bằng observed read rate hoặc bằng chứng đủ mẫu ADC |
| Residual abs(mean)<0,05°/s | Gate pilot do dự án chọn, không phải ngưỡng IEEE đã được xác lập | Kiểm phiên bias/verify trong phạm vi đó; không phải chứng nhận bias stability hoặc sai số góc |
| Bias 60 s + verify 60 s | Thiết kế pilot, hai cửa sổ riêng | Đánh giá mean ngắn hạn; chưa đủ kết luận Allan deviation/bias instability/nhiệt dài hạn |
| Norm accel 0,9…1,1 g | Heuristic kiểm hợp lý của dự án | Không chứng minh đứng yên/không có gia tốc tịnh tiến hoặc accuracy1g |
| Read rate 80…120 Hz, span≥90%, count≥80% | QC pilot trong logger hiện tại, không là specification hãng/IEEE | Chỉ chấm vận hành pilot; cần thiết kế lại validator cho active8, không suy ADC completeness |
| SD read interval mục tiêu <200 µs | Mốc kỹ thuật cũ, chưa có nguồn chuẩn để coi là yêu cầu IEEE | Báo số đo và điều kiện; chưa được dùng làm chứng nhận đồng bộ tám ADC |
| Gate age20 ms / read-skew5 ms | Mặc định ví dụ trong curve, không phải chuẩn đồng bộ | Cần ngân sách sai số/nhịp chuyển động và đo latency; t_read không phải thời điểm ADC |
| EKF sigma_g0,02; sigma_b0,003; sigma_direction0,01 | Defaults engineering, đơn vị theo EKF_MODEL; chưa hiệu chuẩn từ dữ liệu nhiễu riêng | Chưa coi là đặc tính Bosch hoặc covariance/confidence interval đã kiểm định |
| EKF NIS9,21, residual2D | Gần phân vị 99% của chi-square2 theo NIST [6], khi giả thiết phù hợp | Không phải một chuẩn IEEE; nhiễu tương quan/mô hình sai làm diễn giải xác suất không còn được bảo đảm |
| 0,5° / 3 mm trong demo8 cũ | Ngưỡng hồi quy của mô phỏng lý tưởng B4.7.2 | Không chuyển thành độ chính xác thực tế hoặc ngưỡng IEEE |
| CRC/read/tx =0 trong một lượt | Tính toàn vẹn/đếm lỗi của lượt đã lưu | Chỉ kết luận trong số gói/thời lượng đó; không chứng minh tin cậy vô hạn hay accuracygóc |
| Fomex, độ dày đế, cách neo/dán | Chế tạo thử theo bo thật; chưa có dữ liệu cơ khí | Không gán thông số IEEE hoặc độ cứng/tiếp xúc da đã chứng nhận |

Các nguồn [1]–[3] không quy định toàn bộ ngưỡng cho ứng dụng này. Khi chưa có yêu cầu
độ chính xác được thống nhất và chưa biết bất định tham chiếu, báo các đại lượng đo
được cùng phạm vi thay vì tự chọn một số để nói “đạt chuẩn”.

## Tham chiếu để bảo vệ kết quả

1. **Sensor:** dữ liệu raw có cấu hình/điều kiện; dùng datasheet để hiểu đơn vị/giới hạn,
   không dùng số điển hình làm chuẩn đúng cho mọi module.
2. **Thuật toán:** mô phỏng có quỹ đạo giải tích độc lập với EKF/bộ dựng curve; giữ các
   ca false-gravity/thất bại. Đây là kiểm phần mềm, chưa là accuracy đo thật.
3. **Góc thật:** dụng cụ góc có hồ sơ khi có thể mượn; hoặc gá hình học đo bằng thước
   với mốc/độ phân giải/đặt lại được ghi rõ. Không dùng cùng accel làm góc tham chiếu
   cho chính EKF đang dùng accel đó. Điện thoại/IMU khác chưa hiệu chuẩn chỉ là đối chiếu phụ.
4. **Curve thật:** tọa độ nút và hướng chuẩn lấy từ mô hình/thiết bị đo độc lập;
   khớp cùng điểm vật lý và cùng hệ trục. Phẳng chỉ chấm trong mặt phẳng; muốn kết luận
   3D phải có chuẩn không đồng phẳng. Hình CAD danh nghĩa phải được kiểm lại sau chế tạo.
5. **Bề mặt/cơ thể:** skin slip/gá là thành phần sai lệch; không quy đường cong bề mặt
   thành cột sống/xương hoặc góc Cobb nếu không có nghiên cứu/chuẩn tương ứng.

Bài báo IEEE ICORR [4] là ví dụ dùng hệ đo quang học tham chiếu để đánh giá hướng,
không phải tiêu chuẩn chấp nhận cho EKF hay hệ tám BMI270. Chưa triển khai Madgwick
chỉ vì trích bài đó. Chỉ số/sai số công bố của bài không được chép thành ngưỡng đồ án.

## Sai lệch, bất định và quyết định

Với góc có mốc: e_i=theta_est_i−theta_ref_i, đúng quy ước trục/dấu và xử lý wrap.
Hướng3D dùng sai lệch quay quaternion khi có chuẩn hướng3D; chuẩn chỉ tilt thì chỉ
chấm tilt. RMSE=sqrt(mean(e_i²)), báo thêm mean/max abs/SD và từng lượt, không chỉ
lấy trung bình thuận lợi. Không gọi correlation cao hoặc đường nhìn mượt là accuracy.

Với vị trí nút: sai lệch Euclidean tại cùng điểm vật lý, đơn vị mm; báo lỗi đầu mút,
RMSE nút và các tư thế riêng. Không fit alignment theo mỗi đoạn chấm hoặc dùng spline
đẹp thay chuẩn vị trí. Sai số mô hình rời rạc và sai số curve liên tục phải phân biệt.

Đối với tham chiếu hình học theta=asin(h/L), chỉ khi L là khoảng dọc đoạn A–B và h
là chênh cao đúng hai điểm đó. Nếu L là khoảng chiếu ngang thì công thức khác.
Tính bất định từ độ phân giải/hiệu chuẩn dụng cụ, đọc/parallax, điểm kê, độ võng và
lặp đặt; dùng mô hình truyền bất định phù hợp GUM [5], kể cả tương quan khi có.
Không mặc định thước 1 mm là sai số ±1 mm, hoặc k=2 luôn đồng nghĩa đúng95%.

Ngưỡng chấp nhận tương lai phải xác lập **trước đoạn chấm**, dựa mục đích demo/
yêu cầu GVHD, sai số tham chiếu và ngân sách sai số. Khi cần xét giới hạn T, ghi
quy tắc quyết định/ảnh hưởng bất định trước; chưa đủ căn cứ thì kết luận “chưa đánh giá
được theo giới hạn này”. Đo so với tham chiếu giúp báo lỗi có căn cứ; không cần bịa một
tiêu chuẩn chứng nhận để có kết quả khoa học.

## Mẫu hướng dẫn cho mỗi bài thử hoặc HTML

Trước khi yêu cầu người dùng làm, trình bày ngắn theo thứ tự:

1. **Đang kiểm điều gì?** Giải thích từ đầu bằng một câu; ví dụ phân biệt bus và accuracy.
2. **Chuẩn bị gì?** Thiết bị/phần mềm/phiên bản, nối/cấp nguồn hoặc có cần mạch không.
3. **Làm thế nào?** Các bước nhỏ, một lệnh đầy đủ, trạng thái bắt đầu/kết thúc và lúc
   nào cần giữ yên/chuyển động. Không buộc người dùng tự canh thời gian không có thông báo.
4. **Đọc kết quả ra sao?** Giải thích trục, đơn vị, từng đường/màu và số quan trọng;
   nói rõ đâu là mô phỏng, đâu là dữ liệu thật, đâu là tham chiếu độc lập.
5. **Dựa vào đâu để chấm?** Nguồn/điều kiện của tham số, ngưỡng thiết kế nếu có,
   cách đánh giá bất định và điều bài đó không chứng minh.
6. **Lưu/gửi gì và bước kế?** Tên file, giữ originals, kết luận mức bằng chứng;
   giải đáp điều chưa rõ trước khi chuyển sang bài phụ thuộc tiếp theo.

HTML/biểu đồ dùng tiếng Việt, giữ thuật ngữ gốc trong ngoặc khi cần. Thiếu góc chuẩn
thì không xuất bảng accuracy/RMSE đo thật. Kết quả đã kiểm hoặc trạng thái thay đổi
phải được agent tự cập nhật vào STATUS/TEST_LOG/BOM/ma trận báo cáo liên quan và Git
trong phiên làm việc, không đợi người dùng nhắc lại. Không tự merge/publish hoặc
thay bản đo gốc. Không hứa giám sát/đo/cập nhật nền khi không có phiên làm việc.

## Nguồn đã kiểm và mức truy cập

[1] IEEE, *IEEE Standard for Sensor Performance Parameter Definitions*, IEEE Std
2700-2017, 2018, doi:10.1109/IEEESTD.2018.8277147.
[Trang IEEE SA](https://standards.ieee.org/ieee/2700/6770/).
Đã đọc phạm vi/metadata công khai, chưa có toàn văn để gán điều khoản.

[2] IEEE, *IEEE Standard Specification Format Guide and Test Procedure for Linear
Single-Axis, Nongyroscopic Accelerometers*, IEEE Std 1293-2018, 2019.
[IEEE SA](https://standards.ieee.org/ieee/1293/5590/).
Đã đọc phạm vi/metadata công khai; chưa áp dụng toàn bộ test procedure.

[3] Bosch Sensortec, *BMI270 Datasheet*, BST-BMI270-DS000-08, rev.1.6, Mar.2026.
[PDF hãng](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf).
Đã kiểm bìa/revision, thông số chuyển đơn vị/ID nêu trên. Link có thể đổi phiên bản;
khi chốt test lưu revision/hash trong hồ sơ nguồn. Không sửa nguồn/metadata phép đo cũ.

[4] S. O. H. Madgwick, A. J. L. Harrison, and R. Vaidyanathan, “Estimation of IMU and
MARG orientation using a gradient descent algorithm,” in *2011 IEEE International
Conference on Rehabilitation Robotics*, pp.1–7, doi:10.1109/ICORR.2011.5975346.
[DOI](https://doi.org/10.1109/ICORR.2011.5975346),
[bản bài báo](https://collab.dvb.bayern/download/attachments/69683483/Madgwick_Paper.pdf?api=v2&modificationDate=1461080819167&version=1).
Đã mở bản bài báo, phần đánh giá tham chiếu quang học; không lấy số lỗi bài làm chuẩn đạt.

[5] JCGM, *Evaluation of measurement data — Guide to the expression of uncertainty
in measurement*, JCGM100:2008, doi:10.59161/JCGM100-2008E.
[BIPM](https://www.bipm.org/en/doi/10.59161/jcgm100-2008e),
[PDF](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf), mục4–5/7.
Đã mở bản gốc; hướng dẫn bất định, không phải tiêu chuẩn IEEE hoặc giấy hiệu chuẩn dụng cụ.

[6] NIST/SEMATECH, *e-Handbook of Statistical Methods*, mục1.3.6.7.4,
“Critical Values of the Chi-Square Distribution.”
[Bảng NIST](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3674.htm).
Nguồn cho phân vị tham khảo, không chứng minh giả thiết NIS đúng trên dữ liệu dự án.

Tài liệu này là kế hoạch/đối chiếu nguồn, chưa phải kết quả chứng nhận tiêu chuẩn.
