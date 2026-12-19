# Tung — tách tám node và kiểm dây/gá cuối

## Mình làm đến đâu?

Đã đối chiếu run TX buffer: đủ 24.038 records,98,97–101,54 reads/s/node,
gap lớn nhất13,297 ms,không CRC/seq lỗi. Chốt tối ưu UART trên bo trắng.
Bước này thay cơ khí/dây, giữ firmware để nhận biết ảnh hưởng dây mới.

Mục đích: tám module ở các vị trí riêng, giữ chắc, đúng nhãn/trục và vẫn đọc
ổn trên dây thực. Chưa cần gắn lên người hoặc lấybias.

## Làm đế và bố trí

1. Ghi nhãn N0…N7 trên module và đầuCS trước khi tháo. Rút USB trước khi đổi dây.
2. Làm thử một đế fomex theo PCB thực: kê/cách điện mặt dưới và chân hàn,
   cố định không xoay, có điểm neo dây để lực kéo không dồn lên header/mối hàn.
   Khi vừa chắc mới làm đủ 8 đế; không cần chờ bo PCB tự thiết kế.
3. Bố trí tám đế trên dải/mô hình có thể uốn. Ban đầu trải thẳng, các module
   cùng chiều như nhau; đánh dấu +X,+Y theo đúng trục module đã xác định.
   Chưa nhập hướng tiếp tuyến vào code trước khi chốt mapping/calibration.
4. Kích thước dự kiến6,5cm/tâm,45,5cm từ tâm N0 tới N7 chỉ là gợi ý lắp.
   Đo lại bảy khoảng tâm thực sau khi gá; không coi giá trị gợi ý là số đo.
   Để dây có độ chùng khi uốn, cách điện từng mối nối và giữ nhãn đọc được.
5. Không đấu INT1/INT2/SCX/SDX trong bước này.

## Giữ nguyên sơ đồ

Nguồn song song3V3/GND chung, MISO10/MOSI11/SCK12 chung. Tuyến dây có thể đi
dọc N0→N7 nhưng mỗi node có CS riêng; không nối CS cùng nhau hay mắc nguồn nối tiếp.

| Node | N0 | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPIO CS |4|8|6|7|15|16|17|18|

Vỏ2P cho VCC/GND; vỏ5P theo nhóm MISO/MOSI/SCK/CS/INT1, khoang INT1 để trống.
Đối chiếu chữ in trên module trước khi cắm, không suy chiều vỏ từ màu dây.
Không phải một ESP32 cho mỗi node: hệ vẫn một DevKit và tám BMI270.

## Kiểm đầu tiên sau khi chuyển

Không cần nạp lại: giữ firmwareTXbuffer vừa đo,baud 250000.
Đóng Serial Monitor, từ thư mục repo chạy một lượt tĩnh30 s:

```powershell
py .\capture_spi_eight.py --port COM5 --profile --out .\data\spi8_harness_static_01
```

Khi DANG GHI, không chạm/uốn. Chờ SAVED. Mỗi node được init và readback trước/sau
trong bài này; không gửi PROBE,ALL vào firmwareeight vì đó là lệnh của bài pair.
Nếu FAIL, giữfile; node/bước lỗi giúp khoanh vùng dây, chưa kết luận cảm biến hỏng.

Đo DC tại VCC/GND của module xa nhất trước/trong một run. Có thể kê que đo ổn định
trước khi chạy, tránh làm xêdịch dây trong thời gian lấy số. Ghi giá trịV thật
và node đo, không chỉ “không sụt”. Đồng hồDC không đo được hết xung nguồn.
Sau đó mới làm thử tác động riêng từng node trong một bài có thông báopha,
chưa dùng lượt tĩnh này để nhận đã kiểm mappingvị trí.

```powershell
Compress-Archive -Path .\data\spi8_harness_static_01 -DestinationPath .\data\spi8_harness_static_01.zip
```

Gửi ZIP+ảnh rõbố trí/nhãn và bảy khoảng cách tâm+giá trị nguồn đã đo.
Nếu tên đã có, đổi01→02. Ảnh/số đo này để chốt hình học/mapping/nguồn,
không yêu cầu bạn gửi lại nguồn/lịch sử đã có.

Kết quả mong muốn: đủ tám node,không CRC/seq lỗi, nhịp/gap không xấu đáng kể so
với bo trắng và không có nguồn tụt/reset. Mọi sai khác vẫn phải đối chiếu file,
không tự tick PASS theo cảm giác. Giữ cả bộ không đạt nếu có.

## Phần sau, chưa thực hiện

Nghiệm thu60 s/10 phút vẫn chờ công cụ hỗ trợ đúng thời lượng; script hiện cố định30 s,
không tự thêm --seconds. Tiếp đó kiểm node/vị trí, bias/verify tám node cùng phiên,
căn hướng chung, EKF/curve/live. N5 norm khoảng0,9848g sẽ đánh giá offset/scale,
không tự sửa raw để ép 1 g.

Chỉ hướng dẫn không phải bằng chứng đã tách/gá/đo; chờ ảnh/số đo và file thật.
