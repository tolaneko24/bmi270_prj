# Gá cứng 240 s · Kiểm tra trên PC ngày 02/01/2027

Tùng xác nhận còn chỉnh tấm cuối [phiên 203047](SPI8_LIVE_HOLD_02_20270102.md). Giữ nguyên kết quả cũ. Bổ sung lịch tùy chọn trên nền 51526c5. [Cách đo](../../Tung/Tung_24_Demo_3D_realtime_fast.md).

- `spi8_workflow.py run --mode demo --rigid-long` chọn lịch rigid_long dài 240 s. Hai lần chuyển 30 s, mỗi lần giữ sau chuyển 20 s. Đếm ngược từ đồng hồ đọc MCU. Giữ khởi tạo ngang, FIT, VERIFY, bộ lọc, ngưỡng, firmware và GPIO. Chế độ 190 s cũ không đổi.
- `kiem_tra_demo_bmi270.py` kiểm lịch và độ dài nguồn, đếm khung trên đủ 110 s sau phần chuẩn bị, tự kiểm 132–138, 178–187 và 232–238 s. Giữ yêu cầu tĩnh 8/8. Chấm hồi vị khi hai khoảng ngang đạt và người đo xác nhận đúng gá, mốc và hướng. Kiểm đứng riêng.
- `spi8_bias_study.py` dùng đúng khoảng cuối theo lịch, giữ riêng từng nhóm. Replay kế thừa lịch của nguồn. Không suy ra độ chính xác từ độ lặp lại.

## Đã thực hiện

1. `python -m unittest discover -s tests -v` lần đầu chạy 286 ca có một lỗi xử lý dữ liệu cũ thiếu cue_profile trong kiểm thử phân tích. Đã sửa mặc định về lịch cũ, thêm 8 ca tại tests/test_spi8_rigid_long.py. Lần chạy toàn bộ sau cùng **294 PASS, 0 FAIL, 0 ERROR, 0 SKIP**.
2. `python tools/check_spi8_workflow.py --out ../check_long_a --align-time --rigid-long` đạt trên dữ liệu mô phỏng 240 s, 192.000 hàng, 4.348 khung, khoảng cách lớn nhất tính cả hai biên 31,25 ms. Kiểm ba khoảng giữ, hồi vị, chuẩn hình chiếu giải tích, loại CSV bị sửa. Chạy lại QC không xác nhận đặt về mốc thì không chấm hồi vị.
3. Đối chiếu lại dữ liệu thật 190 s của 203047 với tùy chọn xác nhận mốc và ba khoảng cũ. Giữ demo PASS, 2.294 khung, 45.466 cập nhật được nhận, tĩnh 8/8 → 0/8 → 0/8, không chấm hồi vị. Không tính thêm phiên mới.

Chưa đo trên bo hoặc đo tốc độ GUI thật với lịch 240 s. Không sửa dữ liệu gốc hay hạ chuẩn tĩnh.
