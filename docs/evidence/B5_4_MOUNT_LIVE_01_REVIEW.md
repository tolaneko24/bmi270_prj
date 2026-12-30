# B5.4 — Mount-live 30/12/2026: dữ liệu thật sau xử lý kết nối

**AUDITED / DIAGNOSTIC, OPERATOR_STOP.** Không phải nghiệm thu transport 600 s, S09 angle accuracy, hay PASS cơ khí toàn hệ. Tham chiếu code main `81374393e1f72add24349d7255597d4f0fd63a68` (blob capture_spi_eight, spi8_mount_live, spi8_angle_manual và spi8_accel_cal đối chiếu local/remote trùng). Firmware session RUN8, CS N0..N7 = 4,8,6,7,15,16,17,18 (đọc từ START). Không sửa firmware/offset/Q/R hoặc raw trong lượt này.

## Bối cảnh và nguồn
Tung báo trước đó N0 lỗi khởi tạo do dây lỏng (USER-REPORTED; JSON dán vào chat của RUN8 và MOUNT8 N0 có init_failed,node=0, không thu mẫu). Chưa xác định dây cụ thể; không suy GPIO4 hỏng. Phiên mới nhận đủ 5 tệp sau khi sử dụng mount-live. Không có ảnh/số đo mới về độ ngang của bàn/gá, khoảng cách thực, phương pháp neo dây hoặc thử kéo có kiểm soát; chưa xác nhận hoàn thiện khung mới. Không giả định đây là cặp A/B cùng mặt chuẩn. Layout ghi 7 khoảng 64 mm, tangent +Y cả 8; chỉ là metadata.

Tệp gốc người dùng tải lên (giữ bất biến, không đưa raw lớn lên Git):
| Tệp | SHA-256 |
|---|---|
| serial(9).bin | e447a43be0a794d7e078056f3a47f2d612a22e0205b82a66f497133bbe0213cb |
| samples(20261230-051743).csv | 2d8436fb470d531cd4049518e7aa7bf1601effb5048db9b0c1f2ec5dff690489 |
| report(20261230-051741).json | cd2219469df658f084f6d8cdb5800334f9e1843471282fbf6eec88045a0a3cfe |
| mount_live.json | 96351005c2e7e5c4de9a1e688464a23f7259893c4bc2679ed21bfbd45421f661 |
| mount_angles.csv | 71ab99f832b04a8e759a9c7adf4c4e73bf2efd806f13ff5c868d4e2250a72a6d |

3 hash raw khớp metadata; nguồn cal 39210348f010cf9ae99259a8f851bd01653580fd46807760bbf15d4aea0acc89 và snapshot 15e21f45ddc49c0ecddf9022485a116d620af23834c45f4d86acc5dd8ed5e97d đối chiếu đúng. Accel offset-only 6 mặt đã PASS; gyro raw chỉ kiểm stillness, không MEKF/fit session/zero/k.

## Audit raw
- 8.776 packet hoàn chỉnh (START + BATCH, không END), 71.287 records, t MCU cuối 88,970515 s; còn 1 byte COBS chưa hoàn tất khi dừng. Kiểm CRC/nonce/sequence toàn bộ gói hoàn chỉnh; từng node read_seq tăng liên tục, timestamp đúng START và tăng. Từng dòng decode trùng CSV; thống kê summarize khớp report. Không suy ADC completeness/synchrony.
- N0 9.020 mẫu, 101,376 reads/s; 8/8 có dữ liệu, 98,970–101,539 reads/s/node; max gap toàn hệ 13,298 ms; 0 gap >15 ms, 0 saturated rows, 0 zero sensor counter delta. N0 phục hồi đọc trong đoạn này, chưa chứng minh dây lỗi được sửa dứt điểm.
- Requested 600 s, raw failed/error cancelled by operator, mount_live OPERATOR_STOP; không END nên transport_integrity false. Không nâng thành PASS.
- 341 nhóm 8 hàng CSV (5 chưa có MCU timestamp, 336 có timestamp); metadata displayed_frames=348 (bộ đếm có thể tính các lượt render trước khi thư mục CSV tồn tại). Trạng thái trên các hàng CSV: LEVEL 1692, MOVE 829, ADJUST 127, WAIT 80. Không phát hiện chênh lệch khi tái tính số mẫu, X/Y/tilt/norm/gyro SD/trạng thái MOVE/LEVEL/ADJUST và dN0 có giá trị tại đúng MCU timestamp/cửa sổ 1,5 s từ raw. Không tái tạo host timing/stale hoặc kiểm render latency vật lý.

## Đoạn ổn định cuối phiên
14 bảng liên tục, từ 85,269890 đến 88,709225 s (3,439335 s); 8/8 LEVEL, tiêu chí thao tác tilt ≤1°, không phải nghiệm thu sai số. Mean của 14 cửa sổ chồng lấn, không coi là 14 lượt thử độc lập.

| Node | Mean X (°) | Mean Y (°) | Mean tilt (°) | Mean dN0 (°) | Max tilt (°) | Max gyro SD (°/s) |
|---|---:|---:|---:|---:|---:|---:|
| N0 | 0,2474 | 0,1240 | 0,2767 | 0,0000 | 0,2806 | 0,0531 |
| N1 | -0,1502 | 0,4517 | 0,4760 | 0,5153 | 0,4820 | 0,0471 |
| N2 | -0,1015 | -0,5195 | 0,5293 | 0,7320 | 0,5361 | 0,0460 |
| N3 | 0,3724 | 0,1838 | 0,4153 | 0,1386 | 0,4195 | 0,0493 |
| N4 | -0,3843 | 0,5612 | 0,6802 | 0,7683 | 0,6882 | 0,0481 |
| N5 | -0,2373 | 0,3334 | 0,4093 | 0,5281 | 0,4130 | 0,0585 |
| N6 | -0,2415 | -0,1299 | 0,2743 | 0,5509 | 0,2800 | 0,0537 |
| N7 | -0,1444 | 0,2445 | 0,2839 | 0,4099 | 0,2890 | 0,1402 |

Tại bảng cuối max separation vectơ trọng lực giữa N2/N4 = 1,1190° (không phải full relative rotation). N7 MOVE ở 6 bảng 83,679805–85,009028 s do screening chưa tĩnh; không coi cả phiên là stationary. Trong 10 s cuối, 38 bảng, N7 tĩnh 32/38; 7 node còn lại tĩnh 38/38; không có bằng chứng nguyên nhân của MOVE. Max pair ở các bảng đủ tĩnh 10 s cuối 1,1283° N2/N4.

So với replay mốc phẳng lịch sử (N6 tilt≈4,08°, max pair≈4,93°) số mới nhỏ hơn, nhưng khác phiên và chưa có đối chứng cùng mặt ngang/nguyên điều kiện gá. Không coi mức giảm này là định lượng hiệu quả chỉnh gá, không tách hoàn toàn accel residual offset/slope/mounting, không suy yaw. Đoạn cuối chỉ đủ kết luận công cụ đã thu và hiển thị 8 node thật với độ nghiêng biểu kiến nhỏ theo mục tiêu.

## Bước kế
Giữ nguyên dây/mapping, tắt nguồn trước khi chỉnh cơ khí; xác nhận gá mới và 7 khoảng tâm, thử giữ yên 60 s đủ phiên (không thao tác dây) trên mặt chuẩn, kiểm N7 và N0 qua 3 lần khởi động độc lập. Nếu còn muốn đánh giá tác động dây, thực hiện A/B tư thế cùng tham chiếu và tải cáp có kiểm soát; chấm riêng. Khi cấu hình vật lý ổn định, tiếp tục kiểm chứng ±X/±Y dùng spi8_angle_manual (0° đầu/cuối, nhiều góc tự chọn, 130s FIT/VERIFY, giữ 10s/mốc). Không đánh dấu mục cơ khí hoàn thành khi chưa đo khoảng cách, neo dây và lặp. Không thay kết quả góc X PARTIAL trước đó. 
