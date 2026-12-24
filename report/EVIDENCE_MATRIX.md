# Ma trận nguồn báo cáo v3

**A** = [feat/b4-8-ekf @ 2127a5768230b6bf90e18765c4b6a6a5c214a26f](https://github.com/tolaneko24/bmi270_prj/tree/2127a5768230b6bf90e18765c4b6a6a5c214a26f), lịch sử I²C/B4.8.
**B** = [feat/b5-0-spi-one @ a8416861e22f90ed6bb850747b8e9d623b394008](https://github.com/tolaneko24/bmi270_prj/tree/a8416861e22f90ed6bb850747b8e9d623b394008), HEAD mới nhất đọc tại phiên này. Dẫn link cây đúng mốc; các path dưới tính từ gốc cây. Không phải hash firmware bo.
Đã đọc AGENTS.md, README.md, docs/REPORT_LATEX_GUIDE.md, STATUS.md, KNOWN_ISSUES.md, REPORT_HANDOFF.md, REPORT_EVIDENCE_MATRIX.md, TEST_LOG.md và code/hồ sơ được dẫn. Chỉ đọc biên bản đã audit; không nhận audit lại raw giữ ngoài Git. Hình 2.1 và 3.1 là sơ đồ tự vẽ từ mô hình/code, không phải ảnh đo.

| LaTeX label / mục | SHA | Nguồn cụ thể (đường dẫn) | Phạm vi / kết luận |
|---|---|---|---|
| Ch1 & Abstract | B | docs/STATUS.md, docs/REPORT_HANDOFF.md, docs/SYSTEM_REQUIREMENTS.md | Mục tiêu bề mặt, DevKit thay PCB chưa debug, spec đề xuất, 8 SPI đã có các phiên 30 s; TXBUF đạt dải nhịp đọc đề xuất trên bo trắng, không accuracy |
| eq:scale, eq:sensor, eq:bias | A/B | docs/VALIDATION_REFERENCE_POLICY.md, docs/EKF_MODEL.md, include/bmi270_spi_config.h và Bosch datasheet rev1.6 | Đổi đơn vị danh nghĩa, bias fit/verify, chưa hiệu chuẩn |
| eq:quat, eq:exp, eq:comp | A | attitude_core.py, docs/EKF_MODEL.md, Solà, Mahony | Quaternion Hamilton; P-only dự án, không phải full observer |
| eq:err, eq:f, eq:phi, eq:p, eq:jr; eq:measurement, eq:gain, eq:joseph, eq:reset; tab:ekfparam | A | docs/EKF_MODEL.md; attitude_ekf.py, docs/RUN_EKF_COMPARISON.md | MEKF offline; gain constraint riêng. Q/R và gate engineering; chưa covariance consistency |
| eq:tangent, eq:curve, fig:geom | A | docs/CURVE8_CONTRACT.md; curve_geometry.py, curve_pipeline.py | Sơ đồ nguyên lý; gốc và tiếp tuyến, không hình đo |
| fig:arch, tab:pins | B | README.md; docs/SPI_EIGHT_PILOT.md; include/spi_node_pins.h; platformio.ini; src/spi_eight.cpp; docs/HARDWARE_BOM.md | Sơ đồ thiết kế, mapping code 4/8/6/7/15/16/17/18, adapter SPI8→AHRS đã có mã; chưa đo gá cuối |
| Ch3 thu I²C/CRC | A | src/main.cpp, protocol8.py, capture_crc.py; docs/PROTOCOL.md | Một node, 7 OFFLINE; không suy hệ8 |
| Ch3 SPI | B | docs/RUN_SPI_ONE_PILOT.md, docs/SPI_PAIR_PILOT.md, src/spi_pair.cpp, docs/SPI_EIGHT_PILOT.md, src/spi_eight.cpp, capture_spi_eight.py, docs/SPI8_TIMING_PROFILE.md | Pilot ASCII một/cặp; B5.2 CRC S8. B5.2.1 PROFILE code/host và đối chứng thật, B5.2.2 yêu cầu TX buffer 2048 byte |
| tab:i2c | A | docs/evidence/B4_4_CRC_I2C_02_REPORT.md | B4.4 crc_i2c_02, 5933 N0, CRC/read/tx 0 trong run, 93 reject pre-READY, SD >200µs |
| tab:recover | A | docs/evidence/B4_5_CANCEL_01_REPORT.md, B4_5_RESET_01_REPORT.md, B4_5_UNPLUG_01_REPORT.md, B4_5_RESUME_01_REPORT.md | 4 lần một node, bảo toàn prefix, mở thủ công; không long-term reliability |
| Ch4 live/batch | A | docs/evidence/B4_6_LIVE_CRC_01_REPORT.md, attitude_live.py, live_attitude_crc.py | Numeric parity ở mức precision CSV, GUI user-reported, chưa accuracy/latency |
| tab:report-single | B | docs/TEST_LOG.md (14/12 kiểm riêng N0–N7 v2 và N0 v1/v2, N0 bias) | 16.022 records 8 lượt riêng; N7 nhãn gốc 3, ánh xạ người dùng; không sửa raw |
| tab:report-pair | B | docs/evidence/B5_1_SPI_PAIR_02_STATIC_REVIEW.md, B5_1_SPI_PAIR_02_MOTION_REVIEW.md, B5_1_SPI_PAIRS_13_46_57_REVIEW.md; docs/TEST_LOG.md | Hai node mỗi lượt; bias 46 đầu chưa đạt và đạt khi đo lại; xoay chung, report review |
| Ch4 probe | B | docs/TEST_LOG.md (18/12), docs/STATUS.md | USER LOG 8/8; điện áp chỉ user-reported khi probe |
| tab:eight | B | docs/evidence/B5_2_SPI8_FIRST_CAPTURE_REVIEW.md | REVIEWED EIGHT-NODE TRANSPORT 21946 record/30.006652s, 0 CRC/seq lỗi file nhận, 89.47–93.06/s và max gap 26ms; chưa nhịp 100Hz, ADC sync hoặc bias/accuracy |
| tab:report-transport, tab:report-uart, fig:rate, B5.2.1–B5.2.2 | B | docs/evidence/B5_2_1_SPI8_TIMING_REVIEW.md, docs/evidence/B5_2_2_SPI8_TXBUF_REVIEW.md; docs/SPI8_TIMING_PROFILE.md; src/spi_eight.cpp; capture_spi_eight.py; docs/TEST_LOG.md | 28 metric, 22061/22018/24038 record, 90.97–93.41 → 98.97–101.54 reads/s/node sau TXBUF, gap max 26 → 13.297ms; 0 CRC/seq lỗi; 159 host tests. Đối chứng 30 s trên bo trắng, không đồng bộ ADC, không end-to-end latency hoặc nghiệm thu 60 s/10 phút. |
| Ch4 mô phỏng B4.7 | A | docs/validation/B4_7_PIPELINE_VALIDATION.json; B4_7_2_AHRS8_VALIDATION.json; attitude8.py; curve_pipeline.py | SYNTHETIC 174/725 frame; one-node thật trả 0 điểm |
| tab:report-synthetic_rotation, tab:report-synthetic_tilt, kết luận EKF | A | docs/validation/B4_8_EKF_VALIDATION.json; attitude8_ekf.py; docs/EKF_MODEL.md | 6 ca ×2001, 129 host tests; false-gravity kém baseline, yaw chưa quan sát; bank8 121 OK và mất N3 từ chối; hai file one-node không angle truth |
| eq:rmse, Ch4 kế hoạch, kết luận | A/B | docs/VALIDATION_REFERENCE_POLICY.md; docs/REPORT_HANDOFF.md; docs/STATUS.md; GUM và nghiên cứu Madgwick | Xác định chuẩn độc lập/ bất định, không tuyên bố đạt chuẩn vật lý/IEEE |

## Tài liệu ngoài đã kiểm
- Mahony, Hamel, Pflimlin, IEEE TAC 53(5), 1203–1218, 2008, DOI 10.1109/TAC.2008.923738. Bài gốc/metadata đối chiếu, ý tưởng feedback quaternion; không gán mã dự án thành full thuật toán.
- Madgwick, Harrison, Vaidyanathan, ICORR 2011, DOI 10.1109/ICORR.2011.5975346 (metadata/abstract PubMed và IEEE, dùng làm ví dụ đánh giá với tham chiếu quang học).
- Solà, arXiv:1711.02508, 2017 (metadata và mô hình được docs/EKF_MODEL.md trỏ; gain constraint là của dự án).
- Bosch Sensortec BMI270 Datasheet, BST-BMI270-DS000-08, rev1.6, Mar 2026; kiểm bìa và đặc tính cơ bản từ PDF dự án, đối chiếu policy/code.
- JCGM 100:2008(E), BIPM, DOI 10.59161/JCGM100-2008E, nguyên tắc bất định. Không nhận dụng cụ đã hiệu chuẩn hoặc thiết bị tuân chuẩn.

- Espressif Systems, ESP32-S3 Series Datasheet v2.2, mục SPI và UART; https://documentation.espressif.com/esp32_s3_datasheet_en.pdf (đọc 20/12/2026).
- Bosch Sensortec BMI270 Sensor API, https://github.com/boschsensortec/BMI270_SensorAPI (đọc 20/12/2026); chỉ dùng nguồn API hãng, bản triển khai cụ thể ở repo dự án.
- R. E. Kalman, “A New Approach to Linear Filtering and Prediction Problems,” Journal of Basic Engineering 82(1), 35–45, 1960, DOI 10.1115/1.3662552. Bài gốc cho mô hình Kalman.
- MyRef.bib và References.tex chỉ chứa tám nguồn bên ngoài; hồ sơ dự án được truy vết bằng ma trận này, không đưa vào danh mục tài liệu tham khảo.


## Bổ sung mốc B (24/12)

Đã đọc AGENTS.md, docs/REPORT_CONTENT_REQUIREMENTS.md, REPORT_LATEX_GUIDE.md, REPORT_HANDOFF.md, REPORT_EVIDENCE_MATRIX.md, REPORT_TABLES.md, report_templates/RESULTS_TABLES.tex, STATUS.md, TEST_LOG.md, docs/EKF_MODEL.md, docs/SPI8_FINAL_WORKFLOW.md và các hướng dẫn/spec liên quan tại Tung/. Các nguồn bảng dưới đây dùng template kết quả ở mốc B.

| Mục | Nguồn ở B | Mức chứng cứ |
|---|---|---|
| Ch2 quaternion→Euler, MEKF và PhuLuc | attitude_core.py, attitude_ekf.py, docs/EKF_MODEL.md, Solà, Kalman | Phương trình và code, không đo vật lý |
| fig:mekf, fig:geom, fig:workflow | attitude_ekf.py, curve_geometry.py, curve_pipeline.py, spi8_workflow.py | Sơ đồ tự vẽ theo thuật toán |
| Ch3 S8, căn gá, nhóm | src/spi_eight.cpp, capture_spi_eight.py, spi8_workflow.py, docs/SPI8_FINAL_WORKFLOW.md | Code; nhóm max span 5 ms / age 50 ms; không ADC sync |
| Ch4 B5.3–B5.6 | docs/STATUS.md, docs/TEST_LOG.md, Tung/Tung_16_Chay_tuan_tu_he_8_node.md | 168 host tests, 152.000 record replay SYNTHETIC, chưa thu trên gá cuối |
| tab:report-mount | docs/SPI8_MOUNT_SCREEN.md, TEST_LOG.md 21/12 | Chỉ log user không định danh, chưa đủ raw/report |
| tab:report-layout, harness, identity, bias, heading, groups, endurance, restart | docs/REPORT_TABLES.md, docs/SPI8_FINAL_WORKFLOW.md, Tung/Tung_11_Spec_he_thong.md | Chưa có kết quả gá cuối, bảng để trống |
| tab:report-anglepose, anglescore, shapescore | docs/REPORT_TABLES.md, docs/VALIDATION_REFERENCE_POLICY.md | Chưa có chuẩn độc lập hoặc kết quả vật lý |
| tab:report-spec | Tung/Tung_11_Spec_he_thong.md, docs/REPORT_TABLES.md, STATUS.md | Chỉ tiêu đề xuất; chứng cứ từng tầng, không chuẩn IEEE |
