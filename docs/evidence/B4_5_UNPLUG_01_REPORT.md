# B4.5.3 — mất kết nối USB trong lúc ghi

Ngày 07/12/2026 (Asia/Saigon). **PASS trong phạm vi nhận lỗi serial và giữ prefix
của lượt thử rút USB đã hướng dẫn.** Chưa kiểm phiên chạy lại bình thường.

Bản tổng hợp này không chứa tệp đo gốc, hash tệp đo, liên kết riêng tư, boot/session
ID hoặc số đo từng trục. Chi tiết đối chiếu giữ riêng.

| Hạng mục | Kết quả |
|---|---|
| Trạng thái | failed, lỗi GetOverlappedResult / PermissionError từ serial |
| Frame N0 / dòng CSV | 5742 / 45936 |
| Khoảng dữ liệu giữ được | 58,059849 giây |
| Gói hoàn chỉnh qua CRC | 5874, gồm 132 sự kiện |
| CRC errors / rejected completed blocks | 0 / 0 |
| Cuối file | 64 byte chưa hoàn chỉnh; truncated_eof=1 khớp metadata |
| Kết thúc phiên đủ thời gian | Không có run_end; không báo complete |

Tất cả CSV raw/status/counter/time/unit và sự kiện JSONL khớp binary bằng COBS,
struct và zlib độc lập. Metadata summary/config/bias/verify/partial_capture khớp
các sự kiện hoặc dữ liệu đã nhận. Frame/read sequence liên tục, một boot trong
bản ghi. Không nhận fragment cuối thành số đo; không sửa hay xóa byte cuối.

Error xuất hiện ở pha recording sau khi đã mở COM và ghi được dữ liệu, phù hợp
bài ngắt cáp đã hướng dẫn. Bản thân chuỗi PermissionError không xác định duy nhất
việc rút USB, cũng không đủ để kết luận thiếu quyền quản trị. Không tự thay quyền
GitHub hoặc yêu cầu chạy admin để làm cho bài thử ngắt kết nối thành complete.

## Kiểm công cụ và giới hạn

tools/analyze_cancel_run.py thêm --kind unplug cho fixture Windows này; default
cancel giữ nguyên. Chạy lại hai bộ cancel/reset cũ vẫn đạt. Ba bản sao giảcomplete,
sửa CSVunit và sửa byte binary đều bị từ chối. Tệp gốc không thay đổi.

Đạt xử lý lỗi và giữ dữ liệu đã nhận của một lượt, không chứng minh timeout stale
đã chạy vì lượt này kết thúc qua serial exception. Chưa chứng minh tất cả frame
đã phát đều được lưu, độ trễ từ rút cáp đến phát hiện, fsync/mấtđiện, tự reconnect,
ADC completeness hoặc đồng bộ tám node. Không coi 58,06giây gần60 là phiên complete.

## Tái lập và bước kế

```powershell
py tools/analyze_cancel_run.py --input-dir data --prefix recovery_unplug_01 --kind unplug --output data/recovery_unplug_01_review_recheck.json
```

Output chi tiết đặt trong data/ để không tự lên Git.
**Bước tiếp: B4.5.4**, cắm lại, mở phiên mới, bias/verify mới và ghi đủ60giây,
theo [hướng dẫn](../RUN_RECOVERY.md).
