# B4.5.2 — phát hiện reset trong lúc ghi

Ngày 07/12/2026 (Asia/Saigon). **PASS: phát hiện boot mới, dừng phiên cũ và giữ dữ liệu đã nhận.**

Đây là bản tổng hợp cho repo. Tệp đo gốc, hash tệp đo, liên kết riêng tư,
boot/session ID và giá trị từng trục được giữ riêng.

| Hạng mục | Kết quả |
|---|---|
| Trạng thái | failed / device reset/source change during recording |
| Frame N0 / dòng CSV | 2379 / 19032 |
| Khoảng dữ liệu giữ được | 24,052859 giây |
| Gói hoàn chỉnh qua CRC | 2512, gồm 133 sự kiện |
| Dấu hiệu reset | Boot thay đổi; event sequence và đồng hồ MCU bắt đầu lại; có READY mới |
| Dữ liệu boot mới trong CSV cũ | 0 |
| Khối bị từ chối | 93 COBS, toàn bộ sau frame cũ cuối cùng và trước READY mới |
| CRC errors / EOF fragment | 0 / 0 |

CSV raw/status/counter/time/unit, sự kiện JSONL và metadata được đối chiếu độc lập
với binary bằng COBS/struct/zlib. Không có reject trong phần prefix đo đã giữ.
Không tự gán nguồn chính xác cho từng byte ở biên reset; không coi 93 reject ở đó
là 93 mẫu đo bị mất hoặc 93 CRC errors.

Trước OPEN, STOP/HELLO có thể còn nhãn phiên trước. Sau OPEN, các sự kiện của boot
cũ thuộc đúng phiên mới. Sự kiện READY của boot mới được giữ trong binary/JSONL,
không được nhận làm dữ liệu CSV của phiên cũ.

Ba bản sao sửa có chủ đích (giả complete, đổi một dòng CSV sang boot mới, sửa byte
binary) đều bị công cụ từ chối. Tệp gốc không thay đổi.

## Phạm vi và giới hạn

Đạt bài phát hiện manual reset trên kết nối đã thử. Trạng thái failed là kết quả
đúng của bài tạo lỗi; không có run_end duration/QC complete giả.
READY mới chứng minh khởi tạo lại, chưa thay được một phiên bias/verify/ghi thành công.
Chưa kiểm mất USB, tự reconnect, độ bền dài hạn, thời gian từ nhấn nút đến phát hiện,
ADC completeness hoặc đồng bộ tám node. Không nâng kết quả này thành các kết luận đó.

## Tái lập và bước kế

```powershell
py tools/analyze_reset_run.py --input-dir data --prefix recovery_reset_01 --output data/recovery_reset_01_review_recheck.json
```

Công cụ dùng independent decoder và helper require; không import live logger/decoder.
Output chi tiết đặt trong data/ để không tự lên Git.
**Bước tiếp:** [B4.5.3 mất USB trong lúc ghi](../RUN_RECOVERY.md).
