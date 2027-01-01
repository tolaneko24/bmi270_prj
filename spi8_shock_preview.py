"""Display-only continuation after clipping. Never feeds the measured outputs."""
from copy import deepcopy

from pelvis_yaw import pelvic_points
from spi8_time_align import ReadTimeAligner, DELAY_US

QUIET_US = 300_000  # UI holdoff after a rail, not a stillness or accuracy test.
AXES = ("ax", "ay", "az", "gx", "gy", "gz")


class ShockPreview:
    """Fork the last good states once. Clipped rates are limits, not recovered data."""

    def __init__(self, filters, distances_mm, start_us, snapshot):
        self.filters = deepcopy(filters)
        self.distances = [d/1000 for d in distances_mm]
        self.start_us = start_us
        self.snapshot = snapshot
        self.aligner = ReadTimeAligner()
        self.next_us = 0
        self.last_clip_us = None
        self.events = []
        self.frames = 0
        self.last_frame_s = None

    def add(self, row):
        node, _, seq, us, _, *axes = row
        t = (us-self.start_us)/1e6
        clipped = [name for name, v in zip(AXES, axes) if v in (-32768, 32767)]
        if clipped:
            if self.last_clip_us is None or us-self.last_clip_us >= QUIET_US:
                self.events.append(dict(start_s=t, rows=0, axes_by_node={}, resumed_s=None))
                print(f"QC FAIL: bao hoa N{node} {','.join(clipped)} @ {t:.3f}s. Chi xem truoc.", flush=True)
            event = self.events[-1]
            event.update(end_s=t, rows=event["rows"]+1)
            keys = event["axes_by_node"].setdefault(f"N{node}", [])
            keys.extend(a for a in clipped if a not in keys)
            self.last_clip_us = us
            self.snapshot(dict(status="SHOCK_HOLD", t_eval_us=us, t_s=t, points_m=[],
                               detail=f"N{node} {','.join(clipped)}"))
        # Use the actual bounded readings only in this private visual estimate.
        # No bias refit, heading reset, gap bridging or replacement of raw records.
        ekf, cf, _, _ = self.filters[node].step_for_display(t, axes)
        self.aligner.add(node, us, ekf, cf)
        if us < self.last_clip_us+QUIET_US or us < self.next_us:
            return
        self.next_us = us+25_000
        aligned = self.aligner.at(us)
        if aligned is None:
            self.snapshot(dict(status="PREVIEW_GAP", t_eval_us=us, points_m=[]))
            return
        frame_s = (us-DELAY_US-self.start_us)/1e6
        points = pelvic_points(aligned["qs"], self.distances)
        baseline = pelvic_points(aligned["baselines"], self.distances)
        if self.events[-1]["resumed_s"] is None:
            self.events[-1]["resumed_s"] = frame_s
        self.last_frame_s = frame_s
        self.frames += 1
        self.snapshot(dict(status="PREVIEW_ONLY", frame_seq=-self.frames,
                           t_s=frame_s, t_eval_us=us, pelvis_points_m=points,
                           pelvis_baseline_points_m=baseline))

    def report(self):
        return dict(events=self.events, preview_frames_generated=self.frames,
                    last_preview_s=self.last_frame_s, holdoff_ms=QUIET_US//1000,
                    note="Clipping: FAIL. From first rail only a visual estimate using bounded rates. "
                         "Heading may be wrong. Not scored or written to orientation.csv/curve.jsonl.")
