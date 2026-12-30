# Kiểm tra mặt phẳng/gá 8 BMI270 trực tiếp — SPI8 mount-live

**30/12 — mount-static 60 s (AUDITED / TRANSPORT PASS):** 48.074 records/60,000650 s, 5.925 CRC/seq đúng, END đầy đủ, 7/7 gate PASS; N0 đọc 6.083 records, 8/8 98,97–101,54 Hz, max gap 13,289 ms, 0 gap >15 ms/saturation. Sau t5 mean tilt 0,150–0,691°, SD cửa sổ 0,005–0,017°, max tilt 0,704° N4; max pair N2/N4 1,147°. N7 19 MOVE t4,61–16,00 s do gyro SD>0,15°/s (max 0,416); từ 16,26–59,97 s cả 8 LEVEL liên tục. Offset-only, không MEKF/zero/k; ngưỡng thao tác, chưa accuracy hoặc nghiệm thu gá. Kiểm neo dây N7/7 khoảng chuẩn, tiếp tục ±X/Y; A/B và 3 reboot vẫn mở. Không đổi code/firmware. [Bằng chứng](evidence/B5_4_MOUNT_STATIC_60S_REVIEW.md).

**30/12 — mount-live thật (AUDITED / DIAGNOSTIC, OPERATOR_STOP):** 71.287 mẫu/88,970515 s; 8.776 gói hoàn chỉnh CRC/seq đúng, 1 byte COBS dở khi dừng, không END; 8/8 node 98,97–101,54 reads/s (N0 9.020 mẫu, hồi phục đọc); max gap 13,298 ms, 0 gap >15 ms/saturation. Raw failed do cancelled by operator, không transport PASS. 14 bảng cuối t=85,27–88,71 s đều 8/8 LEVEL; mean tilt 0,274–0,680°, max 0,688° N4; max pair ở bảng cuối 1,119° N2/N4. N7 MOVE tại ~83,68–85,01 s. Offset-only, không MEKF/zero/k; chưa có chuẩn ngang/ảnh gá/khoảng cách mới và A/B đồng điều kiện; chưa nghiệm thu cơ khí/góc/độ trễ. N0 init_failed trước đó, Tung báo dây lỏng; chưa xác định dây nào, không kết luận GPIO4 hỏng. Bước kế giữ yên 60 s trên mặt chuẩn, kiểm dây/7 khoảng, lặp 3 lần khởi động, sau đó ±X/Y. [Bằng chứng](evidence/B5_4_MOUNT_LIVE_01_REVIEW.md).

**30/12 — CODE/HOST ban đầu; đã có audit live thật ở trên.** Đây là dụng cụ chỉnh gá cơ khí, không phải phép hiệu chuẩn, MEKF, hay bài chấm sai số góc S09. Không đổi firmware, pinout, hệ số offset, hệ số k, noise/Q/R, hoặc các gate chính thức. Dùng firmware ESP32-S3 session RUN8 hiện tại, N0 CS GPIO4. Tái sử dụng offset-only đã PASS nếu vẫn cùng các module/ID; khai báo đúng hướng tangent của từng node. Không tự zero góc hoặc dùng điểm đầu để fit.

## Chạy tại gốc repo (Windows)

```powershell
git pull
py -m pip install -r requirements_attitude.txt
py spi8_mount_live.py --port COM5 --out data/mount_live_before_01
```

Đóng Serial Monitor khác. Chọn đúng COM nếu không phải COM5. Đặt gá trên mặt phẳng chuẩn nằm ngang đã kiểm bằng thước/thuỷ bình, +Z lên; không mặc định bàn phẳng là bàn ngang. Chương trình tự gửi RUN8 600s, đọc và kiểm CRC/sequence, hiển thị sau khi cửa sổ khoảng 1,5s đủ mẫu. Không chờ FIT/VERIFY 130s vì chỉ dùng vectơ gia tốc đã trừ offset; gyro raw dùng để kiểm độ tĩnh, chưa bù session bias. Bảng làm mới mặc định 4 lần/s (nhịp yêu cầu, chưa đo live actual rendering/latency); vẫn thu raw ~100 lượt/s/node. Cửa sổ 1,5s để ổn định số nên phản hồi không tức thời.

Có thể dùng `--seconds 180` (30–600 giây), `--window 2` (0,5–5s), `--refresh-hz 2` (1–10 Hz), `--target-deg 1` (0,1–10°, mục tiêu chỉnh gá tự chọn, mặc định 1°), hoặc `--plain` nếu terminal không hỗ trợ làm mới ANSI. Dùng tên thư mục mới cho mỗi phiên, không ghi đè raw.

## Đọc bảng

- **X (deg):** roll quanh X chung từ N0 đến N7. Nhìn từ N0 về N7, nâng trái là dương, nâng phải là âm.
- **Y (deg):** pitch quanh Y chung. Nâng đầu N0 là dương, N7 là âm.
- **TILT(deg):** góc lệch của pháp tuyến so với phương +Z khi tĩnh, luôn không âm. Phụ thuộc mặt chuẩn ngang; không đo yaw.
- **dN0(deg):** khoảng cách góc giữa hai vectơ trọng lực trong trục gá chung đã khai báo, của node đó và N0. Chỉ xuất nếu cả hai đủ QC; không phải góc xoay 3D tuyệt đối. N0 là mốc so sánh, chưa mặc định N0 đúng 0. Lech tilt lon nhat giua cap node tính khi đủ 8 node ổn định.
- **GYRO SD:** độ lệch chuẩn lớn nhất của 3 trục gyro trong cửa sổ (°/s), không phải sai số góc. LEVEL: tĩnh và tilt ≤ mục tiêu; ADJUST: tĩnh nhưng tilt vượt mục tiêu; MOVE: số góc chỉ để tham khảo trong khi chưa đủ tĩnh. WAIT/MISSING/STALE/GAP/BAD: thiếu dữ liệu đáng tin, không dùng để chỉnh số. Giá trị 2 chữ số thập phân chỉ là độ phân giải hiển thị, không phải độ chính xác thực.
- Heuristic short-window: ≥80% của 80Hz×window, span ≥80% window, gap ≤50ms, không rail, norm trung bình gần 1g (±0,05g), std norm ≤0,01g, max độ lệch vector acc ≤0,05g, gyro std max ≤0,15°/s, peak lệch gyro ≤2°/s, norm mean gyro raw ≤3°/s (loose guard không fit bias). Không chứng minh tuyệt đối tĩnh/góc đúng khi có gia tốc động. Mất dữ liệu node theo MCU >0,1s hoặc host >0,5s không giữ lại góc cũ; không đo được độ trễ end-to-end bằng thời điểm nhận host.

## Quy trình chỉnh cơ khí trước/sau

1. Ghi `mount_live_before_01` khi gá đặt phẳng và không tác động, chờ các node ổn định. Hãy để cửa sổ đọc vài giây. N0 chưa chắc phẳng nên xem cả tilt tuyệt đối và dN0.
2. Xem node nào lệch nhất; kiểm PCB có bị dây kéo nghiêng ở đầu nối hay không. Tắt nguồn USB trước khi chỉnh dây, tháo/đặt lại module hoặc thay kết nối. Gá cơ khí dự kiến có mặt tựa phẳng cho từng PCB, chốt/kẹp hoặc vít lỗ PCB nếu thiết kế module cho phép, không tỳ lên chip hoặc làm chập chân. Neo dây vào khung bằng điểm giữ riêng, để độ chùng ở đầu nối; không dùng dây dẫn làm phần chịu tải/giữ PCB. Không ép board để đạt số đẹp.
3. Gắn lại và cấp nguồn, chạy phiên mới:
```powershell
py spi8_mount_live.py --port COM5 --out data/mount_live_after_01
```
4. So sánh trước/sau tại cùng mặt chuẩn. Mục tiêu thao tác mặc định là tilt từng node ≤1° và độ lệch tương đối nhỏ; đây không phải ngưỡng nghiệm thu chính thức hoặc chứng minh cơ khí đúng. Nếu toàn bộ node nghiêng cùng chiều, kiểm độ ngang của bàn/gá trước. Nếu một node lệch, xem lại mặt tựa/neo dây, đúng ID và tangent. Kiểm lại 7 khoảng tâm node khi đổi khung; nếu hướng/ID/module thay đổi thì cập nhật layout và hiệu chuẩn xác minh tương ứng. Không tự thay offset từ kết quả xem live.
5. Ctrl+C dừng và lưu nếu xong sớm hoặc đợi hết 600s. Khi Ctrl+C, report transport có thể ghi cancelled by operator/failed do không thu hết session; mount_live.json ghi OPERATOR_STOP, **không tính là transport PASS**. Gửi hai thư mục mount_live_before_01 và mount_live_after_01 để audit, gồm serial.bin, samples.csv, report.json, mount_angles.csv và mount_live.json nếu đã có dữ liệu hiển thị. Giữ raw nguyên vẹn. Sau sửa gá mới chạy lại phiên ±X/±Y có thước tham chiếu và FIT/VERIFY như quy trình cũ.

## Kiểm trên host

- 7 test mới: dấu theo 4 hướng tangent, offset và không tự zero, relative tilt/target, mất/stale, motion/saturation, gap/thiếu mẫu, callback decoder thật bằng wire tổng hợp 30s. 213/213 unit tests toàn bộ PASS, 0 skip (lượt local host sau thêm tool).
- Đọc lại raw thật **phiên 30/12 đã audit** (336.533 samples/420s) qua capture/decoder callback, CRC/sequence, report và hash raw/CSV khớp. Snapshot cửa sổ 1,5s tại t≈234,5s (mốc phẳng) cho N6 X≈−3,80°, Y≈−1,50°, tilt≈4,08°; max góc giữa cặp vectơ trọng lực ≈4,93°. Tại t≈312,5s, N5/N7 báo MOVE (gyro SD max≈0,203/0,309°/s), không hiện dN0 cho hai node này. Đây là **recorded replay**, không phải kết quả đo lại sau sửa gá, không chứng minh hardware live, độ chính xác tuyệt đối hay 20Hz GUI. Mọi thực nghiệm A/B cơ khí còn chưa thực hiện.
