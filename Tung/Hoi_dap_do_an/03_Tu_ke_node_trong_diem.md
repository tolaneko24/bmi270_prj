# 25/12/2026 — So sánh từ kế tại các node trọng điểm

**Phạm vi:** người dùng hỏi khả năng thử thêm từ kế; đây là đề xuất mở rộng, chưa chốt mua, chưa gắn, chưa sửa firmware hoặc bộ lọc, chưa có kết quả đo. Baseline đồ án vẫn 8 BMI270 6 trục qua SPI và MEKF trên PC; không đổi điều kiện nghiệm thu.

## Lợi ích và giới hạn

BMI270 đo lực riêng và vận tốc góc. Trọng lực cho hai thành phần hướng (tilt), nhưng quay về phía khác quanh phương trọng lực không đổi quan sát trọng lực. Từ kế 3 trục đo vector từ trường; nếu trường ổn định, được hiệu chỉnh và không song song trọng lực, có thêm quan sát heading. Heading từ trường không mặc định là hướng Bắc thật; với đồ án có thể dùng vector trường tham chiếu địa phương trong hệ tọa độ buổi đo.

Khi tiếp tuyến dải nằm gần đứng, một sai lệch heading quanh trọng lực ít đổi tiếp tuyến; khi dải nghiêng/uốn theo hướng khác trong không gian, heading sai có thể làm mặt phẳng uốn và đường cong 3D sai. Từ kế không đo trực tiếp vị trí, khoảng cách, độ cong, hay độ trượt da.

| Cấu hình | Lợi ích | Giới hạn |
|---|---|---|
| 0 từ kế | Giữ toàn bộ bản SPI 6 trục; ít dây, ít nhiễu từ, chuẩn ban đầu tương đối | Heading từng node còn trôi |
| 1 tại khung chậu (ví dụ N7 nếu N7 là S2) | Quan sát heading của node gốc khung chậu; một bài thử nhỏ | Không sửa riêng bias/yaw của 7 node còn lại |
| 2 tại hai đầu (ví dụ N0, N7) | Quan sát heading tương đối hai đầu nếu cùng trường đáng tin | Vẫn thiếu heading trực tiếp ở 6 node giữa |
| 3 tại đầu, giữa, khung chậu (ví dụ N0, N3, N7, nếu N0→N7 là C7→S2) | Thêm mốc heading ở ba vùng; thích hợp thử đối chứng theo đoạn | 5 node còn lại vẫn 6 trục; lan truyền/nội suy cần mô hình ràng buộc, kiểm chứng khi xoắn; không tự chặn yaw drift độc lập |
| 8 | Có khả năng quan sát heading riêng cho mọi node khi trường hợp lệ | Chi phí, dây, dữ liệu, hiệu chỉnh, xử lý nhiễu từ nhiều nhất |

N0/N3/N7 là gợi ý phủ đầu–giữa–cuối, không phải các vị trí tối ưu đã được chứng minh. Không thay vị trí giải phẫu hoặc khoảng cách của hệ chỉ để thêm mag.

## Phương án phần cứng có thể thử

BMM150 breakout là ứng viên có ví dụ chính hãng với BMI270. Datasheet BMI270 mô tả AUX I²C master độc lập giao tiếp SPI chính. Trên module V1.3, kiểm tra nhãn SCX (clock AUX) và SDX (data AUX), mức logic VDDIO, nguồn module, pull-up và địa chỉ; không hàn khi đang cấp nguồn. Từ kế đặt cố định tương đối với BMI270, tránh nguồn dòng lớn, vật sắt, nam châm và dây có dòng điện. Hoặc thử một breakout vào bus I²C ESP32 riêng trước; nhiều từ kế trùng địa chỉ cần AUX riêng/địa chỉ cấu hình/mux. Không nối tùy ý một I²C phụ vào bus SPI đang chạy. Cần xác nhận đúng breakout/schematic trước khi chốt dây. BMM350 bare chip yêu cầu VDD 1,72–1,98 V, không dùng 3,3 V trực tiếp cho VDD nếu không có bộ điều áp phù hợp.

## Đề xuất thứ tự

1. Hoàn thành baseline tám BMI270 SPI trên dải thật, kiểm ổn định nguồn/nhịp, bias, căn hướng và hình dạng. Giữ bản này để đối chứng.
2. Thử 1 BMM150 tại node khung chậu trên bàn; đọc từ trường ba trục, đo tĩnh, xoay có mốc góc ngoài, đánh giá độ lặp và nhiễu khi đặt gần vật kim loại hoặc khi hệ hoạt động.
3. Hiệu chỉnh offset hard-iron, biến dạng soft-iron và phép quay từ hệ trục mag sang BMI270 khi đã gá; dùng dữ liệu riêng kiểm chứng. Bộ lọc thêm quan sát vector từ trường địa phương (hoặc heading) và phát hiện nhiễu qua norm/innovation, có thể bỏ cập nhật mag và quay về 6 trục. Norm hợp lệ không tự đảm bảo hướng đúng. Cấu hình/tần số mag, độ trễ, timestamp, payload và gate cần thiết kế/test riêng; không chỉ cộng/trừ yaw trung bình hoặc đưa mag thẳng vào MEKF 6 trục hiện hành.
4. Nếu test một mag tốt, cân nhắc ba node; đánh giá đối chứng cùng quỹ đạo với baseline, đo yaw drift và RMSE góc/điểm so với mốc độc lập (không dùng từ kế làm truth để tự chấm). Chỉ thử thêm 8 mag nếu cần thiết. Không đưa heading anchor sang các node thiếu mag nếu chưa có mô hình và thử kiểm chứng.
5. Gần hạn nộp: nếu chưa đủ thời gian, giữ phần này ở hướng phát triển, không ghi đã triển khai.

Nguồn kiểm tra:
- Bosch BMI270 datasheet, mục 6.1, hình giao tiếp AUX và BMM150: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.PDF
- Bosch SensorAPI ví dụ AUX BMM150: https://github.com/boschsensortec/BMI270_SensorAPI/blob/master/bmi270_examples/aux_fifo_watermark_header_mode/aux_fifo_watermark_header_mode.c
- Bosch BMM150 datasheet: https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmm150-ds001.pdf
- Bosch BMM350 thông số: https://www.bosch-sensortec.com/en/products/motion-sensors/magnetometers/bmm350
- Dynamic Magnetometer Calibration and Alignment to Inertial Sensors by Kalman Filtering, IEEE (2017): https://ieeexplore.ieee.org/abstract/document/7866868
