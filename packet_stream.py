"""RAW8 v1 plus type-2 bounded CRC-protected JSON events. No serial dependency."""
from dataclasses import dataclass
import json
import struct
import zlib
from protocol8 import (HEADER, Frame, cobs_encode, cobs_decode, decode_block, encode)

MAX_JSON = 2048
MAX_BODY = 24+MAX_JSON+4
MAX_BLOCK = MAX_BODY+MAX_BODY//254+1


@dataclass(frozen=True)
class Event:
    seq: int
    boot_id: int
    time_us: int
    synthetic: bool
    data: dict


def encode_event(event):
    data = json.dumps(event.data, separators=(',', ':'), allow_nan=False).encode('utf-8')
    if not 1 <= len(data) <= MAX_JSON:
        raise ValueError('event size')
    body = HEADER.pack(b'T8', 1, 2, event.seq, event.boot_id, event.time_us, 0,
                       int(event.synthetic), len(data))+data
    return cobs_encode(body+struct.pack('<I', zlib.crc32(body)))+b'\0'


def decode_packet(block):
    body = cobs_decode(block)
    if not 28 <= len(body) <= MAX_BODY:
        raise ValueError('size: packet')
    if zlib.crc32(body[:-4]) != struct.unpack_from('<I', body, len(body)-4)[0]:
        raise ValueError('crc: mismatch')
    magic, version, kind, seq, boot, timestamp, count, flags, size = HEADER.unpack_from(body)
    if magic != b'T8' or version != 1 or flags & ~1:
        raise ValueError('schema: header')
    if kind == 1:
        return decode_block(block)
    if kind != 2 or count != 0 or not 1 <= size <= MAX_JSON or len(body) != 28+size:
        raise ValueError('schema: event header')
    try:
        def invalid_constant(value):
            raise ValueError('nonfinite JSON constant')
        payload = json.loads(body[24:-4].decode('utf-8'), parse_constant=invalid_constant)
    except (ValueError, UnicodeError, RecursionError) as error:
        raise ValueError('schema: JSON') from error
    if type(payload) is not dict or type(payload.get('event')) is not str:
        raise ValueError('schema: event object')
    return Event(seq, boot, timestamp, bool(flags & 1), payload)


class PacketDecoder:
    def __init__(self):
        self.buffer = bytearray()
        self.dropping = False
        self.stats = dict(accepted=0, data_frames=0, events=0, rejected=0,
                          crc_errors=0, oversized=0, truncated_eof=0)

    def feed(self, chunk):
        result = []
        self.snapshots = []
        for value in chunk:
            if value == 0:
                if self.dropping:
                    self.dropping = False
                    self.buffer.clear()
                    continue
                if not self.buffer:
                    continue
                block = bytes(self.buffer)
                self.buffer.clear()
                try:
                    item = decode_packet(block)
                except ValueError as error:
                    self.stats['rejected'] += 1
                    if str(error).startswith('crc:'):
                        self.stats['crc_errors'] += 1
                else:
                    result.append(item)
                    self.stats['accepted'] += 1
                    self.stats['events' if isinstance(item, Event) else 'data_frames'] += 1
                    self.snapshots.append(dict(self.stats))
            elif not self.dropping:
                if len(self.buffer) >= MAX_BLOCK:
                    self.stats['oversized'] += 1
                    self.buffer.clear()
                    self.dropping = True
                else:
                    self.buffer.append(value)
        return result

    def finish(self):
        if self.buffer or self.dropping:
            self.stats['truncated_eof'] += 1
        self.buffer.clear()
        self.dropping = False
