# Lỗi và giới hạn hiện tại

| ID | Trạng thái | Nội dung / xử lý |
|---|---|---|
| FW-001 | Đã sửa trongV2 | V1uint64timeout sau1gói; dùng post-I/O time+guard, có regression. [Chi tiết](archive/V2_TIMEOUT_FIX.md) |
| TIM-001 | Còn mở | SDreadinterval≈319…320µs, chưa<200µs; không quy hết cho dây/bo trắng nếu chưa đo nguồn jitter |
| SRC-001 | Đã phân loại ở02 | 93blockCOBSreject trướcREADY;0trongrun. Giữ raw, chưa xác định chính xác nguồn byteboot |
| CTRL-001 | Giới hạn thiết kế | ESP→PCpacket CRC; commandASCII PC→ESP chưaCRC hai chiều |
| META-001 | Giới hạn | Boot/source flags không phải UID/xác thực; config/session/boot phải khớp trước chuyển đơn vị |
| TIME-001 | Giới hạn | t_read là read-begin, sensor counter chưa chứng minh ADCtimestamp hay đồng bộ8node |
| CAL-001 | Chưa làm | Accel scale/misalignment/temp chưa hiệu chuẩn đầy đủ; bias theo phiên không loại hết drift |
| AHRS-001 | Một phần | Complementary baseline offlineCRC đã có; EKF chưa có; liveCRCcapture/math đã kiểm, GUI user xác nhận, chưa latency/angletruth, yaw sáu trục chưa chuẩn tuyệt đối |
| HW-001 | Chưa làm | 8SPI/CS/pinout thật chưa có; không dùng1I²C thành8node giả |
| GEO-001 | Giới hạn | Curve cần khoảng cách/hướnggá/heading chung; spline đẹp hoặcKalman không tự bù xôdịch da/gá |
| DATA-001 | Giới hạn bằng chứng | Bias/verify chỉ logsummaryCRC, không có raw hai đoạn để tính lại fit/SD |
| CANCEL-001 | Giới hạn V2 đã thấy | Ctrl+C gửi STOP rồi đóng, không chờ run_end/ack. recovery_cancel_01 giữ271frame và98byteEOFfragment; chưa chứng minh firmwareIDLE. Không tính fragment thànhCRCfailuregóihoànchỉnh hoặc số đo |

Không nới gate để ép PASS. Không làm lại phép đo cũ chỉ vì một issue chưa liên quan bài đó.
B4.5.1 Ctrl+C đạt lưu prefix và báo cancelled. B4.5.2 reset đạt phát hiện boot mới,
không ghép CSV. 93 COBSreject của lượt reset nằm ở biên khởi động lại; không là
lỗiCRCtrongprefixđo. B4.5.3 mấtUSB đạt xử lýserialexception/lưu prefix,64byteEOFfragment;
B4.5.4 phiênmớisaucắmlại đã đạt; vẫn chưa xác nhận stale-timeout thực. ChuỗiPermissionError
không tự xác định vấnđềquyềnadmin/GitHub. Bốn tìnhhuống đãchọn đạt không thay
kiểm auto-reconnect/reliabilitydàihạn hoặc ADC/8SPI. Xem RUN_RECOVERY.md và TEST_LOG.md.


B4.6.1 chỉ nhận complete/duration với đủ4file và từ chối Python -O.
Normgate0,9…1,1g không chứng minh đứngyên; chưa có angletruth.
Không biến repeatability hoặc analytic/mockPASS thành accuracy thật.


B4.6.2 live_crc_01 đã kiểm đủ6file thật,GUI user xác nhận; chưa đo latencyGUI hoặc
độbềnWindows dài hạn. Không đổi nhịp100Hz thành20Hz vì dashboardrefresh20Hz.
Dừng sớm có thể để lại parserqueue chưa thànhCSV; kiểm partial_capture riêng.
Nguồn gốc thật vẫn cần đối chiếu thiết bị; nonsyntheticflag không là xác thực.


REVIEW-001 đã sửa: reviewer cũ không chấp nhận oldlabelpreOPEN và counter24bitwrap.
Chỉ cho phép oldlabel ởready/idle/info trướcOPEN; sauOPEN vẫn chặtsession.
Modulo chỉ cho sensorcounter, không dùng để che lỗi MCUtimestamp/boot/sequence.


B4.7 pipelinehướng đã có; source/calibrationready là khai báo, không xác thực.
5msreadskew/20msage là vídụengineering, chưa chốt bằng8SPIbench.
Bộ8MEASURED chưa có7khoảngcách/mount/headingthật nên chưa dựngcurve thật.
Giao diện đã kiểm bằng NodeVM và được người dùng xác nhận xem hết, hoạt động ổn;
chưa kiểm render tự động trong trình duyệt.
Chưa kiểm chứng 8 AHRS/SPI, EKF hoặc độ đúng góc/đường cong.
Hai summary khớp không thay việc kiểm toàn bộ bundle và hình học thực tế.

