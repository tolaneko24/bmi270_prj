# Yêu cầu hệ thống — spec v1

20/12 update: 30s TX buffer pilot observed 98.97–101.54/s, max gap 13.297ms;
not yet 60s/10min. [New workflow](SPI8_FINAL_WORKFLOW.md) separately evaluates
proposed S04/S05 and parts of S06–S14; no spec thresholds silently changed.
All new physical results pending. S13 calibrated latency and actual resource
validation/MCU EKF remain open.

Nguồn hiện hành duy nhất cho bảng số và phép chấm: [Tung_11](../Tung/Tung_11_Spec_he_thong.md).
Ngày 19/12: user yêu cầu spec định lượng, không chỉ tính năng 8 node/curve.
Spec v1 là **đề xuất thiết kế**, chưa có phê duyệt số của GVHD; không thay ngưỡng
code, không coi tất cả thông số là đã đạt. S01/03 là config hiện hành; các mục
D là mục tiêu engineering, có ngân sách/cách đo. Không gán IEEE.

Bằng chứng hiện hành: phiên 30 s, 21.946 records, transport khớp; tốc độ 89–93/s
chưa đạt mục tiêu 95–105/s. Nguồn tải, coherence, bias 8, angle/shape, live/latency,
10 phút và lặp lại vẫn chưa kiểm. S12 chỉ định lượng phẳng khi có mốc ngoài;
cảnh không đồng phẳng không có truth không trở thành accuracy 3D.

Lịch [bảy ngày](../Tung/Tung_10_Checklist_7_ngay_cuoi.md). Không giữ hai bộ bảng số
mâu thuẫn ở docs và Tung; agent đọc nguồn này rồi spec được dẫn trước khi sửa QC.
