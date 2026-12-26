# Hướng dẫn viết và rà soát báo cáo LaTeX của Tung

**27/12:** Tung đề xuất chia thiết kế phần cứng, thuật toán, thực nghiệm thành Ch3/4/5. Mẫu đang có bốn chương; giữ Ch1/2, chia Ch3 thành hai nhóm tiểu mục phần cứng/firmware và thuật toán, Ch4 là thực nghiệm. Nếu GVHD cho phép tách mới đổi numbering. Đọc REPORT_HANDOFF và Tung_22 để thêm offset accel sáu mặt, read-time timing và phạm vi bắt buộc; không tự điền số chưa đo.

Nguồn ưu tiên: `Report_DATN_Tung20261.zip` người dùng gửi lại ngày 17/12/2026.
SHA-256 mẫu: `b5018aa51e3665d78eb20fbfb237f1a2d4bfd2c6c431e0192bc66990e638e585`.
Đọc `main.tex` để lấy khung và quy tắc trình bày; `DanhGia.tex` để lấy tiêu chí
giảng viên hướng dẫn và cán bộ phản biện; `readme.pdf` chỉ hướng dẫn mở ZIP trên
Overleaf. Đây là **quy tắc làm việc cho người viết và agent**, không phải nội dung
đồ án. Không nhập nguyên ZIP, lời dặn, điểm mẫu hay dữ liệu cá nhân vào Git.

## Khung cần bám theo

| Thứ tự | Phần theo mẫu | Nội dung cần viết hoặc giữ |
|---|---|---|
| Đầu quyển | Bìa → hai phiếu đánh giá → Lời nói đầu → Lời cam đoan → Mục lục → Danh mục ký hiệu và chữ viết tắt → Danh mục hình → Danh mục bảng → Tóm tắt đồ án | Giữ thứ tự và trang mẫu; chỉ điền thông tin bìa đã xác nhận. Hai phiếu ở `DanhGia.tex` dành cho người chấm: giữ ô điểm, nhận xét và chữ ký trống. Tóm tắt ngắn gọn mục tiêu, cách làm, kết quả có thật và phạm vi. |
| Chương 1 | Chương mở đầu | Vấn đề, tính cấp thiết, cách tiếp cận đã có, mục tiêu, phạm vi/giả thiết, bố cục. Phân biệt demo đường cong 3D **bề mặt lưng** với đo/chẩn đoán cột sống. |
| Chương 2 | Cơ sở lý thuyết | Nghiên cứu liên quan, IMU, hệ trục, gyro bias, ước lượng hướng và nguyên lý dựng đường cong. Giải thích vì sao lý thuyết được dùng ở Chương 3; tìm và kiểm nguồn có liên quan. |
| Chương 3 | Thuật toán | Phần người làm tự thiết kế và triển khai: kiến trúc, firmware/luồng dữ liệu, xử lý và dựng 3D; nêu giả thiết, lựa chọn thiết kế, đầu vào/đầu ra và giới hạn. Tên chương mặc định theo mẫu; có thể chia mục thiết kế/phần cứng/phần mềm phù hợp. |
| Chương 4 | Thí nghiệm và kết quả | Mô tả hệ thử, mốc tham chiếu, điều kiện/tư thế, chỉ số, kết quả và diễn giải. Tách mô phỏng, một node, hai node và hệ tám node; mục nào chưa có phép đo thì ghi chưa đánh giá. |
| Cuối quyển | Kết luận → Tài liệu tham khảo → Phụ lục (nếu có) | Kết luận so kết quả với mục tiêu ban đầu, nói rõ phần đạt/chưa đạt và giải thích hướng phát triển; kiến nghị nếu có. Dữ liệu thô, mã nguồn dài, thông số chi tiết và hình minh họa bổ sung đưa vào phụ lục khi cần. |

Mỗi chương có đoạn mở đầu và tiểu kết. Độ chi tiết và tiêu đề phụ thay được theo
đồ án; không đưa nguyên văn các đoạn “Cách chèn ảnh”, “Cách tạo bảng”, “Nộp đồ án”,
demo 5G/6G/AI, công thức minh họa, ảnh ví dụ, BibTeX mẫu hay `lipsum` vào bản thảo.
Logo/trường, tên đề tài, tên sinh viên, GVHD, mã lớp và ngày tháng chỉ điền khi có
nguồn đúng của Tung, không lấy dữ liệu mẫu hoặc suy từ tên tài khoản.

## Quy tắc trình bày và kiểm tra trước khi nộp

- Giữ định dạng mẫu: A4 hai mặt; mẫu dùng `article`, tiếng Việt T5, chữ thân bài
  13 pt, kiểu Times qua `mathptmx`, giãn dòng 1,2, thụt đầu dòng 1 cm và giãn
  đoạn 6 pt. Lề trong/ngoài 3/2 cm, trên/dưới 2/2,5 cm theo thiết lập của mẫu;
  kiểm trang chẵn/lẻ sau khi biên dịch. Phần nội dung bắt đầu đánh số Ả Rập từ
  Chương 1. Giữ mục lục, danh mục hình/bảng sinh tự động.
- Caption hình đặt **dưới hình**, caption bảng đặt **trên bảng**. Hình/bảng có
  tiêu đề, số theo chương và được dẫn trong thân bài kèm giải thích; ghi đơn vị
  và nguồn nếu có. Phương trình đánh số theo chương; dùng tham chiếu tự động.
  Định nghĩa, định lý, hệ quả và bổ đề dùng chung một dãy theo chương. Kiểm
  bộ đếm/label khi tách chương hoặc đặt tiêu đề không đánh số, không gõ số tay.
- Trích dẫn theo **IEEE dạng [n]**, theo lần xuất hiện đầu, dùng
  `\cite{...}` và `IEEEtran` với `MyRef.bib`. Mỗi mục liệt kê phải được dẫn
  trong báo cáo. Kiểm tác giả, tiêu đề, năm, DOI/URL và nguồn gốc; ưu tiên sách,
  bài báo, tài liệu kỹ thuật gốc và hạn chế website/Wikipedia. IEEE ở mục này
  là **kiểu tham khảo**, không biến chỉ tiêu pilot thành chứng nhận kỹ thuật.
- Checklist theo `DanhGia.tex`: mục tiêu/phạm vi rõ; có nghiên cứu liên quan;
  phương pháp có căn cứ; mô phỏng/thực nghiệm trình bày và phân tích rõ; so
  với mục tiêu; chương có mở và kết; hình/bảng/nguồn đúng; câu văn khoa học
  và dấu câu nhất quán. Không tự điền điểm hoặc ghi giải thưởng khi chưa có.
- Hướng dẫn nộp **ghi trong mẫu**: hai quyển trước bảo vệ ít nhất một tuần, in
  hai mặt, bìa mềm bọc bóng kính, 50–150 trang không tính phụ lục, có chữ ký
  sinh viên sau Lời cam đoan và chữ ký GVHD. Khi đến đợt nộp thật, đối chiếu
  thông báo mới nhất của thầy/bộ môn trước khi in.
- Dùng ZIP làm dự án nguồn LaTeX; PDF hướng dẫn là tài liệu thao tác, không là
  một trang trong báo cáo. Khi có bản thảo hoàn chỉnh, biên dịch đủ mục lục /
  tài liệu tham khảo, rồi rà lỗi label/cite, chữ tiếng Việt, số trang, trang
  hai mặt, hình/bảng vỡ dòng và các chỗ còn nội dung mẫu.

## Quy trình cho agent khi viết hoặc rà bản Tung tự viết

1. Mở hướng dẫn này, [bàn giao](REPORT_HANDOFF.md) và
   [ma trận bằng chứng](REPORT_EVIDENCE_MATRIX.md). Đọc
   [checklist](STATUS.md) và [nhật ký](TEST_LOG.md) ở **HEAD nhánh kỹ thuật**
   trước khi dùng số liệu. Không viết quan sát mô phỏng thành đo thật; không
   viết kết quả hai node thành kết quả hệ tám node.
2. Khi rà một đoạn/mục, báo theo mẫu: **trang/mục → điểm chưa đúng hoặc thiếu →
   quy tắc/bằng chứng cần đối chiếu → một cách sửa cụ thể**. Ưu tiên sai phạm vi
   hoặc tuyên bố chưa có bằng chứng, sau đó mới đến cấu trúc, hình/bảng và câu chữ.
3. Nếu chỉ được yêu cầu góp ý, báo lỗi và gợi ý sửa; nếu được yêu cầu sửa, sửa
   vào bản làm việc. Không tự đặt số đo, nguồn, thông tin bìa hoặc thay kết quả,
   và không đưa checklist này vào PDF báo cáo. Bản thảo chỉ sửa/biên dịch khi
   có nhiệm vụ tương ứng.

## Yêu cầu báo cáo bổ sung — 24/12/2026

Tung yêu cầu viết đầy đủ lý thuyết từ IMU đến MEKF và đường cong 3D; giữ phương trình chính, giả thiết, định nghĩa biến, ý nghĩa và giới hạn ở thân bài, đưa chứng minh dài vào phụ lục. Xem [yêu cầu nội dung và checklist theo chương](REPORT_CONTENT_REQUIREMENTS.md), [19 bảng Chương 4 có truy vết](REPORT_TABLES.md), [khối LaTeX](report_templates/RESULTS_TABLES.tex), [prompt giao agent](../Tung/Tung_20_Prompt_agent_bao_cao.md). Giữ kết quả thật, mô phỏng và mục chưa đo riêng biệt; không tự đặt số hoặc thay cờ PASS. Agent báo cáo làm trên docs/report-latex và tra HEAD nhánh kỹ thuật; không sửa firmware/đo thật. Khối bảng đã kiểm cấu trúc, chưa biên dịch PDF do thiếu LaTeX format/packages ở môi trường hiện tại; agent báo cáo cần compile và rà bản PDF khi tích hợp.
