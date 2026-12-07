# Lỗi và giới hạn hiện tại

| ID | Trạng thái | Nội dung / xử lý |
|---|---|---|
| FW-001 | Đã sửa trongV2 | V1uint64timeout sau1gói; dùng post-I/O time+guard, có regression. [Chi tiết](archive/V2_TIMEOUT_FIX.md) |
| TIM-001 | Còn mở | SDreadinterval≈320µs, chưa<200µs; không quy hết cho dây/bo trắng nếu chưa đo nguồn jitter |
| SRC-001 | Đã phân loại ở02 | 93blockCOBSreject trướcREADY;0trongrun. Giữ raw, chưa xác định chính xác nguồn byteboot |
| CTRL-001 | Giới hạn thiết kế | ESP→PCpacket CRC; commandASCII PC→ESP chưaCRC hai chiều |
| META-001 | Giới hạn | Boot/source flags không phải UID/xác thực; config/session/boot phải khớp trước chuyển đơn vị |
| TIME-001 | Giới hạn | t_read là read-begin, sensor counter chưa chứng minh ADCtimestamp hay đồng bộ8node |
| CAL-001 | Chưa làm | Accel scale/misalignment/temp chưa hiệu chuẩn đầy đủ; bias theo phiên không loại hết drift |
| AHRS-001 | Chưa làm | EKF offline chưa triển khai, yaw sáu trục chưa chuẩn tuyệt đối |
| HW-001 | Chưa làm | 8SPI/CS/pinout thật chưa có; không dùng1I²C thành8node giả |
| GEO-001 | Giới hạn | Curve cần khoảng cách/hướnggá/heading chung; spline đẹp hoặcKalman không tự bù xôdịch da/gá |
| DATA-001 | Giới hạn bằng chứng | Bias/verify chỉ logsummaryCRC, không có raw hai đoạn để tính lại fit/SD |

Không nới gate để ép PASS. Không làm lại phép đo cũ chỉ vì một issue chưa liên quan bài đó.
B4.5sẽkiểm khả năng báo lỗi/giữ file khi dừng/reset/mấtluồng, chưa được đánh dấu đạt.
