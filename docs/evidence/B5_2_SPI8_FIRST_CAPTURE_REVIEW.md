# B5.2 — đối chiếu lần thu tám BMI270 SPI đầu tiên

Ngày kiểm: 19/12/2026. Raw gốc giữ ngoài Git. Kết luận: **đạt kiểm thu/truyền
pilot; cần cải thiện nhịp đọc trước khi nghiệm thu 100 Hz**.

## Nguồn và cách kiểm

Ba tệp người dùng gửi: report(20261218-172230).json, samples(20261218-172230).csv
và serial.bin. Không suy ngày đo từ tên file hoặc timezone máy. Nguồn firmware
tham chiếu: B5.2 ở b4f7f45; người dùng nói đã tự sửa theo Reason::TX thay vì
TX_ERROR. Không có source/binary hash của bo, nên không xác nhận bo chạy nguyên
commit đó. Wire schema SPI8 v1 được kiểm trực tiếp.

| Tệp | Byte | SHA256 |
|---|---:|---|
| report JSON | 3851 | 71501dd0f51c204b3636deb8b05dea2c4d3105b5197e0d5894db59df40086732 |
| samples CSV | 1020776 | 130b8360e53d6e1656369b87fb0e622d2f716c078b52204de78741b8d30c7ee7 |
| serial.bin | 508178 | feed86a402c6478dd7e5d0e88cc953a02432b35f06628a80e50fa51ef88687ac |

Đọc lại mọi khung COBS, kiểm CRC32/header/nonce nhất quán/sequence/type/độ dài;
START và END ở đúng biên; đếm theo node và so từng số nguyên CSV với bản giải
mã binary. Tính lại thống kê node, đối chiếu report (số thực dung sai 1e-12
do cách cộng số thực, không đổi ngưỡng đo). Không fit hoặc bù bias trên đoạn chấm.

## Kết quả

- 2.564 packet, gồm START, 2.562 batch và END; tổng 21.946 bản ghi đúng CSV.
- Không CRC sai, không thiếu/đảo packet seq hoặc node read seq trong file nhận;
  END duration, bộ đếm của cả tám khớp; 30,006652 s.
- Không rail int16, không delta counter bằng 0. Đây không chứng minh không
  bỏ lỡ mẫu ADC nội bộ hoặc timestamp ADC đồng bộ.
- Tất cả qua các gate pilot đang có, gồm dải tốc độ đọc 80–120/s.
  Dải này là kiểm sàng lọc kỹ thuật, không phải chuẩn Bosch/IEEE hoặc nghiệm thu 100 Hz.

| Node | Bản ghi | Lượt đọc/s | Gap lớn nhất ms | Gap >15 ms | Tỷ lệ gap >15 ms |
|---|---:|---:|---:|---:|---:|
| N0 | 2792 | 93.06 | 25.000 | 544 | 19.49% |
| N1 | 2732 | 91.07 | 25.967 | 615 | 22.52% |
| N2 | 2789 | 92.95 | 26.000 | 557 | 19.98% |
| N3 | 2737 | 91.24 | 26.000 | 609 | 22.26% |
| N4 | 2709 | 90.30 | 25.966 | 611 | 22.56% |
| N5 | 2741 | 91.35 | 26.000 | 617 | 22.52% |
| N6 | 2684 | 89.47 | 25.273 | 793 | 29.56% |
| N7 | 2762 | 92.23 | 24.988 | 655 | 23.72% |

Norm accel trung bình 0,98429–1,00985 g, SD theo thời gian 0,00104–0,00119 g.
Gyro SD khoảng 0,0394–0,0557 °/s; đây là thống kê mô tả đoạn dữ liệu nhận,
không phải noise density hãng hoặc chứng nhận độ chính xác. N5 có norm thấp
hơn 1 g khoảng 1,57%; cần giữ để đánh giá bias/scale sau, không đổi số để ép 1 g.

## Giới hạn và bước kế

Nhịp đọc chưa đều: khoảng 19,49–29,56% gap >15 ms tùy node. Với ODR cấu hình
100 Hz, không dùng report complete để nhận đã lấy đủ 100 mẫu ADC/s. Chưa định
lượng mất mẫu ADC, độ lệch sampling giữa chip hoặc lý do từng khoảng hở.

Bước kế là đo thời gian phần đọc SPI, polling và chờ gửi UART để xác định
nút thắt; sửa có đối chứng với lượt này, giữ baud/pinout/gate hiện có trừ khi
có lý do. Chưa đủ căn cứ chuyển sang INT1. Chưa có kết quả firmware tối ưu.
Sau đó mới bias/verify theo phiên tám node, kiểm tác động riêng/xác nhận vị trí,
căn gá/hướng chung và ghép EKF/curve. Chưa có độ đúng góc/đường cong, nguồn đo
trong lượt capture hoặc nghiệm thu dây cuối.
