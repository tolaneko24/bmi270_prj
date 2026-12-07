# B4.5.1 — kiểm hủy bằng Ctrl+C

Ngày 07/12/2026 (Asia/Saigon). **PASS trong phạm vi hủy phiên và giữ phần dữ liệu đã nhận.**

Bản tổng hợp này không chứa file đo, liên kết riêng tư, hash file đo, boot/session ID
hoặc giá trị đo từng trục. Báo cáo đối chiếu chi tiết được giữ riêng cho người dùng.

| Hạng mục | Kết quả tổng hợp |
|---|---|
| Trạng thái | cancelled / operator_interrupt |
| Frame N0 / dòng CSV | 271 / 2168 |
| Gói hoàn chỉnh qua CRC | 403, gồm 132 sự kiện |
| Khoảng thời gian dữ liệu đã nhận | 2,72884 giây |
| Lỗi CRC ở gói hoàn chỉnh | 0 |
| Cuối luồng | 98 byte chưa hoàn chỉnh; truncated_eof=1 |

CSV, sự kiện và metadata đã được đối chiếu với binary bằng COBS/struct/zlib độc lập.
Dữ liệu đã nhận khớp; không nhận fragment cuối thành mẫu đo hoặc báo complete.
Bản phân tích cũng từ chối ba bản sao sửa có chủ đích: đổi trạng thái thành complete,
sửa đơn vị trong CSV và sửa byte binary. Các tệp gốc được giữ nguyên.

## Giới hạn

V2 gửi STOP rồi đóng, không chờ xác nhận. Không có run_end/STOP acknowledgment trong
bản ghi, nên chưa chứng minh firmware đã về IDLE. Kết quả này không chứng minh lưu
toàn bộ frame đã phát, chịu mất điện máy tính, reset/reconnect, ADC completeness
hoặc đồng bộ tám node.

## Công cụ và bước kế

Công cụ tái lập: tools/analyze_cancel_run.py dùng independent decoder
tools/analyze_crc_run.py. Chạy trên bộ file gốc tại máy người dùng; output chi tiết
đặt trong data/ để không tự đưa vào Git.

```powershell
py tools/analyze_cancel_run.py --input-dir data --prefix recovery_cancel_01 --output data/recovery_cancel_01_review_recheck.json
```

**Bước tiếp:** [B4.5.2 reset ESP32 trong lúc ghi](../RUN_RECOVERY.md).
