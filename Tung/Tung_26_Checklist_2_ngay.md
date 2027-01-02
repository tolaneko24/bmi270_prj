# Checklist hai ngày cho hệ 8 BMI270 | Bùi Thanh Tùng

## 01/01/2027 · Tiến độ sau khi nối trực tiếp MISO N0

- [x] DIAG8 đủ 8 node theo terminal, [đã kiểm chứng Harness 30 s và Endurance 600 s](../docs/evidence/SPI8_CS3_SHOCK_20270101.md).
- [x] Đã xác định 13 lượt bão hòa gyro làm demo FAIL. Đã kiểm phần mềm làm mượt hình và xem trước trên PC.
- [x] Đã dùng [chế độ xem trước trên bàn ngày 02/01](../docs/evidence/SPI8_CS3_LIVE_20270102.md). GUI có vẽ lại sau bão hòa. Phiên đo FAIL.
- [x] [Lượt demo tiếp theo ngày 02/01](../docs/evidence/SPI8_CS3_PASS_20270102.md) đạt 14/14, không bão hòa và không có khung hình học bị loại.
- [x] [Lượt demo PASS thứ hai](../docs/evidence/SPI8_CS3_PASS_02_20270102.md) có dữ liệu riêng, 14/14 tiêu chí đạt. Cuối phiên vẫn chuyển động, chưa chấm hồi vị.
- [x] [Kiểm lại lượt FAIL ở BIAS FIT](../docs/evidence/SPI8_CS3_FIT_FAIL_20270102.md). Dữ liệu truyền đủ, chỉ N1 đạt độ tĩnh.
- [x] [Quan sát ngang → gần đứng → ngang trong hệ chung](../docs/evidence/SPI8_CS3_UPRIGHT_20270102.md). Demo 14/14, FIT và VERIFY 8/8.
- [x] Xác nhận cách gá hai đầu N0 và N7. Độ lệch ước lượng tập trung tại N3–N4, chưa có chuẩn ngoài.
- [x] [Đã đo thử trên tấm cứng](../docs/evidence/SPI8_CS3_RIGID_01_20270102.md). Đạt demo, chưa đủ khoảng tĩnh khi đứng và về ngang.
- [x] [Đã kiểm ba phiên gá cứng và truy vết độ lệch ngang](../docs/evidence/SPI8_CS3_RIGID_TRIPLET_20270102.md). Đủ tĩnh đầu và cuối ở 155616, 155941. Loại 155252 khỏi thống kê hồi vị do N7.
- [x] [So sánh hai cách giữ bias dư với MEKF gốc và CF trên PC](../docs/evidence/SPI8_BIAS_STUDY_20270102.md). Tái hiện đường gốc. Đã chấm hai lượt hợp lệ, giữ nguyên hệ thống trực tiếp.
- [x] **Code/host** · Đã tích hợp [cờ realtime và phát lại](Tung_24_Demo_3D_realtime_fast.md), lưu bias từng node và tách hai chế độ khi chấm. [Bằng chứng PC](../docs/evidence/SPI8_LIVE_BIAS_20270102.md).
- [x] [Đã kiểm lượt 200314](../docs/evidence/SPI8_LIVE_HOLD_01_20270102.md). FAIL do N0 có một hàng toàn 0. Khoảng đứng chưa đủ tĩnh.
- [x] [203047 trên bo thật](../docs/evidence/SPI8_LIVE_HOLD_02_20270102.md) đạt 15/15 tiêu chí demo với giữ bias dư. Đã kiểm độ tĩnh 8/8, 0/8, 0/8.
- [x] Đã đối chiếu độ thẳng, dịch ngang và tốc độ trôi trên 2.294 khung của phiên mới. Chỉ dùng chẩn đoán.
- [ ] Chấm hồi vị riêng cho chế độ giữ bias khi có lượt đủ tĩnh, không gộp hai chế độ.
- [ ] Bổ sung một lượt cùng gá để đạt mục tiêu ba lượt hồi vị hợp lệ. Giữ nguyên ngưỡng.
- [ ] Kiểm riêng trên gá cứng, giữ tĩnh trọn 132–138, 153–162 và 183–189 s với `--rigid-cues`. Đặt ngang +Z lên, đợi tới lệnh dựng tại giây 140.
- [ ] Kiểm hồi vị và độ lặp lại với ba lượt khởi động độc lập. Về đúng gá trước giây 180, giữ yên tới SAVED. Chờ chuẩn ngoài.

Cập nhật 31/12/2026. Mốc đối chiếu [eff5d62](https://github.com/tolaneko24/bmi270_prj/tree/eff5d62b6bce90302f60c3df5f266131b32c0d8f). Ưu tiên demo ổn định, chuyển được từ gá ngang sang tư thế đo, có số liệu về độ lặp lại và hình học. Dành khoảng 12–16 giờ cho một người. Không cần chờ đủ mọi tiêu chí để viết phần giới hạn.

**Kế hoạch gốc ngày 31/12** — Xác nhận CS/COM hiện tại, chạy [harness 30 s, kiểm layout rồi demo](Tung_24_Demo_3D_realtime_fast.md). Không đổi GPIO. Lưu mọi lượt lỗi. Xem [chứng cứ PC ngày 31/12](../docs/evidence/B5_4_DEMO_QC_20261231.md).

## Đã có bằng chứng

- [x] Đã có các phiên thu SPI tám node, lưu bản ghi thô, CRC/sequence và thời điểm đọc. Xem hồ sơ S01–S08 bên dưới.
- [x] Đã triển khai hiệu chuẩn offset gia tốc sáu mặt, FIT/VERIFY gyro riêng, CF, MEKF, SLERP theo thời điểm đọc và tích phân hình thang.
- [x] Đã triển khai Fast GUI và test trên máy tính. Hiệu năng GUI trên máy thật vẫn cần đo.
- [x] Tùng xác nhận đã sửa dây N0 và cải thiện cơ khí. Chưa có biên bản kiểm định cấu hình sau sửa trong lần rà này. Không tự đổi CS.
- [x] Đã tích hợp bản vá trên bản làm việc cục bộ của eff5d62. Phiên 31/12 đã chạy lại 249 unit test và 7 kịch bản tích hợp mô phỏng, tất cả đạt, 0 lỗi, 0 bỏ qua. Chưa cài vào máy đo.

## Ngày 1 · Phần mềm và ba lần chạy thật

- [x] **AI · P0** Đã kiểm `git apply --check`, ghép phần còn thiếu và kiểm hai biên ở độ phân giải µs. `test_spi8_demo_qc.py` đạt 12/12, gồm 150 ms đạt, 150,001 ms trượt và mất 15 s cuối dù trung bình 22,5 Hz.
- [x] **AI · P0** Đã chạy toàn bộ kiểm thử, rà diff và tệp mới. Hai replay cùng nguồn giữ nguyên 27 cột cũ trên 100.156 hàng và 2.296 khung. Xem lệnh trong [TEST_LOG](../docs/TEST_LOG.md).
- [x] **AI · P0** Đã kiểm phần mềm phân tích, 17/17 ca trong `test_kiem_tra_demo_bmi270.py`. Đã tách trùng raw, tĩnh, hồi vị, độ lặp lại, N0 giả định, thống kê hai bộ lọc và chuẩn có khai báo.
- [x] **AI · PC** Chuẩn bị kiểm nhanh 5 s riêng từng node bằng check_spi8_init.py, giữ firmware và CS3.
- [x] **AI · PC** Bổ sung chẩn đoán INIT chi tiết mọi node, giữ CS3 và cấu hình IMU; host test, chưa thử bo thật.
- [x] **Tùng · P0** DIAG8 đã báo 8/8 PASS trên terminal. Không cần lặp 5 s khi đã đạt Harness và Endurance, trừ khi lỗi tái diễn.
- [x] **Tùng · P0** Chạy harness 30 s trên dây đã sửa. Có END, đủ tám node, chưa có điện áp ở node xa.
- [ ] **Tùng · P0** Xác nhận thứ tự N0–N7, CS thực tế, hướng trục, điểm neo dây và bảy khoảng tâm sau sửa. Đo dọc dải, ghi độ chia thước và bất định. Chụp tổng thể, chi tiết N0 và đường dây.
- [ ] **Tùng · P0** Chạy ba lần khởi động độc lập, mỗi lần FIT/VERIFY và demo đủ 190 s với cùng bộ module, phần mềm, cách gá và cấu hình. Giữ thư mục riêng và cả lượt lỗi. Một thay đổi dây hoặc code giữa chừng bắt đầu nhóm thử mới.
- [ ] **AI · P0** Khi nhận ba bộ mới, đọc từng bộ log, đối chiếu số node, END, lỗi CRC/sequence, hàng bão hòa, FIT/VERIFY, mức độ liên tục của đường cong và số lần GUI cập nhật thực. Kiểm tra hash nguồn và tách live khỏi replay. Mỗi bản raw chỉ tính một lượt.
- [ ] **AI · P1** Gắn các mốc thao tác thực Tùng cung cấp và tổng hợp cho log mới theo node, theo pha số lần cập nhật trọng lực được chấp nhận và từng lý do từ chối. Loại mẫu khởi tạo khỏi mẫu số. Không coi NIS trống là 0. Đánh dấu dữ liệu cũ thiếu cột là chưa có dữ liệu.

### Thao tác cho ba lượt demo

| Giây tính từ START | Thao tác trên dải mềm |
|---|---|
| 0–5 | Đặt nằm ngang, mặt +Z lên, căn trục tiếp tuyến chung. |
| 5–65 và 65–125 | FIT rồi VERIFY, không chạm vào dải. |
| 125–130 | Chờ xác nhận kết quả. Nếu lỗi, giữ log và ghi nguyên nhân. |
| 130–140 | Giữ thẳng. Cửa sổ đầu 132–138 s. |
| 140–180 | Giữ N0 cố định, uốn chậm C, S và ra ngoài mặt phẳng nhẹ, thực hiện cùng thứ tự cả ba lần. |
| 180–190 | Về đúng gá cũ trước 183 s, giữ yên đến SAVED. Cửa sổ cuối 183–189 s. |

Dùng [mục 1–3 của hướng dẫn PowerShell](Tung_24_Demo_3D_realtime_fast.md). Mặc định không dùng offset cũ. Chỉ tái dùng khi đúng module, ID, hướng gá và hiệu chuẩn tương ứng. Chỉ thêm `--return-flat` khi hai cửa sổ đúng cùng gá cho từng lượt, chỉ thêm `--same-setup` khi cùng cấu hình và thao tác. Không lấy raw trùng làm lượt mới. Để trống bảng cho tới khi thu được dữ liệu sau sửa.

| Đại lượng cần ghi | Lượt 1 | Lượt 2 | Lượt 3 |
|---|---|---|---|
| Thư mục, mã phiên, ngày giờ, CS, commit | | | |
| Khởi động độc lập, can thiệp giữa lượt | | | |
| Số node, lỗi, bão hòa, END | | | |
| FIT/VERIFY, node vi phạm | | | |
| Khung hợp lệ / 60 s (Hz), gap đầu/cuối/max (ms) | | | |
| Số frame GUI phân biệt / 60 s (Hz) | | | |
| p95/max giữa lần vẽ khác nhau (ms), nếu có | | | |
| p95 lag theo đồng hồ đọc MCU (ms), nếu có | | | |
| Hai cửa sổ đúng gá và đủ tĩnh | | | |
| Dịch chuyển N7 khi hồi vị, hệ chung, MEKF/CF (mm) | | | |
| Dịch chuyển N7 khi hồi vị, hệ N0, MEKF/CF (mm) | | | |
| Dao động RMS N7 đầu/cuối (mm) | | | |
| Kết luận và đường dẫn chứng cứ | | | |

## Ngày 2 · Hình học và chuyển tư thế

- [x] **AI · PC** Đã chạy hai mô phỏng gá thẳng 0° → 85° → 0°, có và không SLERP, và kiểm chuẩn XZ giải tích. Xem [chứng cứ](../docs/evidence/B5_4_DEMO_QC_20261231.md). Chưa xác nhận trên thiết bị.

- [ ] **Tùng · P0** Chạy phiên riêng với gá cứng thẳng. Sau khởi tạo, 130–140 s giữ ngang, 140–150 s dựng chậm cả gá, 150–165 s giữ gần đứng, 165–180 s hạ chậm, 180–190 s giữ ngang. Dùng `--rigid-cues` theo mục 4 của hướng dẫn và ghi thời gian giữ thật. Không uốn tấm cứng. Không khởi tạo lại quaternion khi chuyển tư thế.
- [ ] **AI · P0** Khi nhận phiên cứng sau sửa, so sánh ba đoạn giữ yên thực tế, báo chiều dài dây cung N0–N7 và khoảng cách vuông góc lớn nhất của N1–N6 đến đường thẳng N0–N7. Bỏ khung suy biến có N0 trùng N7 và báo số lượng. Hệ chung phản ánh đổi hướng, hệ N0 cho thấy biến dạng tương đối. Hai chỉ số hình dạng bất biến khi cả dải chỉ quay cứng.
- [ ] **Tùng · P0** Đo đường thẳng và khuôn C phẳng. Chụp vuông góc, đặt thước cùng mặt phẳng, đánh dấu tâm tám node, xác định N0 và trục trước khi đo. Dùng tọa độ độc lập. Nếu đủ thời gian, thêm S và tháo lắp ít nhất ba lần mỗi hình.
- [ ] **AI · P0** Sau khi có chuẩn và log thật, báo RMSE theo node, sai lệch cực đại và sai lệch N7 trên đúng các trục quan sát được. Chỉ so CF/MEKF trên cùng frame và cùng chuẩn. Độ lệch sau hồi vị là độ lặp lại. Khi thiếu chuẩn, không gán độ chính xác.
- [ ] **Tùng · P1** Khi còn thời gian, thử cùng khuôn có/không có lớp mút. Ghi kích thước, thay đổi hình học do chiều dày và cách gắn. Đo lại chuẩn bề mặt nếu thay hình dạng. Không suy rộng sang cơ thể người.
- [ ] **Tùng + AI · P0** Chạy thử trước bảo vệ, sao lưu, ghi cả điểm thất bại, chọn kết luận phù hợp dữ liệu. Nếu chỉ phát lại được thì ghi rõ replay.

## Theo dõi S01–S14

Đây là các mục tiêu kỹ thuật của đồ án. Trạng thái tại mốc rà soát chỉ áp dụng cho phiên được dẫn, không tự chuyển sang cấu hình sau sửa dây.

| Mã | Bằng chứng và giới hạn | Còn cần xác nhận |
|---|---|---|
| S01 | Có cấu hình tám BMI270, ±4 g, ±500 °/s, ODR 100 Hz | Xác nhận đủ tám node ở cấu hình cuối |
| S02 | Tùng báo DMM 3,319 V tại N7 trong harness_02 ngày 27/12. Chưa đo sau sửa | Đo tại node xa, đối chiếu 3,20–3,40 V, 0 reset ngoài ý muốn trong 10 phút |
| S03 | Đã có SPI và giải mã UART/CRC/sequence ở các phiên cũ | Xác nhận mapping và log sau sửa |
| S04–S05 | Phiên tĩnh 60 s ngày 30/12 có 48.074 lượt, 98,97–101,54 Hz/node, gap tối đa 13,289 ms | Kiểm phiên 60 s, 95–105 Hz, ≥95% danh nghĩa theo span, p95 ≤15 ms, max ≤25 ms trên cấu hình cuối |
| S06 | Đã có SLERP 15/25/50 ms. Ghép thời gian đọc thô ≤5 ms từng không đạt | Báo spread thô ≤5 ms, bracket, tuổi ≤50 ms và 0 node thiếu/lỗi vào khung hợp lệ. Không suy đồng bộ ADC |
| S07 | Phiên 600 s ngày 27/12 đã có 480.763 lượt, qua kiểm truyền | 10 phút cấu hình cuối cần END, 0 lỗi CRC/sequence, reset hoặc I/O |
| S08 | FIT/VERIFY 8/8 đã có, ví dụ demo 27/12 | Kiểm từng trục ≤0,05 °/s mỗi phiên mới |
| S09 | Tạm hoãn do thiếu chuẩn góc độc lập, phiên âm 02 có 9 hàng bão hòa | Khi đủ chuẩn, đo X/Y ở 0°, ±15°, ±30°, ±45°, ≥3 lần đặt lại, RMSE ≤2°, max ≤5°, bất định ≤0,5° |
| S10 | Có số liệu trôi heading tương đối trên gá | Đối chiếu ≤3°/60 s từng node, không nhận là yaw tuyệt đối |
| S11 | Cấu hình cũ khai 7 × 64 mm | Đo lại 7 khoảng tâm sau sửa, thước có độ chia ≤1 mm |
| S12 | Đã có thuật toán dựng hình. Chưa đủ chuẩn tọa độ | Thẳng/C/S, ≥3 lần đặt lại mỗi hình, RMSE ≤25 mm, bất định chuẩn ≤5 mm. Ảnh đơn chỉ chấm hình chiếu quan sát được |
| S13 | GUI cũ 68/60 s. Replay 2.296 frame. Fast GUI mới chưa có log live được đối chiếu | Kiểm riêng đầu ra và GUI ≥20 Hz. p95 đọc đến hiển thị ≤150 ms cần căn đồng hồ và đo riêng |
| S14 | Chưa có bộ ba lượt sau sửa dây được đối chiếu | ≥3 lần khởi động, hiệu chỉnh và demo không sửa dây hay code giữa lượt. Thử mất node/reset riêng, lưu nhật ký và video |

## Việc mở sau hai ngày

- [ ] Đo X/Y bằng chuẩn phù hợp, xác minh hình 3D bằng tọa độ ngoài, trôi dài hạn, lặp lại khi tháo lắp và ảnh hưởng của neo dây, gá, khoảng node. Không dùng giờ mô phỏng để nghiệm thu.
- [ ] So sánh nhiễu trước và sau thay đổi trên cùng điều kiện. Ghi riêng mô hình mềm, an toàn, hồ sơ đạo đức và thử người sau chấp thuận. Không tự zero độ cong tự nhiên của lưng.

## Giới hạn để ghi vào báo cáo

- [ ] Quy trình gắn từ gá ngang lên lưng, chuyển động giữa cảm biến và mô mềm, độ lặp lại trên người, điều kiện an toàn và phê duyệt phù hợp vẫn cần xác minh trước thử nghiệm người.
- [ ] Độ trôi dài hạn, chuẩn 3D và định lượng tham số nhiễu MEKF chưa hoàn tất. Allan deviation, MEKF thích nghi và nội suy Hermite để phát triển tiếp.
- [ ] Nếu demo 60 s không đủ để chuyển tư thế, ghi thời gian thực tế cần thêm. Chỉ bổ sung chế độ chuẩn bị riêng khi có thể đồng bộ lịch đo, metadata, replay và các cửa sổ phân tích.

Mỗi khi đổi trạng thái, ghi ngày, đầu việc, nguồn chứng cứ, commit hoặc phiên, kết luận và việc tiếp theo. Giữ lại lịch sử FAIL và PARTIAL. Tham chiếu [đặc tả](Tung_11_Spec_he_thong.md), [ma trận bằng chứng](../docs/REPORT_EVIDENCE_MATRIX.md) và [quy trình demo](Tung_24_Demo_3D_realtime_fast.md).
