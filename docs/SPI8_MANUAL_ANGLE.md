# Đo góc tĩnh tự chọn bằng thước đo góc — pilot SPI8 (28/12/2026)

**30/12 — công cụ chỉnh gá realtime (CODE/HOST, chưa thử live ESP32 mới).** `spi8_mount_live.py` dùng RUN8 CS4 hiện có, offset-only đã PASS, không MEKF/zero/FIT130s; gyro raw kiểm stillness 1,5s, bảng terminal nominal 4Hz, X/Y/tilt/dN0 và max pair tilt khi đủ 8 node tĩnh. Target mặc định 1° chỉ là mục tiêu thao tác, không phải acceptance. MOVE/STALE/GAP không coi là số tĩnh đạt; lưu raw/Mount CSV và metadata, Ctrl+C lưu session dừng sớm không transport PASS. 7 test mới và toàn bộ 213 tests PASS/0 skip (local host). Replay raw thật phiên 420s trước qua decoder callback báo N6 tilt≈4,08° (X−3,80°,Y−1,50°) và N5/N7 MOVE lúc t≈312,5s; raw/hash khớp, không phải đo sau sửa gá hay live mới. Gá/neo dây A/B vẫn chưa thực hiện; tắt điện trước khi chỉnh dây/PCB, dùng mặt tựa phẳng, giữ dây có độ chùng. Firmware/filter/offset không đổi. [Hướng dẫn](SPI8_MOUNT_LIVE.md).

**30/12 — cập nhật mục tiêu theo yêu cầu Tung; nguyên nhân nghiêng do dây/gá là USER-REPORTED, chưa kiểm chứng A/B.** Tung quan sát khi dải 8 node được cố định trên tấm phẳng cứng, dây nối kéo/đẩy module khiến từng mặt PCB không hoàn toàn đồng phẳng. Điều này có thể giải thích góc 0° lệch (N6 −3,791°) và rung N5/N7; chưa chứng minh là nguyên nhân duy nhất. Ưu tiên kiểm tra mặt PCB, cố định từng node và neo dây có độ chùng/giảm lực kéo, xác nhận lại thứ tự/hướng gá và 7 khoảng tâm node; đối chiếu lại mốc phẳng + nghiêng trước/sau với cùng góc thước. Không sửa raw, zero tùy tiện, thay offset/k/Q/R hay nới stillness để làm đẹp số. Giữ phiên cũ PARTIAL; chưa có raw sau sửa gá. Không tháo/chỉnh kết nối khi đang cấp nguồn. Khi đo tiếp, quay lại đúng gá cứng chuẩn và chụp/ghi phương án neo dây; lấy mốc 0° đầu/cuối để đối chiếu, không gán lại angle zero từ IMU. Xem [checklist](STATUS.md).

**Trạng thái: đã audit một phiên vật lý 420 s ngày 30/12; transport/replay PASS, 1/2 mốc đủ QC, chưa đạt đối chứng góc nghiêng.** [Bằng chứng](evidence/B5_4_ANGLE_X_MANUAL_01_REVIEW.md). Không thay firmware, mapping, hệ số hiệu chuẩn gia tốc, MEKF hoặc complementary filter. Không nạp lại nếu đang dùng `esp32s3_spi_eight_session` với N0 CS GPIO4. Giao thức RUN8 30–600s hiện có đủ để thu cả lúc chuyển tư thế và lúc đứng yên. Đây là kiểm chứng góc độc lập tại các mốc do người đo chọn, không phải xác nhận đầy đủ S09 ở 7 góc cố định.

## Chuẩn bị Windows

- Cả 8 module cố định trên một mặt cứng, thẳng, không uốn riêng từng node. Dùng chính bộ đã hiệu chuẩn, không đổi ID/hướng gá, CS4 giữ nguyên.
- Dùng file layout đã xác nhận (7 khoảng cách 64 mm, +Y sensor là hướng +X chung) và workflow.json hiệu chuẩn sáu mặt đã PASS. Không dùng file hiệu chuẩn mô phỏng. Khi pull nhánh kỹ thuật, chương trình tự đọc layout và snapshot offset rút gọn có hash của workflow nguồn đã kiểm (không đưa raw hoặc workflow gốc lên Git). Nếu bản ZIP có workflow gốc, chương trình ưu tiên file gốc. Có thể chỉ định lại bằng `--layout "đường-dẫn/layout.json" --accel-cal "đường-dẫn/workflow.json"` khi cần. Không dùng cấu hình nếu đã đổi module/ID/hướng gá.
- Thước góc độc lập: một cạnh theo mặt chuẩn nằm ngang, một cạnh theo gá; không ép hoặc dịch gá khi đọc góc. Ghi góc thực đọc trên thước (không tự gán 15/30/45°). Ghi độ chia và nếu biết thì thêm `--uncertainty-deg` với bất định đo ước lượng; không tự coi độ chia là bất định.
- Quy ước hệ chung: +X từ N0 đến N7, +Z lên, +Y theo hệ tay phải. Nhìn từ N0 về N7, nâng cạnh trái (+Y) để roll X dương, nâng phải để X âm. Xoay quanh Y: nâng đầu N0 (−X) là pitch Y dương; nâng N7 (+X) là Y âm. Nếu chưa chắc hướng, ghi chú cách kê và gửi ảnh gá; không đảo dấu theo số IMU.
- Đóng mọi Serial Monitor; cắm USB, kiểm tra COM. Tại thư mục gốc dự án:

```powershell
py -m pip install -r requirements_attitude.txt
py spi8_angle_manual.py run --axis x --port COM5 --seconds 420 --out data/angle_x_manual_01
```

Chỉ khi chưa nạp firmware session chuẩn mới cần upload đúng env thông qua PlatformIO; không chọn CS9 nếu N0 vẫn GPIO4.

## Thao tác

1. Đặt ngang (+Z lên) và cố định gá. Khi chạy, giữ yên đủ 130s: FIT gyro 5–65s, VERIFY 65–125s, chờ đến 130s. Không kê vật từ sớm.
2. Khi terminal hỏi mốc 1, vẫn để phẳng, đọc thước góc và nhập góc thực có dấu (trong ±3°). Không buộc là 0 nếu thước đọc khác.
3. Khi hỏi mốc tiếp, kê vật có chiều cao bất kỳ; đo góc bằng thước; nhập số có dấu, ví dụ `12.5` hoặc `-18`. Kê/đọc không có slot thời gian riêng, chỉ giới hạn tổng session. Không cần đọc L/H. **Chờ thông báo ĐÃ LƯU MỐC** rồi mới dời vật. Hệ thống lưu 10s giữ yên, chấm đoạn giữa t+2 đến t+8 theo timestamp MCU; các chuyển động khác vẫn được ghi raw nhưng không chấm sai số góc.
4. Khuyến nghị mốc phẳng, một góc âm, một góc dương, rồi mốc phẳng cuối; nếu còn thời gian có thể thêm các góc khác hay lặp một mức. Chỉ làm X trong phiên X. Không bắt buộc đạt đúng góc định trước. Khi xong nhập `done`, giữ nguyên và chờ `SAVED` (firmware chạy hết thời lượng). Không Ctrl+C để kết thúc hợp lệ.
5. Sau SAVED, nén toàn bộ `data/angle_x_manual_01` gửi lại. File bắt buộc: serial.bin, samples.csv, report.json, workflow.json, manual_angles.json. Không sửa marker hay raw sau đo. Có thể gửi thêm ảnh thước/gá và độ chia thước. Khi chạy lại đặt tên thư mục mới, không ghi đè.
6. Khi X đã hoàn thành/kiểm lại, dùng `--axis y` và thư mục khác cho Y; không cần đổi firmware.

## Phân tích (agent; người đo không bắt buộc tự chạy)

```powershell
py spi8_angle_manual.py replay --source data/angle_x_manual_01 --out data/angle_x_manual_01_replay
```

Replay kiểm hash ba file raw, giải mã UART lại và so CSV/report, xác nhận marker hash, kiểm FIT/VERIFY, duy trì MEKF/CF liên tục, SLERP trên thời điểm đọc MCU chung. Mỗi mốc tĩnh chấm sáu giây giữa, kiểm số mẫu ≥570/node và span ≥5,8 s, gap ≤25 ms, norm gia tốc/dao động và gyro residual (heuristic pilot; không chứng minh tuyệt đối bất động). So sánh góc Euler trục được chọn của từng node với **góc thước đã nhập**, sai số có dấu/ RMSE/ max; giữ cả kết quả MEKF và CF. Không ép giá trị 0 hoặc fit theo các góc tham chiếu. Không đổi hệ số k. Xuất `angle_comparison.csv` và `angle_comparison.json`. Trạng thái PILOT_COMPARISON là có mốc đủ QC để đối chứng, không phải PASS độ chính xác hoặc S09 chính thức. Bất định thước chưa rõ giữ null. Mốc rung/thiếu raw không đưa vào RMSE. Không dùng lệnh fixed-angle score/summary cho manual.

## Phạm vi kiểm tra

203 bài host PASS trước khi bổ sung guard loại manual khỏi score/summary fixed; sau guard 16 bài targeted PASS (7 manual, 9 workflow, bao gồm kiểm offset snapshot không đổi). Replay host 190s với dữ liệu tổng hợp tĩnh độc lập với dữ liệu đo thật: transport/processing PASS, 3/3 cửa sổ đủ QC. Chỉ kiểm logic/host, không phải góc thật. Không có dữ liệu đo thước mới, chưa kết luận độ chính xác, không gán tiêu chuẩn xác nhận. Firmware không đổi / không build hoặc nạp trong lượt này.

## Lộ trình sau phiên 30/12 (trước thử vật liệu mềm)

- User xác nhận nâng cạnh phải nhìn N0→N7 là −X theo trục chung; không gọi dấu theo tên cạnh được kê. Lệnh đã in quy ước này ở đầu và trong prompt. Nghiêng −11,7° ở phiên nhận sai dấu và không đủ QC N5/N7, không chấm accuracy. Kiểm căn gá N6 khi phẳng, dây không kéo dải, chờ gá ổn định rồi nhập; không đổi offset/zero IMU để làm đẹp số.
- Đo lại −X và đo +X nhiều mức thật, 0° đầu/cuối. Có thể dùng 600 s nếu thời gian kê hạn chế (470 s sau 130 s). Y thực hiện tương tự. Ví dụ:

```powershell
git pull
py spi8_angle_manual.py run --axis x --port COM5 --seconds 600 --out data/angle_x_neg_02
py spi8_angle_manual.py run --axis x --port COM5 --seconds 600 --out data/angle_x_pos_01
py spi8_angle_manual.py run --axis y --port COM5 --seconds 600 --out data/angle_y_neg_01
py spi8_angle_manual.py run --axis y --port COM5 --seconds 600 --out data/angle_y_pos_01
```

Mỗi phiên ghi 0° đầu, ít nhất 3 mức góc thực có dấu khác nhau theo chiều đang đo, 0° cuối; không bắt buộc 15/30/45°. Tên thư mục mới nếu đã tồn tại. Đọc độ chia/tổng bất định của chuẩn, không tự gán. Lặp mức góc và tháo/lắp lại độc lập ≥3 lượt để đánh giá repeatability. Lưu/gửi đủ 5 tệp. Không phải thực hiện toàn bộ trong một lần.

- Động trên gá cứng: chuyển 0↔góc đã đo chậm/nhanh, lặp 3 lần; nếu có video/timestamp tham chiếu độc lập thì kiểm đáp ứng/độ trễ/cross-axis. Manual chỉ chấm các mốc tĩnh; không gán ground truth cho lúc di chuyển.
- Shape: dải trên chuẩn cứng thẳng/C/S, đo riêng tọa độ 8 node với N0 gốc và cùng trục; xem S12, 3 lượt độc lập; 3D có chuẩn tọa độ riêng nếu muốn đánh giá định lượng. Live/render/latency, identity vật lý, DMM nguồn và restart còn mở; raw+SLERP không đồng nghĩa ADC sync. Sau baseline mới test mô mềm nhiều độ đàn hồi. Xem chi tiết trong evidence trên.
