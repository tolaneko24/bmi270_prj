# BOM phụ trợ — 8 BMI270 SPI + ESP32-S3 N16R8

[02/01/2027 · Phiên giữ bias dư 200314](evidence/SPI8_LIVE_HOLD_01_20270102.md) · N0 dùng CS3, có một lần đọc toàn 0 trong phiên. Chưa kết luận hỏng dây hoặc module. Không đổi linh kiện.

**01/01/2027** Tùng báo nối MISO N0 trực tiếp, dùng CS3, giữ nguyên một bus. [Harness và Endurance PASS](evidence/SPI8_CS3_SHOCK_20270101.md). Bảy khoảng khai 64 mm, +Y, có thể giãn khi uốn. Có vật nặng tại các node, chưa có số đo khối lượng. Không đổi linh kiện hoặc cấu hình IMU. Kiểm neo và đỡ dải khi tháo kê.

**30/12 — thử CS N0 GPIO3 (USER DECISION / CODE-HOST):** Theo yêu cầu Tung, thử riêng N0 CS GPIO3 thay GPIO4 đang `init_failed`; không thay module, ID, dây khác, cấu hình IMU, MEKF/CF, gate hay raw lịch sử. Mapping thử 3/8/6/7/15/16/17/18; MISO10/MOSI11/SCK12. Build `esp32s3_spi_eight_session_cs3` và chọn `--n0-cs3` khi capture/mount/angle/workflow (CS4 mặc định và CS9 dự phòng giữ nguyên). GPIO3 là strapping cho JTAG (xem [Espressif](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-guides/jtag-debugging/configure-other-jtag.html)); không sửa eFuse. Tắt nguồn rồi chuyển dây, kiểm 3 lần MOUNT8 N0 sau các cold boot, rồi RUN8 30 s đủ 8; chưa có số liệu thật hoặc ESP32 build/upload. Chỉ khi cùng bộ module/ID/gá/hướng mới khai `--same-physical-nodes` để tái dùng offset hiệu chuẩn CS4; bias vẫn fit/verify trong phiên. 220 host tests PASS, 0 skip; CS3 MOUNT8 N0 và RUN8, ID khác nhau, kiểm map và binary/CSV/report replay; không chứng minh ổn định vật lý. Kết quả init_failed trước START chỉ ghi map mà host yêu cầu, không xác thực firmware. Chưa kết luận GPIO4 hỏng; nếu thử CS3 không ổn, quay lại dây và firmware CS4. Hướng dẫn ở Tung/Tung_25_Thu_CS_N0_GPIO3.md.

**27/12 — thực tế lắp ráp do Tung báo:** đã lắp đủ 8 module và hệ dây; đế fomex, keo nến, dây vải khó co giãn, Velcro; khoảng mỗi node 6,5 ± 0,1 cm. Nguồn tại ESP32 3,30 V, node cuối 3,25 V. [B5.3 as-built](evidence/B5_3_FINAL_HARNESS_AS_BUILT.md). Chưa xác nhận chiều dài dây thực, điện áp trong lúc thu và kiểm harness. Các phần đề xuất/lịch sử phía dưới giữ nguyên.

**21/12 change proposed by user:** re-solder male header with long
pins upward for easier enclosure fabrication, superseding downward layout
proposal. Project should verify each board electrically after rework, before
glue/mount (Tung_18 --electrical-only). Still keep clearance, same orientation,
strain relief. No confirmed completion or measurement.

**Đề xuất cắt thử mới:** nếu khoảng tâm 6,5 cm, dùng 10 cm dây giữa hai node
liền kề (bảy đoạn khoảng 70 cm đường dây, chưa tính ESP32–N0). Thử một khoảng
và uốn trước khi nhân bảy; chưa có kích thước/gá hoặc phép đo trên dây này.
Đọc [cách giữ đế/neo dây và phân biệt chiều dài CS](../Tung/Tung_15_Tach_node_va_kiem_day_cuoi.md).
Không coi chiều dài cắt thử là giới hạn SPI hoặc số đo hình học thật.

Cập nhật 20/12/2026. Tám module đã thu chung trên bo trắng và đạt pilot gần100 Hz sau TXbuffer.
BOM/dải/gá cuối vẫn là kế hoạch lắp, chưa có ảnh hoặc biên bản dây cuối.
[Ước lượng dải mẫu](DOI_CHIEU_NGUON_VA_CHIEU_DAI.md): 45,5 cm giữa tâm hai đầu,
dải khoảng 50–55 cm. Đo lại sau khi lắp; chưa chốt chiều dài dây. Không dùng 7×5 cm
trong mô phỏng hoặc H/L của bài kê góc cũ làm kích thước gá thật.

## Những gì đã chốt và đã biết

- USER-REPORTED11/12: có đủ **8 BMI270 hỗ trợ SPI**, ESP32-S3 N16R8 và **fomex**.
  Tám module đã qua kiểm SPI riêng lẻ; [nhật ký](TEST_LOG.md) ghi kết quả và mapping từng lượt.
- LOG 18/12: đã có đủ dây, 8 CS đều OK khi cả tám node gắn chung. Người dùng đo
  3V3–GND trên bo không thấy sụt áp lúc probe. Chưa có số đo khi thu tám node.
- USER-REPORTED12/12: có Dupont/đồng hồ, header đã hàn, nhãn chân đúng ảnh.
  Đã báo đo được 3,3 V trên cả tám BMI270; chưa kiểm nguồn khi chạy cùng lúc.
- USER-REPORTED13/12: đã đặt ống co nhiệt và đã hàn header đực trên module.
  Muốn bó dây đi dọc N0 → N1 → … → N7. Đã đặt vật tư cho bó dây; chưa xác nhận
  cấu hình chính xác trong đơn hoặc nhận hàng. Tiếp tục N0 bằng Dupont sẵn có.
- Ảnh sản phẩm cho thấy bo xanh ghi **BMI270 V1.3**, hàng chính 7 chân và hàng phụ 3 chân.
- Chọn dây nguồn 26 AWG đỏ/đen; người dùng đổi dây tín hiệu sang **28 AWG một màu trắng**,
  dùng giấy màu/băng màu và chữ ở cả hai đầu. Quy ước hai màu trước đây được thay thế.
  Có thể dùng 26 AWG nhiều sợi cho cả tín hiệu nếu cos và vỏ vừa dây; chưa xác nhận
  cỡ dây tín hiệu đã đặt. Màu dây là quy ước dự án, không phải chuẩn SPI.
- Đế module: **ưu tiên fomex sẵn có**, làm một mẫu chống xoay/giảm kéo dây;
  PETG chỉ dự phòng. Chưa đo loại/độ dày hoặc kiểm độ rơ/độ võng.
  Miếng dán y tế không gel là phương án người dùng đang cân nhắc,
  chưa có mã/link để kiểm vật liệu, số mặt keo hoặc xác nhận thật sự không gel.
- Chọn phương án cấp **3,3 V từ chân 3V3 của DevKit**, khi DevKit được cấp USB như hiện tại.
  Phải kiểm nguồn thực tế khi tăng 1 → 2 → 8 module; chưa coi là đã kiểm đủ tải.
- Header/Dupont dự kiến chuẩn 2,54 mm; cần đối chiếu bước chân thực tế trước khi đặt
  đầu liền hàng với số lượng lớn. Ảnh không cung cấp kích thước cơ khí chuẩn.

## Dây, vật tư và gá

**Hàng phụ của module V1.3:** mô tả sản phẩm gọi `SCX`/`SDX` ở hàng ba chân là
clock/data của giao tiếp phụ AUX; chưa đối chiếu schematic của breakout. Trên
chính chip BMI270, Bosch gọi các chân AUX là `ASCx`/`ASDx`, còn `SCx`/`SDx`
là clock/data của giao tiếp chính. AUX có thể giao tiếp I²C với cảm biến ngoài,
ví dụ BMM150. `INT2` là chân ngắt cấu hình thứ hai, có thể báo data-ready hoặc
ngưỡng FIFO giống INT1. Dùng đúng hàng chính `SDA/MOSI` và `SCL/SCLK` đã thử;
để cả ba chân hàng phụ không nối và chừa INT1 của hàng chính để thử khi cần.
Nguồn: [Bosch §7.1 và §7.3](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf#page=138)
và [bảng ánh xạ ngắt](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf#page=112).

Bài [hai CS V3](../Tung/Tung_07_Test_bon_cap_SPI.md) giữ MISO10/MOSI11/SCK12
và 3V3/GND chung. Tám dây CS riêng theo thứ tự N0…N7: **GPIO4/8/6/7/15/16/17/18**
(cùng đầu J1; GPIO8 thay GPIO5 cho N1). Đánh nhãn CS0…CS7 ở cả hai đầu. Mapping này đã đưa
vào bài cặp 02/13/46/57 và đã qua probe khi đủ tám node gắn chung; chưa xác nhận
nguồn/bus dưới tải thu 8 luồng hoặc chiều dài bó dây cuối.

Bài đầu dùng [Dupont, một SPI](../Tung/Tung_06_Test_tung_module_SPI.md): 3V3/GND,
MISO10/MOSI11/SCK12/CS13 theo thứ tự header; INT/aux để trống. Đây chỉ là mapping pilot, chưa tám CS
cuối hoặc nguồn đủ tải. Nếu cả hai bo header đực, dùng dây cái–cái.
Đế mẫu/nhãn/đo điện chưa tính là đã làm khi chưa có report hoặc xác nhận.

| ID | Vật tư | Quy cách | Số lượng chuẩn bị | Trạng thái / mục đích |
|---|---|---|---|---|
| W01 | Dây nguồn | Silicone mềm, lõi đồng nhiều sợi, 26 AWG, đỏ | 1 lô/cuộn nhỏ | Chốt loại; số mét để sau |
| W02 | Dây GND | Silicone mềm, lõi đồng nhiều sợi, 26 AWG, đen | 1 lô/cuộn nhỏ | Chốt loại; số mét để sau |
| W03 | Toàn bộ dây tín hiệu SPI | Silicone mềm, lõi đồng nhiều sợi, 28 AWG, trắng | 1 lô/cuộn nhỏ | SCK/MISO/MOSI/CS0…CS7; giấy màu + nhãn chữ hai đầu; số mét để sau |
| W04 | Dây vàng trong phương án cũ | Không cần mua thêm | 0 | Giữ ID để truy vết BOM, thay bằng W03 một màu trắng |
| P01 | Bo hàn phân phối | Bo đục lỗ nếu đổi phương án | 0 cần mua lúc này | Nối nhánh chữ T ngoài module không cần bo chia |
| P02 | Ống co nhiệt | Cỡ phù hợp mối nối | Đã đặt | Không mua lại; bọc riêng từng đường |
| P03 | Băng cách điện | Loại thường hoặc Kapton | 1 cuộn nếu chưa có | Che mặt dưới bo/chân hở |
| P04 | Dây rút nhỏ | Khoảng 2,5×100 mm | 1 túi nhỏ | Giữ dây, giảm lực kéo lên đầu cắm/mối hàn |
| P05 | Giấy/băng màu + bút không phai + băng trong | Nhãn ngắn có chữ, bọc ngoài để chống bong | 1 bộ | CLK/MISO/MOSI/CSi và Ni ở hai đầu; không chỉ nhận diện bằng màu |
| P06 | Velcro | Bề rộng khoảng 15–20 mm | Tận dụng; mua ít nếu cần cho mô hình | Tùy chọn tháo lắp trên mô hình/đai hoặc giữ bó dây; không bắt buộc mua 1 m để dán da |
| P07 | Đế gá fomex riêng cho module | Dùng fomex đã có, đo độ dày; kê cách điện/giữ hai điểm/neo dây | Thử1, sau đó đủ8 dùng; dự phòng tùy vật liệu | Chưa có đế đã kiểm; không yêu cầu mua PETG trước |
| P08 | Cáp USB có truyền dữ liệu | Đúng cổng DevKit hiện có | 1 sợi | Tận dụng cáp đang chạy ổn |
| P09 | Miếng/băng dán y tế không gel để cố định thiết bị | Chỉ định tiếp xúc da nguyên vẹn; kiểm rõ một/hai mặt keo | 1 gói/cuộn nhỏ thử trước | Không mặc định điện cực ECG/EMS là loại phù hợp; mã sản phẩm chưa chốt |
| P10 | Bộ giữ PCB cách điện | Kê/ốc nylon theo lỗ bo thật, hoặc ngàm hai điểm trên đế | 1 bộ thử trước; số lượng theo thiết kế đã khớp | Không mua sẵn M2/M2,5 khi chưa đo lỗ/khoảng trống linh kiện |
| P11 | Dải nền cho mô hình | Uốn được, ít giãn, theo mô hình sẽ thử | 1 dải nếu dùng | Tùy chọn cho mô hình; không mặc định nối cứng tám đế trên da |
| P12 | Đế PETG tùy chọn | In theo PCB, nền1,5mm chỉ là đề xuất trước đây | Chỉ tính khi fomex không đáp ứng | Không bắt buộc mua/in; chưa có CAD/độ dày đã kiểm |

Độ dài một lô bán hàng 5 m/20 m không phải độ dài đường SPI được phép triển khai.
Chưa có số mét mua cuối cùng hoặc chiều dài bus đã được kiểm. Một màu trắng dùng
được; không cần đặt thêm màu vàng chỉ để phân biệt chức năng.

## Quy ước màu và kết nối

| Đường điện | Màu | Nhãn |
|---|---|---|
| 3,3 V | Đỏ, 26 AWG | 3V3 |
| GND | Đen, 26 AWG | GND |
| SCK | Trắng, 28 AWG | CLK |
| MISO | Trắng, 28 AWG | MISO |
| MOSI | Trắng, 28 AWG | MOSI |
| CS riêng từng module | Trắng, 28 AWG | CS0…CS7 |

Mỗi đường điện vẫn là một sợi dẫn riêng. Với cách chọn node trực tiếp dự kiến,
có 3 đường SPI dùng chung (SCK/MOSI/MISO) và 8 đường CS riêng, không nối chung CS.
Bó dây thành cặp chỉ để sắp xếp gọn, không thay việc đánh nhãn hoặc kiểm chất lượng
tín hiệu. Quy hoạch GND, nhánh bus và tốc độ SPI sẽ chốt khi thiết kế harness.

Làm nhãn dạng cờ nhỏ hoặc quấn giấy có chữ, bọc băng trong để chống mồ hôi/bong.
Ở nhánh từng node ghi ví dụ `N3-CLK`, `N3-MISO`, `N3-MOSI`, `N3-CS`;
ở đầu DevKit/bo phân phối, dây CS ghi `CS3`. Ghi tên ở cả hai đầu **trước khi bó dây**,
kiểm thông mạch rồi mới cấp nguồn. Màu giấy chỉ hỗ trợ nhìn nhanh; chữ mới định danh.

## Đế gá module — phương án đề xuất, chưa có CAD đã kiểm

**Từ11/12 dùng fomex sẵn có.** Cắt riêng mỗi đế theo PCB thật, mài/bo cạnh, kê tránh
chân hàn và giữ chống xoay. Đo độ dày/thử độ võng; không suy mọi tấm gọi là fomex có
cùng tính chất hoặc phù hợp tiếp xúc da. Thử một đế trên bàn/mô hình trước khi làm
đủ tám. Không cần in3D ngay, không coi fomex là bìa giấy hoặc ép tám node lên thanh dài cứng.

Đế là chi tiết nhỏ giữ **một PCB BMI270**; khác với dải nền dài hoặc bộ giá kê góc.
Mỗi module cần một đế, thấp và nhẹ; không đặt cả breadboard/ESP32 lên cùng miếng dán.

| Hạng mục | Yêu cầu cho mẫu thử |
|---|---|
| Vật liệu | Fomex sẵn có, độ dày cần đo/thử; PETG1,5mm chỉ là dự phòng, không là chứng nhận tiếp xúc da |
| Mặt bằng | Theo PCB thật, chừa khoảng 2–3 mm mỗi bên làm mép/cánh giữ; chưa chốt dài×rộng bằng mm |
| Mặt dưới | Phẳng, bo góc/mài nhẵn; lớp tiếp xúc da là vật liệu dán đúng chỉ định, không để chân hàn chạm da |
| Giữ PCB | Kê cách điện và cố định ít nhất hai điểm chống xoay; đo lỗ rồi mới chọn ốc nylon, hoặc dùng ngàm đúng PCB |
| Khoảng hở | Cao hơn chân hàn/đầu cắm nhô xuống; độ dày tấm không phải khoảng kê/tổng chiều cao đế |
| Đầu dây | Chừa chỗ rút hai đầu cái 2P và 5P; có tai/khe giữ dây để lực kéo không dồn vào PCB hoặc miếng dán |
| Căn trục | Có nhãn N0…N7, dấu X+/Y+ và một cạnh định hướng rõ để không lắp ngược |
| Cách gắn | Cánh đế để miếng dán phủ xuống da/mô hình; Velcro có thể dùng ở phương án mô hình tháo lắp |

Không tự lấy ảnh bo xoay hoặc bước chân 2,54 mm để suy kích thước toàn PCB.
Nếu chuyển sang in3D, báo bên in: **đế PETG thấp, 1 PCB, có hai điểm giữ chống xoay, tai giữ dây,
mặt dưới phẳng và bo góc**; bổ sung kích thước sau khi đo bo/chân cắm thật.
Làm một mẫu, thử cắm/rút và kéo dây nhẹ trên bàn/mô hình; không rơ/không cấn chân hàn
mới làm tiếp bảy đế còn lại, dự phòng tùy vật liệu. Chưa cần mua cả bộ đế đóng kín hoặc lót
EVA/xốp dày dưới PCB; độ mềm/rơ giữa PCB và đế có thể tạo thêm chuyển động cần kiểm.

## Miếng dán y tế hay Velcro?

Người dùng nói **“mình nghĩ là không có gel”**: ghi là lựa chọn dự kiến, không xác nhận
loại hàng cụ thể. IMU không cần điện cực dẫn điện, gel hoặc dây điện cực nối vào cơ thể.
Chọn theo chức năng **cố định thiết bị trên da**, không chỉ theo tên “điện cực y tế”.

| Cách gá | Điểm hữu ích | Điều còn phải kiểm |
|---|---|---|
| Miếng dán y tế phù hợp + đế thấp | Có thể gắn riêng từng node, không cần quấn đai quanh thân; đề xuất thử khi muốn bám bề mặt da | Keo, diện tích dán, mồ hôi, vị trí và lực kéo dây quyết định độ giữ; vật tư tiêu hao, chưa chứng minh chắc hơn Velcro |
| Velcro gắn trên đai/dải nền | Tháo lắp và tái sử dụng thuận tiện, phù hợp thử trên mô hình | Lớp móc–vòng/đai có thể rơ, trượt hoặc bị kéo; không dán keo Velcro thông thường trực tiếp lên da |

Đề xuất hiện tại: **đế nhựa riêng + miếng dán y tế không gel** cho cách gá trên da;
giữ Velcro như lựa chọn cho mô hình/đai và quản lý dây. Không kết luận phương án nào
đúng hơn trước khi thử cùng chuyển động và cùng cách đi dây. Thay cách gá cần xác lập
lại vị trí/hướng gắn; không mặc định calibration cũ còn đúng.

Phân biệt hai kiểu dán:

- **Một mặt keo:** dùng miếng dán phủ qua cánh/mép đế và bám xuống da hai bên;
  không đặt đế lên mặt không keo rồi coi như đã dính. Chừa đủ mép bám theo sản phẩm thật.
- **Hai mặt keo chuyên cho da/thiết bị:** một mặt giữ đáy đế, một mặt bám da;
  phải kiểm chỉ định của cả vật liệu, không thay bằng băng hai mặt công nghiệp.

Nếu miếng có nút bấm/tiếp điểm, không mặc định nút đó giữ chống xoay cho PCB.
Làm vòng dây chùng nhỏ và neo bó dây riêng để giảm kéo; không để dây căng kéo tám đế
thành một dải. Phần tiếp xúc da theo hướng dẫn nhà sản xuất, dùng trên da nguyên vẹn
và ngừng dùng khi kích ứng. Gá chắc hơn vẫn không loại được chuyển động da/mô mềm;
đường cong đo trên bề mặt không tự trở thành đường cong xương bên dưới.

Nguồn và giới hạn: [Solventum Medical Tape 4576](https://www.solventum.com/en-us/home/f/b5005369004/)
là ví dụ hãng phân biệt băng dùng để gắn thiết bị lên da; **không phải yêu cầu mua
cuộn OEM này hoặc cam kết thời gian bám cho bộ gá tự làm**.
[Danh mục điện cực ECG](https://www.solventum.com/en-us/home/medical/patient-monitoring-and-management/ecg-electrodes/)
cho thấy điện cực có nhiều nền keo/gel, không thể suy từ tên gọi.
[Weber và cộng sự, 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11505205/)
nghiên cứu IMU ở gối và ảnh hưởng cấu hình gá/mô mềm; không là phép so sánh trực tiếp
miếng dán chưa chọn với Velcro trên lưng của dự án. Đế và phương án dán ở trên là
đề xuất kỹ thuật cần thử, chưa có dữ liệu đo hoặc kích thước gá cuối.

## Đầu cắm và bó dây dọc tám node — phương án thử

Giữ các header đực đã hàn. Vì không có vỏ 7P, người dùng chọn hai vỏ Dupont
một hàng đặt sát nhau: **2P** cho VCC/GND và **5P** cho MISO/MOSI/SCK/CS/INT1.
Vỏ 5P chỉ lắp **bốn cos cái**, chừa khoang trùng chân INT1 không có cos hoặc dây.
Đọc chữ trên bo, không suy thứ tự từ hướng nhìn. Thử cắm hai vỏ sát nhau trên N0
khi chưa cấp điện để kiểm bước chân dự kiến 2,54 mm, độ khít và khe hở vỏ; không
ép nếu cấn. Đánh dấu VCC trên 2P và đầu MISO trên 5P vì vỏ không khóa chiều.

Bấm cos vào dây rồi gài vào vỏ cùng hệ; chọn cos phù hợp 26/28 AWG và đường kính
lớp vỏ dây. Phía DevKit vẫn dùng đầu cái 1P nếu là header đực. Không cần hàn dây
trực tiếp vào header đã gắn bo.

Muốn bó dây đi ESP32 → N0 → N1 → … → N7: làm **trục dây chung với nhánh chữ T ngắn**
nằm ngoài bo. Với từng đường 3V3/GND/SCK/MOSI/MISO, nối dây đến, dây đi tiếp và
một đuôi vào module tại điểm rẽ; mỗi chân module vẫn nhận đúng một đầu cái.
Ở node cuối, dây chung kết thúc tại node. Cách điện riêng từng mối bằng ống co
đã đặt; giữ nhánh ngắn, bố trí mối nối lệch nhau và neo bó dây để giảm lực kéo
lên cos/mối hàn. Gỡ module khỏi đầu cái không làm đứt dây trục.

Nguồn mắc song song, GND chung. CS0…CS7 là tám sợi riêng đi từ ESP32 đến module
tương ứng và có thể nằm trong cùng bó dọc. Sợi CSi kết thúc tại Ni, không nối với
CS khác và không đưa MISO của module trước vào MOSI của module sau. Với tám CS
trực tiếp và hai dây nguồn, ESP32→N0 cần 13 sợi; N0→N1 còn 12, N1→N2 còn 11,
N6→N7 còn 6. Đã chọn GPIO cho tám CS; chưa kiểm tải hoặc chốt chiều dài dây. Kiểm MISO nhả bus khi
CS không được chọn trên breakout thật, và kiểm cấp nguồn/đọc SPI từ hai node
trước khi nhân lên tám. Đây là [SPI dùng CS riêng](https://www.analog.com/en/resources/analog-dialogue/articles/introduction-to-spi-interface.html),
không phải daisy-chain dữ liệu qua IC.

### Danh sách mua cho bó dây

| Vật tư | Số lượng / tiêu chí |
|---|---|
| Dây nguồn mềm nhiều sợi 26 AWG đỏ và đen | Chỉ mua nếu chưa đặt/có; số mét theo tuyến đi dây thật |
| Dây tín hiệu mềm nhiều sợi 28 AWG trắng | Chỉ mua nếu chưa đặt/có; gồm SCK, MOSI, MISO và tám CS; nhãn hai đầu |
| Vỏ Dupont một hàng 2P, 5P và 1P, dự kiến 2,54 mm | 10 vỏ 2P + 10 vỏ 5P (mỗi loại 8 dùng + 2 dự phòng); 15–20 vỏ 1P cho ESP32 nếu header đực |
| Cos cái tương thích | 70–80 chiếc hoặc một bịch 100: 48 đầu phía module + 13 phía ESP32 + dự phòng. Chọn dây 26/28 AWG và lớp vỏ thực tế |
| Dụng cụ và giữ dây | Mượn/tận dụng kìm bấm cos và tuốt dây; mỏ hàn + thiếc/flux cho nhánh T; dây rút nhỏ và nhãn chữ nếu thiếu |

Nếu không có kìm bấm, thay cos rời bằng **đuôi cos cái bấm sẵn** cùng hệ vỏ,
khoảng 70 đầu gồm dự phòng; hàn nối đầu dây trần vào bó. Không mua cả hai loại.
Không mua thêm header đực, ống co nhiệt, bo chia, đầu Y hoặc nguồn riêng cho
phương án thử này. Dupont đang có dùng được cho bàn thử. Dùng retention/nhãn VCC
và giữ dây tránh tuột; chưa coi đầu cắm trần này là đầu có khóa chống đảo.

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

Đường dự kiến: USB → ổn áp của DevKit → chân 3V3 → dây trục có nhánh → VCC tám module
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
  giá từng biến thể hoặc chất lượng thực tế; chọn đúng 28 AWG, màu trắng theo phương án mới.
- [Bosch BMI270 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf),
  bảng dòng tiêu thụ, giới hạn logic và sơ đồ primary SPI.
- [Espressif DevKitC-1](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html)
  và [sơ đồ tham khảo](https://dl.espressif.com/dl/schematics/SCH_ESP32-S3-DevKitC-1_V1.1_20220413.pdf).
- [Ví dụ cos cái 22–28 AWG của Pololu](https://www.pololu.com/product/1930).
  Đây là ví dụ thông số; không khẳng định mọi cos bán dưới tên Dupont đều giống nhau.

Đọc tiếp: [kiểm SPI 1 → 2 → 8](NEXT_SPI_CHECKLIST.md).
Xem [lộ trình](ROADMAP_2026_12.md) và [nguồn/ý nghĩa tham số](VALIDATION_REFERENCE_POLICY.md).
Kích thước vật tư/gá là đề xuất thiết kế, không được gắn nhãn chuẩn IEEE.

### 21/12 — foam enclosure details and per-module screening
User soldered straight male header with long pins downward. Support PCB edges
with two raised fomex rails, leave clearance for female Dupont bodies and a
gentle bend underneath, side exit notch and cable strain relief on the base.
Same nominal height/size, allow small manual fabrication deviations; verify
actual distances, height and plane mechanically. No exact height requirement
inferred from illustration. Check each finished box with Tung_18 before
complete harness. No confirmed assembled height or test data received yet.
