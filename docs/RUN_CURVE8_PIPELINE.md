# B4.7.1 — nối hướng nhiều node vào bộ dựng hình3D

## Làm gì và mong muốn gì?

Đưa hướng của từng node qua bộ kiểm nguồn/ID/thời gian/cấu hình, căn sang cùng hệW,
áp dụng hướng gắn rồi dựng8điểm từ7khoảng cách. Phần toán hình học lấy lại từB5;
phần mới là hợp đồng đầu vào và các điều kiện từ chối dữ liệu.

Hiện có1BMI270I²C, támSPI chưa có cập nhật nhận. Bước này offline, không COM,
không nạp firmware, không đo lạiX/Y, không hỏi H/L cũ. Chưa có8AHRS hoặc8SPI thật.

Mong muốn:
- BộSYNTHETIC dựng thẳng/C/S/3D và các lỗi cóchủđích đúng theo nhãn.
- Bộlive_crc_01 thật chỉN0 phải trả INSUFFICIENT_NODES, thiếuN1…N7 và points=[].
- Một frame bịtừchối không giữ lại đường dựng cũ như dữliệu hiện tại.

## Cập nhật nhánh mới

Nhánh feat/b4-7-curve-pipeline dựa trên8cdfaac của feat/b4-6-attitude-crc.
Các nhánhB4.5/B4.6 vàmain giữ nguyên. Khi không có code local đang sửa chưa commit:

```powershell
git fetch origin
git switch --track origin/feat/b4-7-curve-pipeline
```

Nếu đã có nhánh local cùng tên, dùng git switch feat/b4-7-curve-pipeline rồi
git pull --ff-only origin feat/b4-7-curve-pipeline.
NếuGitbáolỗi, gửioutput, không force/reset --hard để xóa sửa đổi.

## A — chạy dữ liệu mô phỏng

```powershell
py curve8.py demo --out data/curve8_demo_01
```

Mở data/curve8_demo_01/curve8_pipeline.html bằng Edge/Chrome.
HTML tự chứa toàn bộ dữ liệu và script, không cần mạng, CDN hoặc webserver.
Demo chỉ dùng Pythonstandardlibrary; phầncheck-one dùng thư việnattitude đãcài.

Thử các mục:
| Chọn | Kết quả mong muốn |
|---|---|
| straight / C / S / helix | 8điểm dựng, nhãn SYNTHETIC, có tham chiếu giải tích |
| Thanh frame / Phát | Hình đổi theo các frame giả lập, không là stream COM |
| ThiếuN4 hoặcN1…N7 | Đường dựng xóa; thông báo thiếu node |
| N3quácũ /read-skew | Từchối frame theo guard ví dụ |
| Headingchưa xác nhận | LAYOUT_NOT_READY, không gán headingidentity |
| Trộn nguồn | MIXED_SOURCE |
| GáN3bùsai | Có thể vẫnOK vềschema nhưng sai số tăng: flagready không chứng minh bùgá đúng |
| Hợplệ→thiếu→hợplệ | Frame thiếu không giữ đường cũ; frame hợp lệ sau tính mới |

Kéo chuột/cuộn chỉ đổi góc nhìn. Nétđứtxám là tham chiếu SYNTHETIC, có thể vẫn hiện
khi đườngxanh bịxóa. Dữ liệu thật không được gán tham chiếu giả hoặc RMSE giả.

Bộdemo gồm12scene/174frame,167frameOK và7frame từchối cóchủđích.
7×5cm chỉ giả lập, không là kích thước gá thật. Sốmm là sai lệch tíchphân hình học,
không phải độ chính xác BMI270 hoặc đồ án.

## B — kiểm bộ một node thật đã có

Giữ đủ6file live_crc_01 trongdata/, chạy:

```powershell
py curve8.py check-one --input-dir data --prefix live_crc_01 --out data/curve8_one_node_01
```

Mở data/curve8_one_node_01/curve8_pipeline.html.
Mong muốn MEASURED + INSUFFICIENT_NODES, unavailable_nodes=[1,2,3,4,5,6,7],
points=0. Đây là guard hoạt động đúng, không yêu cầu đo lại.
Chương trình kiểm cả6file trước, sau đó chỉ chọn frame cuối để minh họa trạng thái.
Không nhân bảnN0, không điền khoảng cách/gá/heading giả vào cấu hình đo.

## File và lưu kết quả

Mỗi lệnh tạo foldermới với:
- curve8_pipeline.html: bản xem;
- orientation8_bundle.json: frame/layout/kết quả có nhãn nguồn;
- summary.json: sốscene/frame/trạngthái và phạmvi.

Nếu folderđãcó, đổi hậu tố02. Không ghi đè. Đầu ra trongdata/ không tự lên Git.
Bạn gửi summary.json của hai lượt hoặc ảnh thông báo nếu khác mong muốn.
Không cần gửi lại6file đo cũ y hệt.

## Điều đã kiểm / chưa kiểm

88hosttests khôngskip:61cũ+14toánhìnhhọcB5+13pipeline/preview.
NodeVM kiểm174frameSYNTHETIC và1frameđothật trên DOM/canvas giả lập:
frame lỗi không vẽ đường xanh. Cập nhật 08/12/2026: người dùng đã xem hết giao diện
và xác nhận ổn, hai summary khớp tham chiếu; chưa kiểm render tự động trong trình duyệt.
Bộđothật đã được audit đủ6file, chỉ dùng để kiểm thiếu node, không dựng curve thật.

Readtimeguard5ms vàage20ms chỉ là vídụkỹthuật tronglayout; chưa chốt cho8SPI,
không phải proofADCsync. Readinessflag là khaibáo, cần bằngchứngcalibrationthật.
Chưa cóSPI/multi-nodeAHRS/EKF, đo7khoảngcách hoặc độđúngcurve.

Chi tiết schema/quyước: [CURVE8_CONTRACT.md](CURVE8_CONTRACT.md).
Giao diện/guard đã có user xác nhận, không cần chạy lại. Bước kế:
[NEXT_SPI_CHECKLIST.md](NEXT_SPI_CHECKLIST.md), chốt module/pinout/nguồn/CS trước
khi triển khai lần lượt 1 → 2 → 8 SPI. Chỉ xác nhận hiệu chuẩn sẵn sàng khi đã thực hiện và kiểm chứng.
