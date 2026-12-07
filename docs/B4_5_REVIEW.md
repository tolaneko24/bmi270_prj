# Review B4.5 trước khi gộp vào main

## Tiêu đề đề xuất

docs: record one-node recovery checks and reproducible evidence review

## Mô tả đề xuất

Khi một phiên đo bị dừng, ESP32 reset hoặc USB bị ngắt, cần giữ phần dữ liệu đã
nhận và phân biệt phiên gián đoạn với phiên hoàn thành. Nhánh này ghi lại bốn
lượt kiểm trên một BMI270 I²C, bổ sung hướng dẫn và công cụ đối chiếu độc lập.

- Ctrl+C: cancelled, giữ prefix, có fragment cuối được tính riêng.
- Reset: phát hiện boot mới, không ghép dữ liệu boot mới vào CSV cũ.
- RútUSB: lỗi serial được giữ cùng dữ liệu đã nhận, không báo complete.
- Cắm lại/chạy mới: session/boot/bias mới, ghi60s duration; mọi gate transport đạt.

Validation: đối chiếu COBS/struct/zlib, tất cả raw/status/counter/time/unit CSV,
eventJSONL vàmetadata. Bốn bộ recovery cùng baselinecrc02 đều được kiểm lại.
Ba bản sao sửa có chủ đích (run_endcount, CSVunit, binarybyte) bị từchối.
ReadintervalSD vẫn≈319µs, chưa đạt mốc<200µs.

Không đổi runtime firmware/logger, SensorAPI, baud, ranges hoặc QCgate.
Git không chứa tệp đo, hash tệp đo hay liên kết riêng tư mới.
Đây là kiểm hồi phục do người dùng thao tác, không phải tựreconnect, độbền dài hạn,
ADCcompleteness, accuracy góc/curve hoặc đồng bộ8SPI. STOPack sauCtrl+C và đường
stale-timeout thực vẫn chưa kiểm.

## Cách tạo PR

Trên GitHub chọn Compare & pull request:
- base: main
- compare: feat/b4-5-recovery

Dán tiêu đề/mô tả trên và Create pull request. Việc mở PR chưa tự gộp main.
Đọc Files changed và kết quả review trước khi merge; không forcepush.
Báo cáo tổng kết: [B4.5](evidence/B4_5_RESUME_01_REPORT.md).

Sau khi chốt mốcGit, việc kỹ thuật kế là B4.6 đưa baseline attitude một node vào
chuỗi rawCRC, bắt đầu xử lýoffline để tái lập trước khi ghép live.
