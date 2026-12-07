# TUNG — Lộ trình, checklist và bàn giao trạng thái đồ án

> **Cập nhật:** 07/12/2026 · **Phiên bản:** 1.32 · **Múi giờ:** Việt Nam (Asia/Saigon).
>
> **Trạng thái hiện tại: B4.4 V2 crc_i2c_02 đã chạy trên bo theo dữ liệu người dùng và được kiểm độc lập đủ4file. PASS transport1I²C trong60s:5933N0/47464CSV,134event,6067packetCRC,0lỗi đoạnghi,frame/readseq liên tục,run_endduration60,000962s/span59,991852s/rate98,880095Hz. Toàn bộ93blockCOBSbịloại nằm trướcREADY, không trongghi. CSV/raw/event/metadata/unit khớp. V1timeoutbug không xuất hiện ởlượt02. TimingSD320,233µs chưa đạt mốc<200µs; chưa ADCcompleteness/accuracy/8node-sync. Sau hỏiđáp tiếp kiểm dừng/reset/mấtkết nối bằngphiênriêng, chưa làm các bài lỗi thật. Giữ firmwareV2/baud460800. Hệđích8SPIchờhàng, hiện1I²C+S3; H/Lchỉhỏi khi bài góc cần.**

## Quy tắc đo H/L mới nhất — hỏi lại khi phép đo cần dùng

Người dùng làm rõ: bo trắng là **hình chữ nhật**; sau này nếu cần H và L cho một phép đo thì hỏi lại. Không tự gán L16,2cm cho X hoặc L10,8cm cho Y theo lịch sử. H/L phụ thuộc cách kê, điểm tì và trục quay thực tế. Xác nhận H là chênh cao hai mốc và L dọc bo giữa đúng hai mốc của phép đo đó.

Không còn yêu cầu người dùng trả lời gá X/Y ngay lúc này. Bài CRC/ghi tĩnh hiện tại không cần H/L. Các số ở ghi chú gá trước chỉ là dữ liệu đã báo/ví dụ điều kiện, chưa cấu hình mặc định cho phép đo sau; giữ nguyên metadata/kết quả các phiên cũ.

## Gá mới — cập nhật H ngày 07/12/2026

Người dùng báo: “gá mới có H là 5,8cm và L vẫn giữ nguyên”. Ghi nhận **H mới = 5,8 cm**, L không được tự thay. Ghi chú lịch sử trước khi người dùng yêu cầu hỏi lại H/L ở mỗi phép đo cần dùng: các góc dưới đây chỉ là điều kiện minh họa theo hai L cũ, không được tự áp cho lần sau:

| Gá theo quy ước cũ | L dọc AB | H của gá mới | Góc danh nghĩa asin(H/L) |
|---|---:|---:|---:|
| Quay quanh X | 16,2 cm | 5,8 cm | 20,978935° |
| Quay quanh Y | 10,8 cm | 5,8 cm | 32,482164° |

Các giá trị mới là điều kiện theo L tương ứng, chưa xác nhận cả hai gá đều đã thay. Hai mốc A/B đo L và chênh cao H phải nhất quán trên cùng mặt/gá. Nếu điểm tì nằm vào trong đầu bo, L là khoảng giữa đúng các điểm tì/mốc, không mặc định toàn chiều dài bo.

**Giữ nguyên H=5,9 cm và mốc góc đã dùng cho dữ liệu X/Y cũ**; không đổi hồi tố kết quả các phiên trước. H=5,8 chỉ áp dụng cho phiên thực sự đo bằng gá mới và phải ghi vào metadata/notes. Chưa nhận phiên đo mới, không yêu cầu tự động lặp lại toàn bộ X/Y. Bước chính CRC/PC và mục tiêu 8 SPI vẫn giữ.

## Quyết định phạm vi mới nhất — giữ đủ 8 node thật

- [x] Người dùng đã hỏi thầy hướng dẫn và xác nhận: **chốt 8 node**.
- Phương án giảm còn 4–5 node chỉ từng là đề xuất tiết kiệm trong trao đổi, chưa được chọn và nay không áp dụng cho bản đích.
- [x] Người dùng chốt **SPI cho hệ cuối cùng**; hàng dự kiến khoảng một tuần nữa.
- [ ] Xác nhận sản phẩm/pinout/nguồn module SPI thực để chốt GPIO và sơ đồ; không hỏi lại lựa chọn bus, chưa xác nhận nhận hàng.
- [ ] Nhận/kiểm đủ 8 module. Hiện vẫn chỉ xác nhận 1 BMI270 I²C; không tự coi module hiện có thuộc bộ SPI tương lai.
- Giữ hướng mở rộng 1→2→8, N0–N7, 8 vị trí/7 khoảng cách. Không nhân bản một node thật hoặc thay các node thiếu bằng mô phỏng mà gọi là hệ 8 node thật.
- Giữ bước kỹ thuật hiện tại: demo B4.3 offline chờ kết quả người dùng, rồi B4.4 một node I²C thật gửi gói CRC với bảy OFFLINE; chưa thay firmware/baud và chưa nhận thông báo PASS demo trên máy người dùng.
- Ưu tiên tiết kiệm qua lựa chọn breakout/bus, tận dụng phần cứng nếu phù hợp và mua theo giai đoạn; không hạ số node của bản đích.

## 1. Đọc nhanh để tiếp tục ở một đoạn chat mới

1. Người dùng đang làm đồ án **ESP32-S3 N16R8 + BMI270**, mục tiêu demo **8 cảm biến thật và đường cong 3D bề mặt**, đã chốt lại với thầy hướng dẫn ngày 07/12/2026; chấp nhận độ chính xác ban đầu còn hạn chế, nhưng cần đo và báo cáo đúng sai số thực tế.
2. Hiện mới xác nhận có **1 BMI270 giao tiếp I²C**, chạy bằng **VS Code + PlatformIO + Arduino**, dùng **Bosch SensorAPI**.
3. Khởi tạo, đọc 6 trục, bù bias gyro, kiểm chứng độc lập và ghi dữ liệu tĩnh **60 giây** đã chạy thật. Phân tích offline đã thực hiện trên dữ liệu người dùng gửi.
4. **Đã phân tích bản ghi 10 phút:** 59.324 dòng, 599,998829s, các file và tính toán khớp. Có xung tại khoảng 32,2s và 52,0s; người dùng xác nhận có chạm nhầm nhưng chưa xác định riêng từng cụm. Phần t>=60s (khoảng 9 phút) ổn định. Chưa hoàn thành hiệu chuẩn định lượng/AHRS khi chuyển động/hệ 8 node/đường cong thật.
5. Các phiên static/cued/gyro X-Y đã phân tích, replay HTML đã xem được. Người dùng đã chạy live_01: cửa sổ hoạt động, gửi metadata/live.json. Hai JSON nội bộ khớp, 5932 raw=processed rows, bias verify PASS, completion duration đủ60s, filter_error=null. Chưa có raw/derived để xác thực số học độc lập hoặc góc chuẩn. Người dùng hỏi về hướng X so với màn hình; cần phân biệt camera, hệ W và sensor, không coi hình khớp là góc đã chuẩn.
6. Hạn nộp **cuối tháng 12/2026**, bảo vệ **giữa tháng 01/2027**. Người dùng có thể dành cả tuần làm. Ngày **31/12/2026** và **15/01/2027** là mốc lập kế hoạch, **chưa phải ngày chính thức của trường**.
7. Cập nhật mới nhất 07/12/2026: **chốt hệ 8 node SPI**, hàng dự kiến khoảng một tuần nữa; chưa xác nhận đã nhận đủ module. Không coi thời gian giao dự kiến là ngày cam kết.
8. **Người dùng đã thông báo chốt SPI.** Trong lúc chờ hàng, phần cứng hiện có vẫn chạy I²C. Có thể chuẩn bị phần mềm SPI theo thông tin module; chỉ kiểm chứng SPI thật khi hàng về, thử1SPI→2SPI→8SPI. Chưa chốt GPIO hoặc cần thiết kế PCB.

### Cách hỗ trợ người dùng đã thống nhất

- Giải thích trước mỗi bước: **làm gì → vì sao → thao tác → kết quả mong muốn → tiêu chí đánh giá**.
- Nếu sửa code, gửi **full code/project hoàn chỉnh**, không chỉ gửi những dòng cần chắp vá.
- Đi lần lượt từng bước và đánh giá kết quả trước khi tuyên bố đạt; có thể chuẩn bị linh kiện/phần mềm song song khi không phụ thuộc phép đo đang chờ.
- Theo yêu cầu mới: **cuối mỗi bước hỏi người dùng còn phần nào chưa hiểu; giải đáp xong mới chuyển bước kế tiếp**. Đây là điểm trao đổi kiến thức, không phải yêu cầu xác nhận lại mọi thao tác đã được giao.
- Trước B2.2 đã hỏi về hệ trục/roll-pitch-yaw/live; người dùng trả lời **“mình không”**, nghĩa là không còn câu hỏi ở điểm chuyển này.
- Người dùng đã thử các tư thế cảm biến và không có giá đỡ. **Không yêu cầu làm lại bài cầm tay 1–6 ngay.** Hiệu chuẩn định lượng bằng gá vẫn là việc còn thiếu.
- Giữ dữ liệu gốc; không ép trung bình bản ghi kiểm tra về 0 rồi gọi đó là kiểm chứng bias độc lập.
- Dùng “mình/bạn” theo cách trao đổi của dự án này.

## 2. Mục tiêu và giới hạn của bản nộp

### Đầu ra cần hướng tới

- [ ] Một hub ESP32-S3 và **8 BMI270 thật**, có ID, cách gá và sơ đồ đấu nối.
- [ ] Thu/log dữ liệu từng node; phát hiện lỗi, stale/mất kết nối; lưu cấu hình, bias, thời gian và phiên bản phần mềm.
- [ ] Ước lượng hướng từng node, hiệu chỉnh hướng gắn và tính hướng tương đối.
- [ ] Giao diện hiển thị 8 node và dựng đường cong 3D theo mô hình hình học đã nêu rõ.
- [ ] Phân biệt rõ chế độ **mô phỏng / replay dữ liệu thật / trực tiếp phần cứng thật**.
- [ ] Mô hình cơ khí thẳng, cong C và cong S; khoảng cách giữa node được đo; có chuẩn đối chiếu và phép đo lặp.
- [ ] Báo cáo sai số, drift, độ lặp lại, tốc độ cập nhật, độ trễ và các ca lỗi quan sát được.
- [ ] Full code, dữ liệu, hướng dẫn chạy lại, báo cáo, video demo và slide bảo vệ.

### Giới hạn phải giữ trong diễn giải

- IMU đo gia tốc/vận tốc góc; **hướng không tự cho biết vị trí**. Dựng đường cong cần quy ước trục, hướng gắn, khoảng cách node và giả định hình học.
- Không dùng tích phân kép accel để khẳng định đã đo vị trí cột sống chính xác.
- BMI270 không có từ kế; yaw tuyệt đối không được xác định từ trọng lực. Mốc yaw ban đầu là quy ước, drift cần đo và báo cáo.
- Không ép yaw về 0 chỉ vì cảm biến đang đứng yên. Đứng yên không cung cấp chuẩn heading tuyệt đối.
- Demo tái dựng hình học bề mặt **chưa chứng minh khả năng đo góc Cobb X-quang hoặc chẩn đoán**.
- Mô phỏng giúp kiểm thuật toán; không thay bằng chứng phần cứng và không ghi mô phỏng thành kết quả thực nghiệm.

## 3. Cấu hình đã xác nhận — giữ làm mốc tái lập

| Thành phần | Cấu hình hiện tại |
|---|---|
| MCU | ESP32-S3 DevKit, bản N16R8 |
| Công cụ | VS Code + PlatformIO |
| Framework | Arduino |
| Cảm biến đang chạy | 1 BMI270 qua I²C |
| SDA / SCL | GPIO8 / GPIO9 |
| Địa chỉ hiện tại | `0x68` |
| I²C clock | 100 kHz |
| ODR cấu hình | Accel 100 Hz; gyro 100 Hz |
| Accel range | ±4 g |
| Gyro range | ±500 °/s |
| Serial / upload | 115200 baud |
| Cổng đã dùng | COM5; kiểm lại nếu máy đổi cổng |
| Driver | Bosch SensorAPI do người dùng cung cấp |

```ini
[env:esp32s3]
platform = espressif32
board = esp32-s3-devkitc-1
framework = arduino

board_upload.flash_size = 16MB
board_build.partitions = default_16MB.csv

monitor_speed = 115200
upload_speed = 115200
```

Snapshot API Bosch trong project: `41129fcfe39c583ee5462d79195741945d51c1fe`.
Các file core gốc: `bmi2.c`, `bmi2.h`, `bmi2_defs.h`, `bmi270.c`, `bmi270.h`; có giấy phép BSD và thông tin SHA256 đi kèm project.

Chưa cần dùng PSRAM cho bước ghi một sensor hiện tại; không tự thêm cờ PSRAM/USB hoặc đổi framework vào cấu hình đã chạy nếu chưa có lý do cụ thể.

### Kế hoạch mở rộng I²C

- [x] Người dùng xác nhận giữ I²C trước mắt; sẽ báo nếu chuyển SPI.
- [x] Đã nêu giới hạn địa chỉ BMI270: `0x68` hoặc `0x69`.
- [x] Đã đề xuất hướng dùng bộ chọn I²C 8 kênh, chẳng hạn TCA9548A, mỗi kênh một BMI270.
- [ ] Xác nhận module thực tế, pinout, nguồn/pull-up và bộ chọn kênh sẽ dùng.
- [ ] Chốt sơ đồ dây và danh sách linh kiện thực tế.
- [ ] Xác nhận đã đặt thêm linh kiện và ngày nhận dự kiến.
- [ ] Đo ngân sách bus/CPU/serial cho 8 node trước khi khẳng định 100 Hz/node đạt.

**Lưu ý:** 8 node qua bộ chọn kênh vẫn được đọc lần lượt. Cùng frame không đồng nghĩa cùng thời điểm lấy mẫu vật lý; không tự công bố skew <100/200 µs.

Tài liệu hãng: [BMI270 datasheet](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf), [TCA9548A](https://www.ti.com/product/TCA9548A).

## 4. Checklist những việc đã thực hiện

### A1 — Khởi tạo và dữ liệu một node

- [x] Xác nhận phần cứng và môi trường phát triển.
- [x] Giao tiếp I²C và khởi tạo BMI270 chạy được.
- [x] Nạp config và kiểm tra `INTERNAL_STATUS = 0x01`.
- [x] Cấu hình accel/gyro, đọc được sáu trục.
- [x] Đổi đơn vị theo range cấu hình.
- [x] Kiểm tra hướng/dấu accel: người dùng đã cung cấp +Z gần +1 g và −Z gần −1 g, đồng thời báo đã thử các tư thế.
- [x] Người dùng xác nhận đã xác định đủ ±X, ±Y, ±Z sau hướng dẫn nhận diện; không yêu cầu lặp lại để tiếp tục B3.2. Đây là xác nhận người dùng, chưa phải bộ dữ liệu chuẩn sáu mặt.
- [ ] Bộ dữ liệu hiệu chuẩn định lượng đầy đủ bằng gá/chuẩn độc lập.

`0x01` ở INTERNAL_STATUS khác mã thành công API `BMI2_OK = 0`.

### A2 — Bias gyro và kiểm chứng độc lập

- [x] Đo gyro tĩnh 60 giây để ước lượng bias.
- [x] Kiểm chứng bằng đoạn 60 giây mới, không dùng lại chính đoạn fit.
- [x] Từng trục đạt ngưỡng kiểm tra sơ bộ `abs(mean residual) < 0,05 °/s` trong phiên xác nhận.
- [x] Chuyển sang đo bias theo phiên thay vì cố dùng một bộ hằng số cho mọi lần bật nguồn.
- [x] Giải thích ảnh hưởng bias: offset vận tốc góc tích lũy thành sai lệch khi tích phân; trừ bias không loại hết nhiễu/drift.
- [ ] Xác thực bias/scale theo nhiệt độ và dài hạn.

### A3 — Thu và phân tích dữ liệu 60 giây

- [x] Logger Python tự thực hiện bias → kiểm chứng → ghi CSV.
- [x] Thu đủ bộ `static_01.csv`, `static_01.metadata.json`, `static_01.serial.bin`.
- [x] Phiên ghi hoàn tất, 5.933 dòng; không thiếu seq firmware, không có timestamp host lùi hay lỗi đọc được báo trong phiên.
- [x] Đối chiếu file và phân tích dữ liệu gốc.
- [x] Tạo biểu đồ accel, norm, gyro trước/sau bù bias, tilt và tích phân từng trục.
- [x] Ghi nhận giới hạn: ổn định tĩnh chưa phải độ đúng góc so với chuẩn.

### A4 — Chuẩn bị bước tiếp theo

- [x] Lập lịch rút gọn đến hạn nộp và bảo vệ theo mục tiêu 8 node.
- [x] Chuẩn bị full project và công cụ `analyze_long_static.py` để xem từng cửa sổ 60 giây.
- [x] Kiểm tra công cụ mới trên dữ liệu 60 giây đã có và dữ liệu giả lập: thời lượng thiếu, thay đổi residual ở phút cuối và counter wrap.
- [x] Người dùng thực hiện bản ghi 10 phút; có ngoại lệ chuyển động trong phút đầu.
- [x] Nhận đủ 5 file, đối chiếu hash/serial/tính lại summary và bảng từng phút; kết luận có giới hạn.
- [x] Bổ sung kiểm SD từng phút và cảnh báo excursion vào analyzer vì mean có thể bỏ qua xung ngắn.
- [x] Viết/test pilot quaternion offline trên mô phỏng nhiều trục, dt không đều và dữ liệu thật.
- [x] Người dùng gửi đủ ba file bài nghiêng X/Y lần đo lại; trợ lý tự tính pilot, đối chiếu dữ liệu và kiểm đồ thị.
- [x] Quan sát phản ứng roll/pitch chức năng; chưa xác nhận dấu trục vật lý bằng chuẩn.
- [x] Đã tính return comparison từ hai cửa sổ đủ yên trong tilt_cued_01; chỉ một lần đo, không chứng nhận repeatability.
- [ ] Độ đúng góc bằng chuẩn độc lập.
- [x] Chuẩn bị full logger có nhắc thao tác cho B3.2, kiểm ranh giới/không lặp/replay timestamp.
- [x] Nhận đủ ba file tilt_cued_01; metadata ghi đủ 9 cue đã phát, chưa đo latency hiển thị thực trên PC.
- [x] Kiểm hashes/serial/dữ liệu và tính lại pilot kp=2/s không đổi.
- [x] Chuẩn bị full project và HTML replay 3D từ dữ liệu thật; đã kiểm logic JS với DOM/Canvas giả lập.
- [x] Người dùng xác nhận đã xem được replay HTML trên máy; đánh giá “tạm tạm”, chưa chứng nhận độ đúng/chi tiết tương tác.
- [x] Đã viết/test live viewer một node; incremental khớp offline trên 5933 mẫu, mock serial/error/stop và headless GUI qua 7 kiểm tra.
- [x] Người dùng chạy live_view.py trên COM thật, báo cửa sổ hoạt động, đã gửi metadata/live summary.
- [x] Đối chiếu nội bộ hai JSON: bias PASS, raw=processed=5932, duration đủ60s, không filter error.
- [ ] Kiểm byte raw/serial/derived và độ đúng góc phiên live độc lập; chưa nhận các file này.

## 5. Kết quả đã xác nhận — chỉ áp dụng đúng phiên đo

### Phiên `static_01`

| Chỉ số | Kết quả |
|---|---:|
| Trạng thái logger | `complete` |
| Số dòng | 5.933 |
| Span giữa mẫu đầu/cuối | 59,994917 s |
| Tần số đọc quan sát của host | 98,875 Hz |
| Mean khoảng thời gian host | 10.113,776 µs |
| SD khoảng thời gian host | 318,137 µs |
| Khoảng thời gian host min / max | 8.917 / 11.000 µs |
| Thiếu seq firmware | 0 |
| Khoảng host >15 ms | 0 |
| Giá trị raw gần bão hòa theo QC | 0 |
| Norm accel trung bình | 1,00894855 g |
| Norm accel SD, population theo QC | 0,00092767 g |

Bias của **phiên này**, đơn vị °/s:

```text
X = -0.071063
Y = -0.367615
Z = -0.169035
```

Không tự hardcode bộ bias trên cho lần bật nguồn/điều kiện nhiệt khác.

| Kết quả gyro sau bù | X (°/s) | Y (°/s) | Z (°/s) |
|---|---:|---:|---:|
| Đoạn kiểm chứng 60 s độc lập | 0,001003 | −0,000849 | 0,001546 |
| Đoạn CSV 60 s tiếp theo | 0,002060 | −0,004136 | 0,003205 |
| SD sample trong đoạn CSV | 0,037039 | 0,039671 | 0,042592 |

Hai dòng mean ở trên là **hai đoạn khác nhau**, không phải hai kết quả mâu thuẫn.

Tilt từ accel trong đoạn CSV: roll mean −1,59538°, SD 0,04357°; pitch mean −0,19404°, SD 0,04246°. Các mean khác 0 có thể do độ nghiêng thực/offset/hướng gắn; chưa có mặt phẳng góc chuẩn để kết luận sai số tuyệt đối.

Tích phân từng trục gyro cuối phiên, trước → sau bù bias:

- X: −4,14075° → +0,12267°.
- Y: −22,30398° → −0,24895°.
- Z: −9,95038° → +0,19086°.

Đây là chẩn đoán tích phân vận tốc góc từng trục ở tư thế gần tĩnh, **không phải thuật toán attitude 3D tổng quát**.

SHA256 của CSV đã đối chiếu:

```text
6f989a553304275f1e1bb72adadcaa9b899260b4626e3af82470abc0632e61c3
```

### Phiên mới `static_10min_01` — đã kiểm tra độc lập

- [x] Đủ ba file gốc và hai file phân tích (`summary.json`, `minute_windows.csv`).
- [x] CSV/serial SHA256 khớp metadata; từng dòng serial khớp CSV; JSON events khớp metadata.
- [x] Tính lại summary/bảng 10 phút khớp (sai số dấu phẩy động cho phép 1e-11).
- [x] Firmware kết thúc theo duration, read_errors=0, 59.324 dòng, span=599,998829s.
- [x] Không thiếu/lùi seq, không timestamp lùi, không host interval >15ms, không bão hòa theo QC.
- [x] Nhận diện hai cụm xung; người dùng xác nhận có chạm nhầm.
- [ ] Toàn bộ 10 phút hoàn toàn đứng yên — KHÔNG kết luận đạt.
- [ ] Timing host SD <200µs — CHƯA đạt, thực tế 318,558µs.

| Chỉ số | Toàn phiên | Phân đoạn t>=60s, khoảng 9 phút |
|---|---:|---:|
| Số dòng | 59.324 | 53.391 |
| Norm mean (g) | 1,00854602 | 1,00854252 |
| Gyro mean X sau bias (°/s) | −0,005088 | −0,005607 |
| Gyro mean Y sau bias (°/s) | −0,010134 | −0,010770 |
| Gyro mean Z sau bias (°/s) | +0,004371 | +0,003114 |
| Gyro SD X (°/s) | 0,039078 | 0,037527 |
| Gyro SD Y (°/s) | 0,039697 | 0,039530 |
| Gyro SD Z (°/s) | 0,149321 | 0,042232 |

Bias đúng phiên mới XYZ = `[-0.080242, -0.325159, -0.162888]` °/s; không thay bằng bias của `static_01` cũ. Kiểm chứng trước stream residual XYZ = `[0.000173, -0.000819, 0.001149]` °/s, PASS ngưỡng sơ bộ.

Quanh 32,2s, gyro Z sau bias đạt +18,626°/s và accel thay đổi. Quanh 52,0s, gyro X có xung xuống −1,583°/s. Chạm nhầm giải thích hợp lý sự hiện diện chuyển động, nhưng không tự gán chắc chắn nguồn cho riêng cả hai cụm xung. Mean từng phút đều <0,05°/s không đủ khẳng định không chuyển động; phút đầu SD gyro Z=0,454736°/s.

Phần t>=60s là phân tích bổ sung chọn sau khi xem dữ liệu, **không phải tập kiểm định độc lập định trước**. Không xóa phút đầu trong raw. Tích phân toàn phiên chứa chuyển động thực; không gọi mọi thay đổi góc cuối phiên là drift.

SHA256 CSV mới: `978be0f702082f853f0603e265f67723b9eae3c90200e6d1fc7202d9d4145aa2`.

**Quyết định:** B1 đã đo/đã phân tích có ngoại lệ; đủ cơ sở tiến đến pilot hướng chức năng. Chưa hoàn tất TN1/timing/hiệu chuẩn định lượng. Chỉ cần đo lại một phiên hoàn toàn tĩnh khi cần dataset chuẩn “tĩnh 10 phút liên tục” để báo cáo noise/drift.

### Phiên `tilt_pilot_01` lần đo lại — B3.1 đã phân tích

- [x] Nhận ba file gốc; CSV/serial SHA256 và mọi dòng/events khớp.
- [x] `verification.pass=true`, `stillness_gate=true`; residual XYZ = `[0.001322,0.001535,-0.000342]` °/s.
- [x] Capture complete: 5.933 dòng, span 59,996921s, không lỗi đọc/gap/reset theo log.
- [x] Tự chạy `estimate_attitude.py` kp=2/s, không chỉnh tham số theo dữ liệu.
- [x] Roll có lượt nghiêng rõ, pitch có lượt nghiêng rõ sau đó.
- [ ] Chứng nhận toàn bộ trình tự đúng mốc hoặc có cửa sổ cuối yên — chưa đạt; 55–60s vẫn chuyển động.
- [ ] Độ đúng/chiều quay vật lý được xác thực độc lập — chưa có chuẩn góc và thông tin thao tác đủ chi tiết.

Bias đúng phiên XYZ: `[-0.089637,-0.338438,-0.160651]` °/s. `device.bias_verified=false` trong metadata là snapshot lúc handshake trước khi đo lại, KHÔNG phủ định kết quả `verification.pass=true` sau đó.

| Đại lượng | Kết quả quan sát |
|---|---|
| Mean roll/pitch đầu 0–5s | -1,5603° / -0,2065° |
| Roll cực tiểu | -24,5519° tại 24,94s |
| Pitch cực tiểu | -27,5256° tại 44,13s |
| Roll cực đại | +18,8482° tại 56,24s |
| Pitch cực đại | +18,5267° tại 52,05s |
| Mẫu cuối roll/pitch/yaw | -1,6377° / -0,1900° / +5,4061° |
| Host interval SD | 318,543µs, chưa đạt mục tiêu 200µs |

Mẫu cuối gần tilt đầu nhưng chỉ là một thời điểm, không thay cửa sổ yên. Không lấy mean 55–60s làm return error vì đoạn đó còn nghiêng rõ. Không gọi +5,4° yaw cuối là drift/error thuần: có thể xoay thật khi thao tác, chưa có chuẩn heading.

Norm động 0,846–1,436g có gia tốc chuyển động; không dùng tiêu chí tĩnh B1 chấm fail bài động. Bộ lọc norm gate chỉ là heuristic. Chưa chứng nhận độ chính xác góc.

SHA256 CSV: `a552732e0c22b72a3e208d72dcf67e20ad001bd4d56d8baec802952f7595e655`.

**Lịch sử trước lần thành công:** người dùng đã gửi console lần thất bại verification X=-0,243773°/s, stillness_gate=false, records=0. Sau đó đo lại cùng tên theo hướng dẫn chuyển/đổi tên bộ cũ; ba file hiện có là phiên thành công mới. Chưa có đủ file phiên lỗi để kết luận nguyên nhân cụ thể; không nhầm dữ liệu mới với log lỗi trước.

### Phiên `tilt_cued_01` — B3.2 đã kiểm

- [x] Ba file gốc đủ; hashes CSV/serial khớp; mọi dòng/events khớp nhau.
- [x] Capture complete, 5.933 dòng, span 59,996912s, read_errors=0, malformed=0, không seq/time lùi/gap.
- [x] Verify PASS, stillness_gate=true, residual XYZ `[0.001384,-0.003169,-0.000375]`°/s.
- [x] Cả cửa sổ 0–5s và 55–60s đạt gate tĩnh pilot (mean gyro <0,05°/s, SD <0,1°/s, norm mean trong 3% và SD <0,01g).
- [x] So sánh mean đầu/cuối, không loại mẫu trong cửa sổ, không fit lại bias/kp.
- [ ] Độ chính xác góc/độ lặp lại tổng quát/heading tuyệt đối — chưa chứng minh.

Bias đúng phiên XYZ `[-0.100289,-0.347429,-0.154121]`°/s.

| Đại lượng | Mean 0–5s | Mean 55–60s | Cuối trừ đầu |
|---|---:|---:|---:|
| Roll sau lọc | -1,515434° | -1,509079° | +0,006355° |
| Pitch sau lọc | -0,189042° | -0,185834° | +0,003208° |
| Yaw theo mốc đầu | +0,011094° | +2,005496° | +1,994402° |

Tilt từ accel cũng gần trở về (delta roll/pitch khoảng +0,00898°/+0,00890°). Bộ lọc có tham chiếu accel nên không lấy kết quả này làm chứng cứ độc lập về độ đúng gyro/scale. Không viết “độ chính xác 0,006°”. Delta yaw có thể chứa xoay thật; chưa có chuẩn heading để tách drift.

**Quan sát trục:** lượt đầu chủ yếu pitch (tới -24,98°), lượt sau roll (tới +16,48°), ngược prompt X rồi Y. Có thể do hiểu “nghiêng theo X” khác “quay quanh X”; chưa đủ cơ sở xác định nguyên nhân riêng. Giữ ax/ay và quaternion convention, không đổi trục để khớp prompt. Trong code quay quanh X -> roll, quanh Y -> pitch.

Host interval SD 318,549µs vẫn chưa đạt mục tiêu 200µs. Chưa quy nguyên nhân cho bo test/dây; code còn polling/delay và nhiều thành phần thời gian khác. CRC/ADC loss và hiệu chuẩn định lượng vẫn mở.

SHA256 CSV: `4fa0e45342ab288157f81d1aaad8f34f526e04e49f27a0b92bd9423d50a99417`.

**Quyết định:** B3.2 đã thực hiện và phân tích trong phạm vi pilot trở về một lần đo; chuyển B5.1 replay 3D một node. Kết luận này là trước khi người dùng chủ động yêu cầu đo lại gyro; yêu cầu đó sau này đã được thực hiện ở phiên retest; xem mục 6 mới nhất.

### Phiên đo lại gyro X/Y — B3.2R đã kiểm

- [x] Đủ ba file upload có hậu tố (1), phiên created_utc=2026-12-05T06:53:50.007151+00:00; khác phiên cued trước.
- [x] CSV/serial hashes khớp, mọi dòng/events khớp, QC tái tính khớp; 5.933 dòng/59,997912s, complete, không lỗi đọc/gap/seq-time lùi theo log.
- [x] Verify PASS, residual XYZ `[-0.002955,0.001206,0.000581]`°/s.
- [x] Lượt đầu 10–25s gx chiếm ưu thế, tín hiệu đi/về đổi dấu; lượt sau 30–45s gy chiếm ưu thế, đi/về đổi dấu.
- [x] Đầu/cuối đủ yên theo gate pilot, gyro sau bù gần 0.
- [ ] Trục Z bằng một bài quay riêng, dấu tuyệt đối theo thao tác tay phải và gyro scale/độ đúng góc — chưa chứng nhận.

Bias đúng phiên XYZ `[-0.092476,-0.339245,-0.159666]`°/s. Đoạn 10–25s gx min/max khoảng -59,14/+57,91°/s; 30–45s gy khoảng -60,44/+98,19°/s. Tỉ phần tổng bình phương vận tốc góc khoảng 88,66% ở X trong lượt đầu và 89,06% ở Y trong lượt sau; chỉ mô tả chuyển động, không phải tiêu chí đạt độc lập hoặc năng lượng vật lý.

Mean gyro sau bù 55–60s XYZ khoảng `[-0.00475,-0.00446,-0.00297]`°/s, SD khoảng `[0.03589,0.03815,0.04112]`°/s. Mean tilt cuối-đầu roll/pitch khoảng +0,00921°/+0,02396°; chỉ là return của một phiên, không phải độ chính xác có chuẩn.

**Euler gần điểm kỳ dị:** pitch tới khoảng -89,35°. Roll có bước đổi nhánh khoảng -359,48° ở t=39,9309s, trong khi quaternion chỉ đổi hướng khoảng 0,03236° ở bước đó. Không gọi đây là reset hoặc một vòng quay tức thời. Yaw unwrapped cuối khoảng -343,88° tương đương +16,12°; chênh mean yaw quy về [-180,180) khoảng +16,13°. Chưa có heading truth để tách xoay thật và drift; không công bố drift 344°.

Tỉ lệ/trục phụ cho thấy có quay chéo khi thao tác; không tự remap raw. Các đoạn ghi nhãn giữ nghiêng vẫn có thể đang quay; đánh giá theo dữ liệu, không theo cue đơn thuần.

SHA256 CSV mới: `f4475a0e092ffc57ced8e0932be3fd9618e25059b63224631af299af2c9e12fe`. Host interval SD=318,177µs còn chưa đạt mục tiêu 200µs; CSV chưa CRC, không suy zero ADC loss từ seq.

Trong gói mới, ba bản sao raw được đổi tên `gyro_xy_retest_01.csv`/`.metadata.json`/`.serial.bin`, nội dung/hash không đổi. Bộ lọc/firmware/logger giữ nguyên. Chỉ replay sửa thống nhất nhánh yaw giữa số hiện và đồ thị, không sửa kết quả bộ lọc hoặc raw.

### Những điều chưa được suy ra từ kết quả trên

- [ ] Chứng minh không mất mẫu ADC nội bộ. Seq hiện đếm dòng firmware, không phải bộ đếm ADC.
- [ ] Đạt jitter lấy mẫu vật lý. `t_us` hiện là thời điểm host bắt đầu đọc.
- [ ] Đạt mục tiêu host-interval SD <200 µs; hiện đo khoảng 318 µs.
- [ ] Có CRC trên dữ liệu truyền. CSV V3 hiện **chưa có CRC**.
- [ ] Hoàn tất toàn bộ TN1.
- [ ] Đạt độ chính xác góc, yaw tuyệt đối, đồng bộ 8 node hoặc độ chính xác đường cong.

## 6. B5.2 đã chạy thật; hệ trục hiển thị và bước tiếp theo

### Kết quả live_01 nhận ngày 06/12/2026

- [x] Người dùng báo cửa sổ hoạt động, nhưng mô hình cảm giác “chưa thật” về hướng X so với màn hình.
- [x] Hai JSON nội bộ thống nhất: status complete, completion_reason duration, requested_duration_reached true, processed_rows=raw_rows=metadata.qc.records=stream_end.rows=5932.
- [x] Bias verify PASS, stillness_gate true; residual XYZ [-0.002411,-0.006455,-0.000237]°/s.
- [x] filter_error=null; span raw theo QC 59,993901s, host rate98,86005Hz.
- [ ] Chưa kiểm trực tiếp các byte CSV/serial hoặc toàn bộ attitude: người dùng mới gửi hai JSON, không suy hashes đã xác minh chỉ vì hai chuỗi SHA trùng nhau.
- [ ] Chưa đo độ trễ GUI khách quan hay góc chuẩn độc lập.

Metadata/live summary cùng ghi CSV SHA256 `62adcfc253fe3a218dd7e732dc36a203db79a385c3137a6f836ef9aeab0a333a`. Đây là đối chiếu nội bộ, không phải hash lại từ raw đã nhận. Host interval SD319,372µs vẫn còn mở so mục tiêu200µs.

### Giải thích định hướng màn hình

Code hiện tại đặt camera đồ họa elev24/azim-55. Quaternion là sensor B -> world W, +Z W theo hướng trọng lực ở điều kiện phù hợp; yaw0 lúc khởi tạo là quy ước. Không có đo vị trí/hướng của màn hình và không có heading tuyệt đối. Vì vậy trục sensor trong hình không tự phải trùng cách người dùng nhìn module hướng về màn hình. Có thể đổi camera để xem, nhưng không thay góc ước lượng. Nếu cần hình khớp bố trí thật, phải định nghĩa tư thế tham chiếu và biến đổi sensor/world/display; không remap raw một cách tùy ý.

Với kiểm chức năng một node, quan sát phản ứng quay hữu ích. Với độ đúng cần góc ngoài độc lập; roll/pitch có tham chiếu trọng lực khi gần tĩnh, yaw chỉ tương đối và có thể trôi. Với nhiều node/dựng curve, common frame và sensor-to-body mounting calibration là bước cần thiết, không bỏ qua vì demo một node.

### Bước tiếp theo đang mở

- [ ] B2.2: chốt mốc tham chiếu/định nghĩa góc muốn kiểm, có góc ngoài để đánh giá độ đúng thay vì chỉ nhìn khối.
- [ ] B4: chuẩn bị hệ quy chiếu chung, hướng gắn node, mapping và phần cứng nhiều cảm biến.
- [ ] Nếu người dùng muốn điều tra cảm giác hướng/độ trễ bằng dữ liệu, nhận thêm raw CSV/serial/attitude đúng live_01; không bắt buộc đo lại chỉ để giải thích hệ trục.

### B4.4 mới nhất — crc_i2c_02 kiểm độc lập đủ bốn file: PASS một phiên thường

Người dùng gửi đủ CSV,serial.bin,events.jsonl,metadata.json. Đọc trực tiếp các bản upload, không sửa input; SHA256/bytes lưu trong báo cáo. Dùng script độc lập COBS/struct/zlib, không chỉ gọi decoder của logger rồi tin metadata.

- [x] V2 đã thực thi trên bo theo nguồn dữ liệu người dùng: firmware marker đúngv2, config readback/session/bias/verify có CRC, nguồnflag khôngsynthetic, mộtboot. Không cần yêu cầu build/nạp lại nếu tiếp thử cùngV2.
- [x] 5933rawN0OK+7OFFLINE; CSV47464dòng (41531OFFLINE), mọi raw/status/ID/seq/time khớp byte-decoded binary. Unitconversion khớp chính xác, ôOFFLINEtrống đúng.
- [x] 134event khớp JSONL; configuration/bias/verify/start/end khớp metadata; eventseq0…133 tăngliên tục. Tổng6067packetCRC/schemahợp lệ.
- [x] Frame_seq0…5932/read_seqN0 1…5933 liên tục; khôngrawrail; CRC/parse/read/tx lỗi0trongrun. Endcounts5933khớp; reasonduration.
- [x] Thời lượng từMCU run_start/end60,000962s; first→lastreadspan59,991852s; rate98,8800946reads/s. LỗiV1dừngsau1frame khôngxuấthiện ởphiên02 này.
- [x] Tái tính mọigatepilot khớp PASS, không nới ngưỡng và không refitbiasđểépzero.
- [x] Toàn bộ93blockCOBSloại nằm trướcREADY đầu, CRCmismatch0toànfile; không thuộccalibration/datarecording. Bytekhởi tạo giữnguyên, chưa quy nguồn chính xácboottext/nhiễu chỉtừfile.
- [ ] Chưa test dừng/reset/ngắt/kết nối lại trên phầncứng; làmphiênriêng sau hỏiđáp. Một phiênthường đạt chưa đồngnghĩa recovery/longterm đạt.
- [ ] Chưa độđúnggóc/AHRS-EKF/8SPI/headingsync/mountcal; giữgiới hạn cũ.

Bias dùng[-0,109900316,-0,386225078,-0,196263056]deg/s. Verify summary độc lập residual[-0,002024046,-0,004441586,+0,003430849]; count5933/60s/pass. Rawghi60s tínhlại mean corrected[-0,003158232,-0,007118882,+0,001177908], SD[0,045499677,0,042219671,0,045966750]deg/s. Calibrationrawkhôngđượclog nên không tính lại fit/SDcủachínhbias/verify; chỉđối chiếu summaryCRC và tínhrawđoạnthứba.

Normmean1,008798920g,SD0,001665200g,min/max0,984314758/1,032071819g; códaođộngngắn~11/25/45s, chưaquynguyênnhân, khônglọcmẫu/khôngyêucầuđolạiX/Yđểđạttransport. Khônggọiđâynoise-labhoàntoànbấtđộng.

Readintervalmean10113,258935µs,SDsample320,232937µs,median10000,min8875,max11000; >15ms0. SDchưa<200µs, khôngsuyADCsampleloss hoặcskewtámnode. MốcPCnhậnchỉkiểmnhấtquántrongfile, khôngtáitạotừbinary/latencychuẩn.

Báo cáo: [B4_4_CRC_I2C_02_REPORT.md](https://chatgpt.com/library?file_id=libfile_2f3e3ee9b82081919de1418a1da0788b&account_id=personal).
Bộkếtquả/scripts/JSON/PNG: [B4_4_CRC_I2C_02_RESULTS.zip](https://chatgpt.com/library?file_id=libfile_42893e3752a481919aa3622b99e5596e&account_id=personal).
Local `output/B4_4_CRC_I2C_02_REVIEW/`.

InputLibraryIDs đểtìmtiếp: CSVlibfile_c041b27c7b248191b52c44f26654544c; binarylibfile_078597a045ac81918ec54fc170cc4a50; eventslibfile_3bfba76ee3588191a8d65f002f724074; metalibfile_f9cc0145397c8191aea5e829239be7c0.

Cuối bước giải thích đạtphạmvi nào, hỏi còn phầnchưarõ rồi tiếp B4.5 dừng/reset/mấtluồng/kết nối lại. Không hỏi H/L ởbài truyền và không tự đổiSPI khi chưahardware.

### Lịch sử B4.4 — V1 lỗi timeout và bản sửa V2 trước khi nhận lượt02


**Bằng chứng người dùng:** B4.4 V1 build/upload và nhận được firmware/metadata/bias/verify; console ghi bias[-0,083641722,-0,393364535,-0,202039432]deg/s, sau đó1rawN0OK+7OFFLINE, frame/validcount khớp, CRC/read/tx0, norm≈1,009560754g. statusqc_failed vì run dừng sớm. User bổ sung run_end reason=no_data, frames_sent=valid_n0_sent=1, start_us128828612/end_us128837016, chỉ8404µs. Đây là log và mẩu metadata do user dán; **chưa đủ bốn file để xác thực byte/số học độc lập**.

**Nguyên nhân đã kiểm:** V1 dùng now lấy trướcI²C để trừ last_fresh lấy sauI²C, hai biếnuint64; nếu last_fresh>now thì phép trừ tràn thành số lớn và báo no_data nhầm. MockV1 không trôi clock trong I²C nên bỏ sót. Thêm clock I²C vào actual-main mock tái hiện đúng1frame/no_data trước khi sửa.

- [x] V2 lấy `timeout_now=nowUs()` sauI/O, guard timeout_now>=last_fresh trước trừ; giữ timeout1s, không hạ/nới QC.
- [x] Firmware/host marker cùng `bmi270_crc_i2c_one_v2`; logger in Connected firmware và run_end_reason. Raw/eventwire layout, baud460800/upload115200, filter/range/ODR, bias/verify và driver giữ nguyên.
- [x] 18rawprotocol+18live/session/actualmain-mock tests PASS, khôngskip. Thêm mockI²Cstatus150µs/data750µs, ADCtick độc lập; regression2s/60s và starvation. V2mock60s:6000N0/span59,9902s/reasonduration; genuine no_data vẫn dừng sau>1s và<1,1s từ fresh cuối. Không dùng số mock làm benchmark phần cứng.
- [x] Full V2ZIP33files cóREADME/FIX_NOTES/VALIDATION/SHA256; driver9filesgiữnguyênbaseline. V1source/ZIP không sửa để giữ dấu vết.
- [ ] Nạp firmwareV2 bằngPlatformIO trên bo thật (chưa toolchain/flashV2 tại môi trường tạo file), đóng monitor, dùng loggerV2. Chỉ thay Python không sửa lỗi đang chạy trênESP32.
- [ ] Chạy lại `py capture_crc.py --port COM5 --seconds 60 --out data/crc_i2c_02.csv --notes "B4.4 V2 timeout fix; one physical I2C node; static transport test"`; giữ yênbias60+verify60+ghi60, không cần gá/H/L, không sửa dây/nguỡng.
- [ ] Giữ bộcrc_i2c_01, nhận4file `_02` sauSAVED để phân tích. Chưa coi B4.4 phần cứng đạt chỉ vì V2testsqua. Nếu cần nguyên nhân01 chi tiết có thể nhận4file01; không cần chặn việc sửa bởi đã xác nhận reason/log và tái hiện bug.

V2 mới nhất: [BMI270_CRC_OneNode_I2C_v2_full.zip](https://chatgpt.com/library?file_id=libfile_44d470ce2c1c819183e229c482a8c630&account_id=personal).
Hướng dẫn V2: [B4_4_HUONG_DAN_CRC_I2C_V2.md](https://chatgpt.com/library?file_id=libfile_a53f4cc140648191b319cfd00a12fb67&account_id=personal).
Local `output/BMI270_CRC_OneNode_I2C_v2/`. Không nhầm folderV1 cùng tên tương tự. FullV2 thay hướng dẫn chạyV1 phía dưới; source/hash V1 giữlịchsử. SPI8node/EKF vẫn chưa triển khai.

### B4.4 V1 — lưu lịch sử chuẩn bị, bản mới dùng V2 ở trên


B4.3 trên máy người dùng đã PASS: 200clean/1600valid; faults195accepted/194complete,1CRC/1oversized/1EOF/1N3invalid/4missingobserved, đúng demo. Đây là kết quả SYNTHETIC, không phần cứng.

- [x] Full project riêng `output/BMI270_CRC_OneNode_I2C/`: src/main.cpp, PlatformIO, lib Bosch nguyên baseline, header encoder RAW8/event, Python live logger, requirements và hướng dẫn.
- [x] Một I²C ở N0; bảy OFFLINE. Giữ GPIO8/9,100kHz,0x68,ODR100Hz/±4g/±500dps/filter baseline; set Wire timeout20ms. Project mới Serial460800, upload115200; không thêm USB/PSRAM flags, không sửa project cũ.
- [x] RAW8 type1 byte layout giữ B4.3; type2 event JSON≤2048byte có COBS/CRC. Command ASCII STOP/HELLO/OPEN/BIAS/VERIFY/START theo dòng chưa CRC hai chiều; kiểm phản hồi session/duration/config. Không in ASCII debug xen binary.
- [x] OPEN session128bit, readback config, bias60s rồi verify60s độc lập (mỗi pha chờ3s), raw trước app bias, run_end đếm số frame/read/tx. Lấy raw theo fresh pair, không sao chép cache/node.
- [x] Logger live bảo vệ4file không ghi đè, giữ raw bytes/event/metadata, chỉ đổi đơn vị sau config/bias verify hợp lệ; CRC/seq/time/source/session/count/readrate gates, boot đổi hoặc stream stale thì dừng và giữ file. BảyOFFLINE là điều kiện đúng. Có end packet đối chiếu số đếm.
- [x] 18 kiểm protocol cũ +15 kiểm mới host/mocks PASS, không skip. Actual main.cpp được g++C++11 compile với real Bosch headers nhưng mock Arduino/Wire/clock/Bosch calls; mô phỏng60s bias+60sverify+2s raw200N0/1400OFFLINE. Không gọi đây là test Bosch core/ESP32.
- [x] 9 file lib Bosch byte-identical baseline, ZIP32files/SHA256 và nội dung kiểm khớp; full source/README/VALIDATION đều có.
- [ ] **Build PlatformIO thật chưa chạy ở môi trường tạo file vì thiếu toolchain.** Người dùng Build/Upload trên VSCode; gửi lỗi nếu có. Chưa flash/COM/bench/physical data.
- [ ] Chạy `py -m pip install -r requirements.txt`, rồi `py capture_crc.py --port COM5 --seconds 60 --out data/crc_i2c_01.csv --notes "B4.4 one physical I2C node; static transport test"`. Đóng Serial Monitor, giữ yên cả lượt đầu, không kê góc hoặc thử ngắt/reset trong `_01`.
- [ ] Nhận/phân tích4file .csv/.serial.bin/.metadata.json/.events.jsonl; logstatuscomplete là pilottransport gate, chưa accuracy/ADC completeness/sync8.
- [ ] Sau đánh giá phiên thường mới làm lượt lỗi reset/ngừng/kết nối lại, rồi ghép pipeline hướng trước khi SPI về; không tự tuyên bố các ca lỗi phần cứng đã thử.

Project: [BMI270_CRC_OneNode_I2C_full.zip](https://chatgpt.com/library?file_id=libfile_152befbf16388191bcc126163b8487b3&account_id=personal).
Hướng dẫn: [B4_4_HUONG_DAN_CRC_I2C.md](https://chatgpt.com/library?file_id=libfile_ada4906d43d48191a1e784e00383bfa8&account_id=personal).

Không cần H/L, không hỏi lại gá ở bài này. Không dùng capture_bmi270.py hoặc decoder B4.3 raw-only để đọc stream event mới. Metadata marker source là hardware-claim cần xác thực dữ liệu/thiết bị; không dùng biên bản mock như bằng chứng đo thật. SPI đích/8node và EKF chưa triển khai.

### B4.1 quyết định mới nhất — SPI đã chốt, chờ hàng khoảng một tuần

Người dùng xác nhận: “chốt SPI nhé nhưng hàng phải tuần nữa, hiện tại vẫn là 1 BMI270 dùng i2c và esp32 s3 devkit”.

- [x] Hệ cuối: **8 BMI270 qua SPI + ESP32-S3 DevKit N16R8**. Không hỏi lại chọn I²C/SPI hoặc giảm node.
- [x] Tách rõ phần cứng hiện có: **1 BMI270 I²C**, giữ SDA8/SCL9 và project đã chạy để kiểm trước.
- [ ] Hàng SPI dự kiến khoảng một tuần nữa; chưa có link/pinout/nguồn cụ thể, chưa chốt GPIO, chưa nhận/đọc thử SPI.
- Trong lúc chờ: hoàn tất B4.3 PC và chuẩn bị B4.4 một I²C thật gửi CRC/metadata, kiểm seq/thời gian/live timeout. Firmware/logger chung là phần sẽ tái sử dụng khi đổi lớp bus.
- Khi hàng về: kiểm một SPI (chip/init/config/6 trục/bias-verify/CRC), rồi hai CS riêng, rồi đủ8; không đo lại toàn bộ bài X/Y chỉ vì đổi bus nhưng phải kiểm phần transport và từng module mới.
- NodeID/hệ trục, hình học, logger/CRC và phân tích vẫn giữ; bias phải lấy theo module/phiên mới. Chưa tự coi code I²C đã kiểm là SPI đã kiểm.
- TCA/I²C nhiều node chỉ còn tài liệu đối chiếu lịch sử, không phải danh sách cần mua cho cấu hình SPI đã chọn.

### B4.3 mới nhất — giao thức prototype 8 node, kiểm offline đã qua

Người dùng nói “mình đã xem hết các chức năng rồi hãy qua bước kế tiếp”: ghi nhận B5 đã được người dùng xem/thử, không yêu cầu quay lại mở HTML. Đã chuyển sang hợp đồng truyền dữ liệu 8 node.

- [x] Header 24 byte + 8 records × 32 byte + CRC32 = 284 byte; COBS và delimiter 0, tối đa 287 byte wire. Little-endian, không truyền trực tiếp struct memory.
- [x] NodeID 0–7, OK/NOT_READY/IO_ERROR/OFFLINE/STALE, kết quả API, read_seq, MCU read/attempt time u64, sensor counter raw 24 bit, 6 raw i16 trước app bias; mode SYNTHETIC có flag riêng.
- [x] Không nhận cache cũ như raw mới; node lỗi có placeholder trên wire nhưng CSV để ô trục trống. CRC của gói và trạng thái node là hai lớp khác nhau.
- [x] Python encoder/decoder, bounded parser chống block dài, kiểm seq/time/boot, offline CSV/QC; portable encoder C++11 và fixture đối chiếu. Chưa receiver live/timeout thực/handshake metadata.
- [x] 18 tests host PASS, không skip. C++ g++ C++11 với cảnh báo thành lỗi, 256 frame khớp từng byte với Python; 2272 single-bit mutations của body bị CRC từ chối trong bài kiểm.
- [x] Demo sạch: 200 gói/1600 node records. Demo lỗi: 195 gói qua CRC/schema, 194 gói đủ node/order, CRC error1, oversized1, EOF dở1, lỗi N3 một record, thiếu4 frame seq quan sát giữa các gói. Không suy mất ADC hoặc seq cuối chưa có end marker.
- [x] Tính ngân sách UART 8N1: tối đa 28700 B/s cho100batch/s; 115200 không đủ, 460800 tải62,3%, 921600 tải31,1% lý thuyết. NativeUSB cần xác định/đo riêng; chưa đổi baud baseline, chưa chứng minh100Hz/node/bus/timing.
- [x] Người dùng đã chạy `py demo_protocol.py` và gửi output PASS đúng counts; đây là kiểm PC/SYNTHETIC, không phần cứng.
- [x] Đã viết full project B4.4 và kiểm host/mocks; xem mục mới nhất.
- [ ] Build/flash/ghi thật và phân tích dữ liệu B4.4 vẫn chờ người dùng.
- [ ] Hai→tám node thật, căn heading/gá/bias, timing/thông lượng bus, kiểm đường cong thật vẫn mở. EKF offline chưa triển khai.

Tệp: [BMI270_Protocol8_Prototype_full.zip](https://chatgpt.com/library?file_id=libfile_938ce43d2adc819182f59f783c28835c&account_id=personal) và [B4_3_GIAO_THUC_8_NODE.md](https://chatgpt.com/library?file_id=libfile_8011cca778448191a862eaebda0c2358&account_id=personal).
Local project `output/BMI270_Protocol8_Prototype/`, có README/VALIDATION/demo_output, ZIP16file/manifestSHA256. Encoder header chưa là firmware hoàn chỉnh, không yêu cầu user chắp vào code cũ. Format mới không đọc trực tiếp file CSV/binary legacy. Không coi source flag hoặc boot token là bằng chứng nguồn thật/UID duy nhất; metadata/cấu hình/phiên phải khớp trước đổi đơn vị. Lỗi timestamp là read-time; CRC không đo angle accuracy.

### B5 — mô phỏng đã triển khai; người dùng xác nhận xem hết chức năng


Người dùng trả lời “oke hãy tiếp tục” sau B4.2. Đã làm full project mô phỏng độc lập với project ESP32:

- [x] HTML ngoại tuyến, không CDN/COM/ESP32; chọn thẳng/C/S/cung xoắn 3D, 11 mức uốn, xoay chung và xoay camera riêng.
- [x] Tám quaternion cùng hệ W → đổi trục gá → tiếp tuyến +X_C → 7 bước tích phân hình thang. Tám điểm, không tạo nhầm tám đoạn.
- [x] Tham chiếu giải tích độc lập với phép tích phân; khoảng cách giả lập 7 × 5 cm, không phải số đo mô hình thật và không lấy L/h bài X/Y.
- [x] Thử lỗi có chủ đích: yaw khác nhau theo node; N3 gắn xoay 90° có/tắt hiệu chỉnh; thiếu N4 từ chối frame và bỏ đường dựng cũ.
- [x] Python standard library: 14 kiểm toán học qua. JavaScript thực trong HTML: 44 trạng thái khớp Python với Node VM và DOM/canvas giả lập; không gọi đây là kiểm render browser.
- [x] JSON/CSV giả lập, báo cáo, PNG so sánh matplotlib đã xem; ZIP 17 file có manifest SHA256, kiểm nội dung khớp.
- [ ] Kiểm render/layout bằng trình duyệt thật: chưa thực hiện được. Binary Chromium hệ thống thiếu, tải Playwright Chromium HTTP 403. Có script kiểm browser tùy chọn nhưng chưa có BROWSER_VALIDATION.json thành công.
- [x] Người dùng xác nhận đã xem hết chức năng và yêu cầu bước tiếp; đã chuyển B4.3. Xác nhận này là review chức năng của người dùng, không thay một bộ kiểm render tự động.
- [ ] Heading chung, hướng gá/khoảng cách thật, AHRS nhiều node, giao tiếp/CRC/timing và 8 cảm biến thật vẫn chưa triển khai/kiểm chứng.

Max sai lệch tại 8 điểm khi không thêm lỗi, mức uốn 100%: thẳng ≈0 mm; C **1,593318 mm**; S **4,380599 mm**; cung xoắn **1,959903 mm**. Đây là sai số tích phân hình học so nghiệm giả lập, **không phải sai số BMI270**. Metric so các điểm cùng chiều dài dọc mô hình, không nearest-distance tới spline. Chưa có AHRS/Kalman/noise/bias/da mềm trong mô phỏng này.

Full project: [BMI270_Curve8_Simulation_full.zip](https://chatgpt.com/library?file_id=libfile_407baed30c4881919c0444a56a1fbf3a&account_id=personal).
Bản xem độc lập: [demo_curve8.html](https://chatgpt.com/library?file_id=libfile_b33e38b7c6248191894df72e4d2bf88d&account_id=personal).
File cục bộ: `output/BMI270_Curve8_Simulation/`, báo cáo `B5_KET_QUA_MO_PHONG.md`, biên bản `VALIDATION.json` và `JS_VALIDATION.json` trong ZIP. Không nạp firmware mới, không yêu cầu thu CSV mới ở bước này.

### B4.2 mới nhất — tiếp tục sau Y04, độc lập lựa chọn bus

Người dùng yêu cầu tiếp tục công việc sau khi Y04 hoàn thành. Đã chuyển từ thảo luận chọn bus sang chuẩn bị quy ước để dựng hình:

- [x] Soạn NodeID 0–7 từ A tới B; ID logic khác kênh I²C/GPIO CS.
- [x] Chọn 8 vị trí, 7 khoảng d0…d6 dọc mô hình; chưa có số đo thật.
- [x] Định nghĩa W: +Z lên, +X dọc mô hình thẳng ban đầu trên bàn; C: +X tiếp tuyến A→B, +Z ra khỏi mặt gá. Ưu tiên sensor trùng C; nếu xoay phải lưu R_SC, R_WC = R_WS · R_SC.
- [x] Nêu yêu cầu căn heading chung bằng gá/điều kiện ban đầu; yaw=0 riêng ở tư thế tùy ý không đủ. Không xóa độ cong ban đầu bằng cách ép mọi node về identity.
- [x] Chọn baseline tích phân hình thang p_next = p + d(t_i+t_next)/2; ghi rõ sai số rời rạc và dây cung không phải chiều dài dọc vật liệu.
- [ ] Người dùng đánh dấu +X/+Y/+Z và nhãn N0 trên gá hiện tại; chưa xác nhận đã làm.
- [x] B5: đã triển khai mô phỏng thẳng/C/S/cong 3D, kiểm toán học và JavaScript; xem mục B5 mới nhất. Người dùng đã xác nhận xem hết chức năng; tiếp B4.3.
- [ ] Căn hướng, đo khoảng cách, gá và kiểm 8 node thật; chưa hoàn thành.

Tài liệu: [B4_2_NODEID_HE_TRUC_HUONG_GAN.md](https://chatgpt.com/library?file_id=libfile_21f9ef0d1bac8191af62d30e8e50f0e8&account_id=personal).

Không cần đo lại X/Y, không nạp code mới ở bước quy ước. Việc chọn module/bus vẫn mở và không chặn mô phỏng. EKF chưa triển khai, giữ trong hạng mục so sánh offline. Cuối bước giải thích các quy ước và hỏi phần chưa rõ trước khi chuyển B5.

### Lịch sử B4.1 — quyền chọn module trước khi người dùng chốt SPI

- [x] Người dùng: **“mình có thể lựa chọn… moduleSPI hoặc modulexàiI²C”**. Khuyến nghịI²Ctrướcdựaquá nhiều vào5chânmodulehiệntại;khôngdùnglýdođóđểépI²Ccho8modulemới.
- [x] Đềxuấtmới: **ưu tiênSPI4dây nếu breakout phù hợp mua sẵn và về cùng tiến độ**,tốtnhấtloạiđưa đủchânhỗtrợcảSPI/I²C. NếuSPIcầnthiếtkếPCB/hàn sửahoặchàngtrễ,giữI²C+TCAcho demo.
- [x] SPI8node:chungSCK/MOSI/MISO,CSriêng8node,khoảng11GPIOtínhiệunếuchọntrựctiếp,chưaINT. GPIOCSdo phầnmềm điềukhiểnkhiphùhợp,khôngcoichipđãcó8CSautomatictrong1controller.
- [x] Tiêuchímodule:đưaSCK/SCL,MOSI/SDI/SDA,MISO/SDO,CS/CSB,nguồn/GND;logic3,3Vphùhợp,cósơđồnguồn/chọngiaotiếp.INTđưarađượclàlợithế. KhôngtựđổiINTthànhCS/MISO.
- [ ] Đãhỏitên/linkmoduleSPIđangcânnhắc;chờthôngtinđểsoátpinout/nguồn/thờigiangiao. Chưasảnphẩmcụthể,chưangườidùngchốtmuahaychuyểnbus.
- [ ] CâuhỏistatusTCAlúctrướckhôngcònlàblockerchoquyếtđịnhmuaSPI. KhôngđềnghịmuaTCAtrướckhichọnhướngmodule.
- [ ] Giữ1BMI_I²Cđangcócho baseline;khônghànphá/chuyểnbusgiảkhimodulethiếuCS/SDO. Tronglúcchờmodulemới,chuẩnbịnodeID/hệtrụcvàmôphỏng8nodecónhãn.
- [ ] KhicóSPI:fullprojectthử1BMI_SPIđầu tiên(CHIP_ID/config/6trục/biasverify),rồi2CSriêng→8node.Mỗi sensorcóbias/hướnggắnriêng. CodeSPIchưaviết/nạp/kiểmtrongbướctưvấn.
- [ ] Khônghứađổichỉmộtdònghoặcchắcđạt100Hz/node;đườngSPI/dây/PCbandwidth/timestamp/CRCvẫncầnđo.SPIkhôngtựchuẩnYaw,đồngbộADC,hiệuchuẩncảm biếnhoặcsửalớpmềm.

TàiliệuB4.1đãđượcđổikhuyếnnghị,lưuphươngánI²Cchỉlàdựphòngđểđốichiếu:[B4_1_I2C_HAY_SPI.md](https://chatgpt.com/library?file_id=libfile_0a446439f1cc8191b83d911df686a360&account_id=personal).

### Lịch sử trước khi làm rõ quyền chọn module — đề xuất I²C cho loại5chân

- [x] UsernóiY03do thao tác,đãthayY04vàyêucầutiếp. ĐiểmhỏiđápsauX/Yđãqua;khôngbắtđo lạiY03,cácphiengốcvẫngiữ.
- [x] UserchốtMCU**ESP32-S3DevKitN16R8**. Hiện**1BMI270**,dựkiến cóbộ**8trongtuầnsau**;chưaxácnhậnđãnhậnhoặcngàygiaochínhthức,khôngtựgánsốlượngđãcó8.
- [x] ModuleBMIhiệntạichỉin**VCC,GND,INT,SDA,SCL**. Đây làpinoutdo usercungcấp,chưasơđồđiện/regulator/pull-up.
- [x] UserđềnghịchoýkiếnI²ChaySPI. **KhuyếnnghịI²CquaTCA9548Acho demo**đểtậndụngmodule5chân;SPIcầnđưaraCSB/SDOhoặcthaymodule/PCB. KhôngkhẳngđịnhchipkhônghỗtrợSPIhoặctựđổiINTthànhCS/MISO.
- [x] Đãđối chiếuTI/Boschchínhthức,lậptàiliệuđềxuấtI²C/SPI,mappingNodeID0–7→nhánh0–7,1BMI/nhánh,mộtkênhmỗi lúc nếu trùngđịa chỉ. TCA0x70khiA0–A2low;BMIhiệntại0x68,chỉcó0x68/0x69nênkhôngnốicả8trựctiếptrùngđịa chỉ.
- [x] Đãtínhgiớihạnthiếtkế:lịchđọcchọnmux+12byte/nodecầnít nhất153SCLclock/node,lượt100Hz×8=122.400clock/s,100kHzkhôngđủcholịchđónày;TCAmax400kHz. Đây làcận dưới,chưabenchmark8node.
- [x] LogUART1152008N1tối đa11.520B/s,800bảnđọc/schỉ14,4B/bản;khôngnhânCSV1nodehiệntạithành8node100Hzmặcđịnh.Sẽthiếtkếgóihiệuquả/CRC/baudsaubenchmark,kiểmnativeUSB-CDC/UARTtrướcchốt.
- [ ] **Chờtrảlờifocusedquestion:TCA9548Ađãcó/đãđặt/chưacó.**Khôngtựcoilàđãcó. Đãhỏilạimộtcâuvìcâutrảlờigộptrướcchưachostatusmux.
- [ ] ChọnbreakoutTCA9548Adùngđược3,3V,8cặpSDn/SCn,tốtnhấtcóRESET;kiểmpull-up/nguồnthậtcủamodule. ChưachốtGPIORESET,nguồn8nodetảithậthoặcdây dài.
- [ ] KhicóTCA:dùng1BMIqua nhánh0scan/CHIP_ID/INTERNAL_STATUS/6trục,so baseline;chưacode/flashmuxtrongbướctưvấnnày.Sauđó2BMIrồi8BMIcódữliệuđộc lập/timestamp/status/biasriêng.
- [ ] Nếuchưacómux:chuẩnbịNodeID/hệtrụcvàmôphỏnghìnhhọc8nodecónhãntronglúcchờlinhkiện.Khôngsaochép1BMIthành8vàgọilàhệthật.
- [ ] Chưachốt100Hz/node,dòADCsynchro,skew,CRCschema/baud. SPIcũngkhôngtựđồngbộ8ADCs;chưamultinodebenchmarks.

Tàiliệu:[B4_1_I2C_HAY_SPI.md](https://chatgpt.com/library?file_id=libfile_0a446439f1cc8191b83d911df686a360&account_id=personal).

### Kết quả mới nhất07/12 — Y01/Y02/Y04 đã đủ bài lặp Y sơ bộ

- [x] Y04đủ5file,5933dòng/60s,biasverifyPASSresidualXYZ[-0,003130;-0,003928;-0,000036]°/s,hashraw/serial/derived,mọidòng/events,seq/time,batchquaternion/Euler,derivedacc/gyrođềukhớp;read_errors0,filter_errornull,QCkhôngchạmrail.
- [x] Y04cửa sổđịnhtrướcPitchđầu-0,637315°,kê+32,361670°,cuối-0,643901°;delta+32,998985°,chênhmốc-0,114308°;returnPitch-0,006585°,Roll-0,014924°. KêSDPitch0,006941°. BaselinecóbiếnthiênnhỏgyroXmax1,322°/s,SD0,09436°/sđượcgiữghi chú,khônggọituyệtđốibấtđộng.
- [x] TổnghợpY01/Y02/Y04:deltaPitchđộlớn[34,711909;34,253179;32,998985]°,mean33,988024°,SDmẫugiữalượt0,886712°,range1,712924°,mớin=3mộtmứcnghiêng/mộtchiều.
- [x] ReturnPitch01/02/04=[+0,005606;+0,020568;-0,006585]°,maxabs0,020568°;returnRoll=[-0,005002;+0,022579;-0,014924]°,maxabs0,022579°. Khôngcoilàaccuracy0,023°.
- [x] GeometryY10,8/5,9,mốc33,113293°cóđiềukiện;chênhđộlớnso mốc[+1,598616;+1,139886;-0,114308]°,mean+0,874732°. Chênhlệchgiữalượtlàgiớihạnphươngpháp/gá/cảm biến/bộlọc,khôngquyriêngnguồnkhi chưađối chiếu.
- [x] ChốtbàiđolặpYsơbộđãthựchiệnvàphântích;khôngyêucầuY05chỉđểcóthêmkếtquảgầnmốc. Y03rơi/chạmrailvẫngiữnguyênchẩnđoán,khônggộpbachukỳkênguyênvẹn.
- [x] CùngbàiX03/04/05đãcóbộmốcchứcnăng/quay-trởvềX/Ymộtcảmbiến. Chưađộđúngchuẩn,hiệuchuẩnnội tạinhiềugóc/haichiều/nhiệt,yaw/timingADC/nhiềunode/curve.
- [ ] ĐiểmhỏiđápsaukếtquảtổnghợpY:giảithíchSDgiữalượt/rangevàreturnkhácaccuracy;chờphầnchưahiểurồitiếplộtrình.
- [x] Đã tiếp B4.2 sau hỏi đáp; soạn ID/hệ trục/hướng gắn độc lập giao tiếp.
- [x] Sau hỏi đáp B4.2, đã triển khai B5 mô phỏng 8 node; chờ xác nhận mở HTML. Phần cứng/hiệu chuẩn thực vẫn mở; chưa chuyển SPI, chưa triển khai EKF.

Báocáo:[B2_2C_Y_01_02_04_REPORT.md](https://chatgpt.com/library?file_id=libfile_9eee0db03abc81918c6a7d4c785f0183&account_id=personal).
Góikếtquả:[B2_2C_Y_01_02_04_RESULTS.zip](https://chatgpt.com/library?file_id=libfile_321d286466248191a90f961145e6a74b&account_id=personal).

### Kết quả trước đó — Y01/Y02/Y03 có ngoại lệ rơi, giữ lịch sử

- [x] Nhận đủ10fileY02/Y03,đối chiếu cùngY01:mọi hashraw/serial/derived,mọi dòng/events,seq/time,batchquaternion/Euler vàderivedacc/gyrođềukhớp. Mỗi phiên5933dòng/60s,read_errors0,filter_errornull,biasverifyPASS;geometryY10,8/5,9/33,113293°khớpmetadata.
- [x] Y02deltaPitch=34,253179°,chênhmốc+1,139886°,returnPitch+0,020568°/Roll+0,022579°. Cửa sổđịnhtrước5–9/25–34/50–59stươngđốiổnđịnh.
- [x] Y03deltaPitch=35,456008°,chênhmốc+2,342715°,returnPitch-0,115198°/Roll+0,000775°. Cửa sổsauđótươngđốiyênnhưngcósựcốtrướcđó.
- [x] Userxácnhận**Y03rơirồinânglại**.RawgyroY=-32768ở16,076912và16,086912s,2mẫuchạmrail;normtoànphiên0,225–1,920g. Khônggọilàdrifthoặclỗibias/GUI;khôngdùngđoạnclipđánhgiáquaynhanh.
- [x] GiữY03nguyêntrạnglàmchẩnđoán,mô tảcửa sổsaurơinhưng**khônggộpnhưlượtkêkhônggiánđoạn**vìđiểmtựa/gócgásaukêlạichưaxáclập. Quyếtđịnhsửdụngsaukiểmtracevàxácnhậnuser,khôngphảichọnloạichỉvìgóccao;khônggiấu03.
- [x] Hai lượtY01/Y02khôngbárơicómeanDeltaPitch34,482544°,SDmẫu0,324371°,range0,458730°,mớin=2,chưabài3lượtkênguyênvẹn. Cảhaitrênmốc1,140–1,599°,chưatáchnguồngá/hiệuchuẩn/bộlọc.
- [x] Mô tảcả3cửa sổnếucần:mean34,807032°,SD0,607030°,range1,202829°;**khônggọilàđộlặp3lượtsạch**vìY03rơi.
- [ ] Bổsung **angle_y_04**,giữL10,8/h5,9,Ysong songmépxoay/vuônggócAB,gávững,dâychùng,cùngnhắc vàcửa sổ. DùnglạiprojectXY,khôngđổicode/firmware. Khôngbắtphảikhớpmốcmớinhậnfile.
- [ ] SauY04đánhgiácùngY01/Y02đủ3lượtnếuhợplệ;rồihỏiphầnchưahiểutrướcchuyểnbước. Chưaaccuracychuẩn/độlặpphổquát,khôngchỉnhL/h/scale/biasđểépfit.

```powershell
py live_view.py --port COM5 --seconds 60 --protocol reference-y --reference-length-cm 10.8 --reference-height-cm 5.9 --out data/angle_y_04.csv
```

Báocáo:[B2_2C_Y_01_03_REPORT.md](https://chatgpt.com/library?file_id=libfile_5bbb7f4242a48191a40f1530608859ad&account_id=personal).
Góikếtquả:[B2_2C_Y_01_03_RESULTS.zip](https://chatgpt.com/library?file_id=libfile_e577509c7a6c8191bb94f68e1776a48a&account_id=personal).

### Kết quả trước đó — Y01, giữ để đối chiếu

- [x] Đủ5fileY01,5933dòng/60s,biasverifyPASSresidualXYZ[+0,000118;+0,002806;-0,000185]°/s;hashraw/serial/derived,mọidòng/events,seq/time,batchquaternion/Euler,derivedacc/gyrokhớp;read_errors0,filter_errornull.
- [x] ProtocolY đã chạyCOMthật theo filelog;axisY,geometryL10,8/h5,9,mốc33,113293°,đủ5cue khớp.CuekhôngxácthựclatencyGUI/đúngmọimốcthao tác.
- [x] Cửa sổđịnhtrước5–9sPitch=-0,484141°/SD0,004055°;25–34s=+34,227768°/SD0,013666°;50–59s=-0,478535°/SD0,004862°. Khôngthaycửa sổ saukhixemdata.
- [x] DeltaPitch=+34,711909°,chênhđộlớnso mốc+1,598616°cóđiềukiện;returnPitch+0,005606°,Roll-0,005002°,Yaw-0,026609°. Khôngcoireturnnhỏlàaccuracy0,006°.
- [x] Kêcóbiếnthiênnhỏgần31s,gyroYmax1,405°/s,SD0,07665°/s;giữghi chú,chưagọilàtuyệtđốitĩnh.Đầu/cuốitươngđốiổnđịnh.Nâng12–17s,hạ37–40s,cửa sổvẫnngoàichuyểnđộngchính.
- [x] GócchiếuYtừacceltrungbìnhdelta≈34,71635°,gócgiữahaihướngtrọnglực≈34,71252°khớpdeltaPitch.CùngnguồnIMUnênkhôngphảichuẩnđộc lập;chưatáchnguồnchênh1,599°.
- [ ] ChưađộlặpY/accuracychuẩnvàchưaquytáchsai sốgá/hiệuchuẩn/bộlọc.CầnY02/03cùnggáđểđánhgiáđộlặp,rồiưu tiênkiểmgá/hiệuchuẩnnếuchênhlặp.
- [ ] Hiệndừnggiảithíchvàhỏiphầnchưahiểu,sauđómớihướngdẫnY02/03;khôngđổicode/firmware,biaspolicyhoặcremapraw.EKFvẫnkếhoạchriêng.

### Lịch sử chuẩn bị B2.2c — protocol và gáY

- [x] Người dùng nhận xét lệch vị trí kê có thể gây chênh giữa lượt X và yêu cầu tiếp. Ghi nhận đây là khả năng, chưa quy toàn bộ sai số cho gá khi chưa tách nguồn.
- [x] Chốt lại hình học Y riêng: **L=10,8cm, h=5,9cm**, theo câu trả lời mới; mốc có điều kiện **33,11329257°**. Không đính chính kích thước X16,2cm/h5,9cm đã dùng.
- [x] Với Y, **Y song song mép xoay A, vuông góc AB**, +Z lên khi phẳng. So mức thay đổi **Pitch** và kiểm trở về, không lấy số Pitch cuối trực tiếp so mốc nếu góc đầu khác0.
- [x] Đã tạo full project [BMI270_AngleReference_XY_full.zip](https://chatgpt.com/library?file_id=libfile_f08c7acb6b108191849c38e2be9c717c&account_id=personal). Thêm reference-y vào CLI/capture/live, metadata axisY và geometry theo tham số; không remap raw.
- [x] Nhắc 0/10/15/35/40s có nhãnY/Pitch; sửa vị trí chữ trạng thái hai dòng tránh đè tiêu đề. Firmware, BoschAPI, PlatformIO, AttitudeStream, batch filter, kp và bias policy không đổi.
- [x] 12 test offline/mock PASS (10 cũ +2Y), kiểm CLI có reference-y, xem ảnhGUIheadless, kiểm ZIP và byte core không đổi. Chưa chạy protocolY trên máy Windows/COM thật; snapshot dùng examples/mock, không phải dữ liệuY thật.
- [x] Đã nhận đủ5fileY01vàphântích; xem kếtquảmớinhấtởtrên.
- [ ] Dùng cửa sổ định trước5–9/25–34/50–59s, kiểm chuyển động, deltaPitch/returnPitch-Roll/cross-axis và chênh mốc có điều kiện. Không đổi cửa sổ hoặc fitbias/scale cho đẹp.
- [ ] Sau kết quả Y01, giải thích/hỏi phần chưa hiểu rồi mới tiếp bước hoặc lượt lặp theo nhu cầu. EKF chưa triển khai/không đổi giữa các phiên baseline.

Lệnh từ thư mục gói XY mới, không cần flash firmwareV3:

```powershell
py -m pip install -r requirements.txt
py live_view.py --port COM5 --seconds 60 --protocol reference-y --reference-length-cm 10.8 --reference-height-cm 5.9 --out data/angle_y_01.csv
```

Đặt phẳng trước khi chạy; tự bias60s+verify60s. Theo nhắc LIVE:0–10sphẳng,10–15snâng,15–35skê và buôngtay,35–40shạchậm vềmặtbàn,40–60sphẳng/buôngtay/không thửthêm. Khi đãlưu,đóngcửasổvàđợiterminalxong. L/h đo giữa đúng hai điểm cùng mặtbo, h vuông góc mặtđáy. Nếu tư thếđầu lệch nhiều hoặc không quaythuầnY, deltaEulerPitch không tự bằng gócgiữahaimặt; xem cảquaternion/hướngtrọnglực vàđiềukiệngá trước kếtluận.

### Kết quả mới nhất07/12 — hoàn tất đo lặp X sơ bộ03/04/05

- [x] Nhận đủ10file04/05vàkiểmđộc lập:hashraw/serial/derived,mọidòng/events,seq/time,batchquaternion/Euler,derivedacc/gyrođềukhớp. Mỗilượt5933dòng/60s,biasverifyPASS,read_errors0,filter_errornull.03đãkiểmtươngtự.
- [x] Cửa sổđịnhtrước5–9/25–34/50–59sdùngđượcởcả3lượt;khôngđổicửa sổđểPASS. Thao tác thực có trễso cue nhưng khôngxâmphạmcửa sổ;khôngkhẳngđịnhđúngmọimốccue.
- [x] DeltaRollđộlớn03/04/05=[22,112695;21,336193;21,601594]°.Mean21,683494°,SDmẫugiữalượt0,394676°,range0,776502°. KhôngnhầmvớiSDnoisehoặcspecaccuracyBMI270.
- [x] ReturnRoll03/04/05=[-0,010602;-0,014797;-0,023028]°;ReturnPitch=[+0,023531;-0,003504;-0,013987]°. MaxabsRoll/Pitch<0,024°trongba lượt;khôngcóchuẩnđộđúng0,024°.
- [x] MốcL16,2/h5,9=21,358206°cóđiềukiện.Chênhđộlớnso mốc03/04/05=[+0,754489;-0,022012;+0,243388]°,mean+0,325288°. Cóbấtđịnhgá/hướnggắn/hiệuchuẩnchưatách;khôngcôngbốaccuracydựavàomean/SDnhỏ.
- [x] ChốtđãthựchiệnvàphântíchbàiđolặpXsơbộ,khôngyêucầuthêmlượtXchỉđểlặplạibằngchứng.01đổitrục,02khôngreturngiữlàmchẩnđoán,khônggộp3lượtnày.
- [ ] Chưaaccuracychuẩn/hiệuchuẩnđagóc/haichiều/Y/yaw/nhiều node. GyroYmeanở03/04cònkháclúcverify,cầntheodõi,khôngcoiverifyPASSlàbiasbấtbiến.
- [ ] Điểmhỏiđápsaukếtquả03–05:giảithíchSDgiữalượt,range,mốcgávàreturn;giảiđápxongmớihướngdẫnbàikiểmY.KhixoảybođểđoYphảikiểmL/hthựctế,chưamặcđịnh16,2/5,9vàchưagửicodeprotocolY.

Báocáo:[B2_2B_X_REPEAT_03_05_REPORT.md](https://chatgpt.com/library?file_id=libfile_b430e26c83308191ba185c6e9f6d1044&account_id=personal).
Góikếtquả:[B2_2B_X_REPEAT_03_05_RESULTS.zip](https://chatgpt.com/library?file_id=libfile_76705f142a34819185747d02d84b6c07&account_id=personal).

### Lịch sử trước khi nhận04/05 — kế hoạch EKF/cách gắn

- [x] Userhỏidasoft/xôdịchvàcókếhoạchKalmanhaykhông;đồngthờiyêucầutiếp04/05. Điểmhỏiđápsau03đãđượcxửlýđểtiếpcùngbước.
- [x] Giảithíchhiệntạilàbộlọcbổsungquaternion,hồitiếptrọnglực,biascốđịnhtheophiên;**chưaphảiKalman**.
- [x] Thốngnhấthướngpháttriển: prototypeEKFofflinechososánh,cóbiasstatekhiphùhợp,đánhgiátrêncùngraw/timestampvàchuẩnngoài;khôngcamkếtEKFtựchắctốthơnhoặcphảilàfilterfinal.
- [ ] ChưacodeEKF/chưachạysosánh;khôngđổi filtergiữacáclượt03/04/05.Kalman6trụckhôngtạomốc yawtuyệtđốitừhưkhông.
- [ ] Cơkhí/hướnggắn: mô hìnhđệm mềm,thửgắn/tháolặpvàxôdịch,đánhdấuvịtrí/trục,mountingcalibration.Nhiễutínhiệuvàxoay/trượtmoduletrênda làhainguồnsai sốkhácnhau.IMUướclượnghướngmodule,khôngtrựctiếpđoxương.
- [ ] Chờ04/05:giữcùnggáL16,2/h5,9,XvuônggócAB/song songmépxoay;buôngtaykhikê/hạvềphẳngđúngcue,khôngthửthêm.

Lệnhchạy04và05lầnlượt(saulượt04đãlưu/đóngcửasổvàterminalkếtthúcmớichạy05):

```powershell
py live_view.py --port COM5 --seconds 60 --protocol reference-x --reference-length-cm 16.2 --reference-height-cm 5.9 --out data/angle_x_repeat_04.csv
py live_view.py --port COM5 --seconds 60 --protocol reference-x --reference-length-cm 16.2 --reference-height-cm 5.9 --out data/angle_x_repeat_05.csv
```

Mỗilượt5file,04/05tổng10file,cóthểZIPchung.Đặtphẳngtrướckhichạy,bias60+verify60,đợinhắcLIVE.0–10sphẳng;10–15snâng;15–35skêbuôngtay;35–40shạchậm;40–60sphẳngbuôngtay.Đánhgiá03/04/05saukhinhậnđủ,khôngtuyênbốđạttrước.

### Kết quả mới nhất07/12 — angle_x_repeat_03, một lượt dùng được

- [x] Đủ5file03,5933dòng/60s;hash3file/serial/events/derivedseq/timestamp/batchkhớp,biasverifyPASSresidualXYZ[+0,001062;-0,000900;+0,001126]°/s,read_errors0,filter_errornull.
- [x] Cửa sổ5–9s:Roll-1,12563°/SD0,00339°;25–34s:-23,23832°/SD0,00497°;50–59s:-1,13623°/SD0,00502°. Giữnguyêncửa sổđịnhtrước.
- [x] DeltaRoll=-22,112695°,chênhđộlớnvớimốc21,358206°=0,754489°cóđiềukiện;returnRoll=-0,010602°,Pitch=+0,023531°,Yaw=-0,422341°. KhônggọiSDnhỏlàaccuracyhoặcdeltaYawlàdriftthuần.
- [x] Nângkhoảng13–17s,hạ40–43s,mộnsoýđịnhcue;3cửa sổvẫnyên.Khôngkhẳngđịnhthựchiệnđúngmọimốc.
- [x] MộtlượtnghiêngX/trởvềdùngđượcchosơbộ.Chưatrộn01đổitrụcvà02giữtay/khôngreturnvàothốngkê3lượtsạch.
- [ ] TheodõimeangyroYsau bù:kê≈+0,05448°/s,trởvề≈+0,04841°/s,kháclúcverify.GatePASSkhôngđảmbảobiasbấtbiến;chưaxácđịnhnguồn,khôngrefitchođẹp.
- [ ] Cần04/05cùnggá/cáchđặtđểđủ3lượtvớicửa sổổnđịnhvàreturn. Hiệndừnghỏiphầnchưahiểuvềkếtquả03;giảiđápxongmớihướngdẫntiếp,còncùngB2.2b.
- [ ] Chưađộlặp3lượt,accuracytheochuẩncóbấtđịnh,yaw/timing8node.

### Kết quả trước đó — angle_x_repeat_02, chưa kiểm trở về

- [x] Đủ5file02,5933dòng/60s,hash3file/serial/events/derivedseq/timestamp/batchkhớp. BiasverifyresidualXYZ[+0,001353;+0,005072;-0,002878]°/s,PASS. Geometry16,2/5,9 đúng,đủ5cue.
- [x] Cửa sổđịnhtrước5–9s:Rollmean-1,07531°,SD0,00413°.25–34s:mean-22,86624°,SD0,03543°,delta-21,79092°,mốc21,35821°,chênhđộlớn0,43272° cóđiềukiện.
- [x] Kê25–34s cóxung gần25s,gyroYmax15,70°/s,SD1,447°/s;khôngcoicảcửa sổtĩnh hoặcđổisangcửa sổđẹpđểPASS. Chỉkếtluậnnghiêngsơbộcóghichú.
- [x] Cửa sổ50–59s vẫnRollmean-21,35613°,SD0,35011°,gyrobiếnthiên;accelcũngsuyRoll≈-21,357°. Khôngcóbằngchứngtrởvềcùngtưthếbanđầu,kýhiệureturnedtrongmetadatachỉlàýđịnh.
- [x] Userbáo giữtaygâyrung;trảlờigầncuốithửcốđịnhbằngtay,trướcđó đểyên≈-22,8°. Đãgiảithích đứngyênlàvậntốcgócgần0,khôngphảigóc0;nghiêngyênphảigiữgócnghiêng.
- [ ] Chờ03:hạthậtvềmặtbàn35–40s,buôngtay40–60s,khôngthửthêm. GeometryL16,2/h5,9,XvuônggócAB/song songmépxoay. Khôngđổicode.
- [ ] Chưacó3lượtsạchđểđánhgiáđộlặp;01đổitrục,02chưareturn. Sau03mớiquyếtđịnhlượtbổsungnếucần,khôngtựgộpchođủ3.

### Đính chính mới nhất07/12/2026 — ưu tiên hơn các ghi chú10,8cm bên dưới

- [x] Chốt hình học: **trụcX cảm biến vuông gócAB và song songmépxoayA**; AB là đường dọc mặt bo từ đầu thấp đến đầu được nâng, không phải hướng trụcX.
- [x] Người dùng làm rõ: theo cáchgáX này **L=16,2cm**,h giữ5,9cm. Mốc cóđiềukiện21,35820573°. Các số10,8cm/33,113° ở bảnv1.12 bên dưới là thôngtin đã bị thaythế cho cáchgáX đúng.
- [x] Lệnh02/03 dùng **--reference-length-cm16.2 --reference-height-cm5.9**. Không cần đổi code hoặc flash. Metadata01ghi16,2cm không cần sửa; tuy nhiên01đổi trục/cáchđặt giữa phiên nên không tự gán một mốcgóc đúng cho mọi đoạn.
- [ ] Chờ02/03 giữ cùng cáchgá và đúng nhắc.01vẫnchẩnđoán do đổi trục/hạ nhanh,không tínhlượtlặpX sạch.

### Lịch sử v1.12 — repeat01 và thông tin L10,8cm đã được làm rõ lại

- [x] Nhận đủ5file repeat01; raw/serial/derived hashkhớp,mọi dòng/events khớp,quaternion batchkhớp≈9,25e-15,5933dòng/60s,biasverifyPASS.
- [x] Người dùng xác nhận **L10,8cm,h5,9cm** cho lượt repeat01 và02/03; mốc hình học có điều kiện33,11329257°. Metadata01 vẫn ghiL16,2/mốc21,358° do lệnh cũ; giữ file gốc,đính chính trong báo cáo. Chưa xác nhận đổi này áp dụng phiên angle_x_01 cũ; không tự sửa phiên cũ.
- [x] Userbáo đầu nhầmY,sauđổiX,hạ/rơi nhanh. Log ban đầuRoll thayđổi mạnh,sauPitch≈33° vàYaw≈90°; chưa khớpnhãn ýđịnh. Khôngremap trục cho khớp lời kể; giữXsensor song songmépxoay suốt phiên.
- [x] Cả3cửa sổ5–9/25–34/50–59s đều bị chuyển động; SD góc lớn. Không chọn lại đểPASS;01chẩn đoán,không tínhlượt lặpXsạch.
- [x] Norm0,376–1,637g,gyroY gần50s≈490°/s. Chưa cóbằngchứng bãohòatheoQC; không gọi xung/quaythật làdrifttĩnh.
- [ ] Chờ02/03 đúngtham sốL10.8,h5.9 và cùngcáchđặt,đúngcue. Sau đó mới xem cần thêm lượt sạch để đủ3lượt.

### Điểm tiếp tục B2.2b — đo lặp X3lượt có nhắc

**Mục tiêu:** kiểm mức thay đổi góc và mức trở về qua3lần kê cùng gá; chưa phải chứng nhận accuracy hoặc drift tĩnh dài hạn.

- [x] Full project mới: [BMI270_AngleReference_full.zip](https://chatgpt.com/library?file_id=libfile_60a25e90abd081918ac06440b764bdaf&account_id=personal).
- [x] Đã thêm protocol reference-x:0–10s phẳng;10–15s nâng;15–35s kê/buông tay;35–40s hạ;40–60s phẳng/buông tay/không thử thêm.
- [x] GUI hiện mốcLIVE và lời nhắc, terminal cũng in. Bias60s+verify60s trước stream giữ nguyên.
- [x] Geometry hữu hạn0<h<L được kiểm trước mở COM/files; lưu L/h và mốc có điều kiện, giả định, cửa sổ5–9/25–34/50–59s vào metadata/live.
- [x]10test offline/mock qua:7test live cũ+3test reference (timing/cue trễ, geometry, callback/raw/GUI/metadata). Đã kiểm byte firmware/Bosch/filter/PlatformIO không đổi và ZIP integrity.
- [x] Có lượt reference-x COM5 thật angle_x_repeat_01,đủ5cue metadata; chưa đo độc lập latencyGUI/thao tác đúng mốc.
- [ ] Nhận đủ3lượt angle_x_repeat_01/02/03,5file mỗi lượt, có thểZIP chung.
- [ ] Kiểm dữ liệu và chuyển động trong cửa sổ định trước; nếu bị chạm thì gắn cờ, không lặng lẽ chọn cửa sổ khác để PASS.
- [ ] So deltaRoll từng lượt với mốc hình học có điều kiện, độ trở về Roll/Pitch, range/SD3lượt; chưa tự đặt ngưỡng accuracy sau khi nhìn dữ liệu.
- [ ] Sau đánh giá hỏi người dùng phần chưa hiểu, giải đáp xong mới chuyển bước kế tiếp.

Lệnh chạy lượt1 trong thư mục gói mới, đặt phẳng trước khi chạy, không flash lại:

```powershell
py -m pip install -r requirements.txt
py live_view.py --port COM5 --seconds 60 --protocol reference-x --reference-length-cm 16.2 --reference-height-cm 5.9 --out data/angle_x_repeat_01.csv
```

Lượt2/3 giữ nguyên gá/cấu hình, chỉ đổi tên ra02/03. Mỗi lần tự lấy/verify bias mới; chờ đã lưu, đóng cửa sổ và terminal xong mới chạy tiếp. Tổng khoảng9–12phút. L/h lấy từ cùng hai điểm cùng mặt bo, h đo vuông góc mặt bàn; không thay bằng chiều cao sách nếu khác. Nếu gá đo lại khác, sửa tham số theo số thật. Không dùng gócIMU để kê cho khớp.

Tài liệu chi tiết trong gói: BUOC_B2_2B_DO_LAP_GOC_X.md. Raw/5file scheme giữ nguyên; thêmmetadata không đổi số đếm. Không ép yaw0/khóa góc/học bias liên tục. Cửa sổ định trước chưa bảo đảm đứng yên; cần xét gyro/accel. Chưa kiểm cue latency thựcPC hoặc ràng buộc đồng bộ vật lý.

### Kết quả mới B2.2 — angle_x_01, ngày06/12/2026

- [x] Người dùng đã thực hiện một lượt thử với bo trắng dài khoảng16,2cm, h báo5,9cm. Cần giữ điều kiện đo đúng hai điểm cùng mặt bo và X song song mép xoay; chưa có ảnh/chuẩn xác nhận hình học độc lập.
- [x] Nhận đủ raw/serial/metadata/attitude/live của **angle_x_01**; không nhầm với live_01 chỉ có haiJSON.
- [x] Hash3file khớp, mọi dòng/events serial khớp metadata/raw; 5934 dòng,59,998918s,complete duration,read_errors0; batch quaternion/Euler khớp live tới sai số máy.
- [x] Bias verify residualXYZ[-0,000512;-0,000260;+0,000021]°/s, PASS và stillness_gate=true. Bias session[-0,208690;-0,373121;-0,203022]°/s đã trừ đúng trong derived; không refit theo bản ghi này.
- [x] Chẩn đoán chọn sau khi xem: đầu0–3s Roll=-1,21958°; kê20–28s=-23,21143°; delta=-21,99186°. Mốc arcsin(5,9/16,2)=21,35821°; chênh độ lớn0,63365°, chưa phải sai số sensor đã tách bất định gá.
- [x] Trong20–28s, SD Roll/Pitch/Yaw=[0,00736;0,00508;0,00634]°, gyro mean nhỏ; SD gyroY≈0,11253°/s vẫn cao hơn lúc bias. SD góc nhỏ không chứng nhận accuracy.
- [x] Có thêm lượt roll quanh46–51s, xung gyroZ gần57s tới4,25°/s. Người dùng xác nhận nâng thử lại rồi cho bo lơ lửng; không tự gán chắc thời điểm từng thao tác, không gọi tất cả biến thiên là drift tĩnh.
- [x] Khoảng54–57s so0–3s deltaRoll=-0,03775°,deltaPitch=-0,00997°,deltaYaw=-1,98800°; khoảng ngắn chọn sau, chưa phải repeatability/heading/drift validation.
- [ ] Chưa kiểm độ lặp, accuracy theo chuẩn đủ tin cậy, hoặc drift dài hạn hoàn toàn tĩnh của lần này.
- [x] Điểm hỏi đáp cuối bước: đã giải thích lại bù bias giảm một nguồn drift nhưng không loại mọi nguồn; roll/pitch có hồi tiếp trọng lực, yaw thiếu mốc heading. Người dùng trả lời “oke hãy tiếp tục”, chuyển B2.2b.

Báo cáo: [B2_2_KET_QUA_ANGLE_X_01.md](https://chatgpt.com/library?file_id=libfile_9e33d64cdca88191be285a91fc18d296&account_id=personal). Không đổi firmware/code và raw.

### B2.2a — Hướng dẫn gá ban đầu, giữ làm lịch sử

- [x] Người dùng xác nhận chỉ có thước thẳng, sách/hộp hoặc tấm cứng.
- [x] Chọn mốc hình học độc lập dựa trên chiều dài và chênh cao; chuẩn bị sơ đồ.
- [x] Đã làm một lượt gá/thử và gửi angle_x_01; độ phẳng/không trượt chưa được đo độc lập.
- [ ] Đo L = khoảng cách A–B dọc theo cùng một mặt tấm; ưu tiên 20cm.
- [ ] Đo h = chênh cao A–B vuông góc mặt bàn, trên cùng mặt tấm; ưu tiên 10cm. Không mặc định chiều cao chồng sách chính là h.
- [ ] Cố định module trên tấm, X song song mép bản lề A và vuông góc chiều A→B; +Z lên khi tấm nằm phẳng. Dây có độ chùng.
- [x] Nhận L≈16,2cm,h=5,9cm và bản ghi angle_x_01; xem kết quả mới ở trên. Các kích thước20/10cm bên dưới là đề xuất ban đầu, không dùng cho phiên này.
- [ ] Sau khi gá rõ: chuẩn bị phép đo phẳng → nghiêng → phẳng có nhắc thời gian, cửa sổ đứng yên và lặp; dùng thay đổi roll so với tư thế đầu. Trở về mốc phẳng không đồng nghĩa góc tuyệt đối bằng0.

Với L=20cm và h=10cm, theta_ref=30°. Đây là góc giữa hai tư thế/mặt tấm và mặt đáy, không mặc định mặt bàn đã cân bằng theo trọng lực. Ở kích thước này, sai lệch1mm riêng ở h gây thay đổi góc khoảng0,33°; gá tự chế không chứng nhận độ đúng0,1°. Độ phẳng, gắn module và độ lặp còn ảnh hưởng. Không dùng góc IMU để chọn h rồi gọi đó là chuẩn độc lập.

**Kết quả mong muốn của B2.2a:** gá đứng vững, biết L/h thực tế và hướng X; người dùng báo lại kích thước. Chưa cần chạy code mới. Khi có kết quả, đánh giá gá và hỏi phần chưa hiểu trước khi chuyển sang phiên đo. Giữ nguyên firmware và project Live OneNode hiện tại; gửi full project nếu bước sau có sửa code.

Sơ đồ: [ga_nghieng_tham_chieu.png](https://chatgpt.com/library?file_id=libfile_e1ddcc8d99908191a2aec067eaf155b9&account_id=personal).

### Hướng dẫn chạy lại live (giữ để tái lập)

Phiên live_01 đã tồn tại trên máy người dùng; khi đo mới hãy đổi tên live_02 hoặc tên mới, không ghi đè. Các lệnh live_01 dưới đây là lệnh của lần thử đã thực hiện.


### B5.1 đã có xác nhận người dùng

- [x] Người dùng báo đã mở/xem HTML và thấy “cũng tạm tạm rồi”.
- [ ] Chưa có nhận xét chi tiết từng thao tác hiển thị/độ đúng; không tự coi replay là chứng nhận góc chuẩn.

### B5.2 — trạng thái triển khai và kiểm chứng

- [x] Full project live: live_view.py + attitude_stream.py + logger có callback/stop, firmware/Bosch/PlatformIO/bộ lọc offline giữ nguyên.
- [x] Serial worker và GUI main thread; dữ liệu raw lưu mọi dòng nhận hợp lệ, refresh vẽ tách riêng.
- [x] Incremental quaternion/gain2/s/bias đúng phiên khớp batch trên 5933 mẫu thật, kể cả Euler gần90.
- [x] 7 kiểm tra qua: incremental, gap/reset/start, protocol callbacks/raw, dừng sớm, verify/lỗi đọc, cancel/overwrite, headless GUI stale/export.
- [x] Người dùng chạy trên COM5 thật và xác nhận cửa sổ hoạt động; cảm giác hướng cần giải thích/căn tham chiếu.
- [ ] Chưa có xác nhận chi tiết latency và độ đúng theo góc chuẩn.
- [x] Đối chiếu row counts/lỗi/nhịp đọc theo hai JSON phiên live đầu.
- [ ] Kiểm độc lập raw/derived đầy đủ nếu cần, chưa có file mẫu của live_01.

**Làm gì:** cửa sổ Python có khối hướng 3D và ba đồ thị cập nhật từ sensor thật qua COM. Giữ hướng/khối tâm cố định, không suy vị trí/curve. Không cần trình duyệt; không cần Build/Upload lại firmware V3 đang chạy.

Giải nén full project mới, đóng Serial Monitor/chương trình giữ COM, chạy terminal tại thư mục có live_view.py:

```powershell
py -m pip install -r requirements.txt
py live_view.py --port COM5 --seconds 60 --out data/live_01.csv
```

Giữ yên lúc lấy bias60s + verify60s (cộng khoảng chờ), chỉ nghiêng khi hiện LIVE. Bài đầu tự ghi60s; nghiêng chậm X/Y và đặt yên, có thể thử Z như quan sát chức năng nhưng chưa tự coi là bài định lượng Z. Không cần mốc thao tác cố định cho bài kiểm GUI này.

Cửa sổ có nút Dừng và lưu. Đợi báo đã lưu, đóng cửa sổ/đợi terminal hoàn tất rồi rút USB. Nếu đóng giữa khởi tạo/hiệu chuẩn, capture cancelled và MCU có thể còn đo tĩnh đến hết; đợi hoặc reset trước khi mở phiên mới. Không nới verification gate.

File xuất:

```text
data/live_01.csv
data/live_01.metadata.json
data/live_01.serial.bin
data/live_01.attitude.csv
data/live_01.live.json
```

Gửi metadata.json và live.json sau lần chạy đầu; kèm raw CSV/serial khi cần phân tích hoặc lỗi. Báo có cửa sổ/khối phản ứng trực tiếp không, có lag/treo/thông báo gì. Chưa chứng nhận latency định lượng từ nhìn bằng mắt.

**Dừng sớm:** status=complete chỉ nghĩa là phiên ngắn đã đóng/lưu hợp lệ; metadata còn có completion_reason=operator_stop, requested_duration_reached=false, stream_end.reason=stopped. Không gọi đã đo đủ requested duration nếu người dùng dừng. Cancel/failed không đổi status thủ công.

Sau khi bài60s hoạt động, có thể --seconds600 với tên mới để dùng tối đa10phút. Không tự lặp lại stream/bias/reset yaw. Output chống ghi đè cả5 file.

Nếu mất dữ liệu >1s, GUI giữ hình cuối kèm cảnh báo dữ liệu cũ. Seq gap/reset/host interval>50ms dừng filter, giữ raw và báo lỗi; không tích phân qua gap hay vẽ 0 giả. Nhịp đọc/refresh GUI khác ODR vật lý. Gần pitch90 Euler có thể đổi nhánh, yaw không có heading chuẩn tuyệt đối.

Nếu lỗi GUI backend hoặc COM, gửi nguyên lỗi; chưa cần nạp lại firmware để xử lý phần PC. Môi trường soạn đã render GUI headless, chưa có COM thật/desktop Windows để xác nhận vận hành trên máy người dùng.

## 7. Lịch và checklist toàn bộ các bước còn lại

Các ngày là kế hoạch từ 05/12/2026, có thể gối đầu. Ngày lịch trôi qua **không tự làm một ô thành hoàn tất**. Đối chiếu tiến độ thực tế ở đầu mỗi phiên.

| Bước | Lịch dự kiến | Công việc/đầu ra | Trạng thái |
|---|---|---|---|
| B1 | 05–06/12 | Ghi tĩnh 10 phút, QC và bảng theo phút | Đã đo/đã phân tích; có xung phút đầu, timing còn hạn chế |
| B2 | 06–09/12 | Chuẩn hóa phép đo, gá, hiệu chuẩn cơ bản và kiểm ngoài tập fit | Chưa thực hiện đầy đủ |
| B3 | 07–12/12 | Ước lượng hướng một node, kiểm tĩnh/động | Đã kiểm thêm gyro X/Y trên phiên mới; Z riêng/chuẩn góc/yaw còn mở |
| B4 | 07–12/12 | Kiến trúc 8 node I²C, frame, timing/băng thông | Mới định hướng |
| B5 | 09–16/12 | Mô phỏng 8 node, dựng hình học và GUI 3D | Replay/live một node đã chạy; còn mốc tham chiếu/độ đúng, chưa 8 node/curve |
| B6 | 10–17/12 | Mô hình cơ khí/chuẩn đối chiếu, viết báo cáo nền tảng | Chưa thực hiện |
| B7 | Khi hàng về; mục tiêu 17–20/12 | Lắp và kiểm theo 1 → 2 → 8 node | Chờ linh kiện |
| B8 | 20–23/12 | Nối dữ liệu thật, thử mô hình, đánh giá định lượng | Chưa thực hiện |
| B9 | 24–27/12 | Chốt chức năng/số liệu, bản thảo và bộ tái lập | Chưa thực hiện |
| B10 | 28–31/12 | Sửa, kiểm tra bàn giao và nộp | Chưa thực hiện |
| B11 | 01–10/01/2027 | Kiểm độ tin cậy demo, slide, video/replay dự phòng | Chưa thực hiện |
| B12 | 11–15/01/2027 | Bảo vệ thử và hoàn thiện | Chưa thực hiện |

### B2 — Hiệu chuẩn thực dụng, chuẩn hóa trục và phép đo

- [x] Nhận diện chiều ±X/±Y/±Z của accel theo xác nhận trực tiếp của người dùng; quy ước đơn vị/trục trong code đã nêu.
- [ ] Kiểm đầy đủ dấu quay gyro và biến đổi hướng gắn khi chuyển sang nhiều node.
- [ ] Có gá/mốc góc có thể đối chiếu; nêu độ không chắc chắn.
- [ ] Khi có gá: thu tư thế accel chuẩn, fit bias/scale cơ bản.
- [ ] Kiểm bằng tư thế độc lập với tập fit.
- [ ] Kiểm scale gyro bằng góc xoay biết trước, ghi điều kiện nhiệt.
- [ ] Lưu tham số theo sensor và bảng trước/sau.

Không fit ma trận tự do đầy đủ chỉ từ sáu giá trị norm; không bắt làm lại bằng tay ngay khi chưa có gá.

### B3 — Ước lượng hướng một node

- [x] Xây pilot bổ sung/quaternion offline và chạy trên dữ liệu cũ.
- [ ] So sánh Madgwick 6 trục khi phù hợp; chưa thực hiện.
- [x] Kiểm dt/dấu hồi tiếp/thứ tự quaternion bằng mô phỏng; đã chốt quy ước code.
- [x] Quan sát phản ứng roll/pitch trên dữ liệu chuyển động thật.
- [x] Người dùng xác nhận chiều trục accel ±X/±Y/±Z.
- [ ] Xác thực đầy đủ dấu quay gyro/hướng gắn bằng phép đo độc lập khi cần.
- [x] Có bài tĩnh và bài nghiêng X/Y đã phân tích.
- [x] Đã tính return comparison một lần đo với khung 0–5/55–60s đủ yên theo gate pilot; chưa nghiên cứu độ lặp lại nhiều lần.
- [x] Đã đối chiếu sơ bộX/Y với mốc hình học thước/sách và phân biệt ổn định, trở về, biến thiên giữa lượt với độ đúng; chưa có chuẩn góc với bất định hiệu chuẩn đầy đủ.
- [ ] Đo drift và công khai giới hạn yaw.
- [ ] Khóa tham số trước khi chấm tập kiểm tra.

Theo yêu cầu mới07/12, thêm nhánh **prototypeEKFoffline để so sánh** sau baselineđolặp;chưatriểnkhai. QuyếtđịnhdùngEKFtrongdemo phụthuộc kếtquả vàtiếnđộ8node,khôngchỉdựavàotênthuậttoán.

- [ ] CàiEKFquaternion/error-statekhiphùhợp,cóbiasgyrostate,môhìnhnhiễuvàgateaccelchuyểnđộng;kiểmđúngquyước/dt/observability.
- [ ] Replaycùngraw/timestamp/biasphiên,vớiquaternionbaseline;sođộđúngchuẩnngoài,daođộng,drift,trễvàCPU.
- [ ] TáchdữliệutuningQ/Rvàkiểmchứng;khóatham sốtrướctậptest,khôngfittrênbảnchấmđểépreturn/gócchuẩn.
- [ ] Nêugiớihạnyaw6trục;ước lượngbiaskhôngtạohướngBắctuyệtđốihoặcpháthiệnmọitrượtmodule.


### B4 — Kiến trúc 8 node và dữ liệu

- [ ] Đã đề xuất TCA9548A theo moduleBMI5chân/I²C; còn chốt breakoutthực,nguồn,pull-up,RESET và sơđồ để thử1→2→8node.
- [x] Soạn ID logic N0–N7, hệ W/C và quy ước hướng gắn; xem B4.2. Chưa xác nhận gá thật.
- [ ] Chốt mapping bus, hiện thực căn heading/hướng gắn và quy tắc lỗi/valid/stale.
- [x] B4.3 đã thiết kế/kiểm prototype frame có version, seq/read_seq, timestamp node, COBS/CRC; chưa tích hợp thiết bị.
- [x] B4.4 code handshake/metadata/start-end, live timeout và firmware/logger đã có, host/mocks đã kiểm.
- [x] B4.4 V2 một node đã chạy thật và kiểm đủ4file lượt02; command chiềuPC→ESP32 vẫn chưaCRC.
- [ ] Recovery/fault/longterm/multi-node bench còn mở.
- [x] Tính cận băng thông UART cho prototype B4.3; 115200 không đủ cho target100batch/s, chưa đổi cấu hình.
- [ ] Đo bus/CPU/transport thật; không coi tính ngân sách là đạt100Hz/node.
- [ ] Chốt mục tiêu update và đo tốc độ thực, không tự đồng nhất ODR với host read rate.
- [ ] Nêu rõ read-skew và sample-skew; chuẩn bị cách đo/giới hạn nếu thiếu thiết bị.

### B5 — Mô phỏng và phần mềm dựng hình 3D

- [x] Dữ liệu mô phỏng 8 node có nhãn SYNTHETIC và cấu hình tham chiếu giải tích; B5 full project đã có.
- [x] Triển khai chuỗi hình học hướng → biến đổi gá → tiếp tuyến → khoảng cách giả lập → điểm trong B5.
- [ ] Đưa khoảng cách đo thật và hướng đã căn chung của phần cứng vào chuỗi này.
- [x] Kiểm toán học mô phỏng thẳng/C/S/3D, xoay chung và khoảng cách không đều; kiểm JS khớp Python.
- [x] Người dùng xác nhận đã xem hết chức năng bản mô phỏng B5.
- [ ] Kiểm phần cứng theo các hình tham chiếu; automated render browser ở môi trường tạo file vẫn chưa chạy.
- [x] Có HTML replay hướng một node từ dữ liệu thật và script tái tạo.
- [x] Người dùng báo đã xem HTML được, nhận xét sơ bộ “tạm tạm”.
- [x] Xác nhận cửa sổ live COM hoạt động và kiểm nội bộ metadata/live JSON.
- [ ] Độ đúng/latency thực tế và common frame nhiều node chưa xác thực.
- [ ] Giao diện live COM và nhiều node, schema/geometry đầy đủ.
- [x] Ghi rõ giả định hình học/tích phân và giới hạn trong báo cáo B5; chưa spline hay chứng minh hình học phần cứng.

### B6 — Cơ khí, chuẩn đối chiếu và viết báo cáo sớm

- [ ] Chuẩn bị 8 vị trí gá, đánh dấu trục và đo 7 khoảng cách giữa node.
- [ ] Tạo cấu hình thẳng/C/S có thể đặt lại và kiểm tra.
- [ ] Thử lớp đệm mềm và tháo/gắn lại trên mô hình; đo ảnh hưởng cách cố định/mounting riêng với ảnh hưởng bộ lọc. Đệm mô hình chưa đại diện chuẩn cho da người; không suy hướng xương từ hướng module khi chưa có đối chiếu.
- [ ] Chọn chuẩn góc/hình học độc lập và đánh giá độ không chắc chắn.
- [ ] Nếu dùng camera đo: hiệu chuẩn thích hợp; ảnh một hướng chỉ cho chuẩn trong mặt phẳng tương ứng.
- [ ] Chốt định nghĩa góc/độ cong sẽ báo cáo.
- [ ] Viết bài toán, cơ sở lý thuyết, hệ thống và phương pháp trong lúc chờ hàng.

### B7 — Phần cứng thật, từ một đến tám node

- [ ] Nhận đủ linh kiện, kiểm riêng từng module.
- [ ] Hai node chạy ổn định, không nhầm dữ liệu/kênh.
- [ ] Tám node chạy, mỗi node có bias và hiệu chỉnh hướng gắn riêng.
- [ ] Kiểm lỗi bus/reset/stale, băng thông và nhiệt/nguồn khi đủ tải.
- [ ] Ghi log nhiều node và tốc độ update thực.
- [ ] Đo lệch thời gian và latency, nêu giới hạn phép đo.
- [ ] Nếu phù hợp logger/timebase: ghi dài hơn để kiểm drift; không lấy 10 phút thay cho kết quả 3 giờ/Allan.

### B8 — Demo thật và đánh giá trên mô hình

- [ ] Kết nối dữ liệu thật vào phần mềm; không dùng giá trị giả thay node lỗi mà không báo.
- [ ] Kiểm thẳng và C trước, rồi S; tĩnh trước, chuyển động chậm sau.
- [ ] Thu phép đo lặp, có tháo/gắn lại.
- [ ] Tính MAE/RMSE/max error theo đại lượng có chuẩn phù hợp; đo drift/độ lặp lại.
- [ ] Báo cáo update rate, latency, lỗi node/frame.
- [ ] Nếu đủ dữ liệu: khảo sát giảm node 8/6/5/4/3/2, tách chọn cấu hình và đánh giá.
- [ ] Nếu có thiết bị và thuộc mục tiêu: đo dòng/năng lượng; không tự suy thời lượng pin.
- [ ] Khóa dataset/phiên bản; giữ cả ca không đạt.

Không công bố độ đúng tọa độ 3D nếu chỉ có hình hiển thị 3D mà chưa có chuẩn tọa độ độc lập.

### B9–B12 — Hoàn thiện và bảo vệ

- [ ] B9: đóng băng chức năng chính khoảng 24/12; sửa lỗi có kiểm tra lại.
- [ ] B9: hoàn thiện kết quả, ngân sách sai số, thảo luận và phần chưa làm.
- [ ] B9: gói full code/data/hướng dẫn chạy lại và video demo.
- [ ] B10: nhận góp ý, sửa báo cáo; kiểm từ thư mục/máy sạch; backup và nộp.
- [ ] B11: thử khởi động lại, mất node/recovery và quy trình demo.
- [ ] B11: làm slide, video/replay dữ liệu thật có nhãn dự phòng.
- [ ] B12: bảo vệ thử; chuẩn bị câu trả lời về yaw, đồng bộ, dựng vị trí từ hướng, chuẩn đo và lý do 8 node.
- [ ] B12: giữ bản ổn định trước bảo vệ; chỉ sửa lỗi cần thiết.

### Mốc kiểm soát tiến độ

- [ ] Trước 10/12: chốt linh kiện/kiến trúc; xác nhận tình trạng đặt hàng.
- [ ] Trước 17/12: pipeline một node, mô phỏng 8 node và mô hình cơ khí sẵn sàng.
- [ ] Khoảng 19–20/12: kiểm tra hàng về và khả năng hai node chạy; nếu trễ, trao đổi GVHD về rủi ro/phạm vi, không tự thay mô phỏng thành kết quả hệ thật.
- [ ] Khoảng 24/12: khóa chức năng chính, ưu tiên báo cáo và tái lập.

**Nguy cơ chính:** linh kiện chỉ về khoảng 19/12 thì còn rất ít thời gian kiểm chứng hệ thật trước hạn nộp. Không coi timeline là cam kết chắc chắn hoàn thành 8 node.

## 8. Phần nghiên cứu đầy đủ để phát triển tiếp

Các mục dưới đây bám bộ TN1–TN10; không mặc định phải hoàn tất tất cả trước hạn demo.

- [ ] **TN1 hoàn chỉnh:** timing có bằng chứng, kiểm toàn vẹn/CRC, phân biệt mất dòng và mất mẫu nội bộ.
- [ ] **TN2:** hiệu chuẩn nội tại từng sensor, nhiệt, scale/misalignment và kiểm ngoài tập fit.
- [ ] **TN3:** độ đúng góc nhiều trục/hai chiều, hysteresis, lặp đủ.
- [ ] **TN4:** drift dài hạn/Allan, nhiệt, yaw và constraints có chuẩn đối chiếu.
- [ ] **TN5:** sample-skew/clock drift/group delay được đo độc lập; chuyển SPI nếu người dùng quyết định.
- [ ] **TN6:** mô hình C/S chuẩn hơn, ảnh hưởng lớp mềm/tháo lắp/chuyển động.
- [ ] **TN7:** năng lượng, pin, cơ khí/pod và độ bền.
- [ ] **TN8:** nghiên cứu độ lặp lại trên người, chỉ khi có hướng dẫn và chấp thuận phù hợp trước tuyển/đo.
- [ ] **TN9:** ablation đầy đủ với chuẩn độc lập, tập chọn/test và uncertainty.
- [ ] **TN10:** đối chiếu lâm sàng khi có hợp tác chuyên môn, giao thức/chấp thuận và chuẩn phù hợp; không suy kết quả này từ demo mô hình.
- [ ] Bài báo và cải tiến thuật toán/phần cứng sau đồ án, theo dữ liệu thực tế.

Q1/Q2 trong hồ sơ là định hướng nghiên cứu, không phải kết quả đã có hoặc bảo đảm đầu ra.

## 9. Tệp để đoạn chat mới tìm đúng dữ liệu/code

Các liên kết dưới đây dùng bản đã lưu, không phụ thuộc đường dẫn tạm của phiên chat. Bản full mới nhất là gói AngleReference_XY ở dòng đầu; các gói cũ giữ để đối chiếu.

| Nội dung | Tệp đã lưu |
|---|---|
| **Full project hiện tại: reference-X/Y, nhắc và geometry đúng trục** | [BMI270_AngleReference_XY_full.zip](https://chatgpt.com/library?file_id=libfile_f08c7acb6b108191849c38e2be9c717c&account_id=personal) |
| Full project trước Y: live + nhắc đo lặp X | [BMI270_AngleReference_full.zip](https://chatgpt.com/library?file_id=libfile_60a25e90abd081918ac06440b764bdaf&account_id=personal) |
| Metadata live đã nhận | [live_01.metadata.json](https://chatgpt.com/library?file_id=libfile_d64aaec5961c81919555c6f0913ddbf0&account_id=personal) |
| Live summary đã nhận | [live_01.live.json](https://chatgpt.com/library?file_id=libfile_e8a90f97a2708191b91ab1dd595d1386&account_id=personal) |
| Full project trước nhắc đo góc: live COM một node | [BMI270_Live_OneNode_full.zip](https://chatgpt.com/library?file_id=libfile_592ec170625c819188bff1cdd3c0997d&account_id=personal) |
| Full project trước live: gyro X/Y và replay | [BMI270_GyroXY_Reviewed_full.zip](https://chatgpt.com/library?file_id=libfile_335b0cd776488191bbbedf89129433b5&account_id=personal) |
| Replay đúng phiên đo lại | [replay_gyro_xy_retest_01.html](https://chatgpt.com/library?file_id=libfile_cde7dcff26188191b175ee986a3a7420&account_id=personal) |
| Báo cáo gyro X/Y | [B3_2R_KET_QUA_GYRO_XY.md](https://chatgpt.com/library?file_id=libfile_5cc5556808088191b4374b6898d75f82&account_id=personal) |
| Đồ thị gyro trực tiếp | [gyro_xy_retest_rates.png](https://chatgpt.com/library?file_id=libfile_367068dd260c8191aaa34f6ae0488399&account_id=personal) |
| CSV upload đo lại | [tilt_cued_01(1).csv](https://chatgpt.com/library?file_id=libfile_b592ef47db9c81919574878d09cf4abb&account_id=personal) |
| Metadata upload đo lại | [tilt_cued_01.metadata(1).json](https://chatgpt.com/library?file_id=libfile_2778174b036c8191ae0c5f401723f4aa&account_id=personal) |
| Serial upload đo lại | [tilt_cued_01.serial(1).bin](https://chatgpt.com/library?file_id=libfile_6e0e41b47e748191a114e2c93e38a456&account_id=personal) |
| Full project trước khi đo lại X/Y | [BMI270_OneNode_Replay_full.zip](https://chatgpt.com/library?file_id=libfile_f8badb1aac548191b5ecf96978295311&account_id=personal) |
| HTML mở trực tiếp | [replay_tilt_cued_01.html](https://chatgpt.com/library?file_id=libfile_ea5d13884ec48191bb42271aae95c545&account_id=personal) |
| Báo cáo B3.2 | [B3_2_KET_QUA_DA_KIEM_TRA.md](https://chatgpt.com/library?file_id=libfile_91c37ef01354819188488eb3cb3624eb&account_id=personal) |
| CSV cued | [tilt_cued_01.csv](https://chatgpt.com/library?file_id=libfile_b28cef310ce081918f6833f350e44e6b&account_id=personal) |
| Metadata cued | [tilt_cued_01.metadata.json](https://chatgpt.com/library?file_id=libfile_7eb936118d188191af312d3337524b00&account_id=personal) |
| Serial cued | [tilt_cued_01.serial.bin](https://chatgpt.com/library?file_id=libfile_a0bc2429493c819195a3e2a4914c866d&account_id=personal) |
| Full project cũ có nhắc B3.2 | [BMI270_Tilt_Cued_full.zip](https://chatgpt.com/library?file_id=libfile_1b95d28fcfe88191948ce2d6aefaa4f0&account_id=personal) |
| Báo cáo bài nghiêng đã kiểm | [B3_1_KET_QUA_TILT.md](https://chatgpt.com/library?file_id=libfile_3dee739240f08191804dc1ac960d5a73&account_id=personal) |
| Biểu đồ hướng bài nghiêng | [attitude_comparison.png](https://chatgpt.com/library?file_id=libfile_2b52a8f62a5c819188be960ad05baa47&account_id=personal) |
| CSV nghiêng lần đo lại thành công | [tilt_pilot_01.csv](https://chatgpt.com/library?file_id=libfile_460bed4148d08191930ef79619acc443&account_id=personal) |
| Metadata nghiêng | [tilt_pilot_01.metadata.json](https://chatgpt.com/library?file_id=libfile_84882291c58c81918d74addd6a8efddc&account_id=personal) |
| Serial nghiêng | [tilt_pilot_01.serial.bin](https://chatgpt.com/library?file_id=libfile_041f8877da20819191220f1d19b56310&account_id=personal) |
| Full project cũ + B1 review + pilot hướng + data | [BMI270_Attitude_Pilot_full.zip](https://chatgpt.com/library?file_id=libfile_e8fe4f53ee308191aa4bf710c3a9e0ff&account_id=personal) |
| Báo cáo B1 đã kiểm tra | [B1_KET_QUA_DA_KIEM_TRA.md](https://chatgpt.com/library?file_id=libfile_ef2cc4cc90cc81919c04637e3768d1c0&account_id=personal) |
| CSV 10 phút | [static_10min_01.csv](https://chatgpt.com/library?file_id=libfile_381a28d4750c81918c6ab86db496adeb&account_id=personal) |
| Metadata 10 phút | [static_10min_01.metadata.json](https://chatgpt.com/library?file_id=libfile_3e22289c59288191956442eafbf4da5a&account_id=personal) |
| Serial 10 phút | [static_10min_01.serial.bin](https://chatgpt.com/library?file_id=libfile_e94f64b1f90c81919e61e094340717c0&account_id=personal) |
| Summary người dùng gửi | [summary.json](https://chatgpt.com/library?file_id=libfile_cc2c27070520819198c76f6264c02371&account_id=personal) |
| Bảng từng phút người dùng gửi | [minute_windows.csv](https://chatgpt.com/library?file_id=libfile_82c4a466f1c48191818a8889a8a091e8&account_id=personal) |
| Full project tháng 12 + script B1 cũ | [BMI270_December_Workplan_full.zip](https://chatgpt.com/library?file_id=libfile_f5c8f2f651dc819196391b5de52f32df&account_id=personal) |
| Project PlatformIO V3 trước khi bổ sung phân tích 10 phút | [BMI270_PlatformIO_N16R8_V3_full.zip](https://chatgpt.com/library?file_id=libfile_a11ea1fcb2448191bb08aa95065c8cc3&account_id=personal) |
| Phân tích 60 giây, dữ liệu và biểu đồ đã có | [BMI270_Analysis_Step_full.zip](https://chatgpt.com/library?file_id=libfile_b1661747daf08191ab38cce3bb12aa5a&account_id=personal) |
| CSV gốc đã phân tích | [static_01.csv](https://chatgpt.com/library?file_id=libfile_86157b116c688191bf32910d371b3365&account_id=personal) |
| Metadata cùng phiên | [static_01.metadata.json](https://chatgpt.com/library?file_id=libfile_8e91b2a1dd4881918cf1f130d3dcecdf&account_id=personal) |
| Serial gốc cùng phiên | [static_01.serial.bin](https://chatgpt.com/library?file_id=libfile_306f4424e6948191a8f2b1697bccaa68&account_id=personal) |
| API gốc người dùng cung cấp | [BMI270_SensorAPI-master.zip](https://chatgpt.com/library?file_id=libfile_4a99f75b28448191bd8cc6727bd87c29&account_id=personal) |

Nếu một đoạn chat không truy cập được tệp qua liên kết, cần người dùng cung cấp đúng gói/dataset đó để phân tích; không tự dựng lại nội dung hay giả định có file 10 phút.

### Nội dung quan trọng trong gói full hiện tại

```text
BMI270_Live_OneNode/
  platformio.ini
  src/main.cpp
  lib/BoschBMI270SensorAPI/...
  capture_bmi270.py
  attitude_stream.py
  live_view.py
  analyze_static.py
  analyze_long_static.py
  estimate_attitude.py
  replay_orientation.py
  BUOC_B5_2_LIVE_COM.md
  KIEM_TRA_DA_THUC_HIEN.txt
  examples/gyro_xy_retest_01.*
  tests/test_live.py
  tests/live_gui_headless.png
  requirements.txt
  BUNDLE_SHA256.json
```

`main.cpp`, cấu hình PlatformIO và các file Bosch không đổi so với gói PlatformIO V3. Gói Live OneNode giữ firmware/driver/PlatformIO và bộ lọc offline. Thêm AttitudeStream, live_view.py; logger bổ sung callbacks/hủy/dừng có xác nhận, giữ gate và CLI cũ. **Không cần flash lại để thử live trên PC.** Dataset trước ở examples để kiểm offline, không phải phiên live đã đo.

Schema CSV V3:

```text
seq,t_us,sensor_time,ax,ay,az,gx,gy,gz
```

- `ax..gz`: số đếm SensorAPI trước bù bias ứng dụng; API Bosch có thể đã xử lý remap/cross-axis, không gọi đây là dump byte thanh ghi nguyên bản.
- Với cấu hình hiện tại: accel g = count/8192; gyro °/s = count/65.536, sau đó trừ bias trong metadata của phiên.
- `t_us`: micro giây từ đầu stream, host ngay trước đọc; không tự gọi là timestamp ADC.
- `sensor_time`: counter 24 bit, 39,0625 µs/tick; wrap sau 655,36 giây, không tự gọi là timestamp ADC đã kiểm định.
- Không chỉnh dữ liệu raw khi hiệu chuẩn; xuất kết quả xử lý sang file riêng.

Lệnh firmware hữu ích: `b` lấy bias 60 s; `7` kiểm chứng 60 s; `r` CSV 60 s; `t` CSV 600 s; `s` dừng; `i` thông tin; `m` menu.

### Mức kiểm tra code đã thực hiện

- Firmware/logging V3 có dữ liệu người dùng chạy thật như mục 5.
- Môi trường soạn code đã đối chiếu API Bosch, compile/link bằng header thật và Arduino/Wire/time giả lập; **chưa có toolchain PlatformIO ESP32 để tự build/flash chip thật trong môi trường này**.
- Công cụ phân tích offline đã chạy trên dữ liệu thật 60 s.
- Công cụ theo phút đã chạy lại trên bản ghi 10 phút thật. Đã bổ sung cảnh báo SD/xung; không sửa dữ liệu raw.
- Pilot quaternion đã qua nghiệm quay nhiều trục Rodrigues với dt không đều, kiểm dấu hồi tiếp, norm, yaw không quan sát được và từ chối gap >50ms; đã chạy dữ liệu thật 10 phút, tilt_pilot_01 và tilt_cued_01. Cue đã có log trên phiên thật; chưa đo độc lập latency hiển thị của cue.

### Tài liệu nguồn của dự án

- `01_KE_HOACH_NGHIEN_CUU_10_THANG.docx`.
- `02_DRAFT_BAI_BAO_Q2.docx` — bản thảo/khung, không coi các chỉ tiêu dự kiến là kết quả.
- `03_BO_THI_NGHIEM_TN1_TN10.docx`.
- `04_HO_SO_Y_DUC.docx` — hồ sơ mẫu, không phải bằng chứng phê duyệt.
- `BO_TAI_LIEU_ESP32S3_N16R8_BMI270_I2C_V2.zip` — hướng dẫn đã rà soát, có các lưu ý/sửa lỗi kế hoạch gốc.
- Hai bản PDF datasheet BMI270 được thêm vào dự án.

Kế hoạch gốc là 10 tháng cho nhóm 3 người. Lịch trong file này đã điều chỉnh theo hạn nộp/mục tiêu mới của người dùng; không coi mọi tuyên bố kiến trúc, ngưỡng và novelty trong bản gốc là đã được chứng minh.

## 10. Quy tắc cập nhật checklist trong những phiên tiếp theo

1. Đọc phần “Điểm tiếp tục” và xem có thông tin/dataset mới hơn không.
2. Chỉ tích `[x]` khi có bằng chứng đúng phạm vi; tách **code đã gửi**, **đã chạy**, **đã phân tích** và **đạt tiêu chí**.
3. Ghi ngày, tên phiên dữ liệu, kết luận và hạn chế vào nhật ký dưới đây.
4. Nếu FAIL/REVIEW, ghi kết quả và việc cần sửa; không xóa dấu vết hoặc lặng lẽ nới ngưỡng.
5. Cập nhật bước hiện tại, bước tiếp theo, cấu hình/code và liên kết tệp nếu có phiên bản mới.
6. Khi đổi phần cứng/SPI/firmware, giữ dữ liệu cũ và ghi rõ phiên bản; không mặc định cấu hình cũ vẫn áp dụng.
7. Xuất lại bản `.md` cập nhật để người dùng dùng cho lần trao đổi sau. Không ghi nhận thành tích chỉ dựa vào việc ngày dự kiến đã đến.

### Xác nhận bổ sung trước B3.2

- [x] Người dùng xác nhận cuối phiên `tilt_pilot_01` vẫn đang nghiêng vì chưa có nhắc thời gian; không dùng phần cuối để kết luận drift hoặc cảm biến lỗi.
- [x] Người dùng yêu cầu tiếp tục theo các bước đã vạch, không tự thay trình tự bằng việc chỉ nhìn đồ thị realtime.
- [x] Người dùng xác nhận đã xác định đủ ±X/±Y/±Z. Giữ trạng thái hiệu chuẩn định lượng chưa hoàn tất.
- [x] B3.2 đã có kết quả; xem phần tilt_cued_01 và bước B5.1 mới ở trên.

### Nhật ký bàn giao

| Ngày | Việc xác nhận | Trạng thái / việc tiếp theo |
|---|---|---|
| 05/12/2026 | Đã có dữ liệu thật `static_01` 60 s và phân tích; chốt mục tiêu 8 node, I²C trước mắt, hạn nộp cuối tháng 12 | Hoàn tất baseline 60 s trong phạm vi nêu trên; còn timing/hiệu chuẩn/độ đúng |
| 05/12/2026 | Đã gửi full project tháng 12 và công cụ phân tích theo phút | **B1 chờ người dùng ghi/gửi 10 phút; chưa đánh giá kết quả B1** |
| 05/12/2026 | Tạo checklist Markdown v1.0 | Trạng thái lịch sử khi B1 chưa có dữ liệu |
| 05/12/2026 | v1.1: nhận 5 file B1, kiểm hash/serial/tính lại; người dùng xác nhận chạm nhầm | Capture hoàn tất; t>=60s ổn định; full-session static/timing vẫn hạn chế |
| 05/12/2026 | Đã tạo và kiểm pilot hướng offline, gửi full project mới | Trạng thái lịch sử khi chờ tilt_pilot_01 |
| 05/12/2026 | Có lần verification fail trước khi ghi, sau đó người dùng đo lại cùng tên | Ba file mới là phiên thành công, không nhầm với log lỗi cũ |
| 05/12/2026 | v1.2: đã kiểm/phân tích tilt_pilot_01; có phản ứng X/Y, cuối vẫn động | Chờ B3.2 tilt_cued_01, 15s cuối yên; chưa chứng nhận return/độ đúng |
| 05/12/2026 | v1.3: xác nhận cuối phiên còn nghiêng do không có nhắc và đã nhận diện đủ ±X/±Y/±Z | Tiếp B3.2 có nhắc; không yêu cầu lặp bài nhận diện trục |
| 05/12/2026 | v1.4: đã kiểm đủ ba file tilt_cued_01; đầu/cuối đủ yên, tính delta tilt; giữ giới hạn accuracy/yaw/trục prompt | Tiếp B5.1 mở replay 3D một node, chưa live COM |
| 05/12/2026 | v1.5: người dùng muốn kiểm lại gyro vì trước đó nghĩ chỉ nghiêng accel | Tạm dừng B5.1, chờ gyro_xy_01, không hủy dữ liệu cũ hay tuyên bố chỉ có accel |
| 05/12/2026 | v1.6: nhận ba file đo lại có (1), kiểm gx đầu/gy sau và đoạn yên, giải thích Euler gần90 | Yêu cầu đo lại đã xử lý; tiếp replay mới B5.1, chưa Z riêng/độ đúng/live COM |
| 06/12/2026 | v1.7: người dùng báo đã xem HTML được (“tạm tạm”); chuẩn bị full live COM và 7 kiểm tra offline/mô phỏng qua | B5.2 chờ người dùng chạy live_01 và xác nhận GUI/COM thực, không coi mock là kết quả hardware |
| 06/12/2026 | v1.8: người dùng xác nhận cửa sổ live chạy, gửi hai JSON; 5932/5932 dòng, bias PASS, không filter_error; hỏi hướng X so màn hình | B5.2 chức năng đã chạy, cần mốc tham chiếu/kiểm góc chuẩn; chưa có raw để xác thực độc lập số học |

| 06/12/2026 | v1.9: chốt nhịp hỏi đáp cuối mỗi bước; người dùng không còn câu hỏi sau live, chỉ có thước/sách/tấm cứng | Tiếp B2.2a làm gá và báo L/h; chưa đo góc chuẩn, chưa sửa code |

| 06/12/2026 | v1.10: kiểm đủ5 file angle_x_01, bias PASS, số học live khớp; deltaRoll≈-21,992° so mốc≈21,358° có điều kiện | Người dùng xác nhận nâng thử/cầm lơ lửng; không gọi cả đoạn cuối là drift tĩnh. Giải đáp rồi hỏi còn phần chưa hiểu trước bước mới |

| 06/12/2026 | v1.11: người dùng đã rõ bias/drift và yêu cầu tiếp; chuẩn bị gói AngleReference full,10test offline/mock qua, firmware/filter giữ nguyên | B2.2b chờ3lượt angle_x_repeat_01/02/03 theo nhắc; chưa kết luận độ lặp/accuracy và chưa chạyCOMreference-x thực |

| 06/12/2026 | v1.12: nhận/kiểm repeat01,đính chínhL10,8/h5,9; người dùng báo nhầmtrục/đổi/hạ nhanh |01chẩn đoán,3cửa sổđịnhtrước đềuđộng,chờ02/03,sửaL10.8,giữXsong songmépxoay,không đổi cáchđặt |

| 07/12/2026 | v1.13: người dùng hỏi XvuônggócAB và xác nhận theo cáchgáX thìLvẫn16,2cm | ChốtXvuônggócAB/song songmépxoay,L16,2/h5,9,mốc21,358°. Không dùngL10,8cho02/03; giữlịch sử vàraw01,01vẫnchẩnđoán |

| 07/12/2026 | v1.14: kiểmrepeat02,deltaRoll21,791°sovớimốc21,358°cóđiềukiện;usergiữtaygâyrung,cuốivẫnnghiêng | Chờ03hạvềphẳngđúngcue;chưađánhgiáreturn/độlặp. Đứngyênkhôngcónghĩagóc0 |

| 07/12/2026 | v1.15: kiểmrepeat03,3windowđịnhtrướcổnđịnh,deltaRoll22,1127°,returnRoll-0,0106°/Pitch+0,0235° | Mộtlượtnghiêng/trởvềdùngđược,cần04/05đủ3lượt;giảiđáp03vàhỏiphầnchưahiểutrướchướngdẫntiếp |

| 07/12/2026 | v1.16: userhỏidamềm/xôdịch/Kalmanvàyêucầutiếp04/05;thêmnhánhEKFoffline+sosánh,cơkhí/gắnlặp | Chờ04/05,cùngfilterL16,2/h5,9;EKFchưacode/khôngthayfiltergiữabàiđo;khônghứaKalmanchữatrượtmodule |

| 07/12/2026 | v1.17: kiểmđủ10file04/05,hoàntấtphântích3lượtXsơbộ03/04/05;mean21,6835°,SD0,3947°,range0,7765°,maxabsreturnRoll/Pitch<0,024° | KhôngđothêmXvôích;dừnghỏiđáp,rồitiếpkiểmgócY/gáphùhợp,chưaaccuracychuẩnhoặcEKFcode |

| 07/12/2026 | v1.18: người dùng yêu cầu tiếp sau X, xác nhận gáY L10,8/h5,9; tạo full projectXY,12testoffline/mockPASS | Chờ angle_y_01 đủ5file; geometryY33,113° cóđiềukiện,khôngđổilịchsửX;chưaYCOMthật hoặcEKFcode |

| 07/12/2026 | v1.19: nhận/kiểmY01đủ5file,deltaPitch34,7119°sovớimốc33,1133°chênh1,5986°,returnPitch+0,0056° | MộtlượtYdùngsơbộcóbiếnthiênnhỏ31s;giảithích/hỏiđáprồitiếpY02/03,chưađộlặp/accuracyvàchưaquytáchnguyênnhân |

| 07/12/2026 | v1.20: kiểm10fileY02/Y03,phântích3phiên;userxácnhậnY03rơi/kêlại,rawgyroYchạmrail2mẫu | Y03chẩnđoán,khônglượtkênguyênvẹn;Y01/Y02dùngsơbộ,chờY04bổsungcùnggá,khôngđổicode |

| 07/12/2026 | v1.21: kiểmY04,hoàn tấtphântích3lượtY01/02/04;mean33,9880°,SD0,8867°,range1,7129°,maxabsreturnPitch/Roll<0,023° | BàiX/Ysơbộđãđovàđánhgiá,khôngthu thêmcùnggávôích;dừnghỏiđáprồichuyểnB4nhiềunode/ID/hệtrục,hướnggắn,chưaaccuracychuẩn |

| 07/12/2026 | v1.22: userchốtDevKitS3,hiện1BMIpinoutVCC/GND/INT/SDA/SCL,bộ8dựkiếntuầnsau;hỏichọnI²C/SPI | ĐềxuấtI²C+TCA9548A8kênh,lậpB4.1mô tả/mapping/băngthông;chờstatusTCAđểthử1nodequamuxhoặcmôphỏng8node,chưacodemux |

| 07/12/2026 | v1.23: userlàm rõcóthểmuamoduleSPI/I²C;đổikhuyếnnghịthànhưu tiênSPI4dâynếumuasẵn/giaođúngtiếnđộ | Chờtên/linkmodule/tiêuchímua,chưauserchốtSPI/chưacode,chưaGPIO;TCAchỉdựphòngkhôngblocker |

| 07/12/2026 | v1.24: tiếp công việc sau Y04, soạn B4.2 ID/hệ trục/hướng gắn và mô hình 8 điểm/7 khoảng | Thiết kế đã có tài liệu; chưa gá/căn hướng thật. Tiếp B5 mô phỏng sau hỏi đáp, không chờ chốt bus và không đo lại X/Y |

| 07/12/2026 | v1.25: triển khai full mô phỏng 8 node, 14 kiểm toán học và 44 trạng thái JS/Python qua, lưu HTML/ZIP | Chờ người dùng mở HTML, render browser chưa kiểm được do thiếu Chromium; sau hỏi đáp tiếp hợp đồng dữ liệu 8 node, không đổi firmware/chốt bus |

| 07/12/2026 | v1.26: user đã xem hết chức năng B5; triển khai B4.3 protocol COBS/CRC/raw8, 18 test qua, 256 frame C++/Python khớp | Chờ chạy demo offline; sau hỏi đáp thử1BMI I²C thật +7OFFLINE bằng full project riêng, chưa sửa firmware/bus/baud |

| 07/12/2026 | v1.27: người dùng hỏi lại thầy và chốt đủ8node | Bỏ hướng giảm4–5node; bus/module/mua hàng vẫn chưa chốt, giữ1→2→8 và bướcCRC hiện tại |

| 07/12/2026 | v1.28: user chốt SPI cho8node, hàng dự kiến khoảng1tuầnnữa; hiện1BMI_I²C+DevKitS3 | Giữ I²C làmCRC/PC trong lúc chờ; hàng về thử1SPI→2→8, chưa GPIO/pinout/benchSPI, không hỏi lại bus |

| 07/12/2026 | v1.29: gá mới H5,8cm, user nói L giữ nguyên | H cũ5,9 giữ cho dữ liệu cũ; chờ xác nhận gáX(L16,2) hayY(L10,8), chưa nhận phép đo mới |

| 07/12/2026 | v1.30: user B4.3PASS; soạn B4.4 fullproject CRC1I²C,33host/mocks kiểm qua; ghi quy tắc hỏiH/L theo phép đo | Chờ user Build/Upload và ghi crc_i2c_01 gửi4file; toolchainESP32/flash/COM chưa kiểm, hệ cuối8SPI giữ |

| 07/12/2026 | v1.31: user V1báono_data sau1frame/8404µs; tái hiệnuint64underflow doI²Ctime, gửifullV2 với36hosttestsqua | Chờ nạplạiV2/capture02; giữ01, khôngnớiQC/đổi gá, chưaV2hardwarePASS |

| 07/12/2026 | v1.32: nhận/kiểmđộc lập4filecrc_i2c_02,V2PASS60s5933N0,CRC0trongrun,CSV/event/meta/unitkhớp | SauhỏiđáptiếpB4.5dừng/reset/mấtkếtnối; SD320µschưa<200,khôngADC/8nodeaccuracyclaim |

### Mẫu câu để bắt đầu đoạn chat mới

> Đọc lộ trình v1.32. B4.4V2crc_i2c_02đã chạy thật theo userdata và kiểm độc lập đủ4file:5933N0+7OFFLINE/frame,47464CSV,134event,6067packetCRC; CSV/raw/event/meta/unitkhớp; seqliên tục/readtxCRC0run; duration60,000962/span59,991852/rate98,880095.93COBSrejectđều trướcREADY,khôngtrongrun. V1uint64timeoutbug khôngxuấthiệnlượt02; V2đãcótrênbo,khôngnạp/đolạivôích. Report/resultsZIPmụcB4.4mớinhất; sourceinputIDsghiđủ. BiasverifyeventPASS; rawthirdsegmentmeanresidual[-.003158,-.007119,.001178]dps,calrawkhônglognênkhôngrecomputefit. TimingSD320,233µschưa<200µs,cótransientnhỏ; khôngADCcompleteness/accuracy/sync8claim. Sau hỏiđáp tiếpB4.5kiểmdừng/reset/mấtkếtnối/recovery,phiênriêng; chưatestfaultthật. FirmwareV2/Serial460800/upload115200. Hệđích8SPIđãchốt,chờhàng;hiện1I²C+ESP32S3N16R8; chưaSPIpinout/GPIO/bench/EKF. H/Lhỏilạikhibàigóccần vìboHCN; CRCkhôngcầngá. Sửa code gửi fullproject, mỗi bước giải thích mục đích/kếtquả; cuối bước hỏi phần chưa rõ.
