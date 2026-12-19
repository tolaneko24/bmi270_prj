# Nhật ký báo cáo
## 20/12/2026 — v1 nội dung
- Đọc mốc cũ feat/b4-8-ekf 2127a5768230b6bf90e18765c4b6a6a5c214a26f và mốc mới feat/b5-0-spi-one e304f74904d8731f28a3042ddc67b2658a6dea45. Cập nhật kết quả SPI 1→2→8; B5.2.1 có mã/host nhưng chưa có đo thật được đối chiếu.
- Dùng mẫu Report_DATN_Tung20261.zip đã xác minh SHA-256 theo docs/REPORT_LATEX_GUIDE.md. Giữ định dạng; tách chương, sửa số, loại ví dụ/điểm/thông tin mẫu, chưa làm bìa và danh mục.
- Thêm nội dung Ch1–4, tóm tắt, kết luận, 2 sơ đồ thiết kế, bảng bằng chứng và BibTeX. Không chạy lại test firmware hoặc audit raw; chỉ tổng hợp biên bản nguồn.
- Không thay firmware, thuật toán, QC, dữ liệu hoặc merge.
- PDF xem trước biên dịch được bằng XeLaTeX với chữ Liberation Serif và Latin Modern Math, tài liệu tham khảo số thủ công vì bộ T5/IEEEtran không có ở máy kiểm. Đường pdfLaTeX/IEEEtran theo mẫu chưa thử trong môi trường này. Không có lỗi unresolved label/cite; còn cảnh báo font toán bold thay dạng thường.\n