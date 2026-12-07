"""Tung raw-frame prototype v1. Pure Python; no serial or hardware dependencies."""
from dataclasses import dataclass
from enum import IntEnum
import struct
import zlib

HEADER = struct.Struct('<2sBBIIQBBH')
RECORD = struct.Struct('<BBbBIQI6h')
BODY_SIZE = HEADER.size + 8*RECORD.size + 4  # 284
MAX_ENCODED = BODY_SIZE + BODY_SIZE//254 + 1  # excludes 0 delimiter: 286
MAX_WIRE = MAX_ENCODED+1
MASK32 = 0xffffffff


class Status(IntEnum):
    OK = 0
    NOT_READY = 1
    IO_ERROR = 2
    OFFLINE = 3
    STALE = 4


@dataclass(frozen=True)
class Node:
    node_id: int
    status: int
    api_result: int
    read_seq: int
    t_read_us: int
    sensor_time: int
    axes: tuple


@dataclass(frozen=True)
class Frame:
    frame_seq: int
    boot_id: int
    t_frame_us: int
    synthetic: bool
    nodes: tuple


def uint(value, bits, name):
    if type(value) is not int or not 0 <= value < 1 << bits:
        raise ValueError(f'{name}: invalid uint{bits}')


def validate(frame):
    uint(frame.frame_seq, 32, 'frame_seq')
    uint(frame.boot_id, 32, 'boot_id')
    uint(frame.t_frame_us, 64, 't_frame_us')
    if type(frame.synthetic) is not bool or len(frame.nodes) != 8:
        raise ValueError('source mode / node count')
    if {n.node_id for n in frame.nodes} != set(range(8)):
        raise ValueError('need unique NodeID 0..7')
    for n in frame.nodes:
        uint(n.node_id, 8, 'node_id')
        if type(n.status) not in (int, Status) or n.status not in range(5):
            raise ValueError('unknown status')
        if type(n.api_result) is not int or not -128 <= n.api_result <= 127:
            raise ValueError('invalid api_result')
        uint(n.read_seq, 32, 'read_seq')
        uint(n.t_read_us, 64, 't_read_us')
        uint(n.sensor_time, 24, 'sensor_time')
        if n.t_read_us < frame.t_frame_us:
            raise ValueError('read/attempt precedes batch start')
        if len(n.axes) != 6 or any(type(v) is not int or not -32768 <= v <= 32767 for v in n.axes):
            raise ValueError('axes need six signed int16 counts')
        if n.status == Status.OK and n.api_result != 0:
            raise ValueError('OK status with API error')
        if n.status == Status.IO_ERROR and n.api_result == 0:
            raise ValueError('IO_ERROR without API error')
        if n.status != Status.OK and (n.sensor_time != 0 or any(n.axes)):
            raise ValueError('invalid node must have zero placeholders, not cached data')


def cobs_encode(data):
    encoded = bytearray([0])
    code_at, code = 0, 1
    for value in data:
        if value == 0:
            encoded[code_at] = code
            code_at = len(encoded)
            encoded.append(0)
            code = 1
        else:
            encoded.append(value)
            code += 1
            if code == 255:
                encoded[code_at] = code
                code_at = len(encoded)
                encoded.append(0)
                code = 1
    encoded[code_at] = code
    return bytes(encoded)


def cobs_decode(data):
    if not data or 0 in data:
        raise ValueError('cobs: empty block or embedded delimiter')
    decoded = bytearray()
    i = 0
    while i < len(data):
        code = data[i]
        end = i+code
        if end > len(data):
            raise ValueError('cobs: truncated run')
        decoded.extend(data[i+1:end])
        i = end
        if code != 255 and i < len(data):
            decoded.append(0)
    return bytes(decoded)


def pack_body(frame):
    validate(frame)
    body = bytearray(HEADER.pack(b'T8', 1, 1, frame.frame_seq, frame.boot_id,
                                frame.t_frame_us, 8, int(frame.synthetic), RECORD.size))
    for n in sorted(frame.nodes, key=lambda node: node.node_id):
        body.extend(RECORD.pack(n.node_id, int(n.status), n.api_result, 0,
                                n.read_seq, n.t_read_us, n.sensor_time, *n.axes))
    body.extend(struct.pack('<I', zlib.crc32(body)))
    return bytes(body)


def encode(frame):
    return cobs_encode(pack_body(frame))+b'\x00'


def decode_block(encoded):
    body = cobs_decode(encoded)
    if len(body) != BODY_SIZE:
        raise ValueError('size: unexpected raw-frame length')
    crc, = struct.unpack_from('<I', body, len(body)-4)
    if zlib.crc32(body[:-4]) != crc:
        raise ValueError('crc: mismatch')
    magic, version, kind, seq, boot, timestamp, count, flags, record_bytes = HEADER.unpack_from(body)
    if (magic, version, kind, count, record_bytes) != (b'T8', 1, 1, 8, RECORD.size) or flags & ~1:
        raise ValueError('schema: unsupported header')
    nodes = []
    for i in range(8):
        identity, status, result, reserved, nseq, t, sensor, *axes = RECORD.unpack_from(body, HEADER.size+i*RECORD.size)
        if reserved != 0:
            raise ValueError('schema: reserved node byte')
        nodes.append(Node(identity, status, result, nseq, t, sensor, tuple(axes)))
    frame = Frame(seq, boot, timestamp, bool(flags & 1), tuple(nodes))
    validate(frame)
    return frame


class StreamDecoder:
    """Bounded packet buffer. Reject overflow until next zero; never parse partial EOF."""
    def __init__(self):
        self.buffer = bytearray()
        self.discarding = False
        self.stats = dict(accepted=0, rejected=0, crc_errors=0,
                          oversized=0, empty_delimiters=0, truncated_eof=0)

    def feed(self, chunk):
        frames = []
        for value in chunk:
            if value == 0:
                if self.discarding:
                    self.discarding = False
                    self.buffer.clear()
                    continue
                if not self.buffer:
                    self.stats['empty_delimiters'] += 1
                    continue
                block = bytes(self.buffer)
                self.buffer.clear()
                try:
                    frame = decode_block(block)
                except ValueError as error:
                    self.stats['rejected'] += 1
                    if str(error).startswith('crc:'):
                        self.stats['crc_errors'] += 1
                else:
                    frames.append(frame)
                    self.stats['accepted'] += 1
            elif not self.discarding:
                if len(self.buffer) >= MAX_ENCODED:
                    self.stats['oversized'] += 1
                    self.buffer.clear()
                    self.discarding = True
                else:
                    self.buffer.append(value)
        return frames

    def finish(self):
        if self.buffer or self.discarding:
            self.stats['truncated_eof'] += 1
        self.buffer.clear()
        self.discarding = False


class SequenceQC:
    """Counters refer to emitted/read records, NOT internal ADC sample counts.

    No clock aging timeout is inferred from an offline stream. A live receiver still
    needs an independent monotonic host timeout to invalidate the last displayed pose.
    """
    def __init__(self):
        self.last = None
        self.nodes = {}
        self.stats = dict(frame_missing_observed=0, frame_duplicates=0,
                          frame_reversed=0, frame_nonincreasing_time=0,
                          node_missing_observed=0, node_bad_order=0,
                          invalid_node_records=0, boot_changes=0,
                          complete_frames=0, partial_or_bad_frames=0)

    def observe(self, frame):
        validate(frame)
        if self.last and frame.boot_id != self.last.boot_id:
            self.stats['boot_changes'] += 1
            self.last = None
            self.nodes.clear()
        if self.last:
            delta = (frame.frame_seq-self.last.frame_seq) & MASK32
            if delta == 0:
                self.stats['frame_duplicates'] += 1
                return False
            if delta >= 0x80000000:
                self.stats['frame_reversed'] += 1
                return False
            if frame.t_frame_us <= self.last.t_frame_us:
                self.stats['frame_nonincreasing_time'] += 1
                return False
            self.stats['frame_missing_observed'] += delta-1
        complete = True
        for n in frame.nodes:
            if n.status != Status.OK:
                complete = False
                self.stats['invalid_node_records'] += 1
                continue
            if n.node_id in self.nodes:
                seq, time = self.nodes[n.node_id]
                delta = (n.read_seq-seq) & MASK32
                if delta == 0 or delta >= 0x80000000 or n.t_read_us <= time:
                    self.stats['node_bad_order'] += 1
                    complete = False
                    continue
                self.stats['node_missing_observed'] += delta-1
            self.nodes[n.node_id] = (n.read_seq, n.t_read_us)
        self.last = frame
        self.stats['complete_frames' if complete else 'partial_or_bad_frames'] += 1
        return complete


def fixture(index):
    """Deterministic edge values for independent C++ interoperability tests."""
    timestamp = (1 << 40)+index*10000
    seq = (0xfffffff0+index) & MASK32
    nodes = []
    for identity in range(8):
        bad = index % 17 == 0 and identity == 3
        axes = tuple(((index*997+identity*811+j*10711) & 0xffff)-32768 for j in range(6))
        nodes.append(Node(identity, Status.IO_ERROR if bad else Status.OK, -1 if bad else 0,
                          seq, timestamp+identity*200,
                          0 if bad else (0xffffe0+index*256+identity) & 0xffffff,
                          (0,)*6 if bad else axes))
    return Frame(seq, 0x1234abcd, timestamp, True, tuple(nodes))
