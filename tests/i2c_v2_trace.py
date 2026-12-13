"""Replay frozen output from the historical I²C V2 host emulator."""
from pathlib import Path
from zipfile import ZipFile

_ARCHIVE = Path(__file__).resolve().parent / "fixtures" / "i2c_v2_host_traces.zip"


def read_i2c_v2_trace(mode: str) -> bytes:
    """Return the original wire bytes; neither compile nor connect to I²C."""
    with ZipFile(_ARCHIVE) as archive:
        return archive.read(f"{mode}.bin")
