# Tung — checklist và lịch bảy ngày cuối

**02/01/2027** · [Lịch gá cứng 240 s có đếm ngược](../Tung/Tung_24_Demo_3D_realtime_fast.md). Dùng `--rigid-long` để có 30 s mỗi lần chuyển và 20 s mỗi lần giữ. Đã kiểm trên PC, chờ đo thật.

**02/01/2027** · [Đo realtime với tùy chọn giữ bias dư sau VERIFY](Tung_24_Demo_3D_realtime_fast.md) · [Kết quả kiểm trên PC](../docs/evidence/SPI8_LIVE_BIAS_20270102.md) · [Checklist](Tung_26_Checklist_2_ngay.md). [Lượt 200314](../docs/evidence/SPI8_LIVE_HOLD_01_20270102.md) FAIL vì một mẫu N0 toàn 0. [Lượt 203047](../docs/evidence/SPI8_LIVE_HOLD_02_20270102.md) đạt demo 15/15, chưa đủ tĩnh để chấm hồi vị.

**31/12/2026** — Xem [checklist hai ngày và trạng thái S01–S14](Tung_26_Checklist_2_ngay.md). Tùng xác nhận đã sửa dây N0. Giữ chân CS đang hoạt động, ghi mã cấu hình thực tế và kiểm lại cả tám node. Những hướng dẫn thử GPIO cũ bên dưới chỉ áp dụng cho sự cố trước đó. [Lệnh đo, replay và QC](Tung_24_Demo_3D_realtime_fast.md) · [Kết quả PC](../docs/evidence/B5_4_DEMO_QC_20261231.md).

**Quyết định cập nhật của người dùng:** mạch tự thiết kế chưa debug nên hiện
không sử dụng được; dùng ESP32-S3 DevKit và module BMI270 cho bản demo. Mạch
riêng để phát triển sau, người dùng tự trao đổi với GVHD, không đặt việc đó
thành điều kiện chặn tiến độ hiện tại. Hệ hiện tại không có từ kế; từ kế và
ứng dụng điện thoại để mở rộng. Giữ chuyển EKF lên ESP32 ở cuối lộ trình sau
khi bản PC chạy đúng với tám node thật; chưa có triển khai hoặc đo tài nguyên MCU.

Cập nhật 19/12/2026. Người dùng báo còn một tuần; lịch làm việc **19–25/12**
là giả định để tổ chức công việc, chưa phải hạn nộp chính thức. Mục tiêu:
demo tám BMI270 SPI dựng đường cong 3D bề mặt, có EKF và số liệu kiểm chứng,
báo cáo theo mẫu. Xem [spec số v1](Tung_11_Spec_he_thong.md).

## Đã có bằng chứng hoặc mã

- [x] Đủ ESP32-S3 N16R8, tám BMI270 SPI, dây, fomex.
- [x] Kiểm chức năng riêng N0…N7, bốn cặp đạt đọc/bias theo từng phiên.
- [x] Probe khi cả tám gắn chung: 8/8 CS OK; nguồn tiền kiểm người dùng báo không sụt.
- [x] Một phiên tám node thật đã đối chiếu: 21.946 records/30,006652 s,
  không CRC/sequence lỗi trong file nhận. Nhịp 89,47–93,06/s, gap tới26 ms.
- [x] Logger CRC, lưu binary/CSV/report; nền tảng recovery đã thử trên một I²C.
- [x] Complementary/live một node, EKF offline và bank 8/curve mô phỏng có mã/host tests.
- [x] Đã đọc mẫu LaTeX, có hướng dẫn và ma trận bằng chứng.
- [ ] Chưa có chứng cứ hoàn tất: gá/dải cuối, bias tám node cùng phiên,
  EKF/curve/live tám SPI thật, đo tham chiếu, PDF báo cáo hoàn chỉnh.

## Việc phải làm để nộp và demo

1. [ ] **Thu ổn định:** đo thời gian SPI/poll/UART, sửa nút thắt có đối chứng.
   Thử tĩnh 60 s + chạy dài 10 phút với dây cuối; đo 3V3 ở node xa khi thu.
   Chỉ dùng tiêu chí spec đã công bố, giữ lượt không đạt.
2. [ ] **Nhận đúng node:** giữ bảy module, tác động từng module một; đối chiếu N0…N7,
   ghi vị trí/CS/trục. Có thể gom một phiên có thông báo pha, không lặp probe vô ích.
3. [ ] **Gá và hình học:** tám đế fomex, cách điện/neo dây/chống xoay; bảy khoảng cách
   đo thật; xác định trục tiếp tuyến, điểm gốc và hệ tọa độ. H/L đo mới khi cần.
   Không tích phân gia tốc hai lần để dựng vị trí.
4. [ ] **Hiệu chỉnh:** fit bias 60 s, verify riêng60 s trên cả tám trong cùng phiên;
   kiểm accel tĩnh, ghi offset/scale bất thường; không hiệu chuẩn bằng số liệu giả.
   Căn hướng gá và heading tương đối chung trong tư thế gá đã biết, làm lại sau reset.
5. [ ] **Tích hợp PC:** adapter SPI8 → tám trạng thái orientation/EKF độc lập →
   curve thật; dùng timestamp thực, bù bias đúng một lần, không nhân bản node.
   Mất node/dữ liệu cũ/đổi phiên phải ngừng dựng và yêu cầu căn lại khi cần.
6. [ ] **Giao diện demo:** tiếng Việt, thấy trạng thái từng node, pha bias/verify,
   hướng/đường cong, lưu kết quả, dừng/reset phiên rõ ràng. Chạy được live tám node.
7. [ ] **Đánh giá có mốc:** góc tĩnh X/Y biết trước; đường thẳng/C/S trên mô hình
   có mốc ngoài. Mỗi hình ít nhất ba lượt đặt lại. So complementary/EKF trên
   cùng dữ liệu và cùng căn chỉnh; giữ cả kết quả kém hơn. Có demo không đồng
   phẳng để thể hiện dựng3D; nếu chưa có mốc 3D thì không ghi accuracy 3D.
8. [ ] **Đóng gói:** ba lần khởi động/hiệu chỉnh/demo chạy lại được; thử dừng,
   reset/mất node trên hệ SPI8 thật; có replay và video dự phòng ghi rõ là phát lại.
   Ghi commit, pinout, nguồn/cấu hình/bias, cách chạy và raw bất biến.
9. [ ] **Báo cáo:** viết song song từ ngày 1 theo bốn chương của mẫu; thêm kết quả
   đúng phạm vi; nguồn/citationIEEE đúng; PDF biên dịch sạch, hình/bảng/nhãn đủ,
   kết luận phần đạt/chưa đạt. Xác nhận thông tin bìa và yêu cầu nộp/in thật.
   Nguồn LaTeX làm nhánh riêng; không nhận báo cáo xong khi chưa có PDF.
10. [x] **Chốt phương án phần cứng theo người dùng:** DevKit + module cho demo,
    PCB riêng chưa debug được và để phát triển sau; người dùng tự báo thầy.
11. [ ] **Bước cuối tối ưu:** sau khi PC-EKF và curve từ tám node thật đã được kiểm,
    profile tài nguyên và cân nhắc chuyển EKF lên ESP32. Chưa chuyển và chưa có
    thời gian chạy/RAM đo thật; không cho hạng mục này chặn hoàn thiện bản demo.

## Lịch bảy ngày

| Ngày | Kỹ thuật/thao tác | Sản phẩm phải có |
|---|---|---|
| 19/12 | Chẩn đoán nhịp đọc, chốt firmware thu; viếtChương 1–2 ngay | Biên bản timing, raw đối chứng; bản thảoChương 1–2 |
| 20/12 | Làm gá cuối, nguồn/nhãn và run10 phút; bias/verify tám node | Gá+ảnh, bảng bảy khoảng cách, file hiệu chỉnh; Chương 3 khung |
| 21/12 | Căn hướng chung; nối SPI8→EKF→curve offline rồi live | Đường cong từ tám node thật; lưu raw và kết quả |
| 22/12 | Chốt live/cảnh báo, thẳng/C/S và một cảnh không đồng phẳng | Demo có lưu, mốc/ảnh tham chiếu, raw các lượt |
| 23/12 | Đo lặp, tính sai lệch/so bộ lọc; reset/mất node | Bảng/hình thật, kết luận từng spec; Chương 4 |
| 24/12 | Đóng băng tính năng, tích hợpPDF, quayvideo/replay | Bản demo cố định, PDF gần cuối, bản sao dữ liệu |
| 25/12 | Chạy lại ba lượt, ràPDF/citation/bàn giao và yêu cầu in/nộp | PDF cuối, commit, hướng dẫn tái lập và bản dự phòng |

Tối ưu nhịp đọc dành tối đa ngày 1. Nếu chưa đạt, ghi đúng phần thiếu và giữ
timestamp; không chặn mọi tích hợp chỉ để đuổi một con số, không tự hạ spec
hay đổi gate để nhận PASS. Đến hết21/12 cần thấy curve từ tám node thật;
nếu chưa có thì ưu tiên adapter/căn hướng, hoãn giao diện đẹp và thử nghiệm mở rộng.

## Để hướng phát triển, không mở thêm trong tuần cuối

- Mạch tự thiết kế chưa debug: để phát triển sau theo quyết định người dùng.
- Thêm từ kế, Wi-Fi, pin hoặc ứng dụng điện thoại. Hệ hiện tại chỉ accel/gyro.
- Chuyển EKF lên ESP32 giữ ở bước cuối nêu trên, chỉ triển khai sau khi bản PC đã được kiểm.
- INT1/FIFO chỉ mở khi timing chứng minh cần để giải quyết nút thắt, không đổi vì đoán.
- Hiệu chuẩn nhiệt/Allan dài giờ, xác nhận lâm sàng, so trực tiếp xương/cột sống.
- Accuracy yaw tuyệt đối/3D trên người khi không có hệ tham chiếu phù hợp.

Các mục trống là chưa thực hiện, không tự tick khi đã được hướng dẫn.
