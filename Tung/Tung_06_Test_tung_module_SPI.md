# Tung — thử module SPI đầu tiên

Cập nhật 14/12/2026. **N0…N7 đã đạt kiểm chức năng khi thử riêng trên SPI v2.**
Ba file mỗi lượt khớp. Trong thư mục N7, file ghi `node_id: 3`; dùng xác nhận
của bạn để gán N7, không sửa file gốc. N4–N6 có nhãn đúng.

## Đo bias gyro sơ bộ với một bộ dây

N0 đã kiểm sơ bộ bằng hai lượt khác nhau cùng boot; sai lệch trung bình giảm
ở cả ba trục khi bù trên lượt check. Tiếp tục N1…N7, mỗi lần một module, giữ
nguyên dây SPI v2 và firmware đã kiểm. Không nạp lại. Đặt module chắc trên bàn cách điện, thả lỏng dây, tránh rung
và không cầm tay. Có thể chờ khoảng 1–2 phút sau khi cấp nguồn cho ổn định
ban đầu; đây là thời gian chờ thực hành, không phải chuẩn ổn định nhiệt.
Đóng Serial Monitor. Chạy từng lệnh riêng và chờ `SAVED` trước lệnh sau:

```powershell
$node = 1
py capture_spi_one.py --port COM5 --node $node --out "data/bias_N${node}_fit_01"
py capture_spi_one.py --port COM5 --node $node --out "data/bias_N${node}_check_01"
```

Thay COM nếu cần. Đổi `$node` theo module thật (1 tới 7), rút USB trước mỗi lần đổi module.
Mỗi lượt chờ 3 s và ghi 20 s. Giữ module và dây yên cả hai lượt;
không cần rút USB giữa chúng. File số liệu cho phép kiểm nhận dạng phiên/boot;
không suy điều kiện nhiệt từ lúc cắm nguồn. Nếu bị chạm/rung, ghi chú và lặp
lượt đó vào thư mục mới, không ghi đè hoặc lọc bỏ đoạn chỉ để số đẹp.
Gửi đủ ba file trong **mỗi thư mục**.

Lượt fit: lấy trung bình từng trục gyro đã đổi sang độ/s làm bias (zero-rate).
Lượt check: trừ đúng vector bias đó và tính trung bình phần dư từng trục,
không dùng lại chính lượt fit để chứng minh bằng 0. Giữ bản gốc và chỉ bù ở PC;
không ghi offset/NVM. 20 s + 20 s là kiểm sơ bộ, không quy thành chuẩn PASS.
Có thể gộp các thư mục fit/check để gửi sau khi xong; giữ đúng nhãn và không
chia sẻ một bias cho tất cả.

Một tư thế không hiệu chỉnh đủ accelerometer: trọng lực vẫn hiện diện.
Để ước lượng offset/scale từng trục cần gá các hướng +X/−X, +Y/−Y, +Z/−Z theo
[AN-1057](https://www.analog.com/en/resources/app-notes/an-1057.html).
Hướng của sensor so với gá, gyro scale và sai lệch theo nhiệt là các bài khác.
[Bosch BMI270](https://www.bosch-sensortec.com/en/products/motion-sensors/imus/bmi270)
ghi zero-rate offset trôi theo nhiệt; kiểm/bù lại sau khi lắp bus/gá cuối và
khi đổi phiên hoặc điều kiện. Không tái dùng lượt kiểm giao tiếp có chuyển động.

Firmware và lệnh bên dưới chỉ dùng **một module**. Bus hai node sẽ dùng hai chân
CS riêng và firmware khác. Chi tiết các lượt đã kiểm xem [nhật ký](../docs/TEST_LOG.md).

## 1. Bài này làm gì?

Kiểm **một module mới** có khởi tạo được qua SPI, nhận đúng cấu hình và đọc được
accel/gyro trong 20 giây không. Bắt đầu bằng module dán nhãn **N0**; bảy module
còn lại để rời, chưa nối điện. Đây là kiểm chức năng, chưa chấm độ chính xác góc,
hiệu chuẩn bias hoặc hệ tám node.

Bạn đã xác nhận có dây Dupont, đồng hồ, module đúng hàng chân và đã hàn header.
Chưa cần AWG hay gá đo góc. Đặt PCB lên mặt cách điện, kê để chân hàn không chạm nhau;
không cần cầm tay giữ trong lúc ghi. Không cần H/L của bài kê cũ.

## 2. Đấu một module

**Rút USB trước khi đấu/đổi dây.** Tháo module I²C cũ ra khỏi DevKit trong bài này.
Dùng dây Dupont gọn, tránh dây nối dài qua nhiều đoạn. Nếu hai bên đều là chân đực,
dùng dây **cái–cái**. Đọc đúng chữ trên module, không đoán thứ tự từ ảnh mặt trước/sau.

| Trên module BMI270 mới | Đến ESP32-S3 |
|---|---|
| VCC | 3V3 |
| GND | GND |
| SDO/MISO hoặc ADO/MISO | GPIO10 |
| SDA/MOSI | GPIO11 |
| SCL/SCLK | GPIO12 |
| CS | GPIO13 |
| INT1 | Để trống |
| SCX, SDX, INT2 ở hàng phụ | Để trống |

GPIO10 nghĩa là chân ghi **10/IO10**, không phải chân thứ 10 trên hàng header.
Bốn tín hiệu đi theo thứ tự GPIO10 → 11 → 12 → 13 trên hàng J1,
để cùng thứ tự MISO → MOSI → SCK → CS của module. Nguồn/GND đi riêng.
Đây là mapping **một module thử**, chưa phải sơ đồ tám CS cuối cùng.
Nguồn và mức tín hiệu dùng 3,3 V; không nối VCC hoặc đường tín hiệu sang 5V.

Sau khi kiểm dây, cắm USB vào **cổng USB-to-UART đang dùng để nạp**. Đặt đồng hồ
ở thang **V DC**, que đen GND, que đỏ VCC ngay trên module; đọc và ghi điện áp.
Mục tiêu là nguồn danh định 3,3 V. Nếu mất nguồn hoặc nhầm 5V, rút USB và sửa dây
trước khi nạp. Đo thông mạch/điện trở chỉ khi đã ngắt nguồn. Điện áp VCC đo được
chưa chứng minh VDD/VDDIO bên trong module hoặc khả năng cấp đủ tám node.

## 3. Lấy đủ mã và nạp

Mở **thư mục gốc repo** trong VS Code (nơi có `platformio.ini` và
`capture_spi_one.py`). Thư mục riêng `spi_one_pilot` đã bỏ. Sau khi lấy mã mới,
bấm **✓ Build** và kiểm tra log `Processing esp32s3_spi_one` rồi `SUCCESS`.

Hoặc dùng lệnh build trong **PlatformIO Core CLI**. Các lệnh Git chạy được
trong PowerShell thường:

```powershell
git status
git fetch origin
git switch feat/b5-0-spi-one
git pull --ff-only
pio run -e esp32s3_spi_one
```

Nếu nhánh chưa có trên máy, Git thường tự tạo nhánh bám theo origin. Nếu không:
`git switch --track origin/feat/b5-0-spi-one`. Nếu có thay đổi local chặn chuyển nhánh,
giữ nguyên và gửi thông báo; không dùng reset --hard hoặc xóa file đang làm.

Build chỉ biên dịch. Khi báo SUCCESS, đóng Serial Monitor, bấm **→ Upload** hoặc chạy:

```powershell
pio run -e esp32s3_spi_one -t upload --upload-port COM5
```

COM5 là cổng bạn thường dùng; nếu Windows đổi cổng, thay bằng cổng thực tế.
Đợi upload SUCCESS. Nếu build/upload lỗi, gửi nguyên lỗi và dừng bước đo.
Nếu PowerShell không nhận `pio`, dùng PlatformIO Terminal của extension đã cài.

Upload thay chương trình đang chạy trên ESP32 bằng **pilot SPI**. Nhánh này
chỉ có một project firmware ở gốc; mã I²C cũ xem ở [bản đã lưu](https://github.com/tolaneko24/bmi270_prj/tree/2127a5768230b6bf90e18765c4b6a6a5c214a26f).
Thư viện Bosch vẫn dùng từ `lib/`.
Bản mới có marker `bmi270_spi_one_pilot_v2`; script từ chối v1 để tránh đo
nhầm khi đã đổi dây. N0 đã chạy thành công với v2.

## 4. Ghi lượt N0

Đóng Serial Monitor và mọi chương trình đang mở cổng COM5. Vẫn ở thư mục gốc repo:

```powershell
py -m pip install -r requirements.txt
py capture_spi_one.py --port COM5 --node 0 --out data/spi_N0_v2_01
```

`--node 0` chỉ là nhãn bạn gán cho module N0 đang cắm, không phải chip tự biết vị trí.
Script tự kiểm firmware, chọn nhãn, chờ **3 giây**, rồi ghi **20 giây**. Giữ module
và dây yên trên bàn từ lúc bắt đầu. Đây **không phải** bài bias 60s + verify 60s cũ.

Bạn sẽ thấy lần lượt:

1. `Đang kiểm firmware SPI` — chưa đo.
2. `CHỜ 3 GIÂY` — chuẩn bị, sau đó tự chạy.
3. `ĐANG ĐO 20 GIÂY` và số mẫu — đang ghi, không chạm dây/module.
4. JSON kết quả và `SAVED` — đã đóng cổng/file, lúc này mới rút USB để đổi module.

Nếu fail, vẫn giữ thư mục đã tạo để kiểm lỗi. Lượt mới đổi hậu tố thành `_02`,
không ghi đè `_01`. Không chạy `capture_crc.py` cho pilot này: hai format khác nhau.

## 5. Đọc kết quả và gửi gì?

Trong `data/spi_N0_v2_01/` có:

| File | Dùng làm gì? |
|---|---|
| `serial.txt` | Byte ASCII/sự kiện thực nhận từ mạch tới hết hoặc tới chỗ lỗi |
| `samples.csv` | Mẫu nguyên 6 trục do Bosch API trả về, cùng số thứ tự/thời gian đọc |
| `report.json` | Cấu hình, số mẫu, trung bình, lý do kết thúc và lỗi |

`status: complete` nghĩa là **ghi xong lượt chức năng**, cấu hình đầu/cuối phù hợp
và số dòng nhận khớp bộ đếm cuối. Chưa có CRC trong pilot ASCII này và chưa có kết luận
độ chính xác/bias đạt. SPI không có ACK, vì vậy chỉ callback trả 0 chưa đủ xác nhận chip.

Các giá trị cần hiểu:

- `chip_id: 36` là **0x24** ở dạng thập phân; thông báo khởi tạo thấp của
  `internal_status` bằng 1 là `init_ok`, theo Bosch.
- Cấu hình: 100 Hz, accel ±4 g, gyro ±500 °/s. Đổi đơn vị: accel = counts/8192,
  gyro = counts/65,536. Trong JSON/Python dấu thập phân là dấu chấm.
- `mean_acc_g`: ba thành phần gia tốc, tùy hướng đặt; khi yên độ lớn thường gần
  1 g. Không bắt cả ba bằng 0. Chưa đặt một ngưỡng tùy ý để nhận accuracy đạt.
- `mean_gyro_dps`: tốc độ góc trung bình, đơn vị °/s, **chưa bù bias** nên có thể khác 0.
- `records`, `observed_span_s`, `mcu_read_hz`: số lần đọc nhận được, khoảng thời gian
  từ mẫu đầu tới cuối và tốc độ đọc. Khoảng 2.000 dòng/20s là ước lượng theo cấu hình;
  không phải chứng minh đọc đủ mọi mẫu ADC. `raw_rail_values` khác 0 cần xem lại dữ liệu.

**Gửi mình cả ba file của N0 trước.** Điện áp 3,3 V đã ghi nhận; báo lại nếu
điện áp thay đổi sau khi đấu. Ghi thêm nếu có
chạm dây/board hoặc rung bàn. Mình đối chiếu xong mới hướng dẫn chuyển N1…N7;
thay module khi USB đã rút. `data/` không tự được sao lưu khi push Git, bạn giữ bản sao riêng.

| Module | Bài SPI thật hiện tại |
|---|---|
| N0 | Đạt chức năng v1 và v2 |
| N1 | Đạt chức năng khi thử riêng trên v2 |
| N2 | Đạt chức năng khi thử riêng trên v2 |
| N3 | Đạt chức năng khi thử riêng trên v2 |
| N4 | Đạt chức năng khi thử riêng trên v2 |
| N5 | Đạt chức năng khi thử riêng trên v2 |
| N6 | Đạt chức năng khi thử riêng trên v2 |
| N7 | Đạt chức năng khi thử riêng trên v2; nhãn N7 dựa trên xác nhận người dùng |

Căn cứ và chi tiết kỹ thuật: [RUN_SPI_ONE_PILOT.md](../docs/RUN_SPI_ONE_PILOT.md).
