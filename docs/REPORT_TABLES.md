# Bảng chuẩn bị cho Chương 5 — cập nhật 24/12/2026

**27/12 — cần bổ sung cột/bảng khi có dữ liệu thật:** từ `analysis.accel_calibration.nodes.N0…N7` lấy offset_g X/Y/Z, half_span_g, before_rmse_g, after_rmse_g, max_abs_error_after_g, gate; giữ fit/verify sáu mặt và số mẫu ở phụ lục. `analysis.read_timing`: mean/p95/max read span (µs), số nhóm hợp lệ, số cửa sổ thiếu/lặp node; firmware scan mean/max, packet integrity; cửa sổ thiếu/lặp không phải đếm mất/trùng ADC. Chưa có phép đo dải thật nên các ô này chưa điền.

Đọc cùng [yêu cầu nội dung](REPORT_CONTENT_REQUIREMENTS.md), [ma trận bằng chứng](REPORT_EVIDENCE_MATRIX.md), [trạng thái](STATUS.md) và [chỉ tiêu](../Tung/Tung_11_Spec_he_thong.md). Đây là bảng làm việc có truy vết, không phải báo cáo đã nghiệm thu. Bản LaTeX chọn từng bảng từ [RESULTS_TABLES.tex](report_templates/RESULTS_TABLES.tex) để chèn đúng mục, không cần chèn cả tệp một lần.

- Dấu `--` nghĩa là **chưa có bằng chứng đủ để điền**; không đồng nghĩa 0, PASS, hay không áp dụng. Khi báo cáo còn ở giai đoạn này, ghi rõ “Chưa thực hiện/chưa có kết quả” bên ngoài bảng.
- Mỗi lần cập nhật: ghi thư mục/lượt, ngày, điều kiện đo, firmware/commit, thang đo, đơn vị, phương pháp tính và nguồn đối chiếu; giữ bản gốc ở vị trí lưu dữ liệu của Tung, không đẩy raw lên Git. Giữ cả lượt FAIL và đo lại.
- Số đã điền là biên bản kiểm trước đó; không dùng chúng để lấp ô đo dải cuối. Mô phỏng và thử nghiệm thực tế tách riêng. Đơn vị độ/s là tốc độ góc; rail là giá trị raw chạm biên; gap là khoảng giữa hai lần đọc; RMSE là căn trung bình bình phương sai số; p95 là phân vị 95%. Baseline là bộ lọc bổ sung làm đối chứng.
- Các ngưỡng nghiệm thu là mục tiêu thiết kế đã ghi trước, không phải chuẩn IEEE bắt buộc. Chỉ tiêu phải có phương pháp đo và nguồn phù hợp; nếu chưa có chuẩn ngoài, gọi rõ là mục tiêu kỹ thuật đề xuất.

## Kết quả sàng lọc riêng từng mô-đun BMI270 trên SPI v2

Nguồn: `docs/TEST_LOG.md, mục 14/12/2026 — hoàn tất kiểm riêng N0…N7 SPI v2.`

| Mô-đun | ID ghi | Bản ghi | Span (s) | Lần đọc/s | Lỗi đọc / rail |
| --- | --- | --- | --- | --- | --- |
| N0 | 0 | 2027 | 19,984710 | 101,378 | 0 / 0 |
| N1 | 1 | 1981 | 19,980710 | 99,096 | 0 / 0 |
| N2 | 2 | 2007 | 19,982710 | 100,387 | 0 / 0 |
| N3 | 3 | 1991 | 19,984710 | 99,576 | 0 / 0 |
| N4 | 4 | 1979 | 19,987710 | 98,961 | 0 / 0 |
| N5 | 5 | 1996 | 19,982710 | 99,836 | 0 / 0 |
| N6 | 6 | 2011 | 19,987710 | 100,562 | 0 / 0 |
| N7 | 3 | 2030 | 19,980712 | 101,548 | 0 / 0 |

Tổng 16.022 bản ghi; từng mô-đun được thử riêng. N7 ánh xạ theo thư mục và xác nhận người dùng; ID gốc 3 được giữ nguyên. Pilot ASCII không có CRC, chưa đánh giá đồng bộ hoặc độ đúng góc.

## Kiểm đọc và bias tĩnh theo cặp SPI

Nguồn: `docs/evidence/B5_1_SPI_PAIR_02_STATIC_REVIEW.md; docs/evidence/B5_1_SPI_PAIRS_13_46_57_REVIEW.md. Phiên 02 xoay chung: docs/evidence/B5_1_SPI_PAIR_02_MOTION_REVIEW.md.`

| Cặp/lượt | Node | Bản ghi | Dư lớn nhất (°/s) | Bias tĩnh | Xoay riêng |
| --- | --- | --- | --- | --- | --- |
| 02 tĩnh | N0 | 6083 | 0,00144 | Đạt | Chưa đo |
| 02 tĩnh | N2 | 6025 | 0,00394 | Đạt | Chưa đo |
| 13 | N1 | 5974 | 0,00345 | Đạt | Chưa đo |
| 13 | N3 | 5946 | 0,00801 | Đạt | Chưa đo |
| 46 lần 1 | N4 | 5939 | 0,12699 | Không đạt | Chưa đo |
| 46 lần 1 | N6 | 6033 | 0,14408 | Không đạt | Chưa đo |
| 46 đo lại | N4 | 5940 | 0,00262 | Đạt | Chưa đo |
| 46 đo lại | N6 | 6033 | 0,00297 | Đạt | Chưa đo |
| 57 | N5 | 5990 | 0,00131 | Đạt | Chưa đo |
| 57 | N7 | 6093 | 0,04312 | Đạt | Chưa đo |

Dư là max theo ba trục của trị tuyệt đối trung bình sau bù trong VERIFY. Lượt 46 đầu không đủ tĩnh, giữ cả kết quả không đạt. Các cặp qua đọc SPI; không suy đã kiểm xoay riêng hay bias tám node cùng phiên.

## Tổng hợp các lượt thu tám node trên bo thử

Nguồn: `docs/evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md; docs/evidence/B5_2_1_SPI8_TIMING_REVIEW.md; docs/evidence/B5_2_2_SPI8_TXBUF_REVIEW.md.`

| Lượt thu | Thời lượng (s) | Bản ghi | Gói | Lượt đọc/s/node | Gap max (ms) |
| --- | --- | --- | --- | --- | --- |
| Ban đầu | 30,006652 | 21946 | 2564 | 89,47–93,06 | 26,000 |
| Control | 30,001651 | 22061 | 2594 | 90,01–92,87 | 26,000 |
| Timing | 30,007651 | 22018 | 2609 | 90,97–93,41 | 26,000 |
| TX 2048 | 30,000663 | 24038 | 2960 | 98,97–101,54 | 13,297 |

Cả bốn bộ đã đối chiếu; lỗi CRC và sequence quan sát bằng 0. Các lượt khoảng 30 s không thay nghiệm thu 60 s/600 s. Số gói khác số bản ghi.

## Đối chứng thời gian xử lý trước và sau khi thêm bộ đệm truyền UART

Nguồn: `docs/evidence/B5_2_2_SPI8_TXBUF_REVIEW.md, đối chứng spi8_timing_01 và spi8_txbuf_01.`

| Chỉ số | Trước | Sau |
| --- | --- | --- |
| Số bản ghi | 22018 | 24038 |
| Serial.write trung bình (ms) | 5,395 | 0,042672 |
| Serial.write lớn nhất (ms) | 9,417 | 0,050 |
| Tổng thời gian Serial.write (s) | 13,914815 | 0,125030 |
| Serial.write/cửa sổ (%) | 46,37 | 0,417 |
| Scan trung bình (ms) | 3,009 | 0,845 |
| Scan lớn nhất (ms) | 17,019 | 2,491 |
| Gap lớn nhất (ms) | 26,000 | 13,297 |
| Gap > 15 ms | Có | 0 |
| Lỗi CRC/seq | 0 | 0 |

Thời gian gọi hàm truyền trung bình giảm 99,21%; bản ghi tăng 9,17% trong một cặp phép thử. Các vùng thời gian lồng nhau, không cộng tổng scan với Serial.write. Không phải độ trễ hiển thị.

## RMSE góc quay 3D (độ) trong sáu ca mô phỏng

Nguồn: `docs/validation/B4_8_EKF_VALIDATION.json: synthetic_cases.*.metrics; 2.001 mẫu mỗi ca, cùng đầu vào/khởi tạo có truth giải tích.`

| Ca giải tích | Gyro | Bù bổ sung | MEKF |
| --- | --- | --- | --- |
| Bias dư tĩnh | 2,829 | 1,160 | 1,155 |
| Nhiễu tĩnh | 0,088 | 0,025 | 0,022 |
| Quay 3D, dt không đều | 1,151 | 0,249 | 0,089 |
| Xung gia tốc ngang | 0,000 | 5,303 | 0,000 |
| Gia tốc ngang chậm | 0,000 | 6,402 | 7,089 |
| Bias yaw không quan sát | 1,732 | 1,732 | 1,732 |

MÔ PHỎNG; 6 ca phát triển/hồi quy, không phải đánh giá mù độc lập hay độ đúng trên BMI270 thật. MEKF kém baseline ở ca gia tốc ngang chậm; yaw vẫn không quan sát được từ trọng lực. Không suy ra MEKF luôn tốt hơn.

## RMSE độ nghiêng (độ) trong sáu ca mô phỏng

Nguồn: `docs/validation/B4_8_EKF_VALIDATION.json: synthetic_cases.*.metrics; 2.001 mẫu mỗi ca, cùng đầu vào/khởi tạo có truth giải tích.`

| Ca giải tích | Gyro | Bù bổ sung | MEKF |
| --- | --- | --- | --- |
| Bias dư tĩnh | 2,582 | 0,110 | 0,014 |
| Nhiễu tĩnh | 0,087 | 0,021 | 0,017 |
| Quay 3D, dt không đều | 1,125 | 0,053 | 0,020 |
| Xung gia tốc ngang | 0,000 | 5,303 | 0,000 |
| Gia tốc ngang chậm | 0,000 | 6,402 | 7,089 |
| Bias yaw không quan sát | 0,000 | 0,000 | 0,000 |

MÔ PHỎNG; 6 ca phát triển/hồi quy, không phải đánh giá mù độc lập hay độ đúng trên BMI270 thật. MEKF kém baseline ở ca gia tốc ngang chậm; yaw vẫn không quan sát được từ trọng lực. Không suy ra MEKF luôn tốt hơn.

## Tiền kiểm sau hàn và kiểm ổn định gá của tám mô-đun

Nguồn: `check_spi_mount.py; electrical_report.json và mount_report.json của từng node. docs/SPI8_MOUNT_SCREEN.md; TEST_LOG.md (21/12).`

| Node vật lý | CS dùng khi thử | Điện: tổng | Gá: tổng | Lệch tải (°) | Sau nhả (°) |
| --- | --- | --- | --- | --- | --- |
| N0 | -- | -- | -- | -- | -- |
| N1 | -- | -- | -- | -- | -- |
| N2 | -- | -- | -- | -- | -- |
| N3 | -- | -- | -- | -- | -- |
| N4 | -- | -- | -- | -- | -- |
| N5 | -- | -- | -- | -- | -- |
| N6 | -- | -- | -- | -- | -- |
| N7 | -- | -- | -- | -- | -- |

Chưa đủ bộ kết quả để điền. Log một lượt chưa rõ node có tĩnh trước/sau và phản hồi sáu trục đạt; chưa có verdict tổng. Đừng gán vào N7 nếu chỉ biết CS thử. Cách gá −Z-up cần hỗ trợ hướng đúng trước khi dùng chấm gá mặc định.

## Cấu hình hình học và hệ trục gá thực tế

Nguồn: `layout_final.json, đo thước/mốc vật lý; ghi độ chia, bất định, thứ tự N0→N7 và ảnh. include/spi_node_pins.h.`

| Node | CS GPIO | Trục dọc | Trục pháp tuyến | Khoảng tới node sau (mm) | Căn gá |
| --- | --- | --- | --- | --- | --- |
| N0 | 4 | -- | -- | -- | -- |
| N1 | 8 | -- | -- | -- | -- |
| N2 | 6 | -- | -- | -- | -- |
| N3 | 7 | -- | -- | -- | -- |
| N4 | 15 | -- | -- | -- | -- |
| N5 | 16 | -- | -- | -- | -- |
| N6 | 17 | -- | -- | -- | -- |
| N7 | 18 | -- | -- | Không áp dụng | -- |

Khoảng tâm đo dọc vật liệu, không điền 65 mm dự kiến. Pháp tuyến phải xác nhận; layout v1 hiện giả định +Z-up, chưa nhận −Z-up. Nếu đổi code, ghi đúng schema và phép biến đổi đã kiểm.

## Nhịp đọc và khoảng đọc trên dải cảm biến hoàn chỉnh

Nguồn: `report.json: nodes.Ni.records/span_s/observed_read_hz/p95_read_gap_ms/max_read_gap_ms. Tạo bản riêng cho harness 30 s, static 60 s và endurance 600 s.`

| Node | Bản ghi | Span (s) | Lần đọc/s | p95 gap (ms) | Max gap (ms) |
| --- | --- | --- | --- | --- | --- |
| N0 | -- | -- | -- | -- | -- |
| N1 | -- | -- | -- | -- | -- |
| N2 | -- | -- | -- | -- | -- |
| N3 | -- | -- | -- | -- | -- |
| N4 | -- | -- | -- | -- | -- |
| N5 | -- | -- | -- | -- | -- |
| N6 | -- | -- | -- | -- | -- |
| N7 | -- | -- | -- | -- | -- |

Mục tiêu 95–105 lượt/s, p95 ≤15 ms, max ≤25 ms; xét đúng thời lượng. Tiêu chí đọc MCU, không suy đầy đủ ADC. Lưu record/gap/counter/rail theo node trong phụ lục.

## Tổng hợp độ ổn định và nguồn trên dải cuối

Nguồn: `report.json, raw parser audit; ghi điện áp DC đầu và trong run, vị trí đo/dụng cụ/độ chia trong nhật ký. Không suy từ dữ liệu IMU.`

| Bài thử | Thời lượng yêu cầu (s) | CRC lỗi / seq lỗi | Reset / I/O lỗi | Điện áp node xa (V) | Kết luận |
| --- | --- | --- | --- | --- | --- |
| Harness | 30 | -- | -- | -- | -- |
| Tĩnh | 60 | -- | -- | -- | -- |
| Dài hạn | 600 | -- | -- | -- | -- |

Mục tiêu nguồn 3,20–3,40 V, run 600 s không lỗi quan sát, kết thúc đủ END. Không coi đo DC là đo ripple.

## Kiểm xác nhận ánh xạ và phản ứng riêng từng node

Nguồn: `workflow.json: analysis.identity; rms_dps, peak_dps, pass_gate theo slot. Đọc schema đang dùng.`

| Node tác động | RMS target (°/s) | Peak target (°/s) | RMS max còn lại (°/s) | Tỉ số RMS | Kết luận |
| --- | --- | --- | --- | --- | --- |
| N0 | -- | -- | -- | -- | -- |
| N1 | -- | -- | -- | -- | -- |
| N2 | -- | -- | -- | -- | -- |
| N3 | -- | -- | -- | -- | -- |
| N4 | -- | -- | -- | -- | -- |
| N5 | -- | -- | -- | -- | -- |
| N6 | -- | -- | -- | -- | -- |
| N7 | -- | -- | -- | -- | -- |

RMS là căn trung bình bình phương độ lớn gyro. Gate: RMS target ≥5, peak ≥15, max RMS node khác ≤3 °/s và target ≥3 lần max còn lại. Ghi đúng thao tác, NO DATA nếu thiếu.

## Ước lượng và kiểm chứng bias gyro trong cùng phiên tám node

Nguồn: `workflow.json: analysis.fit[i].gyro_mean_dps; analysis.verify[i].gyro_mean_dps/residual_dps/stillness_gate/residual_gate; kiểm fit[i].stillness_gate.`

| Node | Fit [X,Y,Z] (°/s) | Mean verify [X,Y,Z] (°/s) | Dư [X,Y,Z] (°/s) | Tĩnh fit/verify | Kết luận |
| --- | --- | --- | --- | --- | --- |
| N0 | -- | -- | -- | -- | -- |
| N1 | -- | -- | -- | -- | -- |
| N2 | -- | -- | -- | -- | -- |
| N3 | -- | -- | -- | -- | -- |
| N4 | -- | -- | -- | -- | -- |
| N5 | -- | -- | -- | -- | -- |
| N6 | -- | -- | -- | -- | -- |
| N7 | -- | -- | -- | -- | -- |

Fit 60 s và verify 60 s độc lập; ghi count/span, SD gyro, mean/SD norm accel theo node ở phụ lục. Mục tiêu max abs(dư) ≤0,05°/s. Không dùng số cặp cũ thay thế phiên tám node.

## Trôi hướng tham chiếu trong khoảng kiểm chứng tĩnh 60 s

Nguồn: `summary analysis.heading_endpoint_drift_deg, orientation CSV nếu trích heading đầu/cuối. So sánh thời điểm và unwrap góc theo code.`

| Node | Heading đầu (°) | Heading cuối (°) | Trôi đầu–cuối (°) | Kết luận |
| --- | --- | --- | --- | --- |
| N0 | -- | -- | -- | -- |
| N1 | -- | -- | -- | -- |
| N2 | -- | -- | -- | -- |
| N3 | -- | -- | -- | -- |
| N4 | -- | -- | -- | -- |
| N5 | -- | -- | -- | -- |
| N6 | -- | -- | -- | -- |
| N7 | -- | -- | -- | -- |

Mục tiêu trôi đầu–cuối theo sai khác góc vòng ≤3°/60 s (không phải tổng biến thiên). Không gọi là độ đúng yaw tuyệt đối; đánh giá trên gá cố định, heading ban đầu quy ước.

## Hiệu quả ghép tám node và xuất khung đường cong

Nguồn: `workflow.json: analysis.valid_frames/frames/valid_per_requested_demo_second/max_valid_read_span_us/max_valid_frame_gap_s; curve.jsonl max_age_us của frame OK; đổi µs, s sang ms.`

| Lượt | Khung hợp lệ / tổng | Khung hợp lệ/s | Spread max (ms) | Tuổi max (ms) | Gap max (ms) |
| --- | --- | --- | --- | --- | --- |
| Demo 1 | -- | -- | -- | -- | -- |
| Demo 2 | -- | -- | -- | -- | -- |
| Demo 3 | -- | -- | -- | -- | -- |

Mục tiêu spread ≤5 ms, tuổi ≤50 ms, ≥20 khung/s trên toàn pha, gap ≤150 ms; ghi lý do reject. Đây là mốc đọc, chưa là đồng bộ ADC. FPS vẽ và p95 latency render phải đo riêng.

## Số đo góc theo từng tư thế tham chiếu (một trục, một lượt)

Nguồn: `Bản ghi angle-x/angle-y, reference JSON độc lập, analysis.poses và score JSON; nhân bảng theo trục/lượt, mở mỗi tư thế thành 8 dòng node hoặc bảng phụ lục.`

| Mốc danh nghĩa (°) | Góc chuẩn đo (°) | Node | EKF (°) | Baseline (°) | Sai số EKF (°) |
| --- | --- | --- | --- | --- | --- |
| 0 | -- | N0–N7 * | -- | -- | -- |
| 15 | -- | N0–N7 * | -- | -- | -- |
| -15 | -- | N0–N7 * | -- | -- | -- |
| 30 | -- | N0–N7 * | -- | -- | -- |
| -30 | -- | N0–N7 * | -- | -- | -- |
| 45 | -- | N0–N7 * | -- | -- | -- |
| -45 | -- | N0–N7 * | -- | -- | -- |

* Dòng N0–N7 là chỗ dành cho tám dòng, không trung bình che sai số node. Ghi mốc tham chiếu thật và bất định; không tự lấy góc nominal làm truth.

## Độ đúng góc tĩnh theo từng lượt đặt lại

Nguồn: `reference score JSON: metrics.ekf.rmse_deg/max_abs_deg và metrics.baseline; reference.uncertainty_deg. 7 tư thế × 8 node mỗi trục/lượt.`

| Lượt / trục | Bất định chuẩn (°) | RMSE EKF (°) | Max EKF (°) | RMSE / max baseline (°) | Kết luận |
| --- | --- | --- | --- | --- | --- |
| 1 / X | -- | -- | -- | -- | -- |
| 1 / Y | -- | -- | -- | -- | -- |
| 2 / X | -- | -- | -- | -- | -- |
| 2 / Y | -- | -- | -- | -- | -- |
| 3 / X | -- | -- | -- | -- | -- |
| 3 / Y | -- | -- | -- | -- | -- |

Mục tiêu bất định ≤0,5°, RMSE ≤2°, max ≤5°. Không tính RMSE khi thiếu chuẩn ngoài. Ghi sai khác vòng và điều kiện remount.

## Sai số vị trí đường cong trên mô hình tham chiếu phẳng

Nguồn: `reference score JSON: results.pose, ekf/baseline.node_rmse_mm, node_max_error_mm/endpoint_error_mm theo schema thực tế; reference.uncertainty_mm.`

| Hình / lượt | Bất định chuẩn (mm) | RMSE EKF (mm) | Max EKF (mm) | Sai số cuối (mm) | RMSE baseline (mm) |
| --- | --- | --- | --- | --- | --- |
| Thẳng / 1 | -- | -- | -- | -- | -- |
| Thẳng / 2 | -- | -- | -- | -- | -- |
| Thẳng / 3 | -- | -- | -- | -- | -- |
| C / 1 | -- | -- | -- | -- | -- |
| C / 2 | -- | -- | -- | -- | -- |
| C / 3 | -- | -- | -- | -- | -- |
| S / 1 | -- | -- | -- | -- | -- |
| S / 2 | -- | -- | -- | -- | -- |
| S / 3 | -- | -- | -- | -- | -- |

Mục tiêu RMSE ≤25 mm với bất định tham chiếu ≤5 mm. Mỗi hình 3 lần đặt lại có dữ liệu độc lập. 3D không đồng phẳng chỉ minh họa khi chưa có chuẩn 3D.

## Thử khởi động, hiển thị và phục hồi lỗi

Nguồn: `summary JSON, log sự kiện, mốc clock đã căn và đo actual render. Giữ raw lượt lỗi; đo latency riêng, không suy bằng 1/fps.`

| Lượt/tình huống | Init / bias | Curve hợp lệ | Render (khung/s) | p95 latency (ms) | Kết quả |
| --- | --- | --- | --- | --- | --- |
| Khởi động 1 | -- | -- | -- | -- | -- |
| Khởi động 2 | -- | -- | -- | -- | -- |
| Khởi động 3 | -- | -- | -- | -- | -- |
| Mất node | -- | -- | -- | -- | -- |
| Reset ESP32 | -- | -- | -- | -- | -- |
| Rút USB | -- | -- | -- | -- | -- |

Mục tiêu ba lần khởi động độc lập không sửa code/dây; lỗi phải chặn curve và phiên mới không trộn dữ liệu cũ. Không ghi auto-reconnect nếu chưa có.

## Đối chiếu chỉ tiêu thiết kế và mức nghiệm thu

Nguồn: `Tung/Tung_11_Spec_he_thong.md (spec đề xuất); STATUS.md, TEST_LOG.md và evidence mới nhất.`

| ID | Chỉ tiêu | Kết quả hiện có | Trạng thái cuối |
| --- | --- | --- | --- |
| S01 | 8 × 6 trục, 16 bit; ±4 g/±500°/s; ODR 100 Hz | Cấu hình/thu thử trên bo | Chờ dây cuối |
| S02 | 3,20–3,40 V dưới tải; 0 reset/600 s | Chưa đo đủ tải | Chờ |
| S03 | SPI 1 MHz, mode 0; UART 250000, CRC32 | Đã đối chiếu lượt 30 s | Chờ dây cuối |
| S04–05 | 95–105/s; p95 ≤15 ms; max ≤25 ms/60 s | 98,97–101,54/s; max 13,297 ms/30 s | Chờ 60 s |
| S06 | Spread ≤5 ms; tuổi ≤50 ms | Code/host | Chờ |
| S07 | 0 lỗi quan sát/600 s | 0 CRC/seq/30 s | Chờ |
| S08 | Bias fit/verify 60+60 s; dư ≤0,05°/s | Đạt theo cặp riêng | Chờ 8 node |
| S09 | RMSE ≤2°; max ≤5°; u ≤0,5° | Chưa có chuẩn | Chờ |
| S10 | Trôi hướng ≤3° /60 s | Chưa đo 8 node | Chờ |
| S11 | 7 khoảng; thước chia ≤1 mm | Chưa đo | Chờ |
| S12 | RMSE phẳng ≤25 mm; u ≤5 mm; 3 lượt | Chưa đo | Chờ |
| S13 | Xuất ≥20/s; p95 latency ≤150 ms | Code/host | Chờ |
| S14 | 3 lần khởi động không sửa dây/code | Chưa thử cuối | Chờ |

Ký hiệu u là bất định mốc tham chiếu. Không tự đổi mục tiêu để đạt; không dùng mục tiêu kỹ thuật làm chuẩn IEEE hoặc tuyên bố lâm sàng.
