# B4.5.4 — phiên mới sau khi cắm lại, tổng kết bốn bài B4.5

Đối chiếu ngày08/12/2026 (Asia/Saigon). **PASS phiên mới60giây và bốn tình huống
B4.5 đã chọn**, với phạm vi/giới hạn bên dưới.

Bản này chỉ là tổng hợp. Tệp đo, hash tệp đo, liên kết riêng tư, boot/session ID
và số đo từng trục giữ riêng, không đưa vào Git.

| Kiểm tra | Kết quả |
|---|---|
| Kết thúc | complete, reason duration |
| N0 / CSV / OFFLINE | 5933 /47464 /41531 |
| Thời lượngrun /readspan | 60,005948s /59,996838s |
| Readrate quan sát | 98,871877reads/s |
| Góihoànchỉnh /event | 6066 /133 |
| CRC/read/tx/reject/fragment | 0 |
| CSV/raw/event/meta/unit | Khớp toàn bộ, mọi gateQC tính lại đạt |
| Phiên so với lượtUSB | Session và bootkhác, có summarybias/verify mới |
| ReadintervalSD | 318,613µs; mốc<200µs còn mở |

Đã kiểm độc lập COBS/struct/zlib, mọi trường raw/status/counter/time, chuyểnđơnvị
theo range/bias phiên, JSONLevent và metadata. Run_endcounts khớp sốframe.
Eventđầutiên ghiđược cóseq1: không yêu cầu READYseq0 đã được log khi mởcổng,
nhưng kiểm liên tục toàn bộ eventsequence quan sát và biênrun_start/run_end.

tools/analyze_crc_run.py thêm --prefix để xử lý phiêntênkhác, không thay defaultcrc02,
không nới gate của firmware/logger. Summarybias/verify được kiểm điều kiệnđộc lập.
Chạy lại crc02/cancel/reset/unplug vẫn đạt. Ba bản sao sửa run_endcount, CSVunit và
binarybyte đều bịtừchối; hash tệp gốc khôngđổi.

## Chốt phạm vi B4.5

| Tình huống | Kết luận |
|---|---|
| Ctrl+C | Phân biệt cancelled, giữ prefix; chưa STOPack |
| Reset ESP32 | Phát hiện boot mới, giữ prefix, không ghépCSV |
| RútUSB | Bắt serialexception, giữ prefix/fragment, không báo complete |
| Cắm lại và chạy script mới | Freshsession/biasverify, phiên60s duration đạt |

Một lần mỗi tình huống không chứng minh mọi đườnglỗi/reliability dài hạn.
Lượt rútUSB kết thúc bằng exception, chưa kiểm stale-timeout phầncứng.
Cắm lại là thao tácngườidùng, không phải auto-reconnect. Không có raw haiđoạn
bias/verify để fit lại độc lập; chỉ kiểm summaryđãquaCRC. Không có angletruth,
ADCcompleteness, yawabsolute, 8nodeSPI hoặc curveaccuracyclaim.

## Tái lập

```powershell
py tools/analyze_crc_run.py --input-dir data --output-dir data/resume_review --prefix recovery_resume_01
```

Output chi tiết đặt trong data/ để không tự lên Git.
Cross-session so với lượt rútUSB được kiểm thêm trong báo cáo riêng.

Bước kế: [reviewPR](../B4_5_REVIEW.md), sau đó B4.6 khôi phục baseline attitude
offline một node từ dữliệuCRC; chưa yêu cầu thêm phép đo hoặc nạpfirmware.
