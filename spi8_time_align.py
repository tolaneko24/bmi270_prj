"""Causal orientation interpolation on MCU read-time axis, not ADC time."""
from collections import deque
import math

import numpy as np

DELAY_US = 15000
MAX_BRACKET_US = 25000
MAX_AGE_US = 50000


def slerp(a, b, fraction):
    """Shortest-arc interpolation of unit Hamilton quaternions."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if (a.shape != (4,) or b.shape != (4,) or
            not np.isfinite(a).all() or not np.isfinite(b).all() or
            not 0 <= fraction <= 1):
        raise ValueError("invalid quaternion interpolation")
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if min(na, nb) < 1e-12:
        raise ValueError("zero quaternion")
    a, b = a/na, b/nb
    dot = float(np.dot(a, b))
    if dot < 0:
        b, dot = -b, -dot
    dot = min(dot, 1.)
    # Only fall back to normalized linear interpolation at the numerical
    # singularity, so ordinary small rotations retain constant angular speed.
    if dot > 1.-1e-10:
        q = (1-fraction)*a + fraction*b
    else:
        theta = math.acos(dot)
        q = (math.sin((1-fraction)*theta)*a + math.sin(fraction*theta)*b)/math.sin(theta)
    return q/np.linalg.norm(q)


class ReadTimeAligner:
    def __init__(self):
        self.history = [deque(maxlen=8) for _ in range(8)]

    def add(self, node, us, ekf, baseline):
        h = self.history[node]
        if h and us <= h[-1][0]:
            raise ValueError("non-increasing node read timestamp")
        h.append((us, ekf, baseline))

    def at(self, evaluation_us):
        target = evaluation_us-DELAY_US
        qs, bs, bounds = [], [], []
        for h in self.history:
            # Use actual timestamps on both sides; never extrapolate or hold stale.
            left = next((s for s in reversed(h) if s[0] <= target), None)
            right = next((s for s in h if s[0] >= target), None)
            if (left is None or right is None or right[0] > evaluation_us or
                    right[0]-left[0] > MAX_BRACKET_US or
                    evaluation_us-left[0] > MAX_AGE_US):
                return None
            span = right[0]-left[0]
            f = (target-left[0])/span if span else 0.
            qs.append(slerp(left[1],right[1],f))
            bs.append(slerp(left[2],right[2],f))
            bounds.append([left[0],right[0]])
        return dict(target_us=target, bounds_us=bounds,
                    max_bracket_us=max(b-a for a,b in bounds),
                    max_source_age_us=max(evaluation_us-a for a,b in bounds),
                    qs=qs, baselines=bs)
