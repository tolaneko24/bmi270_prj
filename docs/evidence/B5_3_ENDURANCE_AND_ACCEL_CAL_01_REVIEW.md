# 27/12 — endurance600 và accel-cal_01 (dải cuối, kiểm từ binary)

## Kết quả thực nghiệm

Replayed binary → CSV/report khớp SHA/bytes (report numeric norm tolerance đã quy định); analysis trùng workflow gốc. 8 BMI270 SPI, ODR 100 Hz, ±4g/±500°/s, baud 250000. Không suy ra ADC sync.

| Bài | Duration (s) | Lượt đọc | Read rate/node (Hz) | Max p95 gap (ms) | Max gap (ms) | Verdict |
|---|---:|---:|---:|---:|---:|---|
| Endurance | 600.000663 | 480763 | 98.975–101.545 | 11.289 | 13.481 | PASS transport/timing |
| Accel-cal | 365.000648 | 292460 | 98.974–101.544 | 11.289 | 13.386 | PASS transport, FAIL calibration |

CRC/sequence/count, không rail/zero counter, các gate transport đều PASS. Endurance không có số DMM mới; 3,319 V là giá trị harness30. Endurance raw group full 52778, p95 8,902 ms, max 10,013 ms; cal 32087, p95 8,903 ms, max 10,007 ms. Vẫn chưa pass raw 5 ms.

| Node | Endurance lượt | Endurance rate | Cal lượt |
|---|---:|---:|---:|
| N0 | 60827 | 101.378 | 37003 |
| N1 | 59447 | 99.078 | 36163 |
| N2 | 60237 | 100.394 | 36644 |
| N3 | 59731 | 99.550 | 36336 |
| N4 | 59385 | 98.975 | 36126 |
| N5 | 59888 | 99.813 | 36432 |
| N6 | 60326 | 100.543 | 36698 |
| N7 | 60922 | 101.545 | 37058 |

## Vì sao phép cal FAIL?

Ngưỡng gyro std mỗi trục ≤0,15°/s, accel std ≤0,015g, gyro deviation max ≤2°/s, accel deviation max ≤0,06g; hướng thành phần chính 0,85–1,15g và thành phần phụ ≤0,15g. Original SLOT 30s, lấy t17–29s của slot. Cả 8 node có cùng mẫu lỗi, không đủ cơ sở quy lỗi cảm biến.

| Phase | Face | Số node PASS | Số node đúng hướng | Max gyro std trên mọi node/trục (°/s) |
|---|---|---:|---:|---:|
| FIT | +X | 0 | 8 | 0.692 |
| FIT | −X | 0 | 8 | 11.841 |
| FIT | +Y | 8 | 8 | 0.080 |
| FIT | −Y | 0 | 8 | 6.039 |
| FIT | +Z | 8 | 8 | 0.089 |
| FIT | −Z | 0 | 8 | 16.110 |
| VERIFY | +X | 0 | 0 | 19.313 |
| VERIFY | −X | 8 | 8 | 0.074 |
| VERIFY | +Y | 8 | 8 | 0.047 |
| VERIFY | −Y | 0 | 8 | 1.218 |
| VERIFY | +Z | 8 | 8 | 0.052 |
| VERIFY | −Z | 0 | 8 | 1.759 |

Ví dụ N0 FIT −X t52–54 s gyro norm peak 274,1°/s (đang xoay mạnh); FIT −Z t172–174 s accel mean [−0,16;0,46;−0,84]g rồi t174–176 s quay mạnh (peak120°/s). VERIFY +X t202–214 s mean [−0,503;0,474;0,221]g, lúc 202–204 s vẫn −X, 210–212 s gần +Y, chỉ t214–216 s tới +X. Đây là evidence chuyển tư thế lấn cửa sổ đo; một số mặt đúng hướng nhưng còn rung hoặc chỉnh góc trong cửa sổ. Không lấy lại cửa sổ khác sau khi xem để đánh dấu PASS; offset_g đều null, không dùng làm calibration.

Manual thay quy trình: ENTER khi kê xong, từng capture 30s (firmware hiện hỗ trợ tối thiểu30s), sử dụng cùng t17–29s và gate; 12 phiên FIT/VERIFY, fail một mặt lưu raw/report và retry riêng; final offset/VERIFY FAIL cho chọn face đo lại. Hash 36 file nguồn 12 mặt distinct. 7/7 kiểm host liên quan PASS, synthetic 12×30s binary/CSV/report replay PASS; phần capture/retry/provenance đã kiểm host; manual thực nghiệm chưa có. Không nhân bản giả dữ liệu hoặc thay ngưỡng. Tất cả mặt cần đảm bảo fixture đủ vuông góc và cứng. Không dùng offset từ cal fail.

## Raw provenance

| Original upload | Bytes | SHA-256 |
|---|---:|---|
| serial(3).bin | 11214014 | 3e36842861ab92293542eb68f37c71f79be09269cf5ec78c6538378779aef640 |
| samples(20261227-032701).csv | 24353423 | 341afa56b87689c9eeaffac035a59b526c00ff3ec0723b8ef04d605b705a4ae4 |
| report(20261227-032701).json | 4250 | 8a121f765d6543778f3a28ca01d00f5af831e225f08f23d244f9d5e1d4b9a928 |
| workflow(2).json | 3334 | 68b90cd1b5b2450fb55e6d3832b41e940dff8cfedde8be13f68f4e08013f754b |
| serial(4).bin | 6821824 | 60e24063feb9f3f75b30784f77dc29e4e7116ba6a405c603c271ce4ebf1d532d |
| samples(20261227-032712).csv | 15669342 | 3a469791cbc208cbb4f7a023040371239ddf9367419918b0707e3e94830b1208 |
| report(20261227-032707).json | 4249 | 5d196363353d88280f5a647328428dba28fa9b36aee2edde98544d2cd6716a54 |
| workflow(3).json | 99750 | d4a83aa36e7134e6bab09d399ca8daf2f1ac3deef52421b5108f5f2a6ca374de |

Tiếp tục theo Tung_23. Chưa có số liệu cal PASS, demo thật/góc/hình. Không làm lại endurance.
