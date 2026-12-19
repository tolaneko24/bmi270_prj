# Tung — hiện tại và bước tiếp

**Mốc mới:** đã kiểm TX buffer:24.038 mẫu,98,97–101,54 lượt/s/node,
gap ≤13,297 ms,không CRC/seq lỗi. Bài timing trên bo trắng đã đạt phạm vi pilot 30 s.
Bước hiện hành [Tung_15](Tung_15_Tach_node_va_kiem_day_cuoi.md): tách module,
làm đế/dây cuối, giữ firmwaređã đo để kiểm nguồn và đường truyền. Chưa bias/căn hướng.

**Làm ngay:** [Tung_14 — thử bộ đệm truyền UART](Tung_14_Thu_TX_buffer_UART.md).
Hai lượt trước đã đối chiếu và đủ file. Chờ gửi UART chiếm gần46,4%thời gian;
code mới chỉ thêm bộ đệmTX2048 byte. Chưa có kết quả đo cải thiện.
Giữ bo trắng, dây và baud; thu một lượt profiling mới, chưa bias/gắn dải.

**Bước hiện hành:** [Tung_13 — hai lượt control/profiling](Tung_13_Do_thoi_gian_SPI_UART.md).
Đã chuẩn bị mã và kiểm host 158 tests; chưa có dữ liệu đo mới.
Giữ bo trắng/dây, nạp bản mới, làm theo lệnh và gửi ZIP. Không cần kiểm lại
từng module, chưa chuyển sang INT1 hoặc đổi baud.

**Quyết định cập nhật của người dùng:** mạch tự thiết kế chưa debug nên hiện
không sử dụng được; dùng ESP32-S3 DevKit và module BMI270 cho bản demo. Mạch
riêng để phát triển sau, người dùng tự trao đổi với GVHD, không đặt việc đó
thành điều kiện chặn tiến độ hiện tại. Hệ hiện tại không có từ kế; từ kế và
ứng dụng điện thoại để mở rộng. Giữ chuyển EKF lên ESP32 ở cuối lộ trình sau
khi bản PC chạy đúng với tám node thật; chưa có triển khai hoặc đo tài nguyên MCU.

**Tiếp theo:** [Tung_12 — bàn giao và bước kỹ thuật kế](Tung_12_Ban_giao_buoc_tiep.md).

**Còn một tuần:** đọc [Tung_10 — checklist và lịch](Tung_10_Checklist_7_ngay_cuoi.md)
và [Tung_11 — spec có số](Tung_11_Spec_he_thong.md). Bắt đầu báo cáo ngay;
bước kỹ thuật hiện hành vẫn là chẩn đoán nhịpSPI/poll/UART.

**Mốc mới:** đã thu đủ tám node, ba file khớp 21.946 mẫu trong khoảng 30 giây.
Đạt bài thu/truyền ban đầu. Nhịp đọc chưa đều (89–93 lượt/s, gap tới 26 ms).
Bước tiếp hiện hành: mình chuẩn bị kiểm thời gian đọc SPI/gửi UART để tìm nút
thắt; bạn giữ nguyên dây và file gốc, chưa cần đo lại hoặc hiệu chỉnh bias.

Cập nhật 19/12/2026.

## Hiện có gì?

- ESP32-S3 DevKit N16R8, đủ **8 BMI270 hỗ trợ SPI**, bìa **fomex**.
- Bạn đã gắn đủ tám module và gửi log **8/8 CS khởi tạo OK**.
- Một cảm biến I²C đã chạy và có dữ liệu kiểm; logger CRC và xem góc live đã có.
- EKF offline, so sánh ba bộ lọc và dựng đường cong từ dữ liệu **mô phỏng** đã có.
- Bạn đo 3V3–GND và không thấy sụt áp lúc probe; **chưa đo khi thu liên tục**.
- **N0…N7 đạt kiểm chức năng khi thử riêng trên SPI v2:** đủ 24 file, 0 lỗi đọc.
  Chỉ N7 ghi nhầm nhãn 3; gán theo thư mục và xác nhận của bạn.

## Việc làm theo thứ tự

| Bước | Kiểm điều gì? | Kết quả cần có |
|---|---|---|
| 1. Một SPI | Nguồn, dây, driver và từng module có hoạt động không? | Khởi tạo/config đúng, đọc được dữ liệu đúng đơn vị; kiểm lần lượt cả tám bằng cùng cách đấu |
| 2. Hai SPI | ESP32 có chọn đúng từng module qua CS không? | Tác động một module thì dữ liệu đúng node thay đổi, không bị sao chép sang node khác |
| 3. Tám SPI | Nguồn/bus/thu dữ liệu có chịu được toàn bộ hệ không? | Đủ tám node trong bộ file đo, có số lỗi và thời điểm đọc từng node |
| 4. Gá và căn hướng | Cảm biến có giữ chắc và cùng hệ tham chiếu không? | Đế ổn định, hướng gá/hướng chung và bảy khoảng cách được xác định thực tế |
| 5. Đo có mốc ngoài | Góc/đường cong sai lệch bao nhiêu? | So với tham chiếu đo độc lập, ghi giới hạn và độ không chắc chắn của mốc đó |
| 6. Chốt demo/báo cáo | Kết quả có chạy lại và giải thích được không? | Code, file gốc, hình/bảng và kết luận khớp nhau |

## Bạn làm được ngay

**Đã sửa lỗi Build TX ở bản tám node; pull và Upload lại, rồi chạy [bài thu 30 giây từ tám node](Tung_09_Thu_tam_node_SPI.md).** Cả bốn cặp
đã đạt đọc và bias tĩnh theo từng phiên; probe tám CS đã đạt. Giữ nguyên dây,
nạp đúng môi trường tám node và đo tĩnh. Sau khi có bộ file mới kiểm nhịp đọc,
lỗi và dữ liệu từng node; xoay riêng và bias tám node cùng phiên để sau.

Nếu làm dải mẫu: đánh dấu **6,5 cm giữa hai tâm liền kề**, từ N0 tới N7 là
**45,5 cm**, dải khoảng **50–55 cm**. Đây là kích thước để thử gá trên mô hình;
sau lắp đo lại bảy khoảng dọc dải, rồi mới nhập vào chương trình.

Xem [đối chiếu đề cương gốc](../docs/DOI_CHIEU_NGUON_VA_CHIEU_DAI.md) và [lộ trình](../docs/ROADMAP_2026_12.md).

