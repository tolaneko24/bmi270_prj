# Hỏi đáp đồ án BMI270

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
