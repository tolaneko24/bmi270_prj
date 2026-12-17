# Tung — kiểm đường SPI khi gắn đủ tám BMI270

**Đã làm ngày 18/12:** log 8/8 CS OK; bạn đo 3V3–GND trên bo không thấy sụt áp
lúc tiền kiểm. [Tiếp theo: thu 30 giây từ tám node](Tung_09_Thu_tam_node_SPI.md).

Cả bốn cặp đo riêng đạt đọc SPI và bias tĩnh. Bước này kiểm tám đường CS
**khi đủ tám module đang cắm**. Không cần xoay. Tắt nguồn/USB trước khi lắp
hoặc đổi dây. Để trống INT1 và hàng SCX/SDX/INT2.

- Dây dùng chung: VCC 3V3, GND, MISO GPIO10, MOSI GPIO11, SCK GPIO12.
- Một CS riêng cho mỗi node. N1 đã đổi sang GPIO8; không dùng lại GPIO5.

| Node | N0 | N1 | N2 | N3 | N4 | N5 | N6 | N7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GPIO CS | 4 | 8 | 6 | 7 | 15 | 16 | 17 | 18 |

Kiểm lại không cắm nhầm vào 5V và không nối chung các CS. Sau khi cắm USB,
đóng Serial Monitor và chạy từ PowerShell. Giữ bản firmware đã có
`PROBE,ALL` và UART 250000; không cần nạp lại cho bước này.

```powershell
py -c "import serial,time; s=serial.Serial('COM5',250000,timeout=8); time.sleep(2); s.reset_input_buffer(); s.write(b'\nPROBE,ALL\n'); s.flush(); print(s.read(4096).decode('ascii','replace')); s.close()"
```

Kết quả mong đợi: tám dòng CS_PROBE,GPIOx,OK và dòng
CS_PROBE_SUMMARY,OK=8,FAIL=0. Gửi lại toàn bộ terminal output. Nếu có FAIL,
giữ log; GPIO trên dòng đó cho biết đường cần kiểm. Không tự suy module lỗi.

Đây là kiểm khởi tạo và đọc lại cấu hình từng module khi cả tám cùng gắn,
chưa phải thu tám luồng dữ liệu. `capture_spi_pair.py` vẫn chỉ thu hai node.
Sau probe mới kiểm thu tám node, tốc độ/bản ghi mỗi node, độ trễ và nguồn
khi chạy tải. Dùng [STATUS](../docs/STATUS.md) để theo dõi phần đã có bằng chứng.
