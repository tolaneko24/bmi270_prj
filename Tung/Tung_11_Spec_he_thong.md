# Tung — yêu cầu định lượng hệ thống, spec v1

Ngày 19/12/2026. **Bản đề xuất thiết kế và kế hoạch nghiệm thu**, chưa là thông số
đã đạt và chưa có xác nhận yêu cầu số từ GVHD. Có số cụ thể để thiết kế/test;
không phải chứng nhậnIEEE. Bản 1 không tự thay config/gate của code hiện hành.
Gate pilot80–120/s giữ nguyên để đối chiếu lịch sử, không thay spec 95–105/s.

Phạm vi kiểm: mô hình/dải gắn cứng chắc, động tác chậm và giữ tĩnh; chương trình
hiển thị tọa độ3D tương đối với gốc/cách gá biết trước. Tốc độ thử mục tiêu
≤30°/s, góc tĩnh tham chiếu trong khoảng −45°…+45°. Đây là điều kiện thử đề xuất,
chưa được đo/xác nhận. Bộ sáu trục không tạo heading tuyệt đối hoặc vị trí
toàn cục; không dùng kết quả mô hình để nhận sai số trên da/cột sống.

## Bảng spec và phép kiểm

H = thông số hãng hoặc lựa chọn cấu hình đã có; D = mục tiêu thiết kế đề xuất.

| ID | Yêu cầu số | Loại/cách kiểm | Trạng thái hiện hành |
|---|---|---|---|
| S01 | 8 node; mỗi node 6 trục16 bit; accel±4g, gyro±500°/s; ODR100 Hz cả hai | H+cấu hình; đọc lại config trước/sau, lưu trong metadata | Đã có readback/phiên8; ODRkhông là tốc độ logger |
| S02 | Nguồn vào module 3,30V, dải mục tiêu3,20–3,40V tại node xa nhất;0 reset ngoài ý muốn trong10 phút | D; đồng hồ DC trước/trong thu ở dây cuối. Không chứng minh ripple/xung hoặc VDDIO nội bộ | Chỉ có báo tiền kiểm không sụt, chưa có trị số trong run |
| S03 | SPI mode 0,1 MHz; UART250000 baud,8N1; CRC32/gói và seq/gói+node | Lựa chọn thiết kế hiện có; readback/decode. UART danh nghĩa25.000 byte/s ở8N1 | Đã giải mã phiên thật |
| S04 | 95–105 lượt đọc/s/node trong60 s; ≥95% số lượt danh nghĩa theo span đọc | D; n−1 chia span. Chỉ kiểm đọc, không khẳng định95% mẫu ADC | Hiện89,47–93,06/s: chưa đạt |
| S05 | p95 khoảng đọc≤15 ms; gap lớn nhất≤25 ms ở từng node trong run60 s | D; thống kê timestamp MCU thực | Đã có gap tới26 ms; cần đánh giá lại với phép thử60 s |
| S06 | Tám bản ghi được ghép một mốc có spread t_read≤5 ms; tuổi dữ liệu≤50 ms;0 node lỗi/thiếu bị đưa vào curve hợp lệ | D; log mốc đọc/ghép/xuất, từ chối khi thiếu. Đây là coherence của dữ liệu theo đồng hồ đọc, không là đồng bộADC | Chưa kiểm adapter8thật |
| S07 | Run10 phút:0 CRC sai,0 packet seq hụt/đảo,0 reset/IOerror; đủ log END | D; báo lỗi quan sát, không là bảo đảm xác suất lỗi0 trong tương lai | Phiên30 s đã0 CRC/seq; chưa10 phút |
| S08 | Bias fit60 s+verify độc lập60 s/node; abs(mean gyro sau bù)≤0,05°/s ở mỗi trục; đo đủ 8 node | D; cố định board, không chạm, ghi raw và trạng thái stillness | Đã đạt theo cặp; chưa cùng phiên8 |
| S09 | Roll/pitch tĩnh: RMSE≤2°, sai lệch tuyệt đối lớn nhất≤5°; mốc ngoài bất định góc mục tiêu≤0,5° | D; đo0°,±15°,±30°,±45° theo từng trục, ít nhất3 lượt đặt lại; công bố bất định thật | Chưa kiểm hệ cuối |
| S10 | Trôi heading tương đối khi cố định gá≤3°/60 s sau căn hướng | D; gá có mốc cố định, dùng heading ban đầu làm gốc; không gọi yawabsolute accuracy | Chưa đo8thật |
| S11 | Bảy khoảng tâm node đo thật với độ phân giải≤1 mm; nominal6,5cm/khoảng,tổng45,5cm chỉ để làm gá | D; lưu7 giá trị và bất định thực. Không tự nhập nominal thành measured | Chưa có số đo gá cuối |
| S12 | RMSE vị trí đường cong≤25 mm trên mô hình phẳngthẳng/C/S; bất định vị trí mốc mục tiêu≤5 mm; ≥3 lượt đặt lại/hình | D; điểm tham chiếu ngoài tại 8 vị trí, gốc/hệ trục chốt trước, không bestfit để che sai; RMSE = sqrt(mean(norm(p−p_ref)^2)) | Chưa có raw/tham chiếu |
| S13 | Xuất/hiển thị curve≥20 lần/s; p95 từ MCU read-begin của mẫu dùng tới render≤150 ms | D; phải căn đồng hồ MCU–PC và đo render; không suy từ fps | Chưa kiểm live 8 |
| S14 | Thử≥3 lần khởi động/hiệu chỉnh/demo;0 lần phải sửa dây/code giữa ba lượt | D; cùng commit/config, nhật ký/video bằng chứng, thử mấtnode/reset riêng | Chưa thử8 cuối |

## Căn cứ của con số

**S01 và giới hạn chip:** [1] Bosch BMI270 datasheet BST-BMI270-DS000-08,
§thông số/cấu hình; hãng cung cấp range,16 bit và ODR. Chọn100 Hz/±4g/±500°/s
là cấu hình của đồ án, không phải cấu hình duy nhất hãng yêu cầu.
VDD của chip 1,71–3,6V và VDDIO 1,2–3,6V không đồng nghĩa chânVCC module có
sơ đồ giống chip; dải3,20–3,40V là mục tiêu đường cấp của hệ, không lấy từ
bảng chuẩn module. Đồng hồDC không đủ chứng minh ripple hay transient.

**Nhịp/timing S04–S06:** cấu hình100 Hz có chu kỳ10ms;95/s là cho phép thiếu
tối đa5% lượt đọc danh nghĩa trong phép kiểm, do đồ án lựa chọn. Đây không là
ước lượng chính xác số ADC mất. Điều kiện động tác30°/s và lệch mốc5 ms cho sai
khác góc do timing cỡ0,15° (ωΔt),15 ms cỡ0,45°,25 ms cỡ0,75°; đó là ngân sách
bậc nhất của thiết kế, không là bảo đảm tổng sai số góc.

**Bias/heading S08/S10:** residual0,05°/s nếu giữ hằng trong60 s tương ứng3°
tích phân gyro. Nhiệt/rung/đổi bias có thể làm xấu hơn; phải kiểm thật.
Tiêu chí này không bảo đảm roll/pitch2° hoặc heading3° khi chạy động.

**Góc/shape S09/S12:**2° là mục tiêu kỹ thuật để hạn chế sai số hướng khi dựng
đường dài cỡ0,455 m. Nếu mọi tiếp tuyến lệch đúng2° theo cùng một hướng,
sai khác cuối đường cỡL sin2°≈15,9 mm. Cộng khả năng sai mốc/gá là lý do đề xuất
ngân sách25 mm cho bài phẳng. Ví dụ này không suy RMSE góc2° tự đảm bảo RMSE
shape25 mm; hai yêu cầu phải đo riêng. Chưa có mốc 3D thì chỉ nhận đạt/không đạt
25 mm ở bài phẳng, còn cảnh không đồng phẳng là demo định tính.

**Hiển thị S13:**20 Hz là50 ms/cập nhật; chọn150 ms cho tối đa ba chu kỳ hiển thị
trong demo chậm. Đây là yêu cầu giao diện đồ án, không tiêu chuẩn lâm sàng.
TimestampPC/MCU khác gốc nên phải hiệu chỉnh clock, không trừ trực tiếp.

Spec này có thể không đạt; khi đó báo trị số thực, điều kiện và giới hạn hoặc
đề nghị thay yêu cầu có lý do được chấp thuận. Không tự nới ngưỡng sau khi xem
kết quả để tick PASS. Nếu GVHD có yêu cầu chính thức, lập v2 và giữ v1.

## Điều kiện hoàn thành ngoài các chỉ số

Có mã/firmware chạy lại được, raw gốc và báo cáo đối chiếu, phiên bản cấu hình,
gá thực, EKF so baseline trên cùng dữ liệu, cảnh3D thật và báo cáoPDF theo mẫu.
Các số góc/shape mới là mục tiêu đề xuất, chưa phải lời cam kết về phần cứng.

[1] Bosch Sensortec, “BMI270 Datasheet,” BST-BMI270-DS000-08.
https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.PDF
Trang hãng: https://www.bosch-sensortec.com/en/products/motion-sensors/imus/bmi270
