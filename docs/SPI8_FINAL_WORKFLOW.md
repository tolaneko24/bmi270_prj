# B5.3–B5.6 prepared workflow — code/host only (20/12)

**02/01/2027** · [Lịch gá cứng 240 s có đếm ngược](../Tung/Tung_24_Demo_3D_realtime_fast.md). Dùng `--rigid-long` để có 30 s mỗi lần chuyển và 20 s mỗi lần giữ. Đã kiểm trên PC, chờ đo thật.

## 31/12/2026 · Demo sau sửa dây

Giữ nguyên CS hiện dùng và firmware. Các lệnh thay chân cũ thuộc giai đoạn khoanh vùng lỗi. Dùng harness 30 s rồi layout đã đo, demo 190 s, replay riêng và `kiem_tra_demo_bmi270.py`. Mặc định vẫn phẳng +Z, FIT/VERIFY tới hết 125 s, chờ 130 s, kết thúc 190 s. Tùy chọn `--rigid-cues` chỉ đổi lời nhắc. Dùng `--motion`, `--hold` và `--rigid` theo thao tác thực. Chỉ bật `--return-flat` khi xác nhận hai cửa sổ cùng gá, `--same-setup` cho nhóm thực sự tương đồng. Có thể tạo mẫu tọa độ ngoài bằng `--make-reference`. Không nạp offset tự động.

[Biên bản PC và replay](evidence/B5_4_DEMO_QC_20261231.md) · [Checklist](../Tung/Tung_26_Checklist_2_ngay.md) · [Lệnh đo](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**30/12 — Tung chốt ưu tiên phát triển demo (USER DECISION):** tạm hoãn đối chứng góc thủ công ±X/±Y và nghiệm thu S09/S12 định lượng đến khi có chuẩn ngoài phù hợp. Giữ nguyên các raw, mốc và verdict PARTIAL/FAIL; không kết luận MEKF accuracy bằng dữ liệu thước thiếu chuẩn. Không yêu cầu lặp −X ngay. Ưu tiên đường cong 3D realtime và ổn định: GUI live cũ 68/60s (1,13Hz), replay 2.296/2.296 frame @38,27Hz (không phải live); bổ sung Tk canvas `--fast-gui` trên cùng pipeline/RUN8/MEKF/CF, giữ gate freshness và render ≥20/s, không nới QC. `--bundled-accel-cal` dùng đúng snapshot offset-only đã xác minh nếu cùng bộ module/ID/hướng gá; layout thật vẫn phải khai đúng. HOST: 219/219 tests PASS, 0 skip (6 test mới); 2.296 frame thật của replay cũ qua projection/freshness, không test GUI màn hình thật/ESP32 mới, chưa đo Hz hoặc latency end-to-end. Mục tiêu tiếp giữ N0 cố định, thẳng→C/S/3D nhẹ trên dải mềm gá chắc (nếu còn tấm cứng chỉ demo tấm thẳng, không ép cong); xem [hướng dẫn](../Tung/Tung_24_Demo_3D_realtime_fast.md).

**27/12 calibration and timing addition:** after final harness, 365 s accel-cal captures 12 separate holds (six fit, six verify), per-node offset only. `--accel-cal` takes PASS workflow.json, checks schema, CS, ±4g, gates and raw hash references; exact coefficients/provenance retained. Same correction applied before MEKF and complementary, as well as accel stillness gates. New read_timing output uses N0 consecutive read windows exactly one/node; reports p95/max, missing/repeated-node windows, profile scan and observed packet integrity, no ADC timing truth. [Tung_22](../Tung/Tung_22_Hieu_chuan_accel_sau_mat.md).

**27/12 as-built (user-reported):** eight-node mounted wired strip complete, foam PVC/hot glue/low-stretch fabric/Velcro, spacing 65±1 mm; ESP32 3.30 V and last node 3.25 V, powered before recording; during-capture voltage pending. [B5.3 as-built](evidence/B5_3_FINAL_HARNESS_AS_BUILT.md). First physical gate remains harness30; signed mount user-confirmed (+Z up, +Y tangent N0→N7 for all nodes); actual seven spacings required before layout. No new firmware changes.

**27/12 — update:** N0 is the user-declared pelvic end; IDs/CS and tangent N0→N7 unchanged. Default demo plots N0-local curves (MEKF and complementary); original fixture-frame points and reference-score modes preserved. New yaw-demo (260 s) records the same format, and replay accepts explicit neutral return slots 1–3 only. No firmware change. See [Tung_21](../Tung/Tung_21_Yaw_khung_chau_N0.md) for physical fixture, gates, output fields and limits.

User explicitly requests prep ahead while assembling final harness, continue after
local PASS without waiting, keep fallback/debug. Work in feat/b5-0-spi-one.
[Tung_16](../Tung/Tung_16_Chay_tuan_tu_he_8_node.md) is the operator runbook;
[Tung_17](../Tung/Tung_17_Debug_va_backup_SPI8.md) the troubleshooting/rollback guide.
The previous physical evidence remains B5.2.2 (TX buffer 30 s on breadboard).

## Firmware

Legacy env esp32s3_spi_eight remains selectable (same 30 s default; code common).
New env esp32s3_spi_eight_session sets TUNG_SPI8_EXTENDED. Commands RUN8 or PROF8
with eight-hex nonce and optional decimal seconds 30..600. No suffix = 30 s.
S8 v1 START reports duration, existing BATCH/END formats/CRC unchanged.
16-bit local read counts/sequence must never wrap: new END reason 8 count_limit
halts if another sample would exceed 65535. At 600 s target 95–105 Hz fits.
Sender keeps original SPI, config, checks, TX buffer, polling. Host rejects duration
mismatch; missing valid packet >2 s after START ends capture; sends STOP best effort
on errors/cancel. No STOP ACK/reconnect guarantee. No direct BMI heartbeat or
automatic reconnection. A readback failure is still FAIL.

## PC acquisition and stages

capture_spi_eight.py remains raw recorder, plus requested_seconds, nearest-rank
p95 gap; original 80–120 pilot gate preserved. spi8_workflow.py adds independent
95–105, p95<=15 ms, max<=25 ms and zero counter repeat functional gates. Harness
30 s (profile) only; 60 s static and 600 s endurance. User logs far-node DC voltage,
not inferred from data. Identity per-node six-second moves, five-second central
scoring windows, other seven still. Thresholds empirical functional gates.

For demo/angle/shape require declared final measured layout (& 1 mm ruler resolution),
orientation of each in-plane tangent axis, +Z up and flat alignment by physical
fixture. Distances are along material, not wire. Continuous raw session: 5 s settle,
fit 60 s, independent verify 60 s, settle5 s, motion. Mean fixed gyro bias once,
no fit on verify. Stillness heuristics explicitly in static_stats; cannot prove
no movement. EKF uses existing attitude_ekf.py (constrained MEKF six state);
complementary P-only kp=2 and pure gyro integrated on same fixed bias/time.
Alignment q_WB derived from initial tangent horizontal projection and declared
fixture +X; q_SC in-plane mounting; exported orientation columns are **q_WC**
(sensor mounting-frame to common world), not raw filter q_BS. No absolute yaw.
Initial flat gate (Z>=.95g and |tangent.z|<=sin5°) only a check of declaration.
Filters never reset inside session. CSV records post-fit orientations, gravity
gate/reason. Group latest real samples at opportunities >=25 ms, waiting up to25 ms
for read span<=5 ms, age<=50 ms. No interpolation/time remapping.
Trapezoid integrator from curve_geometry, N0 anchored. Invalid groups empty points.
Output rate uses full motion phase denominator, gap<=150ms operational guard;
diagnostic 10ms never passes strict gate. These are observed MCU READ times, not
sample/ADC sync. UI additionally rejects locally stale snapshots and shows no
old curve while invalid. Bounded queue decouples raw reading and processing;
overflow latches processing failure while preserving raw. GUI on main thread:
counts distinct drawn frames, no calibrated read-to-render latency yet.
Offline record-only/replay validates all raw hashes, binary decoding, CSV/report
exact equivalence, and source mode/layout. No claim of live speed from replay.
HTML offline viewer label status and shows both curves without fabricated truth.

Angle/shape prompts supply time windows; independently measured references separate.
Angle score uses mean Euler tilt per pose/node, signed error in common frame,
RMSE/max across all 7 poses/8 nodes, baseline alongside. Shape means points during
each hold, compare corresponding centers in declared frame, no fitted translation/
rotation; report per-shape RMSE/max/endpoint. S09/S12 require separate independent
measurements and 3 real remount trials. Three-dimensional pose qualitative.
Reference tool stores declared uncertainty; must not substitute simulated data.
summary refuses duplicate raw SHA within same mode/type, no inference of actual
remounts or complete system acceptance. Source raw stays local; only evidence
summaries/hashes to Git after review.

## Gates and boundaries

PASS is local to the mode, not certified accuracy. PENDING_REPLAY is raw-only.
All actions on real final harness, extended ESP32 compilation/upload, source
voltage, real eight-node identity/MEKF/curve, angle/reference, recovery, latency
and repeatability are **not performed** until confirmed and audited. No MCU EKF
port or performance claims; port is last after actual common-frame PC validation
and explicit numerical parity/time/RAM budget. If not feasible before deadline,
keep PC EKF demo and report future port. No magnetometer/phone/custom PCB required.

## Backup

Exact firmware baseline 67363466a1c9067c11ea4464d5f48af1c1e1d69d; separate worktree
recipe. Pair env PROBE,ALL/individual for diagnosis. Legacy30 env selectable.
Failure keeps raw/report. No force, no overwrites. See Tung_17 for commands.

Host reproducibility: `python -m unittest discover -s tests -v`. Optional full
generated 190s static fixture check: `python tools/check_spi8_workflow.py --out data/host_spi8_session_01`.
The generated source and corrupt copy are **SYNTHETIC ONLY**, not physical evidence.
