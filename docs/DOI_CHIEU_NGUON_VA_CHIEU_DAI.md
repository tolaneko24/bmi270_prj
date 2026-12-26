# Đối chiếu mục tiêu nguồn và bản demo — cập nhật 27/12/2026

**27/12:** bổ sung code/host hiệu chuẩn accel offset sáu mặt (FIT/VERIFY riêng) và thống kê timing nhóm đọc; chưa có raw thật và không nhận đạt TN1/TN2/TN5. Chốt không mở rộng thuật toán trước khi kiểm chứng thật; MEKF MCU/Hermite mở rộng, mag/PCB/mobile phát triển sau.

**27/12 — bổ sung as-built:** 8 node/dây/gá đã hoàn thành do người dùng xác nhận, khoảng cách 6,5 ± 0,1 cm, 45,5 cm danh định; 3,30 V tại ESP32, 3,25 V node cuối. Xem [B5.3 as-built](evidence/B5_3_FINAL_HARNESS_AS_BUILT.md). Chưa có bằng chứng kiểm dải cuối, mốc giải phẫu; hướng gá +Z lên và +Y sensor dọc N0→N7 đã xác nhận. Bảng bên dưới giữ mốc đối chiếu trước khi báo lắp xong.

Đã đối chiếu lại trực tiếp kế hoạch 10 tháng (§0.1–0.2, §2.1–2.6, §3, §5–6, §9–10), draft Q2 (Abstract, III–VI), TN1–TN10 và hồ sơ y đức (phạm vi và CRF). **Đúng hướng về mục tiêu kỹ thuật cốt lõi**, nhưng bản demo hiện tại thu hẹp phạm vi so với kế hoạch nghiên cứu và còn thiếu kết quả nghiệm thu. Không coi spec v1 của demo là thay thế yêu cầu nguồn hoặc đã được GVHD phê duyệt.

| Hạng mục nguồn | Hiện tại | Đối chiếu |
|---|---|---|
| 1 hub ESP32-S3 + 8 BMI270 có dây | 8 node SPI trên bo thử, DevKit N16R8 | Đúng kiến trúc chính; PCB pod riêng, cơ khí và pin/SD chưa đạt thiết kế nghiên cứu |
| 7 mốc dọc lưng + S2 tham chiếu; bảng §3.3: C7,T3,T6,T9,T12,L2,L4,S2 | N0–N7, dự kiến 6,5 cm × 7 = 45,5 cm, trong khoảng thiết kế C7–S2 42–52 cm | Đúng số node, kích thước demo phù hợp; chưa kiểm các mốc giải phẫu/đo từng khoảng thực. Lập luận Nyquist trong nguồn là giả thiết thiết kế, cần kiểm số node để xác nhận |
| ESP-IDF, 2 SPI × 4 CS, USB-CDC/SD | Arduino/PlatformIO, Bosch SensorAPI, 1 SPI/8 CS, UART250000 tới PC | Thay phương án triển khai vì PCB chưa debug; chưa đủ kiểm nghiệm để khẳng định tương đương. Không cần đổi bus chỉ vì khác dự kiến; đo trước |
| §0.2 log 100 Hz, §5.1 & tháng 2 yêu cầu 200 Hz; draft Q2 cũng có 100 Hz cấu hình và 200 Hz claim dự thảo | ODR100 Hz, 24.038 records/30 s, 98,97–101,54 lượt đọc/s/node sau TX buffer; không lỗi CRC/seq quan sát | Mốc 100 Hz pilot phù hợp với §0.2; chưa chứng minh 200 Hz, ADC completeness hay thu dài. Nguồn có hai mốc không đồng nhất, cần GVHD chốt nếu nghiệm thu chính thức |
| Đồng bộ <100 µs ở kế hoạch, TN5 max <200 µs, SD <50 µs | Timestamp MCU read-begin, ghép spread ≤5 ms, age ≤50 ms (host) | Không tương đương đồng bộ lấy mẫu! Cần TN5/thiết bị tham chiếu nếu giữ yêu cầu. Không đổi ngưỡng từ dữ liệu |
| TN2 hiệu chuẩn đủ 6 mặt/gyro bias/scale/nhiệt; TN3 góc tĩnh <0,5° RMSE | Bias sơ bộ theo cặp; MEKF sáu trục và kiểm góc theo spec demo S09 ≤2° RMSE đã chuẩn bị | Chưa hoàn tất TN2/TN3. Gate demo khác mục tiêu nguồn; không gọi đã đạt 0,5° |
| §5.4 yaw tương đối với S2, ZUPT tư thế trung tính đã biết, ràng buộc chuỗi; TN4 <2°/10 phút | MEKF gravity-constrained, yaw khởi tạo bằng mốc gá, drift đo đầu-cuối từng node theo fixture (mục tiêu 3°/60 s) | Thiếu thuật toán reference S2, neutral-posture reset và constraint/Allan test. Tĩnh không tự chứng minh đã về neutral; common-mode phải đo, không mặc định |
| §2.2 và bảng rủi ro: nếu cần, BMM150/MMC5983MA tại C7 & S2 | 0 mag; đề xuất thử 1 rồi 3 được lưu [hỏi đáp](../Tung/Hoi_dap_do_an/03_Tu_ke_node_trong_diem.md) | Từ kế là phương án dự phòng được nguồn cho phép, không bắt buộc. Nếu ưu tiên sát nguồn, thử C7/S2 (N0/N7) sau baseline; thêm N3 là biến thể, không tự khẳng định tốt hơn |
| §5.5 spline Hermite và §5.6 Cobb-eq/kyphosis/lordosis/ATR-eq/TIA | Tích phân hình thang các tiếp tuyến, gốc N0, 8 điểm; code/host demo | Baseline hợp lý; cần dựng hệ khung chậu và tính các chỉ số có định nghĩa/mốc độc lập; Hermite là bước cải tiến chưa triển khai. Không đồng nhất góc bề mặt với Cobb X-quang |
| TN6 phantom: RMSE Cobb-eq đơn <3°, kép <5°; TN9 ablation số node | Mục tiêu demo S12 RMSE điểm ≤25 mm trên mô hình thẳng/C/S; code/host có score | Hai đại lượng khác nhau. Thiếu dữ liệu thật/mốc góc-Cobb-eq; chưa có ablation và kiểm không đồng phẳng định lượng |
| TN7 năng lượng, TN8–TN10 nghiên cứu trên người, Q2/Q1 | Chưa có bằng chứng đầy đủ; demo trên mô hình ngoài người | Không tuyên bố đã đáp ứng. Hồ sơ y đức là mẫu, không là phê duyệt; nghiên cứu người cần chấp thuận theo nguồn |

**Quyết định sau trao đổi 27/12:** N0 ở khung chậu (user xác nhận), N7 phía đầu dải. Không đảo NodeID/CS. Mốc giải phẫu S2/C7 vẫn phải xác nhận. Giữ một SPI bus, ODR100 Hz, MEKF + complementary, hình thang, không mag, PCB riêng để sau. Đã bổ sung biểu diễn N0 tương đối và cập nhật heading tại neutral có xác nhận trong replay; xem [Tung_21](../Tung/Tung_21_Yaw_khung_chau_N0.md). Chưa có dữ liệu thật mới. Bảng đối chiếu ở trên mô tả trạng thái trước quyết định này.

## Khoảng thiếu cần ưu tiên

1. Hoàn thiện điện/gá, 8 node thật; ghi bảy khoảng tâm chip dọc dải và trục gá có dấu. Nếu −Z lên thì sửa và kiểm hướng pháp tuyến trước layout/MEKF; không đảo tùy tiện.
2. Dùng [Tung_16](../Tung/Tung_16_Chay_tuan_tu_he_8_node.md) theo trình tự harness, 60 s/600 s, identity, bias/verify, live/replay, mốc ngoài. Chưa nhận bằng chứng gá/dây cuối hoặc kết quả tiếp sau B5.2.2.
3. **Tham chiếu khung chậu N0:** user đã xác nhận vị trí tương đối, không giả định S2 chính xác. Code tương đối đã bổ sung p'_i = R_WC,0^T(p_i − p_0), R'_i = R_WC,0^T R_WC,i và neutral-return có xác nhận. Chưa kiểm thực tế, chưa ràng buộc chuỗi giải phẫu hoặc đạt TN4; giữ phép dựng fixture cũ để score.
4. Kiểm góc & shape bằng mốc cơ khí độc lập; ưu tiên thẳng/C/S và thử 3D, thêm Cobb-eq nếu đủ mốc; không suy sai số vị trí thành sai số góc. Sau khi có baseline thực mới nghiên cứu Hermite, relative yaw, mag, ablation, 200 Hz, đo sync, embedded EKF.
5. Trong báo cáo trình bày rõ kiến trúc đề xuất so với hiện thực, bảng TN làm được một phần/chưa thực hiện, phạm vi thu hẹp và giới hạn. Điều kiện buộc theo yêu cầu chính thức của GVHD cần xác nhận riêng.

## Truy vết TN (chưa đánh dấu PASS toàn TN)

- TN1: sàng lọc SPI/ID/config đã đi đúng hướng, nhưng chưa đủ tiêu chí gốc (6 mặt đủ mẫu, jitter SD <200 µs, 10 phút, noise).
- TN2–TN3: bias/cặp và pilot góc đã có; bộ đầy đủ hiệu chuẩn đa cảm biến và RMSE góc chuẩn chưa hoàn thành.
- TN4: mô phỏng drift, baseline và MEKF đã có; chưa có static3h, ZUPT relative, Allan, CMRR.
- TN5: đã đo nhịp đọc và timing/quét/transport, không là đo skew mẫu độc lập.
- TN6: công cụ mô phỏng và score điểm chuẩn bị; chưa có phantom thật độc lập và Cobb-eq.
- TN7: chưa PPK2/đo dòng, pin, ODR sweep.
- TN8–TN10: chưa dữ liệu/xác nhận đủ; TN9 có thể bổ sung triệt tiêu số node offline sau khi có chuẩn phantom; nghiên cứu người cần quy trình đã được phê duyệt.

Bên dưới là bản đối chiếu ngày 15/12 giữ nguyên như lịch sử; các mốc cũ không phải trạng thái hiện hành.

---

# Đối chiếu đề cương và chiều dài dải 8 node — 15/12/2026

Mục tiêu giữ nguyên: một ESP32-S3 thu từ tám BMI270 có dây để dựng đường cong 3D **ước lượng của bề mặt lưng**. Bản đồ án trước mắt là demo trên mô hình có mốc đo ngoài. Kế hoạch nghiên cứu 10 tháng và bản thảo Q2 có phạm vi rộng hơn; biểu mẫu y đức, tên bài báo và các chỉ tiêu trong nguồn không phải kết quả.

| Nội dung | Nguồn ban đầu | Phương án và bằng chứng hiện tại |
|---|---|---|
| Giao tiếp | Kế hoạch §2.3–2.5: ESP-IDF, hai bus SPI chia 4+4 và pod riêng | Đã dùng Arduino/PlatformIO + Bosch SensorAPI; I²C là mốc một node. Cả tám module BMI270 V1.3 đã chạy **từng module riêng** với SPI v2; 16.022 bản ghi, 0 lỗi đọc. Dải gá fomex và bó dây dọc đang chuẩn bị. |
| Bus và thời gian | Kế hoạch §0.2 ghi 100 Hz và mục tiêu lệch dưới 100 µs; §5.1 ghi 200 Hz; TN5 nêu tiêu chí khác | Pilot cấu hình ODR 100 Hz, log ASCII, chưa ghép CRC vào SPI. Thử hai CS riêng rồi mới lên tám node; chốt topology/tốc độ sau khi đo nguồn, lỗi truyền và thời gian đọc. Thời điểm MCU đọc không chứng minh các IMU lấy mẫu đồng thời. |
| Hiệu chỉnh và ước lượng hướng | Kế hoạch §5.2 và TN2 mô tả gyro tĩnh, accel sáu tư thế và phạm vi hiệu chuẩn rộng hơn | N0 đã kiểm bias gyro sơ bộ bằng hai lượt tĩnh 20 s; chưa có bias N1…N7 và chưa có hiệu chỉnh trục gá sau lắp. EKF đã chạy offline; chưa chạy live trên tám node. Accel + gyro không cung cấp tham chiếu yaw tuyệt đối. |
| Dựng và kiểm chứng | Kế hoạch §5.5 đề xuất cung cong và Hermite; TN6 kiểm trên mô hình có tham chiếu, các bước sau có phạm vi nghiên cứu trên người | Baseline hiện lấy hướng tiếp tuyến tại từng gá và tích phân hình thang; đã thử với dữ liệu mô phỏng. Chưa có đường cong thật từ tám node. Bước thực nghiệm là so với hình học độc lập trên mô hình thẳng/C/S; thêm mô hình không đồng phẳng nếu muốn kiểm đúng nghĩa 3D. |

**Không sao chép GPIO35–37** từ bảng SPI3 trong đề cương: các chân này không khả dụng trên biến thể DevKitC-1 dùng module có Octal PSRAM như N16R8 ([tài liệu Espressif, mục Header Block](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide.html)). Chọn GPIO thuận tiện và khả dụng trên DevKit cho breakout, vì đây không phải bo tự thiết kế trong đề cương. Mapping v2 chỉ kiểm cho một module; [pilot hai CS](SPI_PAIR_PILOT.md) giữ ba chân bus và dùng bảng tám CS GPIO4/8/6/7/15/16/17/18 ngay từ bài cặp. Đã chạy hai node N0/N2; GPIO8 thay GPIO5 của N1, còn chờ đo cặp 13.

## Kích thước để lên dải mẫu

- Kế hoạch §3.2 ghi **42–52 cm từ C7 đến S2** để lên thiết kế; đây chưa phải số đo người dùng/mô hình. Nếu dùng thứ tự trên xuống: N0 tương ứng C7, N7 tương ứng S2. Bảy khoảng giữa tám tâm trung bình khoảng **6,0–7,4 cm** nếu chia đều phạm vi thiết kế.
- Gá demo có thể đánh dấu cách nhau **6,5 cm** trên dải dài **50–55 cm**, để hai đầu còn chỗ gá. Mốc tâm từ N0 (cm): **0 / 6,5 / 13 / 19,5 / 26 / 32,5 / 39 / 45,5**. Có thể để phôi khoảng 60 cm rồi cắt sau khi thử lắp.
- Chiều dài dùng trong thuật toán là tổng **7 khoảng tâm–tâm đo dọc dải** sau khi lắp, không dùng khoảng cách thẳng nối hai đầu khi đã uốn. Ghi từng khoảng theo đúng thứ tự, đổi sang mét cho `distances_m`. **35 cm = 7 × 5 cm** là bộ tham số mô phỏng hiện có. Dây còn cần đoạn tới ESP32, nhánh/cút và độ chùng; chưa chốt chiều dài dây hoặc chứng minh bus chạy được ở chiều dài đó.

Nguồn gốc đối chiếu: `01_KE_HOACH_NGHIEN_CUU_10_THANG.docx` (§0.2, §2.3–2.5, §3.2, §5.1–5.2, §5.5), `03_BO_THI_NGHIEM_TN1_TN10.docx` (TN2, TN5, TN6), bản thảo và hồ sơ y đức đi kèm. Xem [trạng thái](STATUS.md), [nhật ký kiểm thử](TEST_LOG.md), [hợp đồng dữ liệu dựng cong](CURVE8_CONTRACT.md) và [lộ trình](ROADMAP_2026_12.md).
