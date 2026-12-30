# B5.4 — góc X tự chọn 30/12/2026, lượt vật lý 1 (AUDITED; PARTIAL)

## Nguồn và thao tác
- Mốc mã replay: main `ddcc92771ef088845ce69ea7a5930b7e078156c1`; 7 file lõi (capture, workflow, MEKF, align, manual, layout, snapshot) khớp blob giữa workspace và Git. Raw 5 tệp do Tung gửi; không commit raw/CSV lớn; không ghi đè.
- Cấu hình 8 module CS [4,8,6,7,15,16,17,18], khoảng cách 7×64 mm, +Y sensor dọc +X chung, offset-only snapshot của workflow cal PASS. `same_physical_nodes_confirmed=false` trong file (CS4 mặc định; không suy thêm xác nhận gá).
- Mốc 1: 0° nhập, cửa sổ MCU 229,043800–235,043800 s. Mốc 2: +11,7° nhập, 307,328707–313,328707 s. Sau audit Tung xác nhận đọc 11,7° từ thước chia 1°, nâng cạnh PHẢI khi nhìn từ N0 về N7. Quy ước tay phải +X=N0→N7, +Z lên: cạnh phải là −Y, nâng cạnh phải tạo roll −X. Do đó đối chứng chẩn đoán dùng −11,7° theo thao tác được xác nhận, **giữ nguyên file marker +11,7° và điểm chấm gốc**. Không đổi dấu từ kết quả IMU. Độ chia 1°; 11,7° là giá trị người đo đọc/ước lượng, không xác nhận độ chính xác 0,1°; bất định tổng thể vẫn null, không gán 0,5° cho toàn bộ phép đo.
- Hash nguồn:
  - `serial.bin`: `52b990b496780b27dd71351197cee28285abc520c7e61bcdce17497082edea1d`
  - `samples.csv`: `f370cdf77f6b1aed824c54794612ce1d51ebe5b0320e40eb021dfaaa6a664fe3`
  - `report.json`: `fd237a41fec46198745acbf435a5369b82921b8eec3cf29d0b78a397c923694a`
  - `manual_angles.json`: `84bd898e0051a89e9c4ba0e8e911b48d015b2385b0d487fd20ea703a219da3c5`
  - `workflow.json`: `5463bc541ddc0737f3686bb804bff629be8e42ff5e0cc2ea6dfb931e8b323e49`

## Kiểm transport và replay
- Binary giải mã lại, CRC/sequence, CSV/report và raw/marker hash khớp. 336.533 lượt / 420,001661 s, 8/8 node có raw; tốc độ 98,974–101,545 lượt/s/node, p95 gap max 11,290 ms, max gap 13,387 ms, zero-counter/rail gates PASS. Đây là transport sau sửa dây; không khẳng định chứng minh nguyên nhân lỗi init trước đó. Chưa đo DMM mới.
- Workflow replay **PASS** đủ 13 gate; gyro FIT+VERIFY 8/8, residual lớn nhất 0,035770°/s (≤0,05); heading drift trong pha VERIFY 60s lớn nhất 0,138329°, heading tương đối, không bảo đảm yaw tuyệt đối.
- 11.097/11.097 frame đường cong hợp lệ, 38,266 Hz replay; max gap 31 ms. SLERP delay15ms, bracket max13,387ms và source age max27,665ms; raw read spread ≤5ms không đạt (max raw spread 12,294 ms). Không suy ra ADC sync, live GUI ≥20Hz hoặc p95 latency.
- Mốc tĩnh 0° đủ QC 8/8, 231 frame; mốc nghiêng chỉ 6/8 node đạt stillness dù có 231 frame: N5 gyro SD cực đại 0,167178°/s, N7 0,299045°/s, vượt gate 0,15. **Mốc nghiêng bị loại khỏi số liệu accuracy chính thức**; không hạ ngưỡng, không bỏ node để PASS. Không có mốc trở về phẳng cuối được đánh dấu.
- Official angle_comparison: PILOT_COMPARISON, 1/2 eligible, chỉ mốc 0°. MEKF RMSE 1,725051°, max 3,791431°; CF RMSE 1,727401°, max 3,795169°. Không phải S09 PASS hay RMSE cả phiên. Hash kết quả replay workflow `924c38f6d73dbc761256f49ec8c6b2e94942844eb741666379d1b1de547474fc`; angle_comparison `bd1eec89a9382fda4bafa9b563e96e00d5c1c78e38bfb417bbcdc760ffdabff5`.

## Góc MEKF từng node

| Node | Mốc 0° (đủ QC) | Mốc nghiêng −11,7° (không đủ QC toàn mốc) | Lỗi chẩn đoán mốc nghiêng | Δ từ mốc 0° | Stillness mốc nghiêng |
|---|---:|---:|---:|---:|---|
| N0 | -1.739° | -14.666° | -2.966° | -12.927° | PASS |
| N1 | -0.318° | -13.195° | -1.495° | -12.877° | PASS |
| N2 | +0.039° | -13.535° | -1.835° | -13.575° | PASS |
| N3 | +0.904° | -12.588° | -0.888° | -13.492° | PASS |
| N4 | -1.892° | -16.432° | -4.732° | -14.541° | PASS |
| N5 | -0.436° | -14.632° | -2.932° | -14.196° | FAIL |
| N6 | -3.791° | -17.570° | -5.870° | -13.778° | PASS |
| N7 | -1.311° | -15.670° | -3.970° | -14.359° | FAIL |

CHẨN ĐOÁN, KHÔNG CHẤM: trung bình MEKF mốc phẳng −1,068031°; trung bình mốc nghiêng −14,786101°, Δ trung bình −13,718070°. Với dấu được Tung xác nhận, sai khác mốc nghiêng trung bình −3,086101°, RMSE chẩn đoán 3,471286°, max 5,869541° (N6); sai số Δ trung bình −2,018070°, RMSE Δ 2,100785°; delta không phải hiệu chuẩn hoặc thay accuracy tuyệt đối. CF gần như tương đương (RMSE chẩn đoán mốc nghiêng 3,474810°, RMSE Δ 2,102246°). Không thể chứng minh MEKF vượt CF từ lượt này. N6 mốc phẳng −3,791°, cần kiểm gắn/căn phẳng từng node, mô hình và offset còn dư; chưa khẳng định nguyên nhân. Thước/chuẩn gá và trục ngang chưa được chứng nhận; không suy sai số là do riêng lọc.

## Kế tiếp trước thử vật liệu mềm
- Mỗi trục: giữ rigid fixture, ghi 0° đầu, ≥3 góc thực ở mỗi chiều, 0° cuối; lặp cùng mức 2–3 lần và ghi lại góc độc lập; không ép đúng mốc danh nghĩa. Tách file theo chiều nếu muốn. 600s/phiên nếu cần thời gian (130s FIT/VERIFY, 470s còn lại). Cố định dây, không cầm thước/gá trong 10s giữ; chờ hết mốc. Chưa cần đo lại accel six-face, static60/endurance600 đã PASS nếu setup không đổi.
- Đo +X và −X bổ sung/đo lại mốc nghiêng −X không đủ QC; kiểm N6 trên mặt phẳng. Sau X thực hiện cả ±Y; N0 nâng → +Y, N7 nâng → −Y. Không tự zero IMU; chỉ dùng Δ để chẩn đoán. Cần ≥3 lượt độc lập cho repeat/remount, mức đọc theo thước 1° và ghi bất định dụng cụ/fixture. Pilot tùy góc không thay protocol S09 7 mốc/3 lượt, yêu cầu RMSE≤2°, max≤5°, uncertainty≤0,5° chưa chứng minh.
- Động: dịch từ 0 đến góc xác định và trở lại, chậm/nhanh, 3 lần lặp, ghi tham chiếu thời gian/góc độc lập (video nếu có đồng bộ); kiểm ổn định, thời gian hồi phục, cross-axis, gyro/acc gating. Manual chỉ chấm tĩnh, chưa có accuracy góc động.
- Dựng hình: dải đặt trên chuẩn cứng thẳng, C và S có tọa độ 8 node đo riêng N0 gốc, 3D chuẩn độc lập nếu có. Lặp 3 lần; S12 formal RMSE mặt phẳng ≤25 mm, uncertainty ≤5 mm. Không coi demo 3D đẹp là accuracy.
- Kỹ thuật còn mở: identity vật lý từng node, DMM nguồn dưới tải S02, raw S06 5ms (SLERP không sửa raw/ADC sync), live render/latency S13 (live trước FAIL GUI), kiểm 3 khởi động S14. Không cần lặp transport/bias vô cớ; chưa bắt buộc tất cả PASS để bắt đầu pilot vật mềm nhưng phải ghi giới hạn trước tuyên bố nghiệm thu.
- Không có phép thử mô mềm/người ở lượt này; không tuyên bố giá trị lâm sàng. Thay đổi mới chỉ bổ sung lời nhắc dấu góc CLI, không đổi firmware, filter, hệ số hay gate. 8 manual + 9 workflow host tests PASS sau sửa.
