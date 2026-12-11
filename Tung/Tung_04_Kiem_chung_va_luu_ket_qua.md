# Tung — kết quả dựa vào đâu, lưu những gì?

**Quy tắc tiến độ:** mình mới giao/hướng dẫn bước nào mà bạn chưa gửi report/file
hoặc xác nhận đã làm thì bước đó là **chưa thực hiện**. Mình chạy test phần mềm
không có nghĩa bạn đã đo mạch; bạn xác nhận đã thao tác cũng chưa thay kiểm file độc lập.

## Có cần một tiêu chuẩn bắt buộc không?

**Không bắt buộc có tiêu chuẩn IEEE cho mọi chỉ số. Cần căn cứ độc lập để kiểm kết quả.**
Không tự đặt “sai dưới một mức mình chọn” rồi kết luận hệ chính xác. Khi chưa có
yêu cầu chấp nhận được xác lập, vẫn có thể báo sai lệch đo được, điều kiện và giới hạn.

| Muốn kiểm | Dùng căn cứ nào? |
|---|---|
| Đọc/chuyển đơn vị đúng không | Datasheet/API hãng, đối chiếu cấu hình đọc lại từ cảm biến |
| Thuật toán tính đúng không | Quỹ đạo mô phỏng tính độc lập, kiểm công thức; đây là kiểm phần mềm |
| Góc đo thật đúng đến đâu | Dụng cụ góc hoặc gá hình học có số đo độc lập và độ không chắc chắn được ghi rõ |
| Đường cong thật đúng đến đâu | Vị trí nút đo riêng trên mô hình tham chiếu, cùng hệ trục và cùng điểm vật lý |

Không dùng accel của chính IMU làm “góc chuẩn” cho EKF cũng đang dùng accel đó.
Không lấy curve do chính thuật toán tạo ra làm chuẩn của phép đo thật.

**Độ không chắc chắn của tham chiếu** là mức chưa biết chính xác của mốc dùng để so:
thước có độ phân giải hữu hạn, đặt điểm có thể lệch, gá có thể võng. Nó cũng cần được
đánh giá. Vẽ một góc trên giấy hoặc đọc một dụng cụ chưa kiểm không tự tạo ra chuẩn hoàn hảo.

Chỉ có tham chiếu trong mặt phẳng thì mới chấm trong mặt phẳng. Chấm độ đúng3D cần
tham chiếu không đồng phẳng được đo riêng. Chưa có mốc yaw ngoài thì chưa chấm yaw tuyệt đối.

CRC đúng, hình mượt, số gần nhau hoặc test phần mềm đạt đều hữu ích, nhưng không
thay cho phép so độ đúng với tham chiếu. Các bài không đạt vẫn phải được giữ lại.

## Cần giữ những file nào?

Với **pilot một SPI B5.0** mới, giữ cùng thư mục `serial.txt`, `samples.csv`,
`report.json` và ghi điện áp/ghi chú thao tác; xem [file06](Tung_06_Test_tung_module_SPI.md).
Pilot này ASCII không CRC, format khác bài I²C dưới đây, chưa chấm accuracy/bias.

Với một lượt ghi CRC hoàn chỉnh hiện tại, giữ **cùng nhau, cùng tên gốc**:

| File | Vai trò |
|---|---|
| `.csv` | Dữ liệu dạng bảng để đọc/xử lý |
| `.serial.bin` | Luồng byte gốc nhận từ mạch |
| `.events.jsonl` | Các sự kiện khởi tạo, bias, bắt đầu/kết thúc/lỗi |
| `.metadata.json` | Cấu hình, bias, thông tin phiên và kết quả kiểm |

HTML/PNG/góc đã tính là kết quả xử lý thêm; giữ cả các file đó khi phân tích. Không
sửa file gốc để làm số đẹp hơn. Lượt mới dùng tên/thư mục mới; khi đụng mạch, rơi bo
hoặc thao tác nhầm thì ghi chú để phân tích đúng hoàn cảnh.

Raw trong `data/` hiện bị Git bỏ qua: **push code không tự sao lưu dữ liệu đo**.
Bạn giữ một bản sao riêng ngoài thư mục làm việc. File đo lỗi/reset/đứt USB vẫn giữ,
nhưng không coi là lượt hoàn chỉnh. Các lệnh chấm dữ liệu SPI8 sẽ được cập nhật riêng;
chưa dùng nguyên bộ chấm một I²C để tuyên bố hệ8 đã đạt.

Nguồn và cách đánh giá chi tiết khi cần: [hồ sơ kiểm chứng](../docs/VALIDATION_REFERENCE_POLICY.md).
