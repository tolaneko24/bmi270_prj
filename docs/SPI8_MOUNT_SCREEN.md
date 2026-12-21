# Mounting screen for each foam box — 21/12/2026

**21/12 update:** user now intends to resolder long header pins upward.
After resolder, before mounting, use `--electrical-only` on existing session.
Static windows [5,12), [26,30); motion [12,25), cues X/Y/Z. Require transport
and stillness checks as above; accel range >=0.1g each axis, corrected gyro
peak >=10dps and >=20 samples above5dps each axis. These are proposed
response screening thresholds; no calibrated motion or accuracy, no claim
all latent damage detectable. Insufficient motion/static requires repeat,
not automatic hardware failure. Report electrical_report.json + raw hashes.
No firmware change; no real result yet.

Requested while assembling final enclosures (long male header pins point down).
Prepared code and host verification, physical testing pending. User runbook:
[Tung_18](../Tung/Tung_18_Kiem_ga_tung_node.md).

Firmware: extend only TUNG_SPI8_EXTENDED environment with command
`MOUNT8,<0..7>,<8 lowercase hex nonce>`. Selected node is connected to its final
CS GPIO (see include/spi_node_pins.h). All other CS HIGH; initialize/sample/check
only selected node, reset all local sequence counts; duration 30s. START still
carries fixed config/CS map, wire version1 unchanged; END counts other nodes0.
A subsequent RUN8/PROF8 explicitly restores mask255, including after a mount
run in the same boot. Legacy 30s env ignores MOUNT8; all previous 8-node logger
output fields and gates are unchanged when mount_node omitted. No profile mode
on individual mount run. PC captures with explicit mount_node, rejects any
other node record, keeps nonselected counts0. CRC/seq/config/END/readback remain
required. Per-node 95–105 reads/s, p95≤15ms max≤25ms, no saturated values or
zero counter deltas are functional engineering gates, not ADC completeness.

Score check_spi_mount.py uses accepted raw, mean gravity directions in
MCU-time windows before [5,12), loaded [16,20), after [24,30). The other
windows give operator time to settle/apply/release a small hand cable load.
Windows require >=90% of nominal samples and span within .25s of window
duration, global rate/QC separate. Stillness gate norm 0.95–1.05g, norm/std and
per-component acceleration std <=.01g, max deviation from mean <=.05g,
gyro std <=.15dps and peak deviation from mean <=2dps, as proposed screening
heuristics. No unmeasured claim that the hand load is calibrated.
Apparent tilt atan2(hypot(ax,ay),az), roll atan2(ay,az), pitch
atan2(-ax,hypot(ay,az)) in degrees. Changes computed by atan2(norm(cross),dot)
between the mean vectors. Thresholds: <=2deg apparent tilt, <=.5deg
load/residual direction change; >5deg gross tilt review. These are explicit
design choices, not standards or measured mounting accuracy. A single flat
pose cannot separate accelerometer offset and mechanical inclination, and
cannot resolve yaw about gravity. External level and check of axes,
retention, connector clearance are operator declarations. A tilt-only failure
asks for confirmation, not compulsory rebuild. Missing reference/visual,
unsteady windows or uncertain operator actions never yield PASS.
Height optional recorded actual manual measurement only, not inferred from IMU.
Evidence raw + mount_report.json includes thresholds, decisions, stats, explicit
operator declarations and raw hashes; no overwrites. A baseline of physical
measurements before/after or ruler check is needed to identify mechanical tilt.
Mounting screen cannot replace complete harness tests, bias fit+verify,
mounting calibration or angle/shape reference.

No new custom PCB/MCU MEKF or change in S-priority. Actual user results remain
unseen until supplied. Report human decisions and measurements separately.

Host validation: 176 unittest tests PASS, 0 skip; selected-CS cross-language
Bosch emulation and numerical score decisions covered. Firmware build/upload
and actual physical acceptance still unperformed.
