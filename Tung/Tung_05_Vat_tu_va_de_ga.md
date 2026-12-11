# Tung — vật tư và đế gá

Cập nhật 12/12/2026. Đã có8 module BMI270 hỗ trợ SPI, ESP32-S3 N16R8 và fomex;
dây AWG đang chờ. Đây là tình trạng vật tư, chưa là kết quả kiểm hệ8.
Bạn xác nhận có Dupont, đồng hồ và header đã hàn; nhãn chân trùng ảnh đã gửi.
Chưa có xác nhận đã làm đế mẫu/kiểm điện. [Bài một SPI](Tung_06_Test_tung_module_SPI.md)
dùng Dupont trước, không phải chờ AWG hoặc cắt đủ tám đế mới bắt đầu.

## Dây

| Dùng cho | Lựa chọn |
|---|---|
| Nguồn3,3V | 26AWG đỏ |
| GND | 26AWG đen |
| SCK/MOSI/MISO và CS riêng | 28AWG **một màu trắng** |

Giấy/băng màu để nhìn nhanh, nhưng phải có **chữ ở hai đầu**. Ví dụ nhánh moduleN3:
`N3-CLK`, `N3-MOSI`, `N3-MISO`, `N3-CS`; đầu CS về ESP32 ghi `CS3`.
Bọc băng trong ngoài giấy để chống bong; kiểm thông mạch trước khi cấp nguồn.
Chiều dài dây/GPIO sẽ chốt theo cách lắp thật, chưa có sơ đồ cuối ở file này.

## Một đế fomex cần làm được gì?

- Giữ **một module** không xoay hoặc bập bênh trong đế.
- Có khoảng kê để chân hàn/đầu cắm không cấn xuống dưới; tránh che chỗ rút đầu dây.
- Có chỗ neo dây để dây không kéo nghiêng module.
- Cạnh nhẵn, ghi NodeID và hướng trục để lắp lại không bị ngược.

Làm **một mẫu theo bo thật**, kiểm cắm/rút, độ rơ và độ võng trên bàn/mô hình trước
khi cắt đủ tám. Chưa chốt độ dày/kích thước fomex. Chưa cần mua/in PETG.
Không ghép tám node vào một thanh dài cứng nếu mục đích là theo một bề mặt uốn.

## Miếng dán và Velcro

Miếng dán y tế không gel là phương án bạn đang cân nhắc; chưa có loại cụ thể được
kiểm. Nó giữ **đế trên da**, còn PCB phải được giữ chắc trong đế. Chọn đúng vật liệu
cho tiếp xúc da; “không gel” chưa nói được là một hay hai mặt keo.

Nếu một mặt keo, cần dán phủ qua cánh đế xuống hai bên. Velcro thuận tiện khi tháo
lắp trên mô hình/đai. Chưa khẳng định loại nào chắc hơn khi chưa thử đúng bộ gá/dây.
Gá trên da vẫn có thể đi theo chuyển động da, chưa tự cho hướng của xương bên dưới.

Khi cần mua/kiểm quy cách chi tiết: [BOM kỹ thuật](../docs/HARDWARE_BOM.md).
