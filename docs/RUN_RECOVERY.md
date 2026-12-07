# B4.5 — dừng, reset, mất kết nối và chạy lại

Hiện1BMI270I²C+ESP32-S3N16R8. Hệcuối8SPIchờhàng.
Dùng firmware/loggerV2hiệncó; bài này không đổi sourcefirmware, không cần nạp
lại chỉ vì cập nhật docs/phân tích. COM5 nếu Windows vẫn nhận đúng cổng đó.

## Tiến độ

- [x] B4.5.1 recovery_cancel_01: Ctrl+C, đủ4fileđãkiểm, lưu271N0/2,72884s.
- [ ] B4.5.2 recovery_reset_01: reset trongrecording — bước kế.
- [ ] B4.5.3 mấtUSB trongrecording — hướng dẫn riêng sau khi kiểmreset.
- [ ] B4.5.4 kết nối lại, bias/verifymới và phiênthườngđạt — sau cáclượtthửlỗi.

Không làm nhiều tình huống trong cùng lượt; giữ cả file thất bại. Không tự reconnect
để ghép dữ liệu hai boot. Không cần gá, H/L hoặc nghiêng cảm biến.

## B4.5.2 — làm gì và mong muốn gì?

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
