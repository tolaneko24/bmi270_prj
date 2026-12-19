# B5.2.2 — đối chiếu UART TX buffer 2048 trên tám BMI270

Ngày đối chiếu20/12/2026. Nguồn spi8_txbuf_01.zip (raw gốc ngoài Git).
Kết luận: **đạt transport/timing pilot 30 s trên bo trắng, chốt bước tối ưu UART**.
Chưa là nghiệm thu60 s/10 phút, dây cuối, ADC completeness hoặc sampling sync.

ZIP SHA256: df90cca543ef7021edc58cae56c4289164697c9bed84abd6157060f721810ff1

## Đối chiếu độc lập

Giải mã toàn bộ COBS, CRC32/header/nonce/packetseq, START/END, batch length;
kiểm từng node readseq/timestamp, so từng số nguyên CSV với binary. Tính lại
QC và28 metric; report khớp (số thực dung sai1e-12 nếu cần).
2.960 packet=START+2.930 batch+28 PROFILE+END,24.038record trong30,000663 s.
Không lỗi CRC/sequence, không rail, không delta counter 0.

| Tệp | Byte | SHA256 |
|---|---:|---|
| serial.bin | 561214 | f6fbbfb49a691925fb03527e50f5150421128c66cf3158d8c2ac7d1a176dbe1b |
| samples.csv | 1121350 | d9f5380c367c7845b80d75876ccee1afd96b09d605c73d4f750bcaedd86bd74e |
| report.json | 9246 | afda5acdd82f24aab9b5193dd859a58e6ffad1dce42c98b50cd240114446fbde |

## Trước/sau

| Chỉ số | Timing trước | TX buffer 2048 |
|---|---:|---:|
| Records |22.018|24.038|
| Nhịp đọc/node |90,97–93,41/s|98,97–101,54/s|
| Gap lớn nhất |26ms|13,297 ms|
| Gap >15ms |có|0 trên cả tám|
| Mean Serial.write |5,395 ms|0,042672ms|
| Max Serial.write |9,417ms|0,050ms|
| Tổng Serial.write |13,914815s|0,125030 s|
| Serial.write/window |46,37%|0,417%|
| Mean/max scan |3,009/17,019ms|0,845/2,491ms|

Mean thời gian gọi UART giảm99,21%; tổng số record tăng9,17% ở hai phiên.
Đây là đối chứng thực nghiệm một cặp, không phải ước lượng phân bố độ lặp lại.
Baud/ODR/SPI và QC theo mã tham chiếu giữ nguyên; chưa có hash binary của bo.
Kết quả hỗ trợ kết luận chờ gửiUART là nguyên nhân quan trọng của gap cũ,
không chứng minh không còn giới hạn khác trong mọi cấu hình.

Trong lượt 30 s này, số95–105 reads/s và p95 gap≤15ms/max≤25ms đều được đáp ứng;
spec nêu phép nghiệm thu60 s nên chưa tự tick đã hoàn tất cả phép nghiệm thu.
Không dùng std/gap hoặc UART wall-time để công bố đồng bộ ADC hoặc latency render.
TXbuffer không tăngbaud; bản ghi đếnPC có thể nằm trong hàng đợi, chưa đo latency.

## Phần còn mở và bước kế

Giữ bảnTXbuffer làm mốc. Không tăngbaud/đổiINT1/bỏdelay vì kết quả hiện tại.
Tách module lên tám đế/dải mô hình; cùng firmware kiểm lại init/nguồn/nhịp/lỗi
với dây cuối. Đo bảy khoảng cách, chốt nhãn/vị trí/trục trước bias/căn hướng.
Kiểm nguồn tại module xa nhất trong run vẫn chưa có trị số; chạy dài10 phút
và nghiệm thu60 s vẫn cần công cụ/thời lượng phù hợp (logger hiện tại cố định30 s).
Không hướng dẫn --seconds khi mã chưa hỗ trợ. N5 norm≈0,98479g còn mở cho
đánh giá offset/scale, không tự kết luận sensor hỏng hoặc tự épnorm 1 g.
Chưa có8SPIEKF/livecurve, accuracygóc/shape hoặc dữ liệu trên người.

Lượt này chỉ audit và bàn giao phần cứng; không thay firmware/algorithm/QC,
không chạy lại test phần mềm vì không có mã đổi.
