# B5.0 — one-SPI functional pilot

12/12/2026. Branch `feat/b5-0-spi-one`, based on B4.8 documentation head
`2127a5768230b6bf90e18765c4b6a6a5c214a26f`. User-facing procedure:
[Tung_06](../Tung/Tung_06_Test_tung_module_SPI.md). N0 SPI v1 passed a functional
capture review on hardware; the v2 pinout also passed on the same N0 (see
[TEST_LOG](TEST_LOG.md)). All eight modules passed individually on v2 (16,022
records, zero reported read errors); N7 is operator-mapped from its folder despite
raw label 3. With one cable set, N0 preliminary gyro bias was estimated from an earlier
capture and checked on a nonoverlapping later capture in the same boot (see
TEST_LOG). Reuse v2 as a raw logger for N1…N7; subtraction is offline. Next
integration milestone remains a two-module test with independent CS lines.

## Scope and status

User confirmed Dupont wires, multimeter, matching module pin labels and soldered
headers and reported 3.3 V on all eight module supply inputs. The three N0 v1 capture files agree (2,027 samples; no reported read error).
The v2 hardware capture was reviewed separately: 2,027 samples in 19.984710 s,
zero reported read errors and no raw rails. These are functional results only.

This pilot isolates wiring, initialization, config readback and 20s of integer
SensorAPI data. No angle estimate, bias fit/verify, CRC, FIFO, interrupt use or
multi-node scheduler. It does not replace the old CRC experiment or certify module
accuracy/authenticity. Module label N0 is operator assigned; CHIP_ID is not a UID.

## Source layout and reproducibility

- Root `platformio.ini` defines only `esp32s3_spi_one`. Root `src/main.cpp` and
  `include/spi_port.h` provide the SPI implementation. The v2 sketch swaps
  MISO/CS relative to v1 and reports the configured GPIOs from constants;
  default `lib/` contains the unchanged Bosch API.
- `capture_spi_one.py`: separate ASCII PC logger, existing pyserial dependency.
- `tests/spi_one_host.cpp`, `tests/spi_stubs/`, `tests/test_spi_one.py`: actual new
  sketch and actual vendored Bosch C compiled on host against an emulated chip/SPI.
- The [prior I²C project](https://github.com/tolaneko24/bmi270_prj/tree/2127a5768230b6bf90e18765c4b6a6a5c214a26f) is archived in Git history and on
  `feat/b4-8-ekf`. CRC/logger/filter runtime and Bosch sources are unchanged.
- Platform is inherited as `espressif32`, Arduino, DevKitC-1, 16MB partitions. No
  dependency/version update in this change. Record the user's actual build versions;
  firmware text marker and source SHA do not prove a flashed binary hash.

Build and upload from repository root:

```powershell
pio run -e esp32s3_spi_one
pio run -e esp32s3_spi_one -t upload --upload-port COM5
py capture_spi_one.py --port COM5 --node 0 --out data/spi_N0_01
```

Pilot UART 115200; original one-I²C CRC UART 460800. Use the existing USB-to-UART
port. No USB CDC or PSRAM feature change is introduced. To restore I²C, open the
saved I²C tree in a separate folder and follow [its instructions](RUN_I2C_V2.md).
Do not run either capture tool against the other format.

## SPI and data contract

One module only: 3V3/GND, MISO10/MOSI11/SCK12/CS13. J1 GPIO10–13 are contiguous
and follow the module header order reported by the user. v2 uses signal routing
on the ESP32-S3; use the matching v2 logger/firmware together. Other modules and
old I²C module disconnected. Mode0, MSB first, 1MHz. These are pilot engineering choices, not
IEEE thresholds, final harness validation or an eight-CS allocation.

Vendor source snapshot: `41129fcfe39c583ee5462d79195741945d51c1fe`. In this API,
`bmi2_get_regs` supplies the read bit, adds `dev->dummy_byte` to callback length and
then removes the first byte. `bmi270_init` sets SPI dummy_byte=1 and the API performs
the SPI selection/read after reset. The port callback returns all requested bytes;
discarding another byte there would shift register/data contents. Write callback
has no extra dummy. Each transaction asserts/deasserts CS. SPI transfer has no ACK;
return 0 only means the callback executed. CHIP_ID/init/config/status checks matter.

Configure accel/gyro 100Hz, ±4g/±500dps, normal/performance filters, sensors enabled,
APS disabled. Readback checks ODR/ranges/filter fields and PWR_CTRL. INFO/preflight/
postflight also read CHIP_ID, INTERNAL_STATUS init message and ERR_REG(0x02).
Static sampling requires both DRDY bits, rejects status0xff, and ends if no fresh
read for1s. No assumption of wire-level error detection beyond these checks.

ASCII newline commands: `INFO`, `INIT`, `N0`…`N7`, `STATIC`, `STOP`. No auto-run:
ready → operator label → preflight → wait3s → run20s → postflight → run_end. Busy
commands except STOP are refused. `INIT` resets the selected label. Progress5s;
host prints each phase and SAVED only after files/port close. Durations/timeouts
are test procedure choices, not manufacturer stability/accuracy specifications.

Data line:

```text
D,node_id,seq,t_read_us,sensor_time24,ax_raw,ay_raw,az_raw,gx_raw,gy_raw,gz_raw
```

Sequence starts1. t_read_us is MCU status-read begin, not ADC timestamp.
Sensor time is a free-running 24bit counter, not a precise timestamp for each ADC
sample or proof of inter-node synchronization. No independent FIFO/sample count
is used. `bmi2_get_sensor_data` may apply the vendor gyro cross-sensitivity handling:
these are integer SensorAPI outputs, not a claim of untouched ADC words.
Convert accel/8192 g and gyro/65.536 °/s; no static bias subtraction. Norm is a
functional observation; no user-selected cutoff is relabeled accuracy PASS.

Host validates marker/config/types/boot, node, sequence/t_read monotonicity, integer
bounds, run duration reason, postflight and final row/error/rail counts. On reset,
format/config/source mismatch, timeout, serial error or cancellation it retains the
received prefix and failed/cancelled report, sends best-effort STOP (no STOP-ACK
claim). Existing output is refused. Raw rail values are reported; complete does not
automatically mean rails=0 or passed sensor quality. ASCII lacks CRC, so undetected
digit corruption remains possible. `status=complete` means successful functional
capture completion, not accuracy/bias/transport certification.

Keep `serial.txt`, `samples.csv`, `report.json` plus measured supply and operation
notes. Data stays outside Git; preserve failed attempts too. No user raw was produced
by this implementation. Start with N0 and review before testing the other seven.

## Verification and limits

New host tests exercise actual Bosch init/config/readback and dummy-byte/CS/read/write
contract, wrong CHIP_ID, starvation/disconnection/STOP, busy label change, parser
loss/duplicate/wrong node, reset/source/config mismatch, output preservation, and
unchanged vendor SHA256. CRC tests replay prior synthetic host output without
compiling the historical firmware; see TEST_LOG for counts and scope. Emulated registers do not model analog noise, wiring, board
regulator, power draw, SPI electrical timing or UART real-time throughput.

No PlatformIO/ESP32 toolchain installed in the execution environment; no ESP32 build,
upload or physical SPI run claimed. The guide explicitly performs build before
upload and requests errors if it fails. Hardware status remains pending regardless
of host results. CRC integration, per-node raw bias+independent verify, source/epoch
management and two/eight-node tests follow this preliminary functional screen.

## Primary references checked 12/12/2026

1. Bosch Sensortec, *BMI270 Datasheet*, BST-BMI270-DS000-08, rev1.6, March2026:
   register map CHIP_ID/ERR_REG/INTERNAL_STATUS, data sensitivity and primary SPI
   section6.4. [Manufacturer PDF](https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf).
2. Bosch vendor implementation in `lib/BoschBMI270SensorAPI/`, exact snapshot above;
   see `SOURCE_SNAPSHOT.json` and `bmi2_get_regs`, `bmi2_sec_init`, `bmi270_init`.
3. Espressif, [DevKitC-1 v1.1 guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html),
   N16R8 and header mapping10–13; OctalPSRAM excludes35–37. This does not verify the
   particular third-party BMI270 breakout's schematic or internal supply.
4. Espressif, [Arduino SPI API](https://docs.espressif.com/projects/arduino-esp32/en/latest/api/spi.html),
   SPIClass/SPISettings and custom pins.
5. PlatformIO, [lib_dir](https://docs.platformio.org/en/latest/projectconf/sections/platformio/options/directory/lib_dir.html)
   and [run](https://docs.platformio.org/en/latest/core/userguide/cmd_run.html),
   default project library directory and `-e/-t/--upload-port`.
