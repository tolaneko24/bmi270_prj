# MEKF tùy chọn giữ bias dư sau VERIFY · 02/01/2027

**Trạng thái code/host.** Đã tích hợp cờ `--hold-bias-after-verify` ở chế độ demo. [Hướng dẫn PowerShell](../../Tung/Tung_24_Demo_3D_realtime_fast.md) · [Kết quả đối chiếu và SHA-256](SPI8_LIVE_BIAS_20270102.json) · [Ba lượt nguồn](SPI8_CS3_RIGID_TRIPLET_20270102.md).

## Thay đổi

- `spi8_bias.py` chứa lớp HeldBias chuyển từ công cụ ngoại tuyến. Bộ xử lý live và nghiên cứu cùng dùng một bản. Bộ lọc mặc định vẫn là AttitudeEKF. Không thay đổi Q/R, CF, firmware, GPIO hoặc cấu hình cảm biến.
- `spi8_workflow.py` vẫn kiểm FIT 5–65 s, khởi tạo +Z lên, kiểm VERIFY 65–125 s cho đủ tám node. Nếu đạt, ghi lại ba thành phần bias dư của từng node trước mẫu đầu tiên từ 125 s. Các hàng gain cập nhật bias bằng 0 ở nhánh thử, vẫn dự báo và hiệu chỉnh tư thế. Không đặt lại góc hay làm thẳng dải.
- `workflow.json` ghi `bias_policy` là `continuous` hoặc `hold_after_verify`. Nhánh thử có thêm `analysis.hold_from_s`, `analysis.held_residual_bias_dps` (N0 đến N7, mỗi hàng XYZ, °/s) và `gates.residual_bias_held`. Cổng này kiểm cả tám bộ lọc đã chuyển chế độ và bias dư cuối bằng giá trị đã lưu. Các cổng chất lượng cũ vẫn áp dụng. Trường này không chứng minh bias vật lý bất biến.
- `spi8_fast_viewer.py` hiển thị chế độ trên tiêu đề Tk. GUI Matplotlib và bản xem lại HTML cũng phân biệt chế độ. FAST GUI dùng tọa độ gắn N0 như trước. Xem trước khi bão hòa chỉ dùng bản sao, vẫn giữ FAIL của phép đo.
- Khi phát lại demo, giữ chế độ của nguồn và ghi `source_bias_policy`. Có thể chỉ định cờ để thử nhánh giữ bias từ nguồn cũ. `kiem_tra_demo_bmi270.py` kiểm siêu dữ liệu, tách nhóm lặp lại theo chế độ. `spi8_bias_study.py` đối chiếu nhánh thực sự dùng khi thu trước khi so bốn phương án trên cùng mốc.

## Kết quả phát lại trên PC

Nền ec7446c. Mỗi lượt dùng cùng thư mục gốc đã kiểm, đúng layout của nguồn, --align-time và thư mục kết quả mới. Chương trình chạy cùng Analyzer với live. Đối chiếu theo số thứ tự đọc, thời điểm, quaternion CF và tích phân gyro trong toàn phiên. Với MEKF, đối chiếu trước 125 s khi thử giữ bias và toàn phiên cho mặc định. Sai khác thành phần lớn nhất dưới 3 × 10⁻¹¹. Kiểm số cập nhật gia tốc được chấp nhận, độ lệch Y từng node và dịch chuyển hồi vị trong hai hệ so với [nghiên cứu ngoại tuyến](SPI8_BIAS_STUDY_20270102.md) trên cùng dữ liệu.

| Nguồn | Chế độ phát lại | Khung 3D | Kiểm xử lý | Dịch chuyển N7 hệ N0 (mm) |
|---|---|---:|---|---:|
| 155252 | Giữ sau VERIFY | 2.292 | PASS | Không chấm |
| 155616 | Giữ sau VERIFY | 2.296 | PASS | 1,246 |
| 155941 | Giữ sau VERIFY | 2.296 | PASS | 0,183 |
| 155941 | Liên tục | 2.296 | PASS | 10,899 |

Không chấm 155252 do N7 vượt ngưỡng tĩnh cuối. Hai lần phát lại 155941 sử dụng cùng dữ liệu. Không tính thêm lượt độc lập. Chỉ số `unchanged_q_max_error` trong JSON áp dụng cho các thành phần phải giữ nguyên kể trên. `diagnostic_y_mm` là chênh lệch Y trung bình giữa hai khoảng ngang trong hệ N0, không phải độ lệch 3D.

## Giới hạn

Đã kiểm luồng gọi lệnh, xử lý hàng đợi, chọn nhánh GUI và VERIFY với thiết bị và cửa sổ mô phỏng trong unit test. Các số trong bảng là kết quả phát lại. Chưa có lượt thu trực tiếp với tùy chọn mới, chưa đo FPS mới hoặc độ trễ trên máy Tùng. Chưa xác nhận cải thiện khi chuyển động, khi nhiệt độ thay đổi hoặc khi gắn lên cơ thể. Cần một lượt mới để kiểm riêng trên dữ liệu chưa dùng chọn phương án.
