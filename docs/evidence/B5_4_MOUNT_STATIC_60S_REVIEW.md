# B5.4 — mount-static 60 s (30/12/2026)

**AUDITED / TRANSPORT PASS; kiểm tra tilt ngắn hạn, chưa nghiệm thu gá hoặc sai số góc.** Phiên đo sau mount-live 89 s, theo yêu cầu giữ yên 60 s. Không có xác nhận riêng về mặt chuẩn ngang, ảnh/neo dây, 7 khoảng cách thực hoặc reboot độc lập. Layout metadata 7×64 mm, tangent +Y cả 8; CS4/8/6/7/15/16/17/18 xác nhận trong START. Code mount-live main 8137439, mốc audit trước 699b254; không thay code/firmware/filter/offset trong lượt này.

## Nguồn và đối chiếu
Tệp upload (giữ nguyên ở nguồn ngoài Git), SHA-256:
| Tệp | SHA-256 |
|---|---|
| serial(10).bin | c6505b58459facc0a9d437f9f2ba7b75e8bdbd12e16641492c024f6aad3aff24 |
| samples(20261230-052738).csv | cf1153eb302e59153d111053c06c261365f01ea9c6a4aab26de838a8ead2a2d4 |
| report(20261230-052737).json | 67a575de0fba50f221464a07e40aafd58f22722a4a9f04c34c54dfd7123adc3f |
| mount_live(1).json | ccf490e2838565d37f8ea4abd6ebf3cc235b61bae78a1cb4b66f797f3d28ae51 |
| mount_angles(1).csv | f0d7e06ee24e9dd553da804c1a6e079dd154378961da67fd427ee7f74363742f |

3 hash raw đúng manifest. Source cal 39210348f010cf9ae99259a8f851bd01653580fd46807760bbf15d4aea0acc89, snapshot 15e21f45ddc49c0ecddf9022485a116d620af23834c45f4d86acc5dd8ed5e97d đúng file đã kiểm. Decoder COBS/CRC, nonce, seq, START/END, read_seq, MCU timestamp, từng dòng CSV kiểm độc lập; tất cả thống kê summarize và gate khớp report. 5.925 packet, không byte dở, END duration 60,000650 s, 48.074 record, 98,973577–101,538966 reads/s/node. N0 6.083 records, 101,379189 reads/s, không lỗi khởi tạo trong phiên; max gap toàn hệ 13,289 ms, 0 gap >15 ms, 0 saturated, 0 zero sensor counter delta. 7/7 transport gate true, raw complete / mount COMPLETE. Không suy hoàn chỉnh ADC/đồng bộ thời điểm chuyển đổi, An toàn phần điện, hay S14 3 reboot.

## Tilt, stillness và hạn chế
Accel offset-only (không k, MEKF, fit gyro session hay zero góc); gyro raw để sàng lọc tĩnh. 232 nhóm CSV×8 node (5 bảng trước MCU time, tổng 10 bảng WAIT), metadata displayed_frames=239; render trước lúc tạo thư mục có thể không ghi CSV. Tổng hàng LEVEL 1757, WAIT 80, MOVE 19; không ADJUST/GAP/BAD/STALE/MISSING. 203/222 nhóm sau WAIT đủ cả 8 LEVEL. Tính lại tại MCU timestamp/window 1,5s từ raw: số mẫu, status MOVE/LEVEL, X/Y/tilt/norm/gyro SD và dN0 có giá trị khớp; không có audit thời gian hiển thị end-to-end.

Đoạn t≥5 s đến bảng cuối 59,973599 s = 208 bảng, 191 bảng cả 8 LEVEL. Bảy node N0–N6 LEVEL 208/208, N7 191/208. Tính mean và SD quần thể trên các cửa sổ chồng lấn đủ tĩnh; không coi là lượt đo độc lập hay độ chính xác.

| Node | Mean X (°) | Mean Y (°) | Mean tilt (°) | SD tilt (°) | Min tilt (°) | Max tilt (°) | mean dN0 (°) |
|---|---:|---:|---:|---:|---:|---:|---:|
| N0 | 0,3004 | 0,1044 | 0,3180 | 0,0166 | 0,2748 | 0,3449 | 0,0000 |
| N1 | -0,2595 | 0,5044 | 0,5673 | 0,0081 | 0,5475 | 0,5881 | 0,6881 |
| N2 | -0,1256 | -0,5319 | 0,5466 | 0,0050 | 0,5356 | 0,5592 | 0,7659 |
| N3 | 0,3426 | 0,1702 | 0,3826 | 0,0060 | 0,3646 | 0,3950 | 0,0789 |
| N4 | -0,3889 | 0,5707 | 0,6906 | 0,0049 | 0,6796 | 0,7036 | 0,8322 |
| N5 | -0,2346 | 0,3156 | 0,3933 | 0,0052 | 0,3788 | 0,4067 | 0,5752 |
| N6 | -0,2301 | -0,1545 | 0,2773 | 0,0102 | 0,2569 | 0,2957 | 0,5904 |
| N7 | -0,1455 | -0,0337 | 0,1498 | 0,0128 | 0,1260 | 0,1705 | 0,4659 |

Max pair N2/N4 = 1,146541° qua các bảng 8/8 tĩnh sau t5, bảng cuối 1,129416°. N7 có 19 MOVE toàn phiên (t4,610696–15,996834 s, không liên tục); kiểm lại từng cửa sổ chỉ fail gyroSDmax>0,15°/s, max 0,415800°/s, không fail norm/peak/mean screen khác. Không chẩn đoán nguyên nhân (rung cơ khí, chạm, dây hay nhiễu). Từ 16,260788 đến 59,973599 s (43,712811 s) 8/8 LEVEL liên tục. So sánh mean tilt t5–15 và t50–60 (lọc đủ stillness) thay đổi N0–N7 lần lượt -0,0436/+0,0222/+0,0043/-0,0072/-0,0048/-0,0035/+0,0093/+0,0302°; N7 cửa sổ đầu 25 mẫu bảng, các node khác 38; cửa sổ cuối 38 mỗi node. Không gọi đây là đánh giá drift dài hạn hoặc độ chính xác; không có góc truth độc lập.

## Việc tiếp
Đạt kiểm kết nối 60s sau lỗi N0 và có giai đoạn ổn định cuối; không cần lặp vô cớ cùng bài. Kiểm lại neo dây N7, xác nhận 7 khoảng và gá không biến dạng, mặt chuẩn/thước độc lập. Khi gá ổn định, bắt đầu lại ±X/±Y theo spi8_angle_manual.py (130s gyro FIT/VERIFY, 0° đầu/cuối, nhiều góc thật giữ 10s/mốc, không Ctrl+C; phiên -X trước). S14 3 reboot cần bằng chứng độc lập, A/B dây/neo và đánh giá sai số gá/geometry vẫn mở; đo trước khi tháo/lắp thay đổi và không chấm góc tại cửa sổ fail. Không thay raw/marker, bias, k, Q/R hoặc gate. Không có code mới nên giữ mốc 213/213 unit test host trước đó, không nói đã chạy lại trong lượt docs-only.
