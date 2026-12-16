# 02 — Chân SPI, polling và ngắt

## MISO, MOSI, SCK và CS đi đâu?

Cắm vào hàng chính BMI270: `ADD/MISO → GPIO10`, `SDA/MOSI → GPIO11`,
`SCL/SCLK → GPIO12`. Các node dùng chung ba dây này. Mỗi node có CS riêng;
đối chiếu [bảng GPIO theo cặp](../Tung_07_Test_bon_cap_SPI.md).

## Có INT1 và không có INT1 khác nhau ở đâu?

- **Polling:** ESP32 chủ động đọc thanh ghi STATUS qua SPI để biết node đã sẵn sàng.
- **INT1:** node báo có mẫu mới. ESP32 có thể ghi lúc nhận ngắt và lúc bắt đầu đọc SPI
  để tách thời gian chờ đọc. Không chèn `delay()`; đọc khi bus rảnh và tác vụ đọc
  được chạy. Dùng ngắt không tự làm tám node lấy mẫu cùng lúc.

Đồ án dùng polling trước. Nếu phép đo cho thấy polling là điểm nghẽn, mới thử INT1.
Chừa chân INT1 dễ tiếp cận, chưa cần kéo dây. INT2 là chân ngắt thứ hai có thể cấu
hình, chẳng hạn báo khi FIFO đạt ngưỡng.
[Nguồn: Bosch, bảng ngắt BMI270](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf#page=112).

## SCX/SDX ở hàng phụ có dùng cho từ kế không?

Có thể dùng AUX để nối từ kế ngoài như BMM150. Mô tả module V1.3 gọi cặp
clock/data ở hàng phụ là SCX/SDX; Bosch gọi cặp AUX trên chip là ASCx/ASDx.
Nhãn module và tên chân IC cần phân biệt. Cách đấu hiện tại dùng SPI chính,
để trống cả hàng phụ SCX/SDX/INT2.
[Nguồn: Bosch, sơ đồ AUX](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf#page=138).

## BMI270 mua rẻ có hoạt động đúng nguyên lý không?

Xem dữ liệu trước, đừng kết luận theo giá. Đặt yên trên bàn thì độ lớn accel
gần 1 g và tốc độ quay sau bù gần 0 °/s. Khi xoay, gyro phải phản ứng. Cặp N0+N2
đã cho thấy các dấu hiệu đó trong [phiên dd9775df](../../docs/evidence/B5_1_SPI_PAIR_02_MOTION_REVIEW.md).
Khi hai module gắn chung một bo và xoay cả bo, độ lớn tốc độ quay gần nhau là
mong đợi. Hai module chưa được xoay riêng; trạng thái `review` theo tiêu chí
xoay riêng không phải là dấu hiệu hỏng cảm biến.
Mã chip 0x24 và đọc được mẫu là bằng chứng hoạt động tương thích ở phép thử này,
không xác thực chính hãng hay độ chính xác. Muốn kiểm độ đúng cần mốc độc lập,
chẳng hạn góc đã biết; muốn kiểm đọc đúng riêng từng node thì chỉ xoay một module,
giữ module còn lại đứng yên.
