# Lộ trình hiện hành — từ 8 module SPI đến demo có tham chiếu

**21/12:** new per-box screening step [Tung_18](../Tung/Tung_18_Kiem_ga_tung_node.md)
during enclosure assembly, before harness30. No added mandatory re-tests of
historical bench runs. PASS per box allows next one, needs real hardware
evidence. Use same session firmware for subsequent full eight acquisition.

**20/12 — executable path now prepared:** [Tung_16](../Tung/Tung_16_Chay_tuan_tu_he_8_node.md)
from harness30 → session upload → static60 → isolated identity → 10min → actual
layout → bias+MEKF live demo (3 restart trials) → independent angle/shape and
recovery. [Tung_17](../Tung/Tung_17_Debug_va_backup_SPI8.md) for failures.
No need to wait for agent between local PASS runs. All real steps above remain pending.
MCU EKF last after PC validation; calibrated render latency remains open.

**Kế hoạch mới 19/12:** người dùng báo còn một tuần. Lịch làm việc tạm tính
19–25/12, ưu tiên tích hợp8 SPI thật và báo cáo viết song song. Xem
[checklist 7 ngày](../Tung/Tung_10_Checklist_7_ngay_cuoi.md) và
[spec định lượng v1](SYSTEM_REQUIREMENTS.md). Các chỉ tiêuD là đề xuất thiết kế,
chưa là yêu cầu số được GVHDphê duyệt hoặc kết quả đã đạt. Không thay gatecode trong lượt lập kếhoạch.

Lịch dài bên dưới giữ như kế hoạch gốc; trong tuần cuối ưu tiên lịch mới ở trên.

Mốc lịch gốc 11/12/2026; trạng thái đầu trang cập nhật 18/12/2026. Mục tiêu nộp cuối tháng 12, bảo vệ giữa tháng 1/2027;
ngày chính thức chưa xác nhận. Lịch dưới đây là kế hoạch có điều kiện, không phải
cam kết tiến độ hoặc kết quả đã đạt. STATUS là nơi ghi bằng chứng hiện hành.

Bổ sung12/12: người dùng đọc bản ngắn ở [Tung/](../Tung/README.md); agent tự cập nhật
cả bản này khi có tiến độ. Không bắt buộc chuẩn IEEE cho mọi chỉ số; giữ yêu cầu
căn cứ kỹ thuật và tham chiếu độc lập, không tự chọn ngưỡng để kết luận đúng.

## Điểm xuất phát

- [x] Người dùng xác nhận đã nhận đủ **8 BMI270 có SPI**, có ESP32-S3 N16R8 và bìa fomex.
- [x] Dây dự kiến: nguồn 26 AWG đỏ/đen, tín hiệu 28 AWG trắng có nhãn hai đầu.
- [x] Đã có đủ dây để thu thử tám module.
- [x] User xác nhận12/12 có Dupont/đồng hồ, đúng nhãn chân, header đã hàn.
- [x] Pilot `feat/b5-0-spi-one` đã có dữ liệu thật từ [N0…N7 thử riêng](TEST_LOG.md),
  cả bốn cặp đã đạt đọc và bias theo phiên, chưa thử xoay riêng.
- [x] Đã có bằng chứng một I²C, thu/truyền CRC, recovery, complementary offline/live,
  EKF offline và xử lý curve/bank 8 mô phỏng. Giữ lại để tái sử dụng/đối chiếu.
- [x] 8/8 CS đã qua probe khi cả tám cùng gắn; người dùng báo không thấy sụt
  3V3–GND lúc tiền kiểm.
- [x] Env và logger thu CRC tám node đã kiểm host.
- [ ] [Thu tĩnh B5.2 và đo điện áp khi thu](../Tung/Tung_09_Thu_tam_node_SPI.md);
  sau đó kiểm xoay riêng, bias/verify theo phiên, căn gá/hướng chung và đánh giá với mốc độc lập.
- [ ] [Dải demo dự kiến](DOI_CHIEU_NGUON_VA_CHIEU_DAI.md): 45,5 cm giữa tâm hai đầu,
  dải 50–55 cm; đo lại bảy khoảng sau lắp, chưa chốt chiều dài dây.
- [x] Mẫu TemplateDATN.zip đã được đọc trong phiên làm việc; người dùng yêu cầu giữ
  khung LaTeX, sửa danh mục/thông tin hình thức sau. Nguồn mẫu/báo cáo chưa nhập Git.

## Điều chỉnh để rút ngắn — 15/12

N0…N7 đã qua kiểm riêng. Gộp ba thao tác vào [bài cặp](SPI_PAIR_PILOT.md): đọc
qua hai CS, bias/verify của cả hai và hai lượt xoay riêng. Làm N0+N2
trước, sau đó N1+N3, N4+N6, N5+N7 bằng cùng firmware và ba dây bus chung.
CS cố định theo node (GPIO4/8/6/7/15/16/17/18), đổi hai dây CS theo cặp để giữ cách đánh nhãn cho hệ tám node.
Cả bốn cặp vẫn **chưa thực hiện trên phần cứng**; xem bảng trạng thái ở [STATUS](STATUS.md).
Sau các cặp, chuyển qua nhiều node cùng lúc; dùng mốc 4 để khoanh lỗi nếu cần trước khi lên 8.
Không bắt đo lại một lượt bias riêng nếu đã có kết quả cặp đạt và đủ file.

**Quyết định thu dữ liệu:** polling STATUS trước, giữ nếu bài thu tám node đáp
ứng tiêu chí đã ghi trước (số bản ghi từng node, nhịp đọc, khoảng trống và lỗi).
Nếu không đạt, tách lỗi nguồn/dây/SPI/đường gửi dữ liệu khỏi việc phát hiện mẫu.
Nếu polling là điểm nghẽn, thử INT1 ở N0+N2, ghi giờ ngắt và giờ bắt đầu đọc,
sau đó mới đánh giá mở rộng. Khoảng cách giữa các lần MCU đọc không phải độ lệch
lấy mẫu giữa các IMU.

## Thứ tự ưu tiên và lịch dự kiến

| Thời gian dự kiến | Công việc | Bằng chứng phải có trước khi chuyển bước |
|---|---|---|
| 11–12/12 | Dán nhãn N0…N7; kiểm pin thật; chốt nguồn và mapping SPI; làm 1 đế fomex. Kiểm 1 SPI nếu có dây ngắn/dụng cụ phù hợp | Bảng NodeID–vị trí–CS, sơ đồ dây kiểm được; CHIP_ID/config/raw của module đầu, số đo nguồn khi có đồng hồ |
| 13–14/12 | Dùng đường 1 SPI kiểm lần lượt cả 8 module; sau đó 2 module cùng bus, CS riêng | Tám module có biên bản nhận dạng/khởi tạo; 2 node phản ứng riêng khi chỉ tác động một node; không nhân bản dữ liệu |
| 15–17/12 | Tăng 2 → 8, kiểm nguồn và bus/harness; mở rộng firmware/capture/QC cho đa node | Raw8 thật + binary/events/metadata; bias và verify riêng từng node; read clocks/seq/lỗi/độ lệch thời gian được ghi rõ |
| 18–20/12 | Hoàn thiện tám đế fomex, neo dây; hiệu chuẩn hướng gá/hướng chung; đo bảy khoảng cách; dựng mô hình tham chiếu | Kích thước/gá thực, nguồn tham chiếu và bất định; không dùng 7×5 cm hoặc H/L cũ |
| 21–24/12 | Đo góc tĩnh nhiều tư thế có mốc; kiểm hướng chung; đo đường thẳng/C/S rồi mô hình không đồng phẳng nếu có tham chiếu 3D | Raw cùng kết quả tham chiếu độc lập, nhiều lượt đặt/gá lại; tính sai lệch và bất định. Chưa có chuẩn 3D thì chưa công bố accuracy 3D |
| 25–27/12 | So gyro/complementary/EKF trên cùng dữ liệu tham chiếu; tích hợp live, đo thời gian đáp ứng và kiểm ngắt/reset | Cùng input/time/alignment; tách dữ liệu hiệu chỉnh và dữ liệu chấm; ghi cả ca kém/không đạt |
| 28–31/12 | Đóng băng bản demo; hoàn thiện báo cáo theo mẫu, hình/bảng/citation; diễn tập và dự phòng | Commit/release nội bộ có mức kiểm rõ, raw lưu riêng, PDF kiểm biên dịch/bố cục, kịch bản demo chạy lại được |
| 01–10/01/2027 | Chuẩn bị slide, hỏi đáp, diễn tập bảo vệ; sửa lỗi có kiểm | Mỗi kết luận có nguồn/bằng chứng; giữ bản demo ổn định trước ngày bảo vệ |

Nếu dây đến trễ, vẫn làm kiểm từng node bằng dây ngắn đang có (nếu phù hợp),
đế thử, thiết kế tham chiếu và viết báo cáo phần đã có bằng chứng. Không lắp tám
node bằng dây rối/dài chưa kiểm chỉ để kịp lịch. Dời các mốc phụ thuộc dây và báo
lại ảnh hưởng tới thời hạn; không tự thu hẹp mục tiêu 8 node hoặc bỏ EKF.

## Các bước còn lại và điểm dừng

### B5.0 — kiểm phần cứng và một SPI

Mục đích: tách lỗi điện/bus khỏi lỗi thuật toán. Đọc pin bằng nhãn thật, đối chiếu
ESP32-S3 N16R8 và Bosch SensorAPI; không dùng nguyên callback I²C cho SPI.
Giữ source I²C đã kiểm, phát triển driver trên nhánh feat/... riêng khi bắt đầu code.
Nhánh feat/b5-0-spi-one đã có pilot riêng; đấu/nạp theo Tung_06 khi thực hiện bài.
Không suy đã làm từ code/hướng dẫn; xem [hồ sơ](RUN_SPI_ONE_PILOT.md).

Kết quả mong muốn: một module trả CHIP_ID 0x24, init/config đúng và dữ liệu có đơn vị
đúng theo datasheet. Nguồn/IO phải kiểm theo bo thật. Thử lần lượt từng module bằng
cùng bộ dây/driver để phát hiện module khác biệt trước khi ghép bus.

### B5.1–B5.2 — hai rồi tám SPI

Chứng minh chọn CS đúng, không cùng một dữ liệu được gán cho nhiều node. Nguồn tăng
từng bước, ghi điện áp/dòng khi có dụng cụ; không coi “đọc được” là đã chứng minh đủ tải.
Metadata phải ghi mapping, firmware/source, cấu hình đã đọc lại, bias/verify từng node.
Ghi **raw cả cửa sổ lấy bias và verify mới** để kiểm lại được; dữ liệu I²C cũ chỉ có
summary calibration thì giữ đúng giới hạn cũ, không bổ sung raw giả.

Tần số mục tiêu 100 lần đọc/s/node là lựa chọn thiết kế, chưa phải tốc độ đã đo.
RAW8 hiện có tối đa 287 byte/khung: 100 khung/s tương đương 28.700 byte/s;
ở UART 460800, 8N1 là tối đa lý thuyết 46.080 byte/s, khoảng 62,3% cho RAW trước
event/đệm/chi phí khác. Đây là dự toán từ [giao thức](PROTOCOL.md), không chứng minh
thông lượng thực hoặc ADC đồng bộ. Validator đang khóa một I²C phải được mở rộng
và kiểm lại, không chỉ đổi nhãn bus thành SPI.

### B5.3 — gá và tham chiếu

Cắt đế fomex nhỏ riêng từng node; kiểm độ cứng/chân hàn/giữ chống xoay/neo dây trên
mô hình trước. Không ép tám node lên một thanh dài cứng rồi coi đó là bề mặt uốn tự do.
Fomex chưa được xác định loại/độ dày hoặc kiểm ổn định; PETG chỉ là phương án dự phòng.

Trước khi chấm kết quả, xác định: đo đường cong **bề mặt**, mốc gốc/trục chung,
hướng module so với tiếp tuyến, bảy khoảng dọc gá và phương pháp đo tham chiếu.
Mỗi lần tháo/gá hoặc reset reference epoch phải kiểm lại căn chỉnh tương ứng.

### B5.4 — chấm bằng tham chiếu ngoài

- Góc nghiêng: dùng dụng cụ góc có thông số/hiệu chuẩn khi mượn được; nếu chỉ có
  thước và gá hình học, đo đúng điểm/mốc H–L, tính góc và bất định; ghi mức tham chiếu
  hình học, không gọi là thiết bị chuẩn truy xuất SI khi chưa có hồ sơ.
- Góc hướng: cần mốc yaw cơ khí/quang học ngoài nếu chấm yaw. Đặt yaw=0 bằng code
  chỉ là quy ước khởi tạo, không phải phép đo chuẩn hướng.
- Curve: mốc vị trí nút trên hình tham chiếu được đo độc lập. Thử phẳng là bước đầu;
  đánh giá 3D cần tọa độ tham chiếu không đồng phẳng được đo/đối chiếu riêng.
  Không dùng chính đầu ra IMU hoặc cùng bộ dựng curve để tạo “truth” đo thật.
- Xác định alignment từ mốc/gá hiệu chuẩn riêng, giữ cố định khi chấm; không xoay/
  dịch/fit lại từng curve vào chuẩn để che sai lệch. Báo riêng mọi metric đã căn chỉnh.

### B5.5 — kết quả và báo cáo

Giữ các ca sai/mất gói/không đủ điều kiện. Chấm cả gyro-only, complementary và EKF;
thông số nhiễu/tuning lấy từ đoạn phát triển/hiệu chỉnh riêng, không đoạn chấm.
Nhiều hàng 100 Hz tương quan không thay cho nhiều lượt đặt/gá độc lập. Số góc/lần lặp
sẽ ghi trước mỗi test card, không gán chúng là yêu cầu của IEEE nếu chưa có điều khoản.
Kết luận theo mức bằng chứng, không tự chọn ngưỡng để kết quả có chữ PASS.

## Việc làm ngay khi chờ dây

1. Đánh nhãn N0…N7 và ghi lại nhãn chân; tận dụng ảnh/link đã có, chỉ kiểm khác biệt
   trên hàng thật. Không phải đặt lại module hoặc mua PETG nếu fomex dùng thử đạt.
2. Làm **một đế fomex mẫu** theo bo thật, chưa cắt đủ tám trước khi thử giữ/chân cắm.
3. Dùng Dupont/đồng hồ để làm cặp N0+N2. Nếu chưa chia được dây, đo bias
   từng module còn thiếu bằng env một node; ưu tiên bài cặp khi đấu được.
4. Đọc [chính sách tham số và kiểm chứng](VALIDATION_REFERENCE_POLICY.md). Mỗi bài/HTML
   tiếp theo có hướng dẫn từ đầu, ngắn, đúng thuật ngữ và nêu nguồn/điều kiện chấm.

Theo user12/12, bước đã giao mà chưa có report/file hoặc xác nhận đã làm luôn là
**chưa thực hiện**. Xác nhận thao tác không tự thay audit/độ đúng.
Chỉ đánh dấu theo đúng loại bằng chứng. Agent tự cập nhật tài liệu/commit
sau mỗi thông tin hoặc kết quả mới trong lúc làm việc, không cần nhắc lại. Điều này
không phải một tác vụ giám sát nền hoặc cam kết tự đo khi người dùng chưa thao tác.
