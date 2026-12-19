# Tung — bàn giao và bước tiếp theo

**Cập nhật:** đã chuẩn bị code profiling và host 158 tests. Các dòng “chưa có
firmware profiling” bên dưới là trạng thái bàn giao trước khi làm.
Hiện làm theo [Tung_13](Tung_13_Do_thoi_gian_SPI_UART.md); chưa có run thật.

**Quyết định cập nhật của người dùng:** mạch tự thiết kế chưa debug nên hiện
không sử dụng được; dùng ESP32-S3 DevKit và module BMI270 cho bản demo. Mạch
riêng để phát triển sau, người dùng tự trao đổi với GVHD, không đặt việc đó
thành điều kiện chặn tiến độ hiện tại. Hệ hiện tại không có từ kế; từ kế và
ứng dụng điện thoại để mở rộng. Giữ chuyển EKF lên ESP32 ở cuối lộ trình sau
khi bản PC chạy đúng với tám node thật; chưa có triển khai hoặc đo tài nguyên MCU.

## Mình đang ở đâu?

Đã thu tám node thật và đối chiếu đủ ba file: 21.946 bản ghi trong khoảng
30 giây, không phát hiện lỗi CRC/sequence trong dữ liệu nhận. Nhịp đọc
89–93 lần/s/node, khoảng hở tới 26 ms. Chưa có EKF/live/curve từ tám SPI thật,
bias tám node cùng phiên hoặc phép đo tham chiếu hệ cuối.

## Công việc ngay tiếp theo

**Mục đích:** tìm thời gian đang mất ở đọc SPI, polling hay chờ gửi UART để
sửa có căn cứ. Không phải đo lại module có sống hay không.

- Agent chuẩn bị firmware có bộ đếm thời gian nhẹ, kiểm trên host, giữ nguyên
  sơ đồ chân, ODR/range và baud. Không in liên tục thêm log làm thay đổi phép đo.
- Sau khi có bản hoàn chỉnh, giao Tung lệnh pull/build/upload/capture đầy đủ
  cho Windows và thư mục đầu ra mới; thông báo lúc bắt đầu/đo/xong rõ ràng.
- Tung giữ tám module nằm yên, thu một lượt đối chứng và gửi đủ bộ file mới.
- Kết quả cần có: tốc độ/gap mỗi node và phần thời gian SPI/poll/UART, nguyên
  nhân có bằng chứng hoặc giả thuyết còn mở. Không đổi gate để làm PASS.

Hiện **chưa có firmware profiling mới**, bạn chưa cần nạp hoặc đo lại.

## Sau timing

1. Hoàn thiện gá/nhãn/bảy khoảng cách; kiểm nguồn trong run và đúng vị trí từng node.
2. Bias/verify tám node cùng phiên; căn hướng gá và heading tương đối chung.
3. SPI8 thật → tám bộ EKF trên PC → curve offline → live.
4. Đo có mốc, so complementary/EKF, chốt demo/báo cáo.
5. Cuối cùng profile và đánh giá chuyển EKF lên ESP32 nếu còn thời gian;
   giữ bản PC đã kiểm làm mốc đối chiếu, không bỏ yêu cầu Kalman.

Báo cáo viết song song theo mẫu từ bây giờ.

## Dán khi mở chat kỹ thuật mới

> Tiếp tục repo tolaneko24/bmi270_prj, nhánh feat/b5-0-spi-one.
> Đọc AGENTS.md, docs/STATUS.md và docs/NEXT_TIMING_HANDOFF.md ở HEAD.
> Chuẩn bị bài đo timing SPI/poll/UART, không kiểm lại từ đầu.
> Phần cứng demo dùng DevKit + 8 BMI270 SPI; PCB riêng chưa debug, để sau.
> Không có từ kế, điện thoại để sau; EKF trên PC trước, MCU là bước cuối.
> Giao full code qua Git, câu lệnh Windows đầy đủ, mục đích/kết quả mong muốn
> ngắn gọn; ghi rõ đã làm/chưa làm và tự cập nhật bằng chứng.
