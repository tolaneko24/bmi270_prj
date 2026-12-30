# Demo 3D realtime ưu tiên sau 30/12 — Fast GUI

**30/12 — trước khi demo: [Thử riêng CS N0 GPIO3](Tung_25_Thu_CS_N0_GPIO3.md).** N0 đang FAIL tại CS4; lần này dùng env `esp32s3_spi_eight_session_cs3` và cờ `--n0-cs3`. Chưa có dữ liệu thật, giữ CS4 làm dự phòng. Nếu kiểm 3 lần khởi động và đủ tám node ổn, chạy demo theo lệnh CS3 trong hướng dẫn.

Tung chốt tạm hoãn kiểm chứng góc X/Y bằng thước thủ công vì bất định tham chiếu, trượt vật nặng và cơ khí gá. Không hủy các yêu cầu nghiệm thu định lượng; giữ dữ liệu FAIL/PARTIAL, không fit theo góc thước hoặc suy thuật toán đã chính xác. Ưu tiên demo 3D, ổn định và tốc độ hiển thị, lặp về tư thế trung tính, mô mềm nhân tạo; Adaptive MEKF/Allan nghiên cứu theo bằng chứng. An toàn và phê duyệt trước mọi thử nghiệm người.

## Lý do thay GUI

Demo thật ngày 27/12: raw 152.236 lượt/190s; replay processing PASS 2.296/2.296 frame hợp lệ ~38,27Hz; GUI Matplotlib live 68 frame/60s (~1,13Hz), live FAIL. Không coi replay rate là live rendering. `--fast-gui` mới chỉ thay trình chiếu bằng Tk canvas 3D orthographic orbit, không thay thu raw, firmware, SPI/CS, geometry/integrator, bias, offset, MEKF, CF, SLERP hoặc acceptance. Tùy chọn Matplotlib cũ còn dùng được. Không làm phẳng cơ học hoặc fit vị trí để hình đẹp.

Tk dùng canvas nhẹ, MEKF xanh, CF xanh lam nét đứt, N0…N7, hệ N0-local, kéo chuột xoay 3D và đặt lại camera. Từ chối frame không hợp lệ, thiếu 8 điểm, không hữu hạn, lag read-clock >150ms hoặc host mailbox age >0,5s, xóa đường cong cũ. Đếm distinct frame cập nhật canvas (update_idletasks), không đếm tick/camera redraw. Báo `gui.backend`, `gui.distinct_rendered_frames`, `gui.rendered_per_demo_second`, p95/max lag read-clock MCU; vẫn gate ≥20/s. Không đo physical screen present hoặc sensing-to-display latency, `latency_measured=false`. Lag read-clock chỉ t_eval đến timestamp đọc mới nhất nhận được, không sync ADC.

## Bài chạy tiếp (Windows, không nạp firmware)

```powershell
git pull
py -m pip install -r requirements_attitude.txt
py spi8_workflow.py run --port COM5 --mode demo --align-time --fast-gui --layout manual_angle_config/layout.json --bundled-accel-cal --out data/spi8_fast_demo_01
```

Chỉ dùng layout 7×64mm, tangent +Y sensor theo +X chung, +Z lên nếu vẫn đúng cấu hình thực tế. Nếu đổi 7 khoảng/hướng thì đo layout lại và xác minh cùng module/ID (nếu thay module cần hiệu chuẩn tương ứng); không tự dùng metadata cũ. Flag `--bundled-accel-cal` chỉ áp dụng snapshot PASS (hash nguồn 39210348f010cf9ae99259a8f851bd01653580fd46807760bbf15d4aea0acc89, snapshot 15e21f45ddc49c0ecddf9022485a116d620af23834c45f4d86acc5dd8ed5e97d). Nếu Python thiếu Tk kiểm `py -m tkinter`; không đổi firmware. Không combine fast GUI với --no-gui/--record-only.

- 0–130s: phẳng, đứng yên, đợi FIT/VERIFY; nếu terminal báo chờ VERIFY thì tiếp tục đứng yên.
- 130–140s: dải thẳng, N0 cố định. 
- 140–180s: uốn nhẹ C→S→3D, giữ N0 ổn định và dây có độ chùng; mỗi dáng giữ vài s. Chỉ làm nếu gá/dải linh hoạt phù hợp, không ép uốn PCB/tấm cứng/dây, cố định vật nặng độc lập để không trượt/rơi. Nếu còn gá cứng chỉ demo tấm thẳng và thay tư thế chậm; N0-local có thể giữ đường thẳng khi cả tấm quay cùng nhau, không phải lỗi. Không gọi đó là kiểm chứng C/S. 
- 180–190s: trở lại thẳng, giữ yên tới SAVED. Không đóng GUI/Ctrl+C khi chưa kết thúc.
- Gửi workflow.json, report.json, curve.jsonl trước; giữ serial.bin, samples.csv, orientation.csv nguyên vẹn để audit đầy đủ. Nếu FAIL GUI nhưng raw complete/protocol và pha thao tác hợp lệ, replay raw không cần đo lại.
```powershell
py spi8_workflow.py replay --mode demo --align-time --layout manual_angle_config/layout.json --source data/spi8_fast_demo_01 --out data/spi8_fast_demo_01_replay
py spi8_workflow.py view --source data/spi8_fast_demo_01_replay --out data/spi8_fast_demo_01_replay/demo.html
```
Replay lấy cal từ workflow nguồn; không dùng --bundled-accel-cal ở replay. Giữ thư mục riêng, không ghi đè.

## Host validation

6 bài mới: projection, orbit, dimension/nonfinite, stale/failed/malformed frame, mới/duplicate/camera redraw/clear stale bằng mock, snapshot provenance. Full unit tests 219 PASS / 0 skip (43,568s tại host). 2.296 frame hợp lệ từ demo thật 27/12 (replay đã audit) qua drawable+project cả MEKF và CF, finite/in viewport; chưa test actual Tk paint hoặc timing trên Windows/ESP32. CLI exact flags preflight với run_live mock đúng layout/offset/CS/skew, Tk headless trả lỗi rõ ràng chưa mở màn hình; môi trường host không có pyserial/desktop nên không kiểm capture live hoặc đo tốc độ thực. Không tuyên bố GUI đã đạt 20Hz. 
