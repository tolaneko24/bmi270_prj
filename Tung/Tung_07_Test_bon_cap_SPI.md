# Tung — kiểm bốn cặp SPI và lấy bias cùng lúc

**Bắt đầu N0 + N1.** Bài này kiểm hai module có đọc đúng qua hai chân CS và khi xoay một module, tín hiệu thay đổi ở đúng node. Cùng lượt đo, Python lấy bias gyro riêng cho từng node, rồi kiểm trên đoạn tĩnh mới.

**Trạng thái:** mã đã kiểm trên PC bằng mô phỏng hai chip; cả bốn cặp trên mạch thật vẫn **chưa thực hiện**. Xem [trạng thái và bằng chứng](../docs/STATUS.md).

## 1. Cập nhật và đấu hai module

Trong Terminal ở gốc repo:

```powershell
git status --short
git switch feat/b5-0-spi-one
git pull --ff-only
```

Rút USB trước khi gắn/thay dây. Có thể chia năm đường chung trên breadboard; mỗi CS đi một dây riêng. Đặt hai module riêng trên bàn để xoay một cái mà không kéo cái còn lại.

| Chân trên module | Node số chẵn: N0/N2/N4/N6 | Node số lẻ: N1/N3/N5/N7 |
|---|---|---|
| VCC, GND | 3V3, GND | 3V3, GND chung |
| ADD/MISO | GPIO10 | GPIO10 |
| SDA/MOSI | GPIO11 | GPIO11 |
| SCL/SCLK | GPIO12 | GPIO12 |
| CS | **GPIO13** | **GPIO14** |

Chưa dùng INT1/INT2/SCX/SDX. Đây là mapping cố định của **bài hai CS**, không phải sơ đồ tám chân CS sau cùng. Khi cắm lại USB, có thể đo 3,3 V ngay trên hai module trước khi chạy; đừng chạm dây trong hai pha tĩnh.

## 2. Nạp một lần, rồi ghi từng cặp

Mở gốc repo bằng VS Code. Chọn env **esp32s3_spi_pair** trong PlatformIO, bấm **Build**, rồi **Upload**. Đóng Serial Monitor trước khi chạy Python. Nếu đã cài thư viện Python cho lần đo trước thì không phải cài lại.

```powershell
py capture_spi_pair.py --port COM5 --pair 01 --out data/spi_pair_01_01
```

Đợi hướng dẫn trên terminal. **3 giây chuẩn bị → BIAS 20 giây → VERIFY 20 giây**: giữ yên **cả hai**. Khi hiện **XOAY N0**, chỉ xoay N0 qua lại nhẹ vài lần trong 10 giây, rồi làm tương tự với **XOAY N1**. Dừng xoay khi chuyển pha. Đây là kiểm đúng kênh, không cần kê góc H/L. Đợi dòng **SAVED** rồi rút USB trước khi thay sang cặp khác.

Nếu cặp 01 báo `pilot_pass`, chạy tiếp ba cặp với **cùng firmware, cùng dây, không nạp lại**. Nếu báo `review` hoặc `failed`, giữ file và gửi cặp 01 trước để tránh lặp một lỗi đấu dây hay thao tác trên cả bốn cặp.

```powershell
py capture_spi_pair.py --port COM5 --pair 23 --out data/spi_pair_23_01
py capture_spi_pair.py --port COM5 --pair 45 --out data/spi_pair_45_01
py capture_spi_pair.py --port COM5 --pair 67 --out data/spi_pair_67_01
```

**Thay đúng cặp module giữa hai lệnh**, không dán chạy cả khối. Nếu thử lại, đổi hậu tố `_01` thành `_02`. Tên lệnh không tự xác nhận module vật lý nào được cắm.

## 3. Kết quả mong muốn và file cần gửi

- `read_gate`: cả hai được nhận diện/cấu hình, đọc đều trong cả bốn pha, số thứ tự khớp.
- `static_bias_gate` theo node: tính bias ở đoạn BIAS, trừ nó ở đoạn VERIFY và kiểm phần dư. Kết quả là bias sơ bộ của phiên; không ghi vào chip.
- `isolation_gate` theo node: gyro của module được yêu cầu xoay tăng rõ, module còn lại vẫn yên.

Gửi nguyên thư mục cặp đo gồm **`report.json`, `samples.csv`, `serial.txt`** và báo nếu đã xoay nhầm, lỏng dây hoặc đổi module so với nhãn. Có thể gộp bốn thư mục vào một ZIP. Mình sẽ đối chiếu file và cập nhật Git. Có dòng `SAVED` nghĩa là đã lưu, còn kết quả bài đo nằm trong `report.json`. Bốn cặp đạt chỉ cho phép chuyển sang kiểm tích hợp nhiều node; chưa chứng minh tám node đã chạy cùng lúc.
