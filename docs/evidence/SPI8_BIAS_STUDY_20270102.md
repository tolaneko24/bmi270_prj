# Thử giữ bias dư sau VERIFY trên ba bản ghi gá cứng

**Cập nhật sau nghiên cứu** · Đây là biên bản ngoại tuyến ở thời điểm thử. Đã có [tùy chọn mới cho GUI](../../Tung/Tung_24_Demo_3D_realtime_fast.md). Các kết quả bên dưới thuộc các bản ghi trước khi tích hợp.

Ngày 02/01/2027 · Phân tích ngoại tuyến trên nền `0881e5e`. [Nguồn, xác nhận của Tùng và SHA-256](SPI8_CS3_RIGID_TRIPLET_20270102.md) · [Công cụ](../../spi8_bias_study.py) · [Kết quả chi tiết](SPI8_BIAS_STUDY_20270102.json).

## Kết luận dùng cho báo cáo

Trong hai lượt đủ điều kiện, giữ bias dư cố định từ giây 125 giảm dịch chuyển trung bình của N7 trong hệ N0 từ 13,115 xuống 0,715 mm (giảm 94,55%). Đây là so sánh trên chính dữ liệu đã dùng để nhận diện vấn đề. Chưa có phiên độc lập xác nhận, chưa có chuẩn ngoài, chưa đánh giá trên người. Phiên 155252 có 7/8 node đủ tĩnh cuối do N7, chỉ dùng chẩn đoán. Cả ba phiên thiếu khoảng đứng tĩnh đầy đủ 153–162 s.

![Khoảng dịch chuyển theo node của từng lượt đủ tĩnh](SPI8_BIAS_RETURN_20270102.svg)

### Dịch chuyển 3D của N7 trong hệ tọa độ gắn với N0

Đơn vị mm. Tính khoảng cách giữa hai tọa độ trung bình của N7 trong 132–138 và 183–189 s. Hai khoảng đều phải đạt chuẩn tĩnh gốc tại đủ tám node. Độ lệch chuẩn mẫu giữa hai lượt chỉ mang tính mô tả.

| Phương án | 155616 | 155941 | Trung bình | Độ lệch chuẩn mẫu |
|---|---:|---:|---:|---:|
| MEKF hiện tại | 15,331 | 10,899 | 13,115 | 3,134 |
| CF hiện tại | 2,020 | 0,392 | 1,206 | 1,151 |
| Giữ bias dư sau VERIFY | 1,246 | 0,183 | 0,715 | 0,752 |
| Chỉ dùng bias FIT | 2,026 | 0,419 | 1,223 | 1,137 |

Thay đổi xuất hiện dọc dải. RMS dịch chuyển của N1–N7 trong hệ N0 giảm từ 10,94 xuống 0,66 mm và từ 9,11 xuống 0,21 mm. Trong hệ chung, N7 của MEKF hiện tại dịch 3,457 và 8,392 mm. Phương án giữ bias dư cho 1,464 và 0,183 mm, CF cho 1,383 và 0,078 mm. Thứ tự phụ thuộc hệ tọa độ và chỉ số. Chưa có cơ sở xếp hạng độ chính xác của các bộ lọc.

## Cơ chế và cách kiểm

- Cả bốn nhánh dùng cùng dữ liệu 100 Hz danh định, CS3, layout +Y, 7 khoảng 64 mm. Bias tĩnh giai đoạn FIT được trừ một lần. Kiểm đầu vào nhị phân, thứ tự mẫu, điểm đầu cuối, hash, FIT, VERIFY, khởi tạo phẳng và độ tĩnh theo công cụ hiện hành.
- MEKF gốc tiếp tục ước lượng bias dư khi đổi tư thế. Trong lần chạy lại, bias dư Z của N7 tại 155941 từ gần 0 khi nằm ngang lên khoảng +0,082°/s trong giây 164 rồi xuống −0,308°/s trong giây 174, còn −0,280°/s trung bình trong 183–189 s. Các giá trị nội bộ lấy từ trạng thái bộ lọc khi phát lại, không phải phép đo bias thật.
- Nhánh `hold_after_verify` sao chép trạng thái MEKF ngay trước mẫu đầu từ 125 s. Nhánh `fit_only` giữ bias dư ở 0 từ lúc khởi tạo, vẫn chạy kiểm VERIFY. Khi giữ bias, đặt ba hàng gain cập nhật bias bằng 0. Cập nhật góc nghiêng và hiệp phương sai Joseph bằng chính gain đã ràng buộc. Vẫn dự báo bất định bias. Không ép vị trí cuối, không đặt lại quaternion và không khử độ cong.
- Phát lại cùng 6.884 thời điểm trên 3 lượt. Dùng đúng cặp mốc SLERP của từng node, không suy ra đồng bộ ADC. So sánh mọi tọa độ MEKF và CF gốc trong cả hai hệ với curve.jsonl. Chênh lệch thành phần lớn nhất dưới 0,00000001 mm. Cả ba bản ghi có số quyết định gia tốc chấp nhận ở nhánh gốc khớp nhật ký.
- Các biến thể chỉ chạy trong công cụ nghiên cứu. Firmware, GPIO, tần số, Q/R, mã chạy trực tiếp, CF, MEKF gốc, ngưỡng kiểm tra và kết quả lịch sử giữ nguyên.

### Điều giảm được và điều chưa giải quyết

| Chỉ số chẩn đoán | MEKF hiện tại | Giữ bias dư sau VERIFY |
|---|---:|---:|
| Tốc độ Y của N7 cuối 155616, mm/s | −0,750 | −0,014 |
| Tốc độ Y của N7 cuối 155941, mm/s | −0,510 | −0,041 |
| Tốc độ yaw của N7 cuối 155616, °/s | +0,189 | +0,001 |
| Tốc độ yaw của N7 cuối 155941, °/s | +0,282 | +0,001 |
| Cập nhật gia tốc được nhận trên cả ba demo | 138.787/144.221 | 139.090/144.221 |
| Độ lệch lớn nhất khỏi đường N0–N7 toàn pha demo 155616, mm | 5,06 | 4,96 |
| Độ lệch lớn nhất khỏi đường N0–N7 toàn pha demo 155941, mm | 7,51 | 7,55 |

Tốc độ lấy từ hệ số góc hồi quy theo thời gian trong 183–189 s. Giữ bias dư giảm trôi ngang cuối phiên. Độ lệch cực đại trong chuyển động chưa cải thiện nhất quán. Phương án này không tạo được yaw tuyệt đối và có thể bỏ qua thay đổi bias thật khi nhiệt độ thay đổi hoặc khi đo dài. Mức giảm 94,55% chỉ áp dụng cho trung bình dịch chuyển hồi vị N7 trong hệ N0 của hai bản ghi.

## Tái lập trên Windows

Tại gốc repo, dùng Python 3.10 trở lên có NumPy. Đặt ba thư mục đã giải nén trực tiếp trong data. Nếu ở chỗ khác, thay đường dẫn gốc trong lệnh. Không cần cắm bo khi phân tích.

```powershell
git pull --ff-only origin main
py -m pip install -r requirements.txt numpy
$dirs = @("data/rigid_20270102_155252", "data/rigid_20270102_155616", "data/rigid_20270102_155941")
$out = "data/bias_study_$(Get-Date -Format yyyyMMdd_HHmmss).json"
py spi8_bias_study.py @dirs --return-flat --same-setup --workers 4 --out $out
if ($LASTEXITCODE -eq 0) { (Get-Content $out -Raw | ConvertFrom-Json).paired | ConvertTo-Json -Depth 5 }
```

Dùng --return-flat khi đã xác nhận về cùng gá, mốc và hướng. Chỉ khai --same-setup khi cùng cách gá, cấu hình và quy trình. Nếu thiếu xác nhận, bỏ cờ tương ứng. Một phiên không đủ tĩnh có return_metrics rỗng. Không dùng các trường diagnostic để đưa phiên đó vào thống kê. Công cụ chỉ nhận thư mục live demo đầy đủ, đã căn thời gian, không dùng tệp hiệu chuẩn gia tốc tùy chọn. Chương trình không ghi thêm vào thư mục nguồn.

## Xác nhận trên lượt chưa dùng để chọn phương án

Giữ nguyên tám node trên tấm, đỡ dây hai đầu. Đặt ngang +Z và đánh dấu hai góc. Dùng firmware CS3 đang có, kiểm cổng bằng `py -m serial.tools.list_ports`. Thay COM5 nếu máy báo khác.

```powershell
$run = "data/rigid_$(Get-Date -Format yyyyMMdd_HHmmss)"
py spi8_workflow.py run --mode demo --rigid-cues --port COM5 --n0-cs3 --layout data/layout_01.json --align-time --fast-gui --shock-preview --out $run
```

Đến giây 140 vẫn để ngang. Dựng trong 140–150 s, tựa chắc và buông tay 150–165 s, hạ trong 165–180 s. Để nguyên ngang đến SAVED. Ghi nhận mốc thực tế và có xê dịch hay không. Giữ cả lượt không đạt. Nếu đã về đúng mốc và hướng thì chạy riêng trên lượt mới.

```powershell
py spi8_bias_study.py $run --return-flat --out "${run}_bias.json"
```

Gửi ZIP gồm thư mục đo có đủ sáu tệp gốc. Có thể kèm JSON nghiên cứu. Trước khi gộp với hai lượt trước, báo riêng kết quả lượt mới. Đối chiếu dịch chuyển N7, RMS N1–N7, độ trôi Y và độ thẳng trong chuyển động. Nếu thiếu đoạn tĩnh thì giữ kết luận chưa đủ bằng chứng. Chưa dùng biến thể để điều khiển GUI trực tiếp.
