"""B4.7.2 host-only bank of eight six-axis filters, SYNTHETIC input only.

Uses the existing attitude_core math without changing the one-node live path.
This is not an eight-SPI driver, capture validator, EKF or calibration service.
Missing/bad samples latch the affected node until an explicit new epoch is set.
"""
import math

import numpy as np

from attitude_core import advance, from_euler, up_in_body
from curve_pipeline import CONVENTION, SCHEMA
from protocol8 import Frame, MASK32, Status, validate


def finite_vector(value, size, name):
    result = np.array(value, dtype=float, copy=True)
    if result.shape != (size,) or not np.isfinite(result).all():
        raise ValueError(f'{name}: need {size} finite values')
    return result


class NodeFilter:
    """Independent bias, quaternion and read clock. No online bias refit."""

    def __init__(self, bias_dps, epoch, accel_scale, gyro_scale, kp):
        if not isinstance(epoch, str) or not epoch:
            raise ValueError('Nonempty orientation epoch required')
        self.bias = finite_vector(bias_dps, 3, 'bias')
        self.epoch = epoch
        self.accel_scale = accel_scale
        self.gyro_scale = gyro_scale
        self.kp = kp
        self.q = None
        self.previous = None
        self.blocked_reason = None

    def invalidate(self, reason):
        self.blocked_reason = reason
        # Never retain a usable orientation after an unknown motion interval.
        self.q = None
        self.previous = None

    def update(self, node):
        if self.blocked_reason:
            raise ValueError('REINIT_REQUIRED: ' + self.blocked_reason)
        try:
            if node.status != Status.OK:
                raise ValueError('NODE_UNAVAILABLE')
            if any(v in (-32768, 32767) for v in node.axes):
                raise ValueError('RAW_RAIL_VALUE')
            acc = np.asarray(node.axes[:3], dtype=float) / self.accel_scale
            gyro = np.asarray(node.axes[3:], dtype=float) / self.gyro_scale - self.bias
            norm = float(np.linalg.norm(acc))
            if norm < 1e-8:
                raise ValueError('ZERO_ACCEL_VECTOR')
            if self.previous is None:
                if not .9 <= norm <= 1.1:
                    raise ValueError('INITIAL_ACCEL_NOT_NEAR_1G')
                self.q = from_euler(math.atan2(acc[1], acc[2]),
                                    math.atan2(-acc[0], math.hypot(acc[1], acc[2])))
            else:
                seq, timestamp, old_acc, old_gyro, old_norm = self.previous
                if node.read_seq != ((seq + 1) & MASK32):
                    raise ValueError('NODE_READ_SEQUENCE_GAP')
                dt = (node.t_read_us - timestamp) * 1e-6
                if not 0 < dt <= .05:
                    raise ValueError('NODE_TIME_GAP_OR_REVERSAL')
                omega = np.radians((old_gyro + gyro) * .5)
                correction = np.zeros(3)
                if .9 <= old_norm <= 1.1:
                    correction = self.kp * np.cross(old_acc / old_norm, up_in_body(self.q))
                self.q = advance(self.q, omega + correction, dt)
            self.previous = (node.read_seq, node.t_read_us, acc, gyro, norm)
            return self.q.tolist()
        except ValueError as error:
            self.invalidate(str(error))
            raise


class SyntheticAttitudeBank:
    """Explicit simulation context. Deliberately refuses measured frames.

    Per-node faults isolate that node. Source/boot/session/frame discontinuities
    block the entire bank. A new bank is required after a global discontinuity.
    Restarting a node changes its reference epoch; the curve layer must reject
    its old common-heading calibration until explicitly recalibrated.
    """

    def __init__(self, *, session_id, boot_id, biases_dps, epochs,
                 accel_counts_per_g=8192., gyro_counts_per_dps=65.536, kp=2.):
        if not isinstance(session_id, str) or not session_id:
            raise ValueError('Session required')
        if type(boot_id) is not int or not 0 <= boot_id <= MASK32:
            raise ValueError('uint32 boot required')
        for value in (accel_counts_per_g, gyro_counts_per_dps):
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise ValueError('Positive finite scale required')
        if type(kp) not in (int, float) or not math.isfinite(kp) or kp < 0:
            raise ValueError('Finite nonnegative kp required')
        biases = np.array(biases_dps, dtype=float, copy=True)
        if biases.shape != (8, 3) or not np.isfinite(biases).all() or len(epochs) != 8:
            raise ValueError('Eight independent bias and epoch entries required')
        self.session_id = session_id
        self.boot_id = boot_id
        self.accel_scale = accel_counts_per_g
        self.gyro_scale = gyro_counts_per_dps
        self.kp = kp
        self.filters = [self._new_filter(biases[i], epochs[i]) for i in range(8)]
        self.used_epochs = [{epochs[i]} for i in range(8)]
        self.previous = None
        self.blocked_reason = None

    def _new_filter(self, bias, epoch):
        return NodeFilter(bias, epoch, self.accel_scale, self.gyro_scale, self.kp)

    def restart_node(self, node_id, *, bias_dps, epoch):
        if self.blocked_reason:
            raise ValueError('STREAM_BLOCKED: create a new explicit context')
        if type(node_id) is not int or node_id not in range(8):
            raise ValueError('NodeID must be 0..7')
        if not isinstance(epoch, str) or not epoch or epoch in self.used_epochs[node_id]:
            raise ValueError('Restart requires a new, never-reused orientation epoch')
        replacement = self._new_filter(bias_dps, epoch)
        self.filters[node_id] = replacement
        self.used_epochs[node_id].add(epoch)

    def update(self, frame, *, session_id):
        if self.blocked_reason:
            raise ValueError('STREAM_BLOCKED: ' + self.blocked_reason)
        try:
            if not isinstance(frame, Frame):
                raise ValueError('Protocol8 Frame required')
            validate(frame)
            if frame.synthetic is not True:
                raise ValueError('SYNTHETIC_ONLY: measured frames require a future validated adapter')
            if frame.boot_id != self.boot_id or session_id != self.session_id:
                raise ValueError('BOOT_OR_SESSION_CHANGE')
            if self.previous is not None:
                seq, timestamp = self.previous
                if frame.frame_seq != ((seq + 1) & MASK32):
                    raise ValueError('FRAME_SEQUENCE_GAP')
                if frame.t_frame_us <= timestamp:
                    raise ValueError('NONINCREASING_FRAME_TIME')
        except (ValueError, TypeError, AttributeError) as error:
            self.blocked_reason = str(error)
            for tracker in self.filters:
                tracker.invalidate('STREAM_BLOCKED')
            raise ValueError(str(error)) from error

        nodes = []
        diagnostics = []
        for raw in sorted(frame.nodes, key=lambda item: item.node_id):
            tracker = self.filters[raw.node_id]
            try:
                q_bs = tracker.update(raw)
                status, detail = 'OK', 'UPDATED'
            except ValueError as error:
                q_bs = None
                status = 'OFFLINE' if raw.status == Status.OFFLINE else 'INVALID'
                detail = str(error)
            nodes.append(dict(node_id=raw.node_id, mode='SYNTHETIC', status=status,
                              q_bs=q_bs, t_read_us=raw.t_read_us,
                              orientation_epoch=tracker.epoch))
            diagnostics.append(dict(node_id=raw.node_id, status=status, detail=detail))
        self.previous = (frame.frame_seq, frame.t_frame_us)
        orientation = dict(schema=SCHEMA, mode='SYNTHETIC', frame_seq=frame.frame_seq,
                           boot_id=frame.boot_id, session_id=self.session_id,
                           clock_domain='mcu_read_us',
                           t_eval_us=max(n.t_read_us for n in frame.nodes),
                           quaternion_convention=CONVENTION, nodes=nodes)
        return orientation, diagnostics
