# Dữ liệu đo cục bộ

Đặt các bộ CSV/serial.bin/metadata.json/events.jsonl ở đây. Git bỏ qua mọi nội dung
trong data/ ngoại trừ README này. Repo starter không sao chép raw data người dùng vào Git.

Ví dụ có thể chép bốn file crc_i2c_02 vào data/ để đối chiếu offline:

```powershell
py tools/analyze_crc_run.py --input-dir data --output-dir data/review_crc02
```

Các hash/path nguồn được lưu trong docs/evidence. Link Library riêng không tự cấp quyền
cho tài khoản khác; người cần kiểm raw phải được người dùng cung cấp các tệp gốc.
Lưu một bản sao raw ngoài thư mục này trước khi di chuyển/xóa dữ liệu cục bộ.
