# Bàn giao cho agent báo cáo LaTeX

**Bắt đầu từ [khung LaTeX và checklist của thầy](https://github.com/tolaneko24/bmi270_prj/blob/feat/b5-0-spi-one/docs/REPORT_LATEX_GUIDE.md).**
Tung đã gửi lại `Report_DATN_Tung20261.zip` ngày 17/12/2026. Dùng chỉ dẫn
trong `main.tex` và `DanhGia.tex` để viết/rà, không đưa lời dặn hoặc ví dụ mẫu
vào bản nộp. Khi Tung tự viết, báo đúng vị trí, quy tắc/bằng chứng và cách sửa.
Đọc [trạng thái](https://github.com/tolaneko24/bmi270_prj/blob/feat/b5-0-spi-one/docs/STATUS.md), [ma trận bằng chứng](https://github.com/tolaneko24/bmi270_prj/blob/feat/b5-0-spi-one/docs/REPORT_EVIDENCE_MATRIX.md)
và [bàn giao hiện hành](https://github.com/tolaneko24/bmi270_prj/blob/feat/b5-0-spi-one/docs/REPORT_HANDOFF.md) trên nhánh kỹ thuật trước
khi trích kết quả. Các mốc và tên mẫu ở phần dưới chỉ lưu lịch sử bàn giao.

Bổ sung12/12: user xác nhận không bắt buộc chuẩn IEEE, nhưng kết quả cần căn cứ
kiểm chứng/tham chiếu độc lập; không tự chọn ngưỡng để nhận là đúng. Bản dễ đọc cho
user ở [Tung/](../Tung/README.md); agent vẫn đọc hồ sơ nguồn ở docs/ và cập nhật
hai nơi khi trạng thái/cách làm đổi. Không dùng bản giản lược thay nguồn báo cáo.

Cập nhật 11/12/2026 theo yêu cầu người dùng. Đây là điểm bắt đầu dành cho agent
viết báo cáo; chưa phải báo cáo LaTeX hoàn chỉnh và chưa có mẫu LaTeX trong repo
tại lần bàn giao này. Không tự lấy tên sinh viên/trường từ tài khoản hoặc đoán bìa.

Mẫu **TemplateDATN.zip đã nhận/đọc trong phiên**, chưa nhập Git. User giữ khung LaTeX,
viết nội dung có bằng chứng trước, danh mục/hình thức để sau; lỗi biên dịch/đánh số
vẫn sửa khi cần. Chưa có PDF báo cáo đã biên dịch. Ngày11/12 user xác nhận đủ8 SPI
và fomex, chờ AWG; chưa kiểm SPI thật. Không gọi nhận vật tư là kết quả thực nghiệm.

## Đọc gì trước?

1. [AGENTS.md](../AGENTS.md) → [STATUS.md](STATUS.md) → [KNOWN_ISSUES.md](KNOWN_ISSUES.md).
2. [REPORT_EVIDENCE_MATRIX.md](REPORT_EVIDENCE_MATRIX.md): phần được viết ngay,
   loại bằng chứng, nguồn và điều không được suy ra.
3. [TEST_LOG.md](TEST_LOG.md), tài liệu evidence/validation được trỏ từ ma trận,
   rồi code của phần đang mô tả. Không chỉ đọc README hoặc thư mục archive.
4. [HARDWARE_BOM.md](HARDWARE_BOM.md) và [PLAN_EKF.md](PLAN_EKF.md).
5. [Lộ trình hiện hành](ROADMAP_2026_12.md) và [nguồn/kiểm chứng](VALIDATION_REFERENCE_POLICY.md).
   Tham số cần nguồn đúng phạm vi; IEEE2700 mới đọc scope công khai, chưa toàn văn.
   Không nhầm kiểu trích dẫn IEEE với chứng nhận; không gán ngưỡng pilot thành IEEE.
   Chấm góc/curve thật bằng tham chiếu độc lập và bất định, không tự tạo truth từ IMU.

Nhánh kỹ thuật hiện hành: `feat/b4-8-ekf`, từ B4.7 head
`e6f6c87f61189ff4f6e4b3a31129efdf57af55b3`; không dùng riêng main làm trạng thái
mới nhất. B4.8 thêm EKF offline, không đổi firmware. Đọc model/run/validation B4.8.
Mốc mã B4.7.2: `8fc4a1903e87246763736f6188cd2263bb00700f`.
Mốc chốt yêu cầu EKF: `4a1f79a4183d96bc0c2250cbc3138b5c5a4bcb6d`.
Tài liệu BOM/bàn giao có thể mới hơn hai mốc đó. Khi bắt đầu và sau mỗi lần cập nhật,
ghi SHA **thực tế đã đọc** vào tài liệu báo cáo; không ghi một SHA chưa kiểm.
Mốc source của repo không tự chứng minh firmware đã nạp trên bo khớp nhị phân.

## Bản đồ phần có thể viết ngay

| Phần báo cáo | Có thể viết bây giờ | Phần phải để chờ |
|---|---|---|
| Tổng quan, mục tiêu/phạm vi | Demo đường cong 3D bề mặt, đích 8 BMI270 SPI + ESP32-S3 N16R8 | Tên đề tài/bìa chính thức nếu mẫu chưa có; không tự thêm tuyên bố chẩn đoán |
| Cơ sở lý thuyết | IMU, gyro bias, quaternion, complementary, EKF sai số nhân có ràng buộc, CRC, dựng đường từ tiếp tuyến | Trích nguồn gốc đã kiểm; không gán gain constraint riêng cho paper Solà |
| Thiết kế hệ thống | Tách firmware thu/truyền và Python/HTML xử lý; kiến trúc mục tiêu 8 SPI; BOM | GPIO/CS cuối, nguồn đủ tải, kích thước gá và sơ đồ module chưa được xác nhận |
| Triển khai đã có | Firmware I²C V2, logger/codec/session, offline/live baseline một node, curve/bank mô phỏng, EKF offline B4.8 | Driver/capture nhiều node SPI thật, live EKF, nhiễu/latency/covariance consistency |
| Thực nghiệm một node thật | B4.4, bốn tình huống B4.5, B4.6.2 theo biên bản; giới hạn rõ | Không biến độ nhất quán live/batch thành độ chính xác góc |
| Thực nghiệm phần mềm/mô phỏng | B4.7.1/B4.7.2/B4.8 tách khỏi đo phần cứng; B4.8 có sáu ca giải tích và bank8 smoke | B4.7.2 và B4.8 chưa có xác nhận GUI người dùng; ca phát triển không phải test mù |
| Thảo luận/kết luận giai đoạn | Kết quả đã kiểm, các giới hạn và việc còn thiếu | Không kết luận hoàn tất hệ 8 SPI hoặc đạt độ đúng đường cong thật |

Không bắt đầu lại các bài X/Y hoặc yêu cầu đo mới chỉ để có hình đẹp cho báo cáo.
Các bài gá cũ chỉ là pilot; H/L cũ không dùng cho gá mới. Muốn báo cáo thêm số liệu
ngoài biên bản đã có thì cần đúng bộ dữ liệu và ngữ cảnh tương ứng.

## Task giao cho agent

**Mục tiêu:** tạo bộ báo cáo LaTeX biên dịch được theo mẫu người dùng, viết đầy đủ
những phần đã đủ căn cứ, tạo cấu trúc chờ cho phần chưa thực hiện.

1. Nhận bộ mẫu ZIP gồm tex/cls/sty/bib/hình/logo và PDF mẫu nếu có. Kiểm cấu trúc,
   engine và lệnh biên dịch; giữ quy cách của mẫu. Chưa có mẫu thì chuẩn bị đề cương,
   bảng nguồn và danh sách thiếu; không dựng một mẫu khác rồi nói đã theo mẫu.
2. Tạo nhánh `docs/report-latex` từ commit kỹ thuật/tài liệu thực tế đã đọc nếu nhánh
   chưa tồn tại. Nếu đã có, đọc lịch sử và giữ công việc sẵn có; không force-push.
3. Đặt nguồn báo cáo trong `report/`. Viết theo cấu trúc trường yêu cầu; đề cương
   dự kiến: tổng quan → lý thuyết → thiết kế → triển khai → thực nghiệm/thảo luận
   → kết luận/hướng phát triển. Không ép số trang khi chưa có yêu cầu.
4. Mỗi hình/bảng/kết luận kết quả phải ghi nguồn, phiên đo/mô phỏng và source commit.
   Dùng các loại bằng chứng trong ma trận. Có thể trích dẫn nguồn hãng/paper gốc cho
   lý thuyết nhưng phải kiểm nguồn; không bịa bib/DOI hoặc dùng repo làm nguồn lý thuyết duy nhất.
5. Phần EKF là yêu cầu bắt buộc, **offline đã triển khai/kiểm B4.8**. Đọc
   [EKF_MODEL](EKF_MODEL.md), [RUN_EKF_COMPARISON](RUN_EKF_COMPARISON.md) và
   [validation](validation/B4_8_EKF_VALIDATION.json). Viết đúng constrained MEKF,
   causal residual bias, units/gates/reset và ca false-gravity EKF kém baseline.
   Không ghi covariance đã được kiểm định, hết trôi yaw hoặc live/8 SPI đã có.
   Hai bộ một node cũ chạy lại được chỉ là tích hợp/biến thiên, không có RMSE góc thật.
   Không lấy số góc/bias/hash riêng mới từ chat để đưa lên Git.
6. Biên dịch PDF, kiểm lỗi LaTeX, trích dẫn/nhãn/hình/bảng thiếu và xem bố cục đầu ra.
   Nếu chưa thể biên dịch, ghi rõ nguyên nhân và phần chưa kiểm; không gọi PDF đã đạt.
7. Khi bên kỹ thuật có mốc mới: đọc lại STATUS/TEST_LOG và bằng chứng, cập nhật các
   đoạn bị ảnh hưởng, ghi vào nhật ký báo cáo. Không tự đổi cờ PASS của dự án.

Đầu ra cần có:

- Toàn bộ nguồn LaTeX và PDF theo mẫu khi đã nhận đủ mẫu/có thể biên dịch.
- `report/README.md`: file chính, engine, lệnh và dependencies để biên dịch.
- `report/EVIDENCE_MATRIX.md`: từng hình/bảng/kết luận → nguồn cụ thể và commit đã dùng.
- `report/TODO_REPORT.md`: thiếu dữ liệu, hình, thông tin bìa hoặc kết quả nào.
- `report/CHANGELOG.md`: mốc kỹ thuật đã cập nhật, file đã sửa, trạng thái biên dịch.

## Phân công và đồng bộ

Agent kỹ thuật giữ firmware/thu dữ liệu/thuật toán/tests và trạng thái kỹ thuật.
Agent báo cáo chỉnh `report/` trên nhánh riêng, không sửa firmware, thuật toán,
ngưỡng QC, raw hoặc dữ liệu đã ghi để làm kết quả đẹp hơn. Không tự merge vào main
hoặc nhánh kỹ thuật. Task này chưa tự tạo agent/nhánh báo cáo; mẫu đã nhận trong
phiên nhưng chưa nhập repo. Không dùng thông tin bìa/ví dụ làm thông tin sinh viên thật.

Để tìm tiến độ mới, fetch nhánh kỹ thuật và đọc các file ở đúng ref đó; nhánh báo cáo
không tự cập nhật khi nhánh kỹ thuật có commit mới. Ghi source SHA đã dùng vào từng
phiên bản báo cáo. Không cần chép toàn bộ lịch sử chat để tiếp tục.

Raw trong `data/` bị Git bỏ qua. Repo có công cụ và biên bản tổng hợp, chưa đủ mọi
bộ đo gốc để agent mới tự phân tích lại. Cần biểu đồ đo mới thì xin đúng bộ file
riêng; không nhúng liên kết ChatGPT riêng, ID file, boot/session hoặc raw vào Git.
Tài liệu kế hoạch/draft cũ chỉ dùng cho định hướng, không thay trạng thái hiện hành.
