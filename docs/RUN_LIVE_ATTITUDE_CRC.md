# B4.6.2 — live một BMI270 qua CRC

> Bài I²C cũ: khi cần build hoặc nạp, mở [bản Git đã lưu](https://github.com/tolaneko24/bmi270_prj/tree/2127a5768230b6bf90e18765c4b6a6a5c214a26f).
> Nhánh SPI hiện chỉ build firmware SPI.

## Mục đích và kết quả mong muốn

Xem khối3D và roll/pitch/yaw khi ESP32 gửi gói CRC, đồng thời lưu đủ dữ liệu đã
nhận. Dùng nguyên firmware bmi270_crc_i2c_one_v2, I²C GPIO8/9,0x68,100kHz,
ODR100Hz/±4g/±500dps; serialPC460800. **Không cần nạp lại firmware.**

Hiện chỉ N0 thật, N1…N7OFFLINE. Khối có tâm cố định, chỉ biểu diễn hướng, không
tính chuyển vị hoặc đường cong8node. Đây là bài chức năng, không đo accuracygóc.

B4.6.1 offline đã được người dùng chạy và gửi ảnh phù hợp kết quả dự kiến.
Cập nhật: live_crc_01 đã kiểm đủ6file, capture/mathPASS; người dùng xác nhận
GUIWindows cậpnhật vàlưuxong. Chưa có latency hoặc angletruth độc lập.

## Cập nhật và chạy trên máy

Trong folder repo, khi không có file code đang sửa chưa commit:

```powershell
git switch feat/b4-6-attitude-crc
git pull --ff-only origin feat/b4-6-attitude-crc
```

Dependency đã cài ở B4.6.1; chỉ cài nếu máy hiện tại chưa có:

```powershell
py -m pip install -r requirements_attitude.txt
```

Cắm mạch, xác nhận COM5 hoặc thay bằng cổng thực tế. Đóng Serial Monitor và các
chương trình đang dùng cổng. Chạy ở desktop Terminal:

```powershell
py live_attitude_crc.py --port COM5 --seconds 60 --out data/live_crc_01.csv
```

Nếu một trong sáu file cùng tên đã tồn tại, đổi sang live_crc_02; không ghi đè.
Không cần dùng H/L hoặc gá góc trong bài này. Không chạy capture_crc.py song song.

Nếu báo Interactive GUI backend required hoặc lỗiTk/Qt, gửi nguyên lỗi trước
khi sửa môi trường. Đây khác với lỗi COM hoặc cảm biến. Không cần đổi driver
firmware chỉ vì cửa sổ Python chưa mở được.

## Thao tác theo cửa sổ

1. Đang kết nối/khởi tạo: giữ yên.
2. LẤY BIAS: chờ3s và giữ yên60s; có số mẫu tiến trình.
3. KIỂM CHỨNG BIAS: tiếp tục giữ yên, chờ3s rồi đo60s độc lập.
4. Chỉ khi LIVE xuất hiện mới bắt đầu bài thao tác. Hướng dẫn trên cửa sổ:
   0…5s giữ yên; 5…20s nghiêng chậm quanh X; 20…25s đặt yên;
   25…40s nghiêng chậm quanh Y; 40…60s giữ yên đến khi lưu xong.
5. Chờ ĐÃ LƯU HOÀN CHỈNH trên cửa sổ và SAVED trong terminal. Đóng cửa sổ để
   terminal trở về dấu nhắc, rồi mới rút nguồn.
6. Gửi console cuối, ảnh cửa sổ và bộ sáu file để kiểm. Không cần gửi lại X/Y cũ.

Nếu không tự tin cầm chắc, có thể chỉ nghiêng nhẹ và chậm; tránh rơi board hoặc
kéo dây. Không đánh giá sai số theo việc cầm tay giữ một góc không có chuẩn.

## Ý nghĩa màn hình

Xđỏ/Yxanhlá/Zxanhlam là trục sensor trong hệworld, không phải hướngBắc thực.
Roll/pitch ban đầu không bị ép0; yaw đầu0 là quy ước, có thể trôi.
Nhịp vẽ mục tiêu20Hz khác nhịp đọc khoảng100Hz và chưa được đo latency thực.
Worker xử lý mọi frame đã qua CRC/session/boot/sequence/CSVvalidation; GUI chỉ
đọc snapshot gần nhất và tối đa3000điểm cho đồ thị. Không bỏ mẫu ghi khi bớt vẽ.

Mất mẫu mới hơn1s: giữ nguyên hướng cuối và hiện cảnh báo, không tiếp tục tíchphân
bằng dữ liệu cũ. Logger sẽ báo lỗi hoặc timeout theo luồng thực. Không auto-reconnect.

## Dừng sớm và lỗi

- Nút Dừng và lưu hoặc đóng cửa sổ sớm: yêu cầu dừng hợp tác, rawstatus cancelled/
  operator_stop; không tính là phiên60scomplete. Ctrl+C cũng yêu cầu dừng và chờ lưu.
- Không nhấn dừng ở lượt đầu bình thường; để chạy đủ60s.
- CRC/sequence/boot/timegap/invalidN0/filtererror: dừng và giữ bằng chứng, không tự
  reset yaw hay ghép boot để tiếp tục.
- Dừng dùng STOP như V2, chưa chờACK. Binary có thể chứa gói đã nhận/giải mã vào
  queue nhưng chưa nhận thành dòngCSV tại lúc hủy; partial_capture là sốdòngCSV
  đã xử lý. Không suy mọi gói parseraccepted đều đã là mẫuđođượcghi.
- Nếu mởCOM thất bại trước capture, bốn file raw có thể chưa được tạo; liveJSON
  vẫn báo lỗi nếu recorder khởi tạo được. Giữ các file đã tạo và console lỗi.

## Sáu file

| File | Nội dung |
|---|---|
| live_crc_01.csv | RAW8 CSV,8dòng/frame,N0thật+7OFFLINE |
| live_crc_01.serial.bin | Byte serial nguyên trạng |
| live_crc_01.events.jsonl | Sự kiện qua CRC/schema |
| live_crc_01.metadata.json | Phiên/config/bias/verify/end/QC hoặc lỗi |
| live_crc_01.attitude.csv | Một dòng hướngN0 cho mỗi frame xử lý được |
| live_crc_01.live.json | Trạng thái live, sốdòng raw/derived, lỗi và giới hạn |

Mong muốn phiên thường: raw/live đều complete, transport_pass true,
processed_rows=raw_frames, filter_error null, run_end_reason duration.
Không cần đúng6000frame. Lưu data/ ngoàiGit như trước.

## Nguồn và mức kiểm

capture_crc.py chỉ thêm observer on_state/on_frame tùy chọn sau validation và
stop_event; CLI cũ/gates/protocol/firmware không đổi. Tắt hooks vẫn qua45bài cũ.
attitude_live.py dùng cùng core với offline, fixedsessionbias, khôngEKF/refit.

56 host tests không skip đã qua: parity incremental/batch, callback validation/deepcopy,
rawbytes, dừng trongbias/recording, CRC/reset/stale, workerIO,6000dòngkhôngdecimate,
headlessGUI/cues/stalefreeze. Kiểm chưa thay một lần live thật/Windows GUI.
Xem docs/validation/B4_6_LIVE_HOST_VALIDATION.json.

Bộlive đầu đã được kiểm, xem [báo cáo](evidence/B4_6_LIVE_CRC_01_REPORT.md).
Kiểm lại offline sáu file khi cần:

```powershell
py tools/review_live_attitude.py --input-dir data --prefix live_crc_01 --out data/live_crc_review_01 --plot
```

61hosttestsđạt, gồm kiểm preOPEN/counterwrap. Không cần thu lại file chỉ vì sửa
bộ kiểm offline; không nạp/đổiSPI cho đến khi nhận module và xác nhận pinout.
