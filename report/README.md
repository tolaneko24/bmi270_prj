# Nội dung chính đồ án Tung — bản thảo v2

Kỹ thuật: feat/b5-0-spi-one @ 39ea0d9001ab28ab95a9eefbc83e2bf0086b64e4 (đọc 20/12/2026).
Lịch sử B4.8: feat/b4-8-ekf @ 2127a5768230b6bf90e18765c4b6a6a5c214a26f.
Chỉ chỉnh nội dung chính: Abstract, Chuong1–4, KetLuan, NoiDung, MyRef/References. Nội dung đã xác nhận có trong thân bài; các đề mục chưa có kết quả để trống (comment trong mã, không in vào PDF). Các đề mục kế hoạch được phân biệt với kết quả. EVIDENCE_MATRIX.md truy nguồn; TODO_REPORT.md là checklist còn thiếu; không đưa raw, tài liệu riêng hoặc dữ liệu cá nhân lên Git.

## Dùng cùng mẫu của sinh viên

Giữ bìa, phiếu đánh giá, lời nói đầu, cam đoan, danh mục của mẫu. Chép các tệp Abstract.tex, Chuong1.tex–Chuong4.tex, KetLuan.tex, NoiDung.tex và MyRef.bib vào dự án; sau Abstract và phần pagenumbering{arabic}, thay các chương và kết luận minh họa bằng \input{NoiDung}; giữ bibliographystyle{IEEEtran} và bibliography{MyRef}. Preamble cần định nghĩa chapterhead và pending, cùng numberwithin cho equation/figure/table, các gói amsmath, graphicx, tikz, tabularx, booktabs, caption, hyperref. Chép định nghĩa từ main.tex đi kèm nếu chưa có, không tạo trùng. Main.tex trong ZIP xem trước chỉ có nội dung chính, tóm tắt, mục lục, danh mục hình/bảng; không thay bìa/phiếu chấm của mẫu.

## Biên dịch

Overleaf: upload ZIP, chọn main.tex, compiler pdfLaTeX (T5/vntex, mathptmx, IEEEtran). Hoặc:
    latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

Nếu thiếu T5 hoặc IEEEtran, dùng bản xem trước XeLaTeX (Liberation Serif + Latin Modern Math, tài liệu tham khảo đã định dạng thủ công):
    xelatex -interaction=nonstopmode -halt-on-error -jobname=main "\def\ManualReferences{1}\input{main.tex}"
Chạy hai hoặc ba lần để cập nhật danh mục, cross-reference. Cảnh báo font toán bold là giới hạn bản preview; bản nộp nên dùng pdfLaTeX theo mẫu. Cần kiểm tra lại với GVHD trước khi nộp.

## Phạm vi

Kết quả SPI8 TXBUF đã đối chiếu 30 s trên bo trắng; không phải nghiệm thu toàn hệ hoặc xác nhận accuracy. Không sửa firmware, thuật toán, QC, raw; không merge. Không thêm số liệu hoặc tài liệu tham khảo chưa kiểm chứng.
