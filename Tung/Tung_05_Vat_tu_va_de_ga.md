# Tung — vật tư và đế gá

Cập nhật 13/12/2026. Đã có8 module BMI270 hỗ trợ SPI, ESP32-S3 N16R8 và fomex;
dây AWG đang chờ. Đây là tình trạng vật tư, chưa là kết quả kiểm hệ8.
Bạn xác nhận có Dupont, đồng hồ và header đã hàn; nhãn chân trùng ảnh đã gửi.
Bạn báo đo được 3,3 V trên cả tám BMI270, đã đặt ống co nhiệt và đã hàn header đực.
Bạn đã đặt vật tư cho bó dây; chưa xác nhận đã nhận hàng. Tiếp tục thử N0 bằng
Dupont sẵn có theo [Tung_06](Tung_06_Test_tung_module_SPI.md). Chưa có kết quả SPI hoặc đế mẫu.

## Dây

| Dùng cho | Lựa chọn |
|---|---|
| Nguồn3,3V | 26AWG đỏ |
| GND | 26AWG đen |
| SCK/MOSI/MISO và CS riêng | 28 AWG trắng; có thể dùng 26 AWG nhiều sợi nếu cos và vỏ vừa dây |

Giấy/băng màu để nhìn nhanh, nhưng phải có **chữ ở hai đầu**. Ví dụ nhánh moduleN3:
`N3-CLK`, `N3-MOSI`, `N3-MISO`, `N3-CS`; đầu CS về ESP32 ghi `CS3`.
Bọc băng trong ngoài giấy để chống bong; kiểm thông mạch trước khi cấp nguồn.
Chiều dài dây/GPIO sẽ chốt theo cách lắp thật, chưa có sơ đồ cuối ở file này.

## Đầu cắm và danh sách mua

Giữ header đực trên bo. Gài **cos cái phù hợp dây 26/28 AWG** vào vỏ Dupont
một hàng: **2P cho VCC/GND**, **5P cho MISO/MOSI/SCK/CS**, để khoang **INT1 trống**
(không cos, không dây). Kiểm bước chân 2,54 mm, thử cắm hai vỏ sát nhau trên N0
khi chưa cấp điện. Đánh dấu VCC và MISO để tránh cắm ngược. Không có kìm thì
chọn đuôi cos cái bấm sẵn cùng hệ vỏ, hàn nối dây và bọc co.

Bó dây đi dọc N0 → N1 → … → N7. Năm đường chung (3V3/GND/SCK/MOSI/MISO) rẽ chữ T
ngắn vào từng module. Mỗi chân chỉ cắm một đầu cái. CS mỗi node đi riêng từ ESP32
trong cùng bó và dừng ở node đó. Thử hai node trước khi làm cả tám.

- Nếu chưa đặt: dây mềm nhiều sợi 26 AWG đỏ/đen và 28 AWG trắng. Số mét tính sau.
- 10 vỏ 2P + 10 vỏ 5P (mỗi loại 8 dùng, 2 dự phòng), 15–20 vỏ 1P cho đầu ESP32
  có header đực. Vẫn khoảng 70–80 cos cái (hoặc một bịch 100). Nếu dùng đuôi
  bấm sẵn thì thay cos rời, không mua cả hai.
- Thiếu món nào mới mua/mượn món đó: kìm tuốt/bấm, mỏ hàn/thiếc/flux, dây rút nhỏ và nhãn.
- Ống co nhiệt đã đặt; không cần mua lại, không cần bo chia, header đực hoặc nguồn riêng.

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
