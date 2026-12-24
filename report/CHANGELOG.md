# 24/12/2026 — v3

- Nguồn kỹ thuật a8416861e22f90ed6bb850747b8e9d623b394008; base báo cáo 75ed936e0307aa4740b4ec2f00bc4dcfb6d542b3.
- Mở rộng Chương 2 từ BMI270, bias, quaternion, MEKF sai số nhân đến dựng tiếp tuyến; thêm phụ lục chứng minh và danh mục thuật ngữ.
- Cập nhật B5.3–B5.6 theo trạng thái code/host và log 21/12 chưa đủ chứng cứ; lấy 19 bảng từ template kỹ thuật, giữ ô chưa đo.
- Tám tài liệu tham khảo bên ngoài, nguồn nội bộ nằm trong EVIDENCE_MATRIX.md.
- Giữ lời nói đầu, khuôn định dạng và nội dung đã có, không sửa firmware/QC/raw.

# Nhật ký báo cáo
## 20/12/2026 — v1 nội dung
- Đọc mốc cũ feat/b4-8-ekf 2127a5768230b6bf90e18765c4b6a6a5c214a26f và mốc mới feat/b5-0-spi-one e304f74904d8731f28a3042ddc67b2658a6dea45. Cập nhật kết quả SPI 1→2→8; B5.2.1 có mã/host nhưng chưa có đo thật được đối chiếu.
- Dùng mẫu Report_DATN_Tung20261.zip đã xác minh SHA-256 theo docs/REPORT_LATEX_GUIDE.md. Giữ định dạng; tách chương, sửa số, loại ví dụ/điểm/thông tin mẫu, chưa làm bìa và danh mục.
- Thêm nội dung Ch1–4, tóm tắt, kết luận, 2 sơ đồ thiết kế, bảng bằng chứng và BibTeX. Không chạy lại test firmware hoặc audit raw; chỉ tổng hợp biên bản nguồn.
- Không thay firmware, thuật toán, QC, dữ liệu hoặc merge.
- PDF xem trước biên dịch được bằng XeLaTeX với chữ Liberation Serif và Latin Modern Math, tài liệu tham khảo số thủ công vì bộ T5/IEEEtran không có ở máy kiểm. Đường pdfLaTeX/IEEEtran theo mẫu chưa thử trong môi trường này. Không có lỗi unresolved label/cite; còn cảnh báo font toán bold thay dạng thường.\n

## 20/12/2026 — v2 mẫu đầy đủ
- Đọc HEAD kỹ thuật feat/b5-0-spi-one 39ea0d9001ab28ab95a9eefbc83e2bf0086b64e4; bổ sung phép đo timing và TXBUF 2048, phân biệt host test và đo thật.
- Giữ các chương và kết quả v1, cập nhật phần đã có bằng chứng mới; ưu tiên nội dung chính theo yêu cầu mới nhất.
- Chưa có accuracy góc/hình học thật, thử nghiệm gá/dây cuối, bias 8 node cùng phiên. Không sửa firmware, thuật toán, QC, raw hoặc merge.

- Theo yêu cầu mới nhất: chỉ sửa nội dung chính, giữ bốn chương; chèn tiêu đề trống cho các mục chưa đủ bằng chứng, bổ sung tài liệu hãng và hồ sơ kỹ thuật được trích dẫn. Không thay các trang bìa, phiếu chấm, lời cam đoan trên Git.

