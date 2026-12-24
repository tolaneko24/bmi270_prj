# Nội dung chính đồ án Tung — bản thảo v3

Kỹ thuật: feat/b5-0-spi-one @ a8416861e22f90ed6bb850747b8e9d623b394008 (đọc 24/12/2026).
Lịch sử B4.8: feat/b4-8-ekf @ 2127a5768230b6bf90e18765c4b6a6a5c214a26f.
Chỉ chỉnh nội dung chính: Abstract, Chuong1–4, KetLuan, NoiDung, MyRef/References, PhuLuc, Abbreviations, tables/. Nội dung đã xác nhận có trong thân bài; các bảng chưa có kết quả để dấu gạch ngang và ghi mức chứng cứ. Các đề mục kế hoạch được phân biệt với kết quả. EVIDENCE_MATRIX.md truy nguồn; TODO_REPORT.md là checklist còn thiếu; không đưa raw, tài liệu riêng hoặc dữ liệu cá nhân lên Git.

## Dùng cùng mẫu của sinh viên

Giữ bìa, phiếu đánh giá, lời nói đầu, cam đoan, danh mục của mẫu. Chép các tệp Abstract.tex, Chuong1.tex–Chuong4.tex, KetLuan.tex, NoiDung.tex, PhuLuc.tex, Abbreviations.tex, MyRef.bib và thư mục tables/ vào dự án; sau Abstract và phần pagenumbering{arabic}, thay các chương và kết luận minh họa bằng \input{NoiDung}; giữ bibliographystyle{IEEEtran} và bibliography{MyRef}; thêm \input{PhuLuc} sau tài liệu tham khảo. Preamble cần định nghĩa chapterhead và pending, cùng numberwithin cho equation/figure/table, các gói amsmath, graphicx, tikz, tabularx, booktabs, caption, hyperref. Chép định nghĩa từ main.tex đi kèm nếu chưa có, không tạo trùng. main.tex xem trước chỉ có nội dung chính, tóm tắt, mục lục, danh mục hình/bảng; không thay bìa/phiếu chấm của mẫu.

## Biên dịch

Overleaf: upload ZIP, chọn main.tex, compiler pdfLaTeX (T5/vntex, mathptmx, IEEEtran). Hoặc:
    latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

Nếu thiếu T5 hoặc IEEEtran, dùng bản xem trước XeLaTeX (Liberation Serif + Latin Modern Math, tài liệu tham khảo đã định dạng thủ công):
    xelatex -interaction=nonstopmode -halt-on-error -jobname=main "\def\ManualReferences{1}\input{main.tex}"
Chạy hai hoặc ba lần để cập nhật danh mục, cross-reference. Cảnh báo font toán bold là giới hạn bản preview; bản nộp nên dùng pdfLaTeX theo mẫu. Cần kiểm tra lại với GVHD trước khi nộp.

## Phạm vi

Kết quả SPI8 TXBUF đã đối chiếu 30 s trên bo trắng; không phải nghiệm thu toàn hệ hoặc xác nhận accuracy. Không sửa firmware, thuật toán, QC, raw; không merge. Không thêm số liệu hoặc tài liệu tham khảo chưa kiểm chứng.


## Trạng thái phiên 24/12/2026
- Base nhánh báo cáo: 75ed936e0307aa4740b4ec2f00bc4dcfb6d542b3. Giữ lời nói đầu đã có.
- 19 bảng từ docs/report_templates/RESULTS_TABLES.tex (bản nguồn kỹ thuật) được tách theo nhãn để điền tiếp, không sửa template phía kỹ thuật.
- B5.3–B5.6: mã và 168 host tests; replay tổng hợp 152.000 record/190 s. Chưa xác nhận phần cứng gá cuối.
- Bản PDF xem trước dùng XeLaTeX và References.tex; cần kiểm lại pdfLaTeX/IEEEtran trên môi trường đầy đủ của mẫu khi ghép bìa.
