# 27/12 — manual accel-cal 01, 8 node PASS (audit thực)

Dải thật 8 BMI270 SPI ±4g, ±500°/s, ODR 100 Hz. 12 capture 30s độc lập đã được chọn qua kiểm tra tĩnh/hướng, dùng cửa sổ read-time 17–29s như phương án hẹn giờ. 13 capture tổng vì FIT −Z attempt001 FAIL tĩnh N0/N3, attempt002 PASS; lưu cả thất bại. 288455 lượt đọc được chọn, 360,014860 s; tổng có cả lần FAIL 312494 lượt. Tần số 12 lượt chọn 98,973–101,543 lượt/s/node, max p95 gap 11,295 ms, max gap 13,297 ms; toàn bộ gate transport/CRC/sequence/count/rail/zero-counter đều PASS. Không phải chứng minh ADC sync.

Audit toàn bộ 12 lượt được chọn bằng replay binary/CSV/report; SHA 36/36 khớp, trạng thái và offset khớp, chỉ 6 giá trị norm_error_after_g sai khác số thực ≤2,22e−16. Audit riêng FIT −Z failed attempt001: raw transport PASS, N0/N3 tĩnh FAIL, còn 6 node PASS. Không dùng attempt001 để fit. Calibration loader xác nhận hợp lệ.

| Node | bx (g) | by (g) | bz (g) | RMSE trước (g) | RMSE sau (g) | Max residual (g) |
|---|---:|---:|---:|---:|---:|---:|
| N0 | -0.002947 | 0.000612 | 0.004787 | 0.032336 | 0.032919 | 0.097112 |
| N1 | 0.004729 | -0.005808 | 0.004506 | 0.021730 | 0.021596 | 0.048035 |
| N2 | 0.005886 | -0.010853 | -0.003205 | 0.016418 | 0.013027 | 0.026190 |
| N3 | 0.015502 | -0.017004 | 0.006386 | 0.021887 | 0.016835 | 0.033964 |
| N4 | 0.014980 | -0.011390 | 0.001882 | 0.024359 | 0.021803 | 0.072918 |
| N5 | 0.014851 | -0.008728 | -0.011712 | 0.030286 | 0.024632 | 0.050575 |
| N6 | 0.006570 | -0.012182 | 0.011107 | 0.018963 | 0.018170 | 0.063225 |
| N7 | 0.006729 | -0.010362 | 0.002882 | 0.026253 | 0.024657 | 0.070541 |

Pooled RMSE trên 144 thành phần trung bình VERIFY (8×6×3), tính sqrt(mean(RMSE_node²)): trước 0.0245607865 g, sau 0.0224260809 g, giảm tương đối 8.6915%. N0 tăng 1,8% nhẹ, các node khác giảm; không nhận định tất cả tốt hơn. Max absolute offset 0.0170043 g (<0.15 g), max residual N0 0.0971123 g (≤0.10 g), max norm error 0.0122996 g (N4 −X, ≤0.05 g). Gate engineering, độ phẳng/vuông góc phụ thuộc gá thủ công; không phải độ đúng hướng đo với thiết bị chuẩn. Offset-only, chưa bù scale/cross-axis/thermal. Dùng đúng file workflow từ dải hiện tại cho cả MEKF và Complementary; không áp dụng offset khi thay/mount lại chip mà chưa kiểm.

## Raw provenance

- Original upload spi8_accel_cal_manual_01.zip: 9957151 bytes, SHA-256 ba8d072df191830faa402dfcbb531901d8376f9fcfa489edf8dc2095d05bf8e2.
- workflow.json nguồn: 228788 bytes, SHA-256 39210348f010cf9ae99259a8f851bd01653580fd46807760bbf15d4aea0acc89.
- [Summary JSON](B5_3_ACCEL_CAL_MANUAL_01_REVIEW.json) có 36 hash nguồn được chọn và số liệu full precision.

## Tiếp theo

Layout đo từng khoảng thật; demo với --align-time và --accel-cal data/spi8_accel_cal_manual_01/workflow.json. Gyro bias FIT/VERIFY trong phiên. Còn thiếu accuracy angle/shape, live latency, yaw động/tham chiếu; raw skew 5ms chưa đạt, time align estimator không chứng minh ADC sync. Không cần cal lại nếu chưa thay đổi hệ.
