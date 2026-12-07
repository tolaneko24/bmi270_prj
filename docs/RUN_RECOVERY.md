# B4.5 — dừng, reset, mất kết nối và chạy lại

Hiện1BMI270I²C+ESP32-S3N16R8. Hệcuối8SPIchờhàng.
Dùng firmware/loggerV2hiệncó; bài này không đổi sourcefirmware, không cần nạp
lại chỉ vì cập nhật docs/phân tích. COM5 nếu Windows vẫn nhận đúng cổng đó.

## Tiến độ

- [x] B4.5.1 recovery_cancel_01: Ctrl+C, đủ4fileđãkiểm, lưu271N0/2,72884s.
- [x] B4.5.2 recovery_reset_01: phát hiện boot mới, lưu2379N0/24,052859s, không ghépCSV.
- [ ] B4.5.3 mấtUSB trongrecording — bước tiếp theo hướng dẫn bên dưới.
- [ ] B4.5.4 kết nối lại, bias/verifymới và phiênthườngđạt — sau cáclượtthửlỗi.

Không làm nhiều tình huống trong cùng lượt; giữ cả file thất bại. Không tự reconnect
để ghép dữ liệu hai boot. Không cần gá, H/L hoặc nghiêng cảm biến.

## B4.5.2 — reset trong lúc ghi (đã kiểm, giữ quy trình để tái lập)

Kiểm việc ESP32 khởi động lại giữa phiên có được logger phát hiện, dừng phiên và
giữ phần dữ liệu đã nhận thay vì báo complete. Không cần thay đổi cách nối I²C.

1. Mở repo trongVSCode. Nếu không có thay đổi localchưacommit, cập nhật nhánh:

   ```powershell
   git status --short
   git switch feat/b4-5-recovery
   git pull --ff-only origin feat/b4-5-recovery
   ```

   Nếu statusliệtkêfileđang sửa hoặc pullbáoconflict/divergence, giữ chúng và gửi
   output để xử lý; không reset--hard, restore hoặc forcepush nhằm bỏ qua thay đổi.

2. Xác định nút **RST/RESET/EN** trên devkit. Bài này dùng nútreset, không dùngBOOT.
   Nếu không có hoặc không rõ nhãn, gửi ảnhbo để xác định trước; không chậpchân.
3. ĐóngSerialMonitor. Chạy trong thư mục chứa capture_crc.py:

   ```powershell
   py capture_crc.py --port COM5 --seconds 60 --out data/recovery_reset_01.csv --notes "B4.5 manual ESP32 reset during recording; USB kept connected"
   ```

4. Giữ bo/dây yên khi BIAS60s vàVERIFY60s. Connectedfirmwarephải là
   bmi270_crc_i2c_one_v2. Nếu bias/verifyfail, chưa nhấnreset; giữ bộfile và gửi lỗi.
5. Đợi RECORDING60s, chờ khoảng10s rồi nhấn-thả **RST/EN một lần**.
   Giữ USB cắm. KhôngCtrl+C, khôngrútUSB hoặc dâyBMI trong lượt này.
6. Để script tự xử lý. Kết thúc mong muốn là failed với lý do reset/bootchange,
   stale/no-valid-packet timeout hoặc serialdisconnection tùy đườngUSB/driver thực.
   Đây là kết thúc cóchủđích của bài lỗi, không chấm theo pass_transport_pilot60s.
7. ChờSAVED và terminaltrởvề. Nếu còn chạy sau khoảng15s kểtừreset hoặc lỗi chưa
   rõ, gửi thông báo và thời điểm thao tác; không thử thêm nhiều nút trong cùng lượt.
8. Gửi đủ4file recovery_reset_01.csv/.serial.bin/.events.jsonl/.metadata.json,
   kèm consolecuối và xác nhận đã nhấn nút nào. Nếu Windows đổiCOM, ghi lại cổng mới.

## Điều kiện đánh giá sau khi nhận file

- Prefix đãnhậnđượcgiữ; metadata phản ánh giánđoạn, không complete/60sdurationgiả.
- Không có raw củabootmới bịghép vàoCSVphiêncũ. Binarycóthểchứabootmessages mới;
  điều đó khác với việc nhận chúng làm mẫu đo củaphiêncũ.
- Đối chiếu CRC/sequence/event/CSV và thời điểm biên giánđoạn. Fragmentcuối hoặc
  bootnoise phải được phânloại, không mặcđịnh mọirejectđềulàlỗitruyềntrongrun.
- Một lần resetđượcpháthiện chưa chứng minh tựphụchồihoặc reconnectđạt; cần lượt
  mới thànhcông sauđó. ReopenCOM cóthể tựreset, nên so sánh bootcần bám rawmetadata.

## Ghi chú Ctrl+C đã kiểm

V2 bắt KeyboardInterrupt: metadata cancelled/operator_interrupt, gửiSTOP rồi
đóng file/cổng, khôngchờrun_end. recovery_cancel_01 có98byteEOFfragment.
Đã đạt lưu dữliệunhậnđược; không có bằngchứng STOPack/firmwareIDLE.
Xem [báo cáo](evidence/B4_5_CANCEL_01_REPORT.md) vàKNOWN_ISSUES/CANCEL-001.

## B4.5.3 — mất USB trong lúc ghi (bước tiếp, chưa thực hiện)

Mục đích: PC phải phát hiện mất kết nối hoặc luồng im, giữ prefix đã nhận và báo
failed; không báo complete hoặc tự ghép hai phiên. Dùng nguyên firmware/logger V2.

1. Cắm mạch bình thường, COM5 nếu Windows vẫn nhận cổng này. Đóng Serial Monitor.
2. Chạy trong thư mục repo:

   ```powershell
   py capture_crc.py --port COM5 --seconds 60 --out data/recovery_unplug_01.csv --notes "B4.5 USB unplug during recording; reconnect only after capture closes"
   ```

3. Giữ bo yên trong BIAS60s và VERIFY60s. Nếu hai pha này fail thì chưa rút USB;
   giữ bộ file để kiểm và dùng tên mới khi cần chạy lại.
4. Khi thấy RECORDING60s, chờ khoảng10s rồi rút **cáp USB đang dùng cho COM5** một lần.
   Không bấm RST/BOOT, không Ctrl+C và không tháo dây nguồn/SDA/SCL riêng của BMI.
5. Giữ cáp rút, để logger tự kết thúc. Mong muốn failed với lỗi serial/cổng hoặc
   stream stale/timeout tùy driver; qc và run_end có thể vắng/null.
   Một frame cuối chưa đủ hoặc không có run_end là điều có thể xảy ra khi mất kết nối.
6. Chờ SAVED và dấu nhắc terminal trở lại rồi mới cắm USB lại. Nếu khoảng15s vẫn chưa
   dừng, gửi console/tình trạng hiện tại; đừng cắm lại hoặc thử thêm reset cùng lượt.
7. Gửi đủ4file recovery_unplug_01.csv/.serial.bin/.events.jsonl/.metadata.json
   cùng console cuối và xác nhận đã rút cáp. Ghi cổng mới nếu Windows đổi COM.
8. Sau khi bộ này được đối chiếu mới làm B4.5.4: kết nối lại, bias/verify mới và một
   phiên60s thành công. Không dùng việc COM xuất hiện lại làm bằng chứng đã phục hồi.

Không yêu cầu đủ6000record cho phiên bị ngắt. Đánh giá nguyên nhân dừng, dữ liệu
được giữ và biên gián đoạn; không nới QC60s để biến một phiên bị ngắt thành complete.
