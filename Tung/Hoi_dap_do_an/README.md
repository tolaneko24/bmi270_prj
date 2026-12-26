# Hỏi đáp đồ án BMI270

- [04 — Đối chiếu SPI, MEKF, gốc khung chậu, Hermite và yaw](04_Doi_chieu_SPI_MEKF_Yaw_Hermite.md) (27/12)

Nơi lưu các câu hỏi bạn đặt về đồ án và lời giải thích bằng tiếng Việt. Mỗi mục
gồm câu hỏi, câu trả lời và lưu ý nếu phụ thuộc phiên bản mạch/firmware. Khi câu
trả lời thay đổi, cập nhật mục cũ và ghi rõ bản áp dụng.

| Chủ đề | Nội dung |
|---|---|
| [01 — SPI pair và nạp firmware](01_SPI_pair_va_nap_firmware.md) | Ý nghĩa `esp32s3_spi_pair`, pull/build/upload, RTS và kết quả cần xem |
| [02 — Chân SPI, polling và ngắt](02_Chan_SPI_polling_va_ngat.md) | MISO/MOSI/SCK/CS, polling và INT1, INT2, SCX/SDX và từ kế |

Câu hỏi mới được bổ sung theo chủ đề; không đưa log thô hoặc thông tin ngoài
đồ án vào đây. Tiến độ thực nghiệm theo [checklist](../../docs/STATUS.md).


- [Lỗi Build TX trong firmware tám node](Tung_Loi_build_TX.md).

## Ưu tiên bo trắng hay tách tám node ra dải cuối?

**Hỏi:** nên giữ tám BMI270 chung bo trắng để kiểm firmware, hay tách thành tám
vị trí riêng trước?

**Trả lời:** giữ bo trắng cho một lượt chẩn đoán timing có đối chứng với baseline,
rồi chuyển sớm sang dải/dây cuối. Không đồng thời thay firmware và toàn bộ cách
đấu khi chưa xác định nguyên nhân. Đây là lựa chọn trình tự kiểm, không phải kết
luận bo trắng gây hoặc không gây gap.

Sau khi chuyển, dùng cùng cấu hình/firmware để kiểm lại nguồn, lỗi và nhịp đọc
trên dây thật (lượt 60 s; tiếp đó run dài 10 phút khi đã ổn), rồi mới bias/verify,
căn hướng chung, EKF và đường cong. Trên dải cuối phải kiểm từng vị trí/node phản
ứng đúng; bài xoay chung bo trước đó chưa kiểm tác động riêng.

Có thể làm đế fomex/nhãn/đo khoảng cách song song trong lúc chuẩn bị code timing.
Chưa cần gắn lên người để kiểm bus. Không trì hoãn hoàn thiện demo chỉ để đuổi100Hz
trên dây thử. Hiện chỉ chốt trình tự; chưa có profiling hoặc xác nhận đã tách gá.

## Chống xoay, neo dây và chiều dài cắt thử

**Chống xoay:** module không được tự xoay/trượt so với đế khi dải uốn. Dùng hai
điểm giữ cách nhau (hai lỗ PCB nếu có, hoặc hai dải giữ ở mép bo), không chỉ
một chấm keo giữa bo. Đế vẫn có thể nghiêng cùng dải theo chuyển động cần đo.

**Neo dây:** giữ bó dây vào đế/dải trước chỗ cắm module. Chừa một đoạn dây mềm
hơi cong từ chỗ neo tới header, để lực kéo truyền vào đế thay vì chân cắm/mối
hàn. Không siết dây căng hoặc để điểm neo kéo xoay module.

**Chiều dài đề xuất, chưa đo thực tế:** nếu dùng khoảng tâm dự kiến 6,5 cm,
cắt thử **10 cm cho đoạn dây giữa hai node liền kề**. Phần dư khoảng 3,5 cm
dành cho đường đi tới đầu cắm/neo và uốn; chiều dài hữu dụng còn tùy cách bấm/hàn.
Làm thử N0–N1 và uốn dải trước, thấy vừa mới nhân đủ bảy khoảng. Nếu tâm khác
6,5 cm, đo đường đi thực qua hai điểm neo/đầu cắm rồi thêm phần chùng thích hợp,
không áp cứng 10 cm.

Bảy khoảng tâm dự kiến tổng 45,5 cm; bảy đoạn dây 10 cm tổng khoảng 70 cm,
chưa tính từ ESP32 tới N0. Đây là chiều dài theo đường dây, không phải chiều
dài hình học của dải. Cùng chiều dài đề xuất cho dây nguồn/bus đi dọc khoảng đó.
Dây CS từ ESP32 đến node xa phải đủ cả tuyến đi tới node đó; không cắt mọi CS
chỉ 10 cm và không nối chung các CS. Nhãn từng dây giữ nguyên.

10 cm là kích thước lắp thử, không phải giới hạn tiêu chuẩn SPI hoặc cam kết
đường truyền đã đạt. Kiểm lại nguồn/CRC/nhịp đọc trên bó dây thực theo Tung_15.
Chưa có xác nhận người dùng đã cắt, làm đế hoặc kiểm chiều dài này.

## 20/12 — Có cần heartbeat, có cần chờ agent sau mỗi phép đo?
BMI270 không cần heartbeat riêng. Mỗi luồng đọc đã có STATUS/no_data, CRC/sequence
và số đếm. Bản logger mới có watchdog PC: mất gói hợp lệ hơn 2 s sau START thì
FAIL, gửi STOP nếu còn cổng; không tự nối session cũ. Không gọi đây là kiểm
heartbeat phần cứng đã qua thực nghiệm.
User muốn chuẩn bị các phần sau khi đang làm dây/gá. Đã có chuỗi lệnh Tung_16
và debug/backup Tung_17. PASS từng bài, đúng thao tác thì đi tiếp; chỉ cần liên
hệ debug khi FAIL hoặc cần mốc ngoài chưa rõ. Giữ raw, report; agent audit và
ghi kết quả vào Git sau khi nhận. Code/host PASS không là kết quả vật lý.

## 21/12 — Hộp fomex và kiểm từng node
Header dài cắm xuống dưới: kê hai mép PCB, để khoang dưới cho Dupont, dây thoát
ra ngang và neo ở đế; không cấn đầu cắm hoặc tạo nghiêng do dây. Hộp chênh vài mm
có thể chấp nhận cho demo nếu gá chắc, đo lại tâm; module bị nghiêng/xoay ảnh
hưởng trực tiếp hướng tiếp tuyến. Mục tiêu sàng lọc 1–2° là đề xuất kỹ thuật,
không là chuẩn. MOUNT8 + check_spi_mount.py kiểm 30s, đo nghiêng biểu kiến và
thay đổi hướng khi giữ/thả dây. Cao hơn 2° cần xác minh mặt ngang, offset
accelerometer và gá; không tự suy phải làm lại cả hộp. Gravity tĩnh không đo yaw,
không suy độ cao. Xem [Tung_18](../Tung_18_Kiem_ga_tung_node.md).

## 21/12 — Kiểm sau khi hàn lại header hướng lên
Trước khi dán hộp, kiểm SPI, tĩnh và phản ứng accel/gyro 6 trục với
check_spi_mount.py --electrical-only. ESP32 vẫn dùng MOUNT8 session, chọn đúng
CS. Chỉ PASS sàng lọc chức năng; không suy đã hiệu chuẩn hoặc chắc chắn không
có lỗi tiềm ẩn. Lưu electrical_report.json cùng raw. Xem Tung_18.

## Lật PCB và tĩnh FAIL khi kiểm sau hàn

Hàn đổi hướng header không đổi trục cảm biến; lật PCB 180° quanh X thì Y/Z đổi
dấu, X giữ nguyên (quanh Y thì X/Z đổi dấu). Góc biểu kiến gần 180° khi −Z lên
không phải lỗi điện. Electrical-only dùng độ lớn/phản hồi, không chấm +Z up;
kiểm cơ khí và layout hiện giả định +Z lên, cần xử lý hướng gá cuối nếu đổi.
Khi giữ bằng tay, rung nhỏ có thể khiến RETEST_STATIC. Đặt module trên bàn
trong hai cửa sổ tĩnh, xoay trong pha chuyển động; tĩnh FAIL không tự chứng minh
hư hỏng. Cả sáu trục True xác nhận có phản hồi theo gate; xem KẾT QUẢ tổng để
quyết định chuyển node.

## Tổng hợp cơ sở lý thuyết (23/12)

[Đọc Tung_19](../Tung_19_Ly_thuyet_uoc_luong_va_dung_duong_cong_3D.md) — từ MEMS tới quaternion, MEKF, sai lệch gá, thời gian, tích phân tiếp tuyến và kiểm chứng, giải thích các thuật ngữ/viết tắt. Dán các node trên dải ít co giãn giúp giữ khoảng và hướng gá qua các lần gắn; vẫn cần mốc tư thế/căn dải mỗi phiên. Không tự nhận đã bù sai gá tùy ý hoặc khử xô dịch trên da.

## 25/12 — Cân nhắc thêm từ kế

[03 — So sánh từ kế các node trọng điểm](03_Tu_ke_node_trong_diem.md): 0/1/2/3/8 từ kế, ứng viên BMM150 và AUX, kiểm chứng nhiễu từ, heading và giới hạn. Đề xuất thử sau baseline, chưa thực nghiệm hoặc chốt thay đổi thiết kế.
