# Pilot hai BMI270 chung bus — B5.1

Hướng dẫn thao tác: [Tung_07](../Tung/Tung_07_Test_bon_cap_SPI.md). Trạng thái từng cặp và
từng hạng mục ở [STATUS](STATUS.md); nhật ký ở [TEST_LOG](TEST_LOG.md).

- Kiến trúc pilot V3: chung SCK12/MOSI11/MISO10, SPI mode 0 ở 1 MHz, accel/gyro
  ODR 100 Hz, ±4 g/±500 °/s. CS N0…N7 = **4, 8, 6, 7, 15, 16, 17, 18**
  trên đầu J1; N1 dùng GPIO8 thay GPIO5 ([DevKit v1.0](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.0.html#header-block),
  [v1.1](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html#header-block)).
  [Khai báo chân](../include/spi_node_pins.h) dùng chung được cho firmware tám node sau này.
  Firmware kéo toàn bộ CS lên HIGH trước khi khởi tạo SPI; mỗi lượt chỉ đọc hai node.
  Giao thức `BMI270_PAIR_V3` nhận `PAIR,<hai chữ số node>,<token>`; bài hiện hành có
  **02/13/46/57**. Firmware phản hồi hai ID và GPIO đã chọn trong bản tin mở phiên,
  logger kiểm cả hai trước khi ghi và xuất đúng ID vào CSV. Firmware bản cũ
  vẫn khai báo GPIO5 sẽ bị từ chối ở cặp 13; cần nạp bản có CS GPIO8. Bản tin mở phiên không xác thực đấu dây vật lý.
- `esp32s3_spi_pair` build riêng `src/spi_pair.cpp`; giữ `esp32s3_spi_one` độc lập.
  Hai đối tượng Bosch `bmi2_dev` cùng bus, mỗi cái điều khiển một CS. Cấu hình và
  CHIP_ID/INTERNAL_STATUS/ERR_REG được đọc lại trước và sau khi ghi. CHIP_ID chung
  0x24 không xác nhận serial/UID của module. Ghi đúng node theo cặp người thao tác xác nhận.
- ASCII UART bài cặp hiện dùng **250000 baud** (firmware, monitor, logger phải
  cùng mức). Với UART 8N1, ngân sách lý thuyết là 25.000 byte/s; log cặp 02
  ở bản cũ có khoảng 608 kB trên 60 s (khoảng 10 kB/s), nên dự kiến đủ cho
  bài hai node. [Ba phiên 13/46/57](evidence/B5_1_SPI_PAIRS_13_46_57_REVIEW.md)
  đã đạt thu từng cặp ở mức mới; chưa stress-test thông lượng hoặc thu tám node. Firmware ghi sequence và thời điểm MCU đọc theo slot;
  kiểm thiếu dòng không thay CRC hoặc đo đồng bộ ADC.
- Cùng một lượt: ổn định 3 s, bias tĩnh 20 s, verify tĩnh độc lập 20 s, xoay slot
  chẵn 10 s, xoay slot lẻ 10 s. Văn bản serial, CSV counts thô, report có hash của
  hai file; phần bias chỉ tính trên PC. Chưa hiệu chuẩn accel/gá/nhiệt, chưa kiểm
  độ ổn định qua khởi động lại. Kiểm lại khi lắp hệ cuối.
- Ngưỡng **sàng lọc pilot**, không phải chuẩn hãng/IEEE: báo rate đọc và counts
  tương ứng 80–120 Hz ở mỗi pha; không raw rail; độ lệch chuẩn gyro dưới 0,15 °/s
  mỗi trục ở hai đoạn tĩnh, dư trung bình tuyệt đối dưới 0,05 °/s mỗi trục khi verify.
  Khi xoay, phân vị 95 của độ lớn gyro sau trừ bias ở module đích ≥12 °/s; module
  còn lại <5 °/s. Điều này giúp sàng lọc giữ nhầm/thao tác chung hoặc nhầm mapping,
  không dùng làm kết luận độ đúng góc/đồng bộ. Nếu báo `review`, đọc từng gate
  và đối chiếu log/điều kiện thật trước khi kết luận do sensor hay thao tác.
- Sau khi có bốn lượt kiểm thật: kiểm tích hợp **tám node trong cùng phiên**
  (có thể lên 4 nếu cần khoanh lỗi), nguồn dưới tải, bus theo chiều dài bó dây,
  số lỗi và tính toàn vẹn truyền. Chưa thay đường chạy CRC, AHRS hoặc curve.

**Phương án đã chốt: polling trước.** Firmware bài cặp đọc STATUS để biết
mẫu accel/gyro sẵn sàng. Thử cùng nguyên tắc ở hệ tám node, đánh giá số bản ghi
từng node, khoảng thời gian giữa các lần đọc và lỗi phiên theo tiêu chí công bố
trước. Nếu không đạt do vòng đọc phát hiện mẫu muộn, thử **INT1 data-ready** ở
N0+N2: ghi thời điểm ISR nhận ngắt, đọc SPI ngoài ISR và ghi thời điểm đọc để so
độ trễ. Chưa triển khai INT1, chưa đo thử và chưa cấp GPIO cho nó. INT1 không
tự đồng bộ lấy mẫu, sửa lỗi bus hoặc chống đầy bộ đệm.

Dữ liệu gốc để ngoài Git, theo chính sách repo. Mỗi cặp lưu version firmware/logger,
slot→module, điều kiện đo, kết luận tách theo đọc/bias/giữ đúng kênh, vị trí file
và SHA-256 khi đã review; giữ cả lượt không đạt. Sửa [STATUS](STATUS.md),
nhật ký, ma trận báo cáo và hướng dẫn người dùng theo đúng mức bằng chứng trong cùng lần cập nhật.
  
Lệnh `PROBE,<GPIO>` dùng để kiểm riêng một chân CS đã có trong mapping lúc
firmware rảnh. Lệnh dùng cùng quy trình Bosch init và readback với bài cặp
nhưng trả `CS_PROBE,GPIOx,OK/FAIL` thay cho việc mở phiên đo. Chỉ nối một
module khi thực hiện đối chứng bộ dây. Sau khi gắn các module cần đo, dùng
`PROBE,<GPIO>` cho mỗi CS hoặc `PROBE,ALL` nếu gắn đủ tám. `PROBE,ALL` kiểm
lần lượt, kể cả khi có một chân lỗi, rồi báo tổng OK/FAIL. Đó là bước tiền kiểm,
không phải thu tám node đồng thời. Không đổi protocol của logger `BMI270_PAIR_V3`.
