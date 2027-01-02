# Tung — đọc từ đây

**02/01/2027** · [Lịch gá cứng 240 s có đếm ngược](../Tung/Tung_24_Demo_3D_realtime_fast.md). Dùng `--rigid-long` để có 30 s mỗi lần chuyển và 20 s mỗi lần giữ. Đã kiểm trên PC, chờ đo thật.

**02/01/2027** · [Đo realtime với tùy chọn giữ bias dư sau VERIFY](Tung_24_Demo_3D_realtime_fast.md) · [Kết quả kiểm trên PC](../docs/evidence/SPI8_LIVE_BIAS_20270102.md) · [Checklist](Tung_26_Checklist_2_ngay.md). [Lượt 200314](../docs/evidence/SPI8_LIVE_HOLD_01_20270102.md) FAIL vì một mẫu N0 toàn 0. [Lượt 203047](../docs/evidence/SPI8_LIVE_HOLD_02_20270102.md) đạt demo 15/15, chưa đủ tĩnh để chấm hồi vị.

**31/12/2026** — Xem [checklist hai ngày và trạng thái S01–S14](Tung_26_Checklist_2_ngay.md). Tùng xác nhận đã sửa dây N0. Giữ chân CS đang hoạt động, ghi mã cấu hình thực tế và kiểm lại cả tám node. Những hướng dẫn thử GPIO cũ bên dưới chỉ áp dụng cho sự cố trước đó. [Lệnh đo, replay và QC](Tung_24_Demo_3D_realtime_fast.md) · [Kết quả PC](../docs/evidence/B5_4_DEMO_QC_20261231.md).

**30/12 — trước khi demo: [Thử riêng CS N0 GPIO3](Tung_25_Thu_CS_N0_GPIO3.md).** N0 đang FAIL tại CS4; lần này dùng env `esp32s3_spi_eight_session_cs3` và cờ `--n0-cs3`. Chưa có dữ liệu thật, giữ CS4 làm dự phòng. Nếu kiểm 3 lần khởi động và đủ tám node ổn, chạy demo theo lệnh CS3 trong hướng dẫn.

**27/12 — manual accel-cal PASS (AUDITED), 8/8 node.** 12/12 mặt FIT/VERIFY độc lập được chọn, tổng 288.455 lượt/360,014860 s. FIT −Z lần đầu FAIL tĩnh ở N0/N3, đo lại PASS, giữ đủ 13 lần (312.494 lượt). Replay 12 binary/CSV/report và cả lần FAIL, SHA khớp; verdict và offset khớp, norm sai khác số thực tối đa 2,22e−16. Toàn bộ gate transport và cal của 12 mặt PASS. RMSE thành phần gia tốc VERIFY gộp 8×6×3: 0,024561→0,022426 g, giảm 8,69%; 7/8 node giảm, N0 tăng nhẹ 0,032336→0,032919 g; max residual component 0,097112 g N0 <0,10; max norm error 0,012300 g N4 <0,05; max |offset| 0,017004 g. Không tuyên bố độ đúng góc hay chuẩn phòng lab. [Bằng chứng](../docs/evidence/B5_3_ACCEL_CAL_MANUAL_01_REVIEW.md). Không đo lại cal. Bước tiếp: đo 7 khoảng tâm chip, layout +Y N0→N7/+Z lên, demo --align-time --accel-cal data/spi8_accel_cal_manual_01/workflow.json. Giữ dải phẳng yên 130s đầu, rồi theo cue C/S/3D. Nếu live GUI fail, giữ raw và replay; chưa nghiệm thu demo/đối chứng. Identity vẫn hoãn; MCU MEKF và Hermite để sau.

**27/12 — PASS 60 s. Còn một ngày:** ưu tiên [hướng dẫn chạy nhanh từng bước](Tung_23_Ngay_cuoi_demo_va_doi_chung.md); identity → độ bền 10 phút → hiệu chuẩn 6 mặt → layout → demo/đối chứng. Từ demo trở đi thêm `--align-time` + file hiệu chuẩn PASS; không cần nạp lại firmware. Kết quả 60s 48.077 lượt, 8/8 đạt nhịp; raw 5 ms chưa đạt, căn hướng trên PC đã thử host, chưa kiểm thực tế.

**27/12 — Bài dây cuối đã PASS. Làm tiếp [Tung_16 bước 2–3](Tung_16_Chay_tuan_tu_he_8_node.md#2-nạp-bản-session-một-lần).** N7 đo khi thu 3,319 V; 8 node đạt nhịp đọc. Giữ nguyên dây và nguồn. Sau 60 s PASS → identity → 10 phút → [hiệu chuẩn sáu mặt](Tung_22_Hieu_chuan_accel_sau_mat.md). Chưa được đánh dấu đồng bộ 5 ms hay demo đạt. [Kết quả](../docs/evidence/B5_3_SPI8_HARNESS_02_REVIEW.md). Các mục cũ là lịch sử.

**27/12 — báo cáo:** Tung xác nhận bố cục 5 chương (mở đầu, lý thuyết, phần cứng/firmware, thuật toán, thực nghiệm/đánh giá). Tung tự chỉnh template nếu cần; agent báo cáo thực hiện theo bố cục mới và giữ quy tắc trình bày. Không thay đổi trạng thái phép đo hay firmware.

**27/12 — bổ sung bước hiệu chuẩn accel:** sau harness và bài transport/identity/endurance PASS, làm [Tung_22](Tung_22_Hieu_chuan_accel_sau_mat.md) (365 s, 2 vòng 6 mặt). Dùng file calibration PASS cho MEKF/Complementary và mọi bài góc/hình. Bước đầu vẫn harness30. Code/host đã chuẩn bị, chưa đo thật.

**27/12 — dải 8 node đã lắp xong:** bạn đã báo 3,30 V tại ESP32 và 3,25 V node cuối, cách nhau 6,5 ± 0,1 cm, gá fomex/keo nến, dây vải/Velcro. Đi ngay đến [Tung_16 bước 1](Tung_16_Chay_tuan_tu_he_8_node.md#1-dây-cuối--30-s-b53) (harness 30 s); đo nguồn khi thu, giữ raw. Không suy PASS vì đã lắp. Đã xác nhận cả 8 +Z lên, +Y sensor dọc N0→N7; layout nhập +Y cho cả 8.

**27/12 — N0 khung chậu:** [Tung_21 — yaw tương đối và mốc thẳng](Tung_21_Yaw_khung_chau_N0.md). Dải đã dán theo xác nhận người dùng; kiểm dây/gá thật theo Tung_16 trước, chưa có kết quả đo đủ. Hỏi đáp xem [đối chiếu SPI/MEKF/Hermite](Hoi_dap_do_an/04_Doi_chieu_SPI_MEKF_Yaw_Hermite.md).

**Hàn lại header hướng lên:** [Tung_18](Tung_18_Kiem_ga_tung_node.md)
có thêm lệnh --electrical-only kiểm 30s sau hàn, trước khi dán gá.

**Đang làm hộp fomex:** [Tung_18 — kiểm từng node đã dán, 30 giây](Tung_18_Kiem_ga_tung_node.md).
Chọn đúng node; kiểm gá và dây trước khi nhân đủ 8. PASS thì chuyển hộp kế;
nghiêng cao cần xác minh cơ khí trước khi chỉnh. Sau lắp đủ tiếp tục Tung_16.

**Điểm tiếp tục 20/12:** [Tung_16 — chạy tuần tự đến demo và đo mốc ngoài](Tung_16_Chay_tuan_tu_he_8_node.md).
Mã mới đã chuẩn bị; làm xong dây/gá [Tung_15](Tung_15_Tach_node_va_kiem_day_cuoi.md) rồi chạy.
PASS mỗi bài thì tự đi tiếp, FAIL xem [Tung_17 — debug và backup](Tung_17_Debug_va_backup_SPI8.md).
Không phải hỏi agent giữa các lượt PASS; gửi đủ file sau hoặc theo nhóm.
Kết quả thật mới nhất vẫn là TX buffer trên bo trắng 30 s (24.038 records), chưa có
thực nghiệm dây cuối. Đọc [spec](Tung_11_Spec_he_thong.md) và [lịch](Tung_10_Checklist_7_ngay_cuoi.md).

**Cơ sở lý thuyết từ đầu đến cuối:** [Tung_19 — IMU, MEKF, hệ tọa độ và dựng đường cong 3D](Tung_19_Ly_thuyet_uoc_luong_va_dung_duong_cong_3D.md). Có công thức, giải thích thuật ngữ và phân biệt lý thuyết/triển khai/thực nghiệm.

| Bạn cần gì? | Mở file |
|---|---|
| Biết đã làm đến đâu, làm gì tiếp | [Tung_01_Hien_tai_va_buoc_tiep.md](Tung_01_Hien_tai_va_buoc_tiep.md) |
| **Làm ngay: thu tĩnh tám BMI270** | [Tung_09_Thu_tam_node_SPI.md](Tung_09_Thu_tam_node_SPI.md) |
| Xem lại cách probe khi gắn tám node | [Tung_08_Probe_tam_node.md](Tung_08_Probe_tam_node.md) |
| Xem lại bài đo bốn cặp | [Tung_07_Test_bon_cap_SPI.md](Tung_07_Test_bon_cap_SPI.md) |
| Đo riêng một module nếu chưa chia được dây | [Tung_06_Test_tung_module_SPI.md](Tung_06_Test_tung_module_SPI.md) |
| Đọc lại câu hỏi và lời giải thích đã trao đổi | [Hỏi đáp đồ án](Hoi_dap_do_an/README.md) |
| Tự viết hoặc rà báo cáo theo mẫu của thầy | [Khung LaTeX và checklist](../docs/REPORT_LATEX_GUIDE.md) |
| Hiểu cảm biến, ESP32 và bộ lọc làm gì | [Tung_02_Hieu_he_thong.md](Tung_02_Hieu_he_thong.md) |
| Đọc HTML EKF và các đường biểu đồ | [Tung_03_Doc_HTML_EKF.md](Tung_03_Doc_HTML_EKF.md) |
| Hiểu căn cứ kết luận và các file cần giữ | [Tung_04_Kiem_chung_va_luu_ket_qua.md](Tung_04_Kiem_chung_va_luu_ket_qua.md) |
| Xem vật tư, dây và đế fomex | [Tung_05_Vat_tu_va_de_ga.md](Tung_05_Vat_tu_va_de_ga.md) |


Các hướng dẫn cũ Tung_06…14 là lịch sử/backup theo scope riêng; không làm lại
các bước đã kiểm nếu không có lỗi mới. Tất cả lệnh cập nhật nhánh, nạp, chạy, đo,
đóng gói nằm trong Tung_16/17. Agent đọc AGENTS.md + docs/STATUS.md.

**Báo cáo — 24/12/2026:** [Prompt để giao agent báo cáo](Tung_20_Prompt_agent_bao_cao.md), [yêu cầu chi tiết năm chương](../docs/REPORT_CONTENT_REQUIREMENTS.md), [bảng kết quả chuẩn bị sẵn](../docs/REPORT_TABLES.md). Số đã có từ evidence, ô chưa có dữ liệu giữ trống có chú thích. Chưa sửa bản thảo ở nhánh báo cáo.
