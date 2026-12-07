# Làm việc trong dự án Tung

## Bắt đầu

Đọc README.md → docs/STATUS.md → docs/KNOWN_ISSUES.md → các mục liên quan trong
docs/TEST_LOG.md. Chỉ mở docs/archive khi cần chi tiết lịch sử.
STATUS là bàn giao hiện hành trong repo; các tệp archive giữ trạng thái tại lúc lưu,
không được dùng dòng “chưa làm” cũ để phủ định bằng chứng mới.

## Phạm vi đã chốt

- Hệ cuối: 8 BMI270 thật qua SPI + ESP32-S3 N16R8, đường cong3D bề mặt.
- Hiện có một I²C N0, bảy OFFLINE. Chưa phần cứng SPI, pinout/GPIO SPI chưa chốt.
- B4.4 V2 phiên thường đã được kiểm độc lập. B4.5.1 Ctrl+C đã kiểm đủ4file:
  cancelled/operator_interrupt,271frame/2,72884s,98byte EOFfragment được giữ riêng.
  B4.5.2 reset đã kiểm: giữ2379frame/24,052859s, phát hiện READY/boot mới,
  CSVkhôngghépboot;93COBSreject ởbiênreset. B4.5.3 mấtUSB đã kiểm: serialexception,
  giữ5742frame/58,059849s,64byteEOFfragment. Phiên chạy lại B4.5.4 là bước kế;
  STOPackCtrl+C/stale-timeout thực/reliability dài hạn vẫn chưa kiểm.
- Quaternions baseline Hamilton[w,x,y,z], sensor→world; W+Z lên. Sensor orientation
  không tự cho vị trí; cần heading/mounting/common frame và khoảng cách.
- Bo gá hình chữ nhật: khi bài đo cần H/L, hỏi lại H, L, trục quay và mốc kê thực tế.
  Không tự lấy lại 16,2/10,8/5,8/5,9cm cho phép đo mới. Bài CRC không cần H/L.

## Giữ tính tái lập

- Phân biệt reported / host-mock / dữ liệu thật đã kiểm độc lập; không biến simulation
  hoặc một sensor nhân bản thành hệ8thật. Không khẳng định internal ADC loss bằng seq.
- Bias lấy theo node/phiên, verify bằng đoạn mới, không fit lại trên đoạn chấm để ép0.
- Không thay metadata/kích thước của bản ghi cũ để làm kết quả gần chuẩn hơn.
- Giữ raw binary và các tệp gốc bất biến. Lưu raw ở data/hoặc nguồn ngoài; commit báo cáo,
  hash và vị trí bằng chứng. Không đưa dữ liệu lớn vào Git bằng git add -f để bỏ qua ignore.
- Source Bosch trong lib giữ nguyên cùng giấy phép/hash. Mọi thay đổi dependency,
  platform, config hoặc format cần có lý do và ghi vào docs.
- Chưa có EKF; baseline quaternion và viewer nằm ở lịch sử nguồn trước. Nếu cần đưa
  chúng vào repo, truy lại source bundle được ghi trong archive, không tuyên bố đã có sẵn.

## Thực hiện và báo kết quả

- Giải thích mục đích, thao tác, kết quả mong muốn trước bước đo; cuối bước giải đáp.
- Nếu giao code sửa cho người dùng, giao full project/chỉ rõ branch và commit dùng,
  không yêu cầu chắp vài dòng vào nhiều ZIP không rõ nguồn.
- Không yêu cầu đo lại X/Y đã đạt sơ bộ nếu không có thay đổi hoặc câu hỏi kiểm chứng mới.
- Kiểm phù hợp thay đổi: `py -m unittest discover -s tests -v` cho codec/session/firmware
  logic. Bài dùng g++ chạy actual main với mocks, không phải ESP32 build/flash.
- Firmware thực dùng PlatformIO env esp32s3; runtime code trong repo khởi đầu được giữ
  byte-identical với V2 đã dùng. Host tests sau tổ chức không chứng minh flash mới.
- Ghi PASS/FAIL/skip và phạm vi. Không nới ngưỡng QC chỉ để PASS.
- Sau bằng chứng mới, cập nhật STATUS + TEST_LOG; lỗi mới thêm KNOWN_ISSUES, link dữ liệu/hash.

## Git

main giữ mốc có mức kiểm rõ ràng; sửa tính năng trên feat/... hoặc fix/....
Bước kế đề xuất feat/b4-5-recovery; SPI có nhánh riêng khi bắt đầu phần đó.
Không trộn thay đổi kiến trúc thư mục với sửa thuật toán mà không cần thiết.
Không sửa lại lịch sử/force push hoặc công bố repo khi người dùng chưa yêu cầu.
Chỉ commit/merge trong phạm vi được giao và mô tả đúng phần đã kiểm.

