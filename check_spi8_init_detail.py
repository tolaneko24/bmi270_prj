"""Diagnose all eight BMI270 initialization paths without starting acquisition."""
import argparse
import json
from pathlib import Path
import secrets
import struct
import time

from capture_spi_eight import BAUD, CS, SUPPORTED_CS_MAPS, Decoder, add_cs_option, selected_cs_map

INIT_DIAG = 5
DIAG_END = 6
DETAIL = struct.Struct("<6BbB4b5b5B")
NOT_RUN = 127
EXPECTED_CHIP_ID = 0x24
CONFIG_STAGES = ("get_sensor_config", "set_sensor_config", "enable_accel_gyro", "disable_aps")
READBACK_STAGES = ("chip_id", "internal_status", "error_register", "power_control", "sensor_config")
CHECKS = ("chip_id", "internal_status", "error_register", "power_control", "accel_config", "gyro_config")
ERRORS = {
    0: "BMI2_OK", -1: "BMI2_E_NULL_PTR", -2: "BMI2_E_COM_FAIL",
    -3: "BMI2_E_DEV_NOT_FOUND", -4: "BMI2_E_OUT_OF_RANGE",
    -5: "BMI2_E_ACC_INVALID_CFG", -6: "BMI2_E_GYRO_INVALID_CFG",
    -7: "BMI2_E_ACC_GYR_INVALID_CFG", -8: "BMI2_E_INVALID_SENSOR",
    -9: "BMI2_E_CONFIG_LOAD", -13: "BMI2_E_SET_APS_FAIL",
}


def rc_value(value):
    return None if value == NOT_RUN else value


def decode_node(payload, expected_node, cs_map):
    if len(payload) != DETAIL.size:
        raise ValueError("invalid INIT_DIAG payload length")
    node, cs, passed, reads, dummy, chip, init, load, *tail = DETAIL.unpack(payload)
    config, readback = tail[:4], tail[4:9]
    rb_chip, status, err, power, bits = tail[9:]
    if (node != expected_node or node not in range(8) or cs != cs_map[node]
            or passed not in (0, 1) or reads > 2 or init == NOT_RUN or bits > 63):
        raise ValueError("invalid INIT_DIAG node/order/map/fields")
    # Firmware short-circuits after the first failed API call.
    reached = True
    for rc in (init, *config, *readback):
        if (rc == NOT_RUN) == reached:
            raise ValueError("inconsistent INIT_DIAG stage sequence")
        reached = reached and rc == 0
    if init == 0 and (reads != 2 or chip != EXPECTED_CHIP_ID):
        raise ValueError("inconsistent successful driver identity")
    if bool(passed) != (reached and bits == 63) or (not reached and bits != 0):
        raise ValueError("inconsistent INIT_DIAG verdict")
    if reached:
        expected = (int(rb_chip == EXPECTED_CHIP_ID) | (2 * int(status & 15 == 1))
                    | (4 * int(err == 0)) | (8 * int(power & 6 == 6)))
        if bits & 15 != expected:
            raise ValueError("inconsistent readback checks")
    stage, failure_rc = None, None
    if init:
        stage = "chip_id" if init == -3 else "driver_config_load" if init == -9 else "driver_init"
        failure_rc = init
    else:
        for name, rc in zip(CONFIG_STAGES, config):
            if rc != 0:
                stage, failure_rc = "configure." + name, rc
                break
        if stage is None:
            for name, rc in zip(READBACK_STAGES, readback):
                if rc != 0:
                    stage, failure_rc = "readback." + name, rc
                    break
        if stage is None and bits != 63:
            stage = "readback_mismatch"
    return {
        "node": node, "cs_gpio": cs, "status": "PASS" if passed else "FAIL",
        "expected_chip_id": EXPECTED_CHIP_ID,
        "first_chip_id_unvalidated": dummy if reads >= 1 else None,
        "chip_id": chip if reads >= 2 else None,
        "driver_init_rc": init,
        "driver_load_status": load if init in (0, -9) else None,
        "configure_rc": dict(zip(CONFIG_STAGES, map(rc_value, config))),
        "readback_rc": dict(zip(READBACK_STAGES, map(rc_value, readback))),
        "readback": dict(zip(READBACK_STAGES[:4],
                             (value if rc == 0 else None
                              for value, rc in zip((rb_chip, status, err, power), readback)))),
        "readback_checks": {name: bool(bits & (1 << i)) if reached else None
                            for i, name in enumerate(CHECKS)},
        "failure_stage": stage, "failure_rc": failure_rc,
        "failure_name": ERRORS.get(failure_rc) if failure_rc is not None else None,
    }


def hexbyte(value):
    return "--" if value is None else f"0x{value:02X}"


def format_node(row):
    rb = row["readback"]
    detail = ""
    if row["failure_stage"]:
        detail = f" | {row['failure_stage']}"
        if row["failure_rc"] is not None:
            detail += f" ({row['failure_rc']} {row['failure_name'] or 'Bosch rc'})"
        failed = [k for k, v in row["readback_checks"].items() if v is False]
        if failed:
            detail += ": " + ", ".join(failed)
    return (f"N{row['node']} GPIO{row['cs_gpio']:2} | CHIP_ID {hexbyte(row['chip_id'])} "
            f"| init_rc {row['driver_init_rc']:3} | load {hexbyte(row['driver_load_status'])} "
            f"| RB_ID {hexbyte(rb['chip_id'])} STATUS {hexbyte(rb['internal_status'])} "
            f"ERR {hexbyte(rb['error_register'])} PWR {hexbyte(rb['power_control'])} "
            f"| {row['status']}{detail}")


def diagnose(port, out, nonce, cs_map=CS, *, clock=time.monotonic, notify=print, serial_error=OSError):
    cs_map = tuple(cs_map)
    if cs_map not in SUPPORTED_CS_MAPS:
        raise ValueError("Unsupported SPI8 CS map")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    rows, done, error = [], False, None
    decoder = Decoder()
    with (out/"serial.bin").open("wb") as raw:
        try:
            command = f"\nDIAG8,{nonce:08x}\n".encode("ascii")
            if port.write(command) != len(command):
                raise OSError("short UART command write")
            deadline = clock()+20
            notify("KIEM TRA N0..N7 | CHIP_ID mong doi 0x24 | -- = chua doc")
            while not done:
                if clock() >= deadline:
                    raise TimeoutError("No complete DIAG8 response within 20 s of last packet. "
                                       "Check COM and upload the updated session firmware.")
                chunk = port.read(min(port.in_waiting or 1, 4096))
                raw.write(chunk)
                for kind, session, seq, payload in decoder.feed(chunk):
                    if session != nonce or seq != len(rows) or done:
                        raise ValueError("DIAG8 session/sequence mismatch")
                    if kind == INIT_DIAG and len(rows) < 8:
                        row = decode_node(payload, len(rows), cs_map)
                        rows.append(row)
                        notify(format_node(row))
                    elif kind == DIAG_END and len(rows) == 8 and payload == b"\x08":
                        done = True
                    else:
                        raise ValueError("unexpected DIAG8 packet or premature END")
                    deadline = clock()+20
            if decoder.buffer:
                raise ValueError("trailing partial DIAG8 packet")
        except (ValueError, OSError, serial_error, KeyboardInterrupt) as exc:
            error = str(exc) or type(exc).__name__
    transport_ok = done and error is None and len(rows) == 8
    report = {
        "status": "PASS" if transport_ok and all(r["status"] == "PASS" for r in rows) else "FAIL",
        "transport_complete": transport_ok,
        "error": error,
        "nodes": {f"N{r['node']}": r for r in rows},
        "unchecked_nodes": list(range(len(rows), 8)),
        "expected_cs_gpio": list(cs_map),
        "interpretation": "Initialization diagnostics only; no sampled-data/rate/angle acceptance. "
                          "SPI has no ACK; received bytes and Bosch codes do not identify the exact faulty wire.",
    }
    (out/"report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    if error:
        notify(f"ERROR: {error}")
    notify(f"SAVED: {out/'report.json'} | {len(rows)}/8 nodes | {report['status']}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", required=True)
    parser.add_argument("--out", type=Path, required=True)
    add_cs_option(parser)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Output directory already exists; choose a new one")
    try:
        import serial
    except ImportError:
        parser.exit(1, "Chua co pyserial. Chay: py -m pip install -r requirements.txt\n")
    try:
        with serial.Serial(args.port, BAUD, timeout=.15, write_timeout=2) as port:
            time.sleep(2)
            port.reset_input_buffer()
            report = diagnose(port, args.out, secrets.randbits(32), selected_cs_map(args),
                              serial_error=serial.SerialException)
    except (OSError, serial.SerialException) as exc:
        parser.exit(1, f"Khong mo duoc cong/tep: {exc}\n")
    return int(report["status"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
