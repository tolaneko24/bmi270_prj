"""Pelvic N0 reference and explicitly confirmed neutral-heading updates.

All quaternions are Hamilton active aligned-mount -> common world.
Offsets are corrections to reported headings, not updates to EKF state/covariance.
"""
import math

from curve_geometry import qaxis, qconjugate, qmul, qnormalize, reconstruct, rotate

PELVIS_NODE = 0
NEUTRAL_WINDOWS = {1: (170, 180), 2: (210, 220), 3: (250, 260)}
MIN_STILL_S = 2.0
MIN_GROUPS = 40
MAX_GAP_S = .15


def wrap(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def pelvic_quaternions(qs):
    if len(qs) != 8:
        raise ValueError("need all 8 orientations")
    inv = qconjugate(qnormalize(qs[PELVIS_NODE]))
    return [qnormalize(qmul(inv, qnormalize(q))) for q in qs]


def pelvic_points(qs, distances_m):
    nodes = [dict(node_id=i, valid=True, q_ws=q, q_sc=(1, 0, 0, 0))
             for i, q in enumerate(pelvic_quaternions(qs))]
    # Integration order remains N0 (pelvis) -> N7 (cranial end).
    return reconstruct(nodes, distances_m)["points_m"]


def relative_heading(qs):
    """Heading of projected mounting tangent about world gravity, in radians.

    None means near vertical / not observable as a projected heading.
    Not an anatomical axial twist angle.
    """
    headings = []
    for q in qs:
        x, y, _ = rotate(q, (1, 0, 0))
        headings.append(math.atan2(y, x) if math.hypot(x, y) >= .2 else None)
    ref = headings[PELVIS_NODE]
    return [None if h is None or ref is None else wrap(h-ref) for h in headings]


class NeutralYaw:
    """Causal output correction: once per explicitly confirmed flat return."""
    def __init__(self, confirmed=()):
        self.confirmed = set(confirmed)
        if not self.confirmed <= NEUTRAL_WINDOWS.keys():
            raise ValueError("neutral-return slots must be 1, 2 or 3")
        self.offsets = [0.] * 8
        self.events = {}
        self.slot = None
        self.buffer = []

    def corrected(self, qs):
        return [qnormalize(qmul(qaxis((0, 0, 1), d), q))
                for q, d in zip(qs, self.offsets)]

    def reject(self):
        self.buffer.clear()

    def step(self, t, qs, acc, gyro):
        slot = next((i for i, (a, b) in NEUTRAL_WINDOWS.items() if a <= t < b), None)
        if slot != self.slot:
            self.reject()
            self.slot = slot
        if slot not in self.confirmed or slot in self.events:
            return
        # User declares that all mounts really returned to the same straight
        # horizontal fixture. These gates can reject bad data, not prove it.
        flat = all(rotate(q, (0, 0, 1))[2] >= math.cos(math.radians(5))
                   for q in qs)
        still = (all(abs(math.hypot(*a)-1.) <= .05 for a in acc) and
                 all(math.hypot(*g) <= 2. for g in gyro))
        headings = relative_heading(qs)
        if not flat or not still or any(h is None for h in headings):
            self.reject()
            return
        if self.buffer and not 0 < t-self.buffer[-1][0] <= MAX_GAP_S:
            self.reject()
        self.buffer.append((t, headings))
        if len(self.buffer) < MIN_GROUPS or t-self.buffer[0][0] < MIN_STILL_S:
            return
        # Circular mean, avoiding a discontinuity at +/-180 degrees.
        mean = [math.atan2(sum(math.sin(h[i]) for _, h in self.buffer),
                           sum(math.cos(h[i]) for _, h in self.buffer))
                for i in range(8)]
        # Require stable projected headings throughout the window as well.
        if any(abs(wrap(h[i]-mean[i])) > math.radians(2)
               for _, h in self.buffer for i in range(8)):
            self.reject()
            return
        self.offsets = [-h for h in mean]
        self.offsets[PELVIS_NODE] = 0.
        self.events[slot] = dict(t_s=t, groups=len(self.buffer),
                                 span_s=t-self.buffer[0][0],
                                 raw_mean_relative_heading_deg=list(map(math.degrees, mean)),
                                 applied_offsets_deg=list(map(math.degrees, self.offsets)))
        self.reject()

    def report(self):
        return dict(reference_node="N0", confirmed_slots=sorted(self.confirmed),
                    slots={str(i): dict(status=("APPLIED" if i in self.events else
                           "NOT_APPLIED" if i in self.confirmed else "UNCONFIRMED"),
                           **self.events.get(i, {})) for i in NEUTRAL_WINDOWS},
                    final_offsets_deg=list(map(math.degrees, self.offsets)),
                    note="User-confirmed same flat fixture only; no absolute heading, no anatomical twist truth.")
