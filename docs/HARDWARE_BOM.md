# BOM phụ trợ — 8 BMI270 SPI + ESP32-S3 N16R8

Cập nhật 09/12/2026. Đây là BOM chuẩn bị mua/lắp, **không phải xác nhận hệ 8 node đã chạy**.
Chiều dài dây và dải gá để chốt sau theo yêu cầu người dùng; không lấy 7×5 cm trong
mô phỏng hoặc H/L của bài kê góc cũ làm kích thước gá thật.

## Những gì đã chốt và đã biết

- Hiện có 1 BMI270 I²C + 1 ESP32-S3 DevKitC-1 N16R8 đang dùng.
- Người dùng đã đặt module cho hệ 8 SPI; chưa có xác nhận nhận hàng hoặc kiểm điện.
- Ảnh sản phẩm cho thấy bo xanh ghi **BMI270 V1.3**, hàng chính 7 chân và hàng phụ 3 chân.
- Chọn dây nguồn 26 AWG đỏ/đen; dây tín hiệu 28 AWG chỉ cần **2 màu vàng/trắng**.
  Đây là quy ước của dự án, không phải chuẩn màu bắt buộc của SPI.
- Chọn phương án cấp **3,3 V từ chân 3V3 của DevKit**, khi DevKit được cấp USB như hiện tại.
  Phải kiểm nguồn thực tế khi tăng 1 → 2 → 8 module; chưa coi là đã kiểm đủ tải.
- Header/Dupont dự kiến chuẩn 2,54 mm; cần đối chiếu bước chân thực tế trước khi đặt
  đầu liền hàng với số lượng lớn. Ảnh không cung cấp kích thước cơ khí chuẩn.

## Dây, vật tư và gá

| ID | Vật tư | Quy cách | Số lượng chuẩn bị | Trạng thái / mục đích |
|---|---|---|---|---|
| W01 | Dây nguồn | Silicone mềm, lõi đồng nhiều sợi, 26 AWG, đỏ | 1 lô/cuộn nhỏ | Chốt loại; số mét để sau |
| W02 | Dây GND | Silicone mềm, lõi đồng nhiều sợi, 26 AWG, đen | 1 lô/cuộn nhỏ | Chốt loại; số mét để sau |
| W03 | Dây tín hiệu | Silicone mềm, lõi đồng nhiều sợi, 28 AWG, vàng | 1 lô/cuộn nhỏ | SCK và MISO, bắt buộc nhãn phân biệt |
| W04 | Dây tín hiệu | Silicone mềm, lõi đồng nhiều sợi, 28 AWG, trắng | 1 lô/cuộn nhỏ | MOSI và CS0…CS7, bắt buộc nhãn phân biệt |
| P01 | Bo hàn phân phối | Bo đục lỗ hai mặt khoảng 7×9 cm | 1–2 bo | Dự trù; bố trí cụ thể chưa chốt |
| P02 | Ống co nhiệt | Bộ cỡ nhỏ khoảng 1,5–4 mm | 1 bộ | Cách điện từng mối hàn; chọn theo đường kính thực |
| P03 | Băng cách điện | Loại thường hoặc Kapton | 1 cuộn nếu chưa có | Che mặt dưới bo/chân hở |
| P04 | Dây rút nhỏ | Khoảng 2,5×100 mm | 1 túi nhỏ | Giữ dây, giảm lực kéo lên đầu cắm/mối hàn |
| P05 | Nhãn + bút không phai | Nhãn nhỏ hoặc co nhiệt có đánh dấu | 1 bộ | Tên tín hiệu ở hai đầu, NodeID, phía VCC |
| P06 | Velcro | Bề rộng khoảng 15–20 mm | Khoảng 1 m, dự trù | Tháo lắp gá/dây; chưa xác nhận độ chắc khi chuyển động |
| P07 | Đế gá module + dải nền uốn được, ít giãn | Theo kích thước module và mô hình thật | 8 đế + 1 dải | Chưa chốt kích thước; chưa cần đặt trước |
| P08 | Cáp USB có truyền dữ liệu | Đúng cổng DevKit hiện có | 1 sợi | Tận dụng cáp đang chạy ổn |

Độ dài một lô bán hàng 5 m/20 m không phải độ dài đường SPI được phép triển khai.
Chưa có số mét mua cuối cùng hoặc chiều dài bus đã được kiểm. Không cần mua thêm
hai màu tín hiệu chỉ để phân biệt chức năng; đánh nhãn ở cả hai đầu là bắt buộc.

## Quy ước màu và kết nối

| Đường điện | Màu | Nhãn |
|---|---|---|
| 3,3 V | Đỏ, 26 AWG | 3V3 |
| GND | Đen, 26 AWG | GND |
| SCK | Vàng, 28 AWG | CLK |
| MISO | Vàng, 28 AWG | MISO |
| MOSI | Trắng, 28 AWG | MOSI |
| CS riêng từng module | Trắng, 28 AWG | CS0…CS7 |

Mỗi đường điện vẫn là một sợi dẫn riêng. Với cách chọn node trực tiếp dự kiến,
có 3 đường SPI dùng chung (SCK/MOSI/MISO) và 8 đường CS riêng, không nối chung CS.
Bó dây thành cặp chỉ để sắp xếp gọn, không thay việc đánh nhãn hoặc kiểm chất lượng
tín hiệu. Quy hoạch GND, nhánh bus và tốc độ SPI sẽ chốt khi thiết kế harness.

## Header và đầu cắm — chọn phương án phù hợp

Trên module: hàn **header đực thẳng 1×7** vào hàng chính. Trên dây: dùng **đầu cái**
để cắm vào header đực. Đầu về DevKit đã có header đực cũng dùng đầu cái 1P, chọn
theo GPIO sẽ chốt. Chưa có bảng GPIO/CS được duyệt; không tự điền chân ESP32.

### A. Thử trên bàn / chưa có kìm bấm cos

| Vật tư | Số lượng dự trù | Ghi chú |
|---|---|---|
| Dupont cái–cái 2,54 mm ngắn 10–20 cm | 2 bó × 40 sợi, nếu chưa có | Dùng thử trên bàn với header đực |
| Dupont đực–cái | 1 bó × 40 sợi nếu cần breadboard | Tận dụng dây hiện có; không bắt buộc mua mới |
| Đuôi dây Dupont cái đã bấm sẵn | Theo số đầu harness cần làm | Có thể hàn nối dây silicone rồi bọc co nhiệt từng mối; mua đúng đầu cái |

Thanh header đực rời xuất hiện trong ảnh bộ sản phẩm. Khi nhận đủ bộ kèm chân,
không cần mua thêm header cho module. Kiểm hàng thực tế trước khi tính phần thiếu.
Đuôi bấm sẵn và dây cái–cái là các cách chuẩn bị đầu dây; không mặc định phải mua
cả hai với số lượng đầy đủ. Chưa có kìm thì ưu tiên đầu đã bấm sẵn, cố định giảm kéo
và kiểm thông mạch từng sợi sau khi nối.

### B. Tự làm harness bằng dây silicone và cos rời

Chỉ mua nhóm này nếu chọn tự bấm cos. Không mặc định mua cả bộ A và B.

| Vật tư | Dự trù nếu làm cả hai đầu qua bo phân phối | Điều kiện |
|---|---:|---|
| Vỏ Dupont một hàng 7P | Khoảng 20 vỏ | 8 đầu module + 8 đầu phân phối + dự phòng; xác nhận pitch trước |
| Vỏ Dupont 1P | Khoảng 40 vỏ | Đầu DevKit/bo phân phối + dự phòng, điều chỉnh theo sơ đồ cuối |
| Cos **cái** cho vỏ Dupont | Khoảng 200 cos | Chọn loại được nhà bán xác nhận nhận dây 26/28 AWG và đường kính vỏ dây thực |
| Header đực 1×40 cho bo phân phối | Khoảng 2 thanh | Cắt theo bố trí thật; không tính thay cho chân module nếu đã kèm |
| Kìm bấm tương thích cos nhỏ | 1, mua hoặc mượn | Phải bấm đúng phần lõi và phần giữ vỏ; dây tuột/cos lỏng phải làm lại |

Các số lượng nhóm B là dự trù cho một phương án harness tháo rời hai đầu,
không là sơ đồ lắp đã chốt. Vỏ nhựa thường **không gồm cos**. Vỏ 7P có thể để trống
vị trí INT1 nếu chưa dùng; không mua đầu cái hàn PCB rồi mặc định đó là cos bấm dây.

## Pinout quan sát trên ảnh sản phẩm

Hàng chính, đọc theo **tên in trên bo**, không dựa vào trái/phải của ảnh xoay:

| Chữ trên bo | Dùng trong SPI |
|---|---|
| VCC | Nguồn vào module; mục tiêu cấp 3,3 V |
| GND | Mass chung |
| …/MISO | Dữ liệu BMI270 → ESP32; phần tiền tố địa chỉ trên ảnh/mô tả không thống nhất ADD/AD0 |
| SDA/MOSI | Dữ liệu ESP32 → BMI270 |
| SCL/SCLK | Clock từ ESP32 |
| CS | Chọn chip riêng, tác động mức thấp |
| INT1 | Ngắt; chưa cần dùng ở bài SPI đầu tiên |

Hàng phụ có chữ SCX, SDX, INT2, chưa dùng trong kế hoạch SPI chính hiện tại.
Đọc đúng hàng SDA/MOSI và SCL/SCLK; không nhầm với hàng phụ chỉ vì tên gần giống.
Chữ V1.3 là nhãn bo quan sát, không phải bằng chứng xác thực nguồn gốc chip hoặc
phiên bản datasheet. Cần kiểm CHIP_ID/config/raw trên module thật khi hàng về.

## Nguồn 3,3 V: phương án đã chọn, chưa kiểm đủ tải

Đường dự kiến: USB → ổn áp của DevKit → chân 3V3 → bo phân phối → VCC tám module
mắc song song; GND chung. Không lấy GPIO làm đường nguồn. Không nối thêm một đầu
ra ổn áp 3,3 V khác song song với chân 3V3 trong phương án hiện tại.

Người bán ghi VCC nhận 3,3 V hoặc 5 V. Đây là mô tả **nguồn vào bo**, không chứng minh
chân tín hiệu của chip chịu 5 V, cũng không xác định được sơ đồ ổn áp/chuyển mức trên bo.
Theo datasheet, dòng chip điển hình 685 µA normal hoặc 970 µA performance ở điều kiện
thử VDD=1,8 V, 25°C, ODRmax. Tám chip tương ứng 5,48/7,76 mA chỉ là tính tham khảo,
không phải dòng đo tám module ở 3,3 V hoặc dòng cực đại để chốt nguồn.

Khi nhận hàng: kiểm nguồn vào và nguồn nội bộ/VDDIO trên một module, rồi tăng
1 → 2 → 8, đo điện áp tại module xa nhất, dòng tải và tình trạng reset/sụt nguồn.
Đối chiếu IC ổn áp thật của DevKit; không mặc định mọi bo mang tên N16R8 đều có
cùng ổn áp hoặc toàn bộ dòng định mức của ổn áp còn dư cho tải ngoài.
Đồng hồ đo DC kiểm được mức nguồn, không chứng minh ripple/xung ngắn đã đạt.

Chưa cần đặt nguồn riêng, pin, mạch sạc, bộ chuyển mức, tụ hoặc điện trở bổ sung
khi chưa kiểm sơ đồ/module. Tụ decoupling có thể đã có sẵn trên bo mua nguyên module.

## Dụng cụ và nguồn tham khảo

Nên có hoặc mượn: đồng hồ đo điện, mỏ hàn, thiếc/flux, kìm tuốt dây, nhíp và thước.
Không đưa dụng cụ đã có vào danh sách mua lại. Chưa chốt giá/tổng tiền; không lấy
giá thấp nhất của listing nhiều biến thể làm giá đúng của 28 AWG hoặc đầu nối.

- Sản phẩm người dùng đã đặt: https://shopee.vn/product/1456687807/48469450355
  (tên bo và pinout lấy từ ảnh/mô tả người dùng cung cấp, chưa có schematic của bo này).
- Listing dây có ghi 28 AWG: https://shopee.vn/product/1427783833/40568832989
  và https://shopee.vn/product/952445437/24282812565. Chưa xác nhận tồn kho từng màu,
  giá từng biến thể hoặc chất lượng thực tế; chọn đúng 28 AWG, vàng/trắng nếu có.
- [Bosch BMI270 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf),
  bảng dòng tiêu thụ, giới hạn logic và sơ đồ primary SPI.
- [Espressif DevKitC-1](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html)
  và [sơ đồ tham khảo](https://dl.espressif.com/dl/schematics/SCH_ESP32-S3-DevKitC-1_V1.1_20220413.pdf).
- [Ví dụ cos cái 22–28 AWG của Pololu](https://www.pololu.com/product/1930).
  Đây là ví dụ thông số; không khẳng định mọi cos bán dưới tên Dupont đều giống nhau.

Đọc tiếp: [kiểm SPI 1 → 2 → 8](NEXT_SPI_CHECKLIST.md).
