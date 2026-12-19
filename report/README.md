# Báo cáo đồ án Tung — bản thảo nội dung v1

Mốc đọc kỹ thuật mới nhất: **feat/b5-0-spi-one @ e304f74904d8731f28a3042ddc67b2658a6dea45** (tài liệu 19/12/2026). Mốc lịch sử I²C/B4.8: **feat/b4-8-ekf @ 2127a5768230b6bf90e18765c4b6a6a5c214a26f**. Không phải hash firmware bo thật.
Khung dựa trên Report_DATN_Tung20261.zip, SHA-256 b5018aa51e3665d78eb20fbfb237f1a2d4bfd2c6c431e0192bc66990e638e585, đọc main.tex và DanhGia.tex. Mẫu gốc giữ ngoài Git theo hướng dẫn (không đưa dữ liệu bìa/điểm mẫu vào báo cáo). Giữ article, 13 pt, Times, A4 hai mặt, lề mẫu, giãn 1,2, thụt 1 cm, giãn đoạn 6 pt; sửa đánh số tự động theo chương và leading tiêu đề. 
Bản này chỉ là nội dung, bìa, phiếu đánh giá, lời nói đầu/cam đoan, danh mục để hoàn thiện sau. Không phải bản đủ 50–150 trang để nộp.

## Thứ tự chỉnh sửa

1. main.tex: định dạng, điểm vào.
2. Abstract.tex: tóm tắt; cập nhật sau mỗi mốc.
3. Chuong1.tex: mở đầu, nghiên cứu liên quan, mục tiêu/phạm vi.
4. Chuong2.tex: cơ sở lý thuyết.
5. Chuong3.tex: thuật toán, phần cứng/phần mềm.
6. Chuong4.tex: kiểm thử, kết quả và giới hạn.
7. KetLuan.tex: kết luận.
8. MyRef.bib: BibTeX; References.tex là bản trích dẫn thủ công dự phòng.
NoiDung.tex nối các chương. EVIDENCE_MATRIX.md truy nguồn; TODO_REPORT.md liệt kê phần thiếu; CHANGELOG.md ghi mốc.

## Biên dịch

Cách ưu tiên: upload toàn bộ thư mục nguồn trên Overleaf (main document: main.tex; compiler pdfLaTeX). Hoặc TeX Live đầy đủ, hỗ trợ Vietnamese T5 (vntex), mathptmx, scrextend, tikz/PGF, titlesec, caption, tabularx, hyperref, IEEEtran.bst:
    
    cd report
    latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

Hoặc chạy pdflatex main.tex → bibtex main → pdflatex main.tex hai lần.
Nếu thiếu T5/IEEEtran, có đường xem trước XeLaTeX (font Liberation Serif, Latin Modern Math), References.tex đánh số theo thứ tự trích dẫn. Có thể chạy hai lần:
    
    xelatex -interaction=nonstopmode -halt-on-error -jobname=main "\def\ManualReferences{1}\input{main.tex}"

Bản XeLaTeX có khác biệt font toán và Times thay thế; dùng pdfLaTeX/IEEEtran khi chốt bản nộp. Các mục danh sách tự động trong main.tex hiện comment theo yêu cầu hoãn hình thức. Khi tích hợp Bia/DanhGia/LoiNoiDau/LoiCamDoan/Abbreviations từ mẫu của bạn, chỉ điền thông tin xác nhận, để phiếu đánh giá trống điểm/nhận xét/chữ ký; không dùng câu minh họa.
 
## Cập nhật mốc
Trước khi thêm số liệu, đọc STATUS/REPORT_HANDOFF/REPORT_EVIDENCE_MATRIX/TEST_LOG đúng HEAD kỹ thuật, code và evidence. Ghi SHA trong Abstract, ma trận và changelog, không chỉnh firmware/QC/raw, không tự merge; không dùng trạng thái lịch sử phủ định bằng chứng mới.
