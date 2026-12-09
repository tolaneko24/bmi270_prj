"""SYNTHETIC-only eight-node EKF bank; inherits the existing context/epoch guards."""
import numpy as np

from attitude8 import SyntheticAttitudeBank, finite_vector
from attitude_ekf import AttitudeEKF, EKFConfig
from protocol8 import MASK32, Status


class EKFNode:
    def __init__(self, fixed_bias, epoch, accel_scale, gyro_scale, config):
        if not isinstance(epoch, str) or not epoch:
            raise ValueError('Orientation epoch required')
        self.bias = finite_vector(fixed_bias, 3, 'fixed session bias')
        self.epoch = epoch
        self.accel_scale, self.gyro_scale = accel_scale, gyro_scale
        self.core = AttitudeEKF(config)
        self.q = None
        self.previous = None
        self.origin_us = None
        self.blocked_reason = None

    def invalidate(self, reason):
        self.blocked_reason = reason
        self.core.invalidate()
        self.q = self.previous = None

    def update(self, raw):
        if self.blocked_reason:
            raise ValueError('REINIT_REQUIRED: '+self.blocked_reason)
        try:
            if raw.status != Status.OK:
                raise ValueError('NODE_UNAVAILABLE')
            if any(v in (-32768, 32767) for v in raw.axes):
                raise ValueError('RAW_RAIL_VALUE')
            if self.previous is not None:
                seq, timestamp = self.previous
                if raw.read_seq != ((seq+1) & MASK32):
                    raise ValueError('NODE_READ_SEQUENCE_GAP')
                if not 0 < raw.t_read_us-timestamp <= 50000:
                    raise ValueError('NODE_TIME_GAP_OR_REVERSAL')
            else:
                self.origin_us = raw.t_read_us
            acc = np.asarray(raw.axes[:3], dtype=float)/self.accel_scale
            # Fixed calibration is removed here, exactly once. Core learns only
            # the remaining bias through causal gravity corrections.
            gyro = np.asarray(raw.axes[3:], dtype=float)/self.gyro_scale-self.bias
            state = self.core.update((raw.t_read_us-self.origin_us)*1e-6, acc, gyro)
            self.q = state['q']
            self.previous = (raw.read_seq, raw.t_read_us)
            return self.q.tolist()
        except ValueError as error:
            self.invalidate(str(error))
            raise


class SyntheticEKFBank(SyntheticAttitudeBank):
    def __init__(self, *, session_id, boot_id, biases_dps, epochs,
                 accel_counts_per_g=8192., gyro_counts_per_dps=65.536, config=None):
        self.ekf_config = EKFConfig() if config is None else config
        if not isinstance(self.ekf_config, EKFConfig):
            raise ValueError('EKFConfig required')
        super().__init__(session_id=session_id, boot_id=boot_id, biases_dps=biases_dps,
                         epochs=epochs, accel_counts_per_g=accel_counts_per_g,
                         gyro_counts_per_dps=gyro_counts_per_dps)

    def _new_filter(self, bias, epoch):
        return EKFNode(bias, epoch, self.accel_scale, self.gyro_scale, self.ekf_config)
