"""Shared experimental MEKF variant for SPI8 demo and offline comparison."""
import math

import numpy as np
from attitude_ekf import AttitudeEKF, advance, gravity_jacobian, right_jacobian


VERIFY = (65, 125)
CONTINUOUS = "continuous"
HOLD = "hold_after_verify"


def recorded_policy(meta):
    """Historical demo logs predate the opt-in bias policy."""
    policy = meta.get("bias_policy", CONTINUOUS)
    if policy not in (CONTINUOUS, HOLD):
        raise ValueError("Unknown recorded bias policy")
    return policy


class HeldBias(AttitudeEKF):
    """Experimental Schmidt-style update. Only the nuisance bias gain is zero.

    Prediction and initialization are inherited. Keep the six-state covariance,
    including bias uncertainty. Joseph update must use the *actual* gain.
    """

    def __init__(self, method):
        if method not in (HOLD, "fit_only"):
            raise ValueError("Unknown bias policy")
        super().__init__()
        self.method = method
        self.held = method == "fit_only"

    def update(self, time_s, acc_g, gyro_session_corrected_dps):
        if time_s >= VERIFY[1]:
            self.held = True
        return super().update(time_s, acc_g, gyro_session_corrected_dps)

    def _correct_gravity(self, acc, norm):
        if not self.held:
            return super()._correct_gravity(acc, norm)
        # Same pre-update tests as AttitudeEKF. Do not restore b after using
        # an unconstrained gain: that would leave an inconsistent covariance.
        cfg = self.config
        h, E, H = gravity_jacobian(self.q)
        z = acc / norm
        angle = math.degrees(math.acos(float(np.clip(h @ z, -1., 1.))))
        if abs(norm - 1) > cfg.accel_norm_tolerance_g:
            return False, 'ACCEL_NORM_REJECTED', None, angle
        if angle > cfg.max_innovation_deg:
            return False, 'ACCEL_DIRECTION_REJECTED', None, angle
        residual = E.T @ (z - h)
        R = np.eye(2) * cfg.accel_direction_sigma**2
        S = H @ self.P @ H.T + R
        nis = float(residual @ np.linalg.solve(S, residual))
        if nis > cfg.nis_limit:
            return False, 'ACCEL_NIS_REJECTED', nis, angle
        K = np.linalg.solve(S, H @ self.P).T
        K[:3] = (np.eye(3) - np.outer(h, h)) @ K[:3]
        K[3:] = 0.
        delta = K[:3] @ residual
        self.q = advance(self.q, delta, 1.)
        A = np.eye(6) - K @ H
        posterior = A @ self.P @ A.T + K @ R @ K.T
        reset = np.eye(6)
        reset[:3, :3] = right_jacobian(delta)
        self.P = reset @ posterior @ reset.T
        return True, 'GRAVITY_UPDATED', nis, angle
