"""Decode a saved prototype byte stream to raw-count CSV. Does not open a serial port."""
import sys
from pathlib import Path as _Path
sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
import argparse
import csv
import json
from pathlib import Path
from protocol8 import StreamDecoder, SequenceQC, Status


def decode_file(source, csv_out):
    parser, qc = StreamDecoder(), SequenceQC()
    source, csv_out = Path(source), Path(csv_out)
    if source.resolve() == csv_out.resolve():
        raise ValueError('input and CSV output must differ')
    mode_counts = {'SYNTHETIC': 0, 'HARDWARE_FLAG_ONLY': 0}
    with source.open('rb') as stream, csv_out.open('w', encoding='utf-8', newline='') as target:
        writer = csv.writer(target)
        writer.writerow(['source_mode', 'boot_id', 'frame_seq', 't_frame_us',
                         'frame_complete_for_next_stage', 'node_id', 'status', 'api_result',
                         'read_seq', 't_read_us', 'sensor_time_raw', 'ax_raw', 'ay_raw', 'az_raw',
                         'gx_raw', 'gy_raw', 'gz_raw'])
        while True:
            chunk = stream.read(113)  # deliberately not aligned to packet boundary
            if not chunk:
                break
            for f in parser.feed(chunk):
                complete = qc.observe(f)
                mode = 'SYNTHETIC' if f.synthetic else 'HARDWARE_FLAG_ONLY'
                mode_counts[mode] += 1
                for n in sorted(f.nodes, key=lambda n: n.node_id):
                    valid = n.status == Status.OK
                    writer.writerow([mode, f.boot_id, f.frame_seq, f.t_frame_us, complete,
                                     n.node_id, Status(n.status).name, n.api_result, n.read_seq,
                                     n.t_read_us, n.sensor_time if valid else '',
                                     *(n.axes if valid else ('',)*6)])
    parser.finish()
    return {'decoder': parser.stats, 'qc': qc.stats, 'source_flags': mode_counts,
            'interpretation': 'CRC/schema-accepted records are logged, including duplicates/out-of-order or invalid-node statuses; complete flag is a separate gate. HARDWARE_FLAG_ONLY is an unverified source claim, not proof of acquisition. No unit/bias conversion without session metadata.'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', required=True)
    p.add_argument('--out', required=True)
    args = p.parse_args()
    report = decode_file(args.input, args.out)
    print(json.dumps(report, indent=2))
