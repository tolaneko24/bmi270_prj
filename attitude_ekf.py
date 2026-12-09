"""B4.8 six-axis constrained multiplicative error-state EKF, host/offline first.

Hamilton wxyz, active sensor->reference, +Z up. Right/local rotation error:
q_true = q_nominal * Exp(delta_theta); six error states [delta_theta, delta_b].
Input gyro is deg/s AFTER the caller subtracts the fixed session bias once.
The internal bias is the remaining bias, estimated causally, not a new batch fit.
Gravity provides no absolute heading. See docs/EKF_MODEL.md and Solà 1711.02508.
"""
from dataclasses import asdict, dataclass
import math

import numpy as np

from attitude_core import advance, from_euler, to_euler, up_in_body

BACKEND = 'mekf6_gravity_constrained_v1'
MAX_DT_S = .05


def skew(v):
    x, y, z = v
    return np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])


def right_jacobian(phi):
    phi = np.asarray(phi, dtype=float)
    a2 = float(phi @ phi)
    if a2 < 1e-8:
        a = .5 - a2/24 + a2*a2/720
        b = 1/6 - a2/120 + a2*a2/5040
    else:
        angle = math.sqrt(a2)
        a = (1-math.cos(angle))/a2
        b = (angle-math.sin(angle))/(a2*angle)
    W = skew(phi)
    return np.eye(3) - a*W + b*(W@W)


def rotation_exp(phi):
    phi = np.asarray(phi, dtype=float)
    a2 = float(phi @ phi)
    if a2 < 1e-8:
        a = 1 - a2/6 + a2*a2/120
        b = .5 - a2/24 + a2*a2/720
    else:
        angle = math.sqrt(a2)
        a = math.sin(angle)/angle
        b = (1-math.cos(angle))/a2
    W = skew(phi)
    return np.eye(3) + a*W + b*(W@W)


def transition(omega_rad_s, dt):
    """Exact frozen-rate local-error transition, including bias coupling."""
    phi = np.asarray(omega_rad_s)*dt
    result = np.eye(6)
    result[:3, :3] = rotation_exp(-phi)
    result[:3, 3:] = -dt*right_jacobian(phi)
    return result


def process_covariance(omega_rad_s, dt, gyro_density_rad, bias_walk_rad):
    """Integral Phi(s) Qc Phi(s)^T, positive 3-point Gauss-Legendre quadrature.

    Continuous white-rate density -> angle variance proportional to dt.
    Bias walk includes theta/bias cross-covariance, not just a diagonal add-on.
    """
    qc = np.diag([gyro_density_rad**2]*3 + [bias_walk_rad**2]*3)
    result = np.zeros((6, 6))
    for abscissa, weight in ((-math.sqrt(3/5), 5/9), (0., 8/9), (math.sqrt(3/5), 5/9)):
        Phi = transition(omega_rad_s, dt*(abscissa+1)/2)
        result += dt/2*weight*(Phi@qc@Phi.T)
    return (result+result.T)/2


def tangent_basis(up):
    axis = np.eye(3)[int(np.argmin(np.abs(up)))]
    first = np.cross(up, axis)
    first /= np.linalg.norm(first)
    return np.column_stack((first, np.cross(up, first)))


def gravity_jacobian(q):
    h = up_in_body(q)
    E = tangent_basis(h)
    H = np.zeros((2, 6))
    H[:, :3] = E.T@skew(h)
    return h, E, H


@dataclass(frozen=True)
class EKFConfig:
    # Engineering defaults, not noise parameters calibrated for this BMI270.
    gyro_noise_dps_per_sqrt_hz: float = .02
    bias_walk_dps_per_sqrt_s: float = .003
    accel_direction_sigma: float = .01
    initial_tilt_std_deg: float = 2.
    initial_heading_std_deg: float = 45.
    initial_residual_bias_std_dps: float = .2
    accel_norm_tolerance_g: float = .1
    max_innovation_deg: float = 25.
    nis_limit: float = 9.21

    def __post_init__(self):
        for name, value in asdict(self).items():
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise ValueError('Positive finite EKF parameter required: '+name)
        if self.accel_norm_tolerance_g >= .5 or self.max_innovation_deg >= 90:
            raise ValueError('EKF acceleration guards exceed supported range')


class AttitudeEKF:
    """One independent state/covariance. Invalid input/time latches this instance."""

    def __init__(self, config=None):
        self.config = EKFConfig() if config is None else config
        if not isinstance(self.config, EKFConfig):
            raise ValueError('EKFConfig required')
        self.q = None
        self.P = None
        self.bias_rad_s = np.zeros(3)
        self.previous = None
        self.failed = False

    def invalidate(self):
        self.failed = True
        self.q = self.P = self.previous = None

    def _correct_gravity(self, acc, norm):
        config = self.config
        h, E, H = gravity_jacobian(self.q)
        z = acc/norm
        angle = math.degrees(math.acos(float(np.clip(h@z, -1., 1.))))
        if abs(norm-1) > config.accel_norm_tolerance_g:
            return False, 'ACCEL_NORM_REJECTED', None, angle
        if angle > config.max_innovation_deg:
            return False, 'ACCEL_DIRECTION_REJECTED', None, angle
        residual = E.T@(z-h)
        R = np.eye(2)*config.accel_direction_sigma**2
        S = H@self.P@H.T + R
        nis = float(residual@np.linalg.solve(S, residual))
        if nis > config.nis_limit:
            return False, 'ACCEL_NIS_REJECTED', nis, angle
        K = np.linalg.solve(S, H@self.P).T
        # A six-axis gravity update must not apply a correction about gravity.
        # Large heading covariance can otherwise leak nonlinear/linearized tilt
        # errors into yaw. Constrain both corrections to instantaneous observable
        # directions. This is conservative during motion, not an optimal full
        # bias observer. Joseph form below uses this actual constrained gain.
        observable = np.eye(3)-np.outer(h, h)
        K[:3] = observable@K[:3]
        K[3:] = observable@K[3:]
        delta = K@residual
        self.q = advance(self.q, delta[:3], 1.)
        self.bias_rad_s += delta[3:]
        A = np.eye(6)-K@H
        posterior = A@self.P@A.T + K@R@K.T  # Joseph form.
        reset = np.eye(6)
        reset[:3, :3] = right_jacobian(delta[:3])
        self.P = reset@posterior@reset.T
        return True, 'GRAVITY_UPDATED', nis, angle

    def update(self, time_s, acc_g, gyro_session_corrected_dps):
        if self.failed:
            raise ValueError('EKF_BLOCKED: new explicit context required')
        try:
            if not math.isfinite(time_s):
                raise ValueError('Nonfinite EKF time')
            acc = np.array(acc_g, dtype=float, copy=True)
            gyro = np.array(gyro_session_corrected_dps, dtype=float, copy=True)
            if acc.shape != (3,) or gyro.shape != (3,) or not np.isfinite(acc).all() or not np.isfinite(gyro).all():
                raise ValueError('Need finite three-axis EKF input')
            norm = float(np.linalg.norm(acc))
            if norm < 1e-8:
                raise ValueError('Zero acceleration vector')
            config = self.config
            if self.previous is None:
                if abs(norm-1) > config.accel_norm_tolerance_g:
                    raise ValueError('Initialize near static, near 1 g')
                self.q = from_euler(math.atan2(acc[1], acc[2]),
                                    math.atan2(-acc[0], math.hypot(acc[1], acc[2])))
                h = up_in_body(self.q)
                along_up = np.outer(h, h)
                self.P = np.zeros((6, 6))
                self.P[:3, :3] = (math.radians(config.initial_tilt_std_deg)**2*(np.eye(3)-along_up)
                                   + math.radians(config.initial_heading_std_deg)**2*along_up)
                self.P[3:, 3:] = np.eye(3)*math.radians(config.initial_residual_bias_std_dps)**2
                accepted, reason, nis, angle = False, 'INITIALIZED_FROM_ACCEL', None, 0.
            else:
                old_time, old_gyro = self.previous
                dt = time_s-old_time
                if not 0 < dt <= MAX_DT_S+1e-12:
                    raise ValueError('EKF time gap >50 ms/nonpositive; no bridging')
                omega = np.radians((old_gyro+gyro)*.5)-self.bias_rad_s
                Phi = transition(omega, dt)
                Qd = process_covariance(omega, dt, math.radians(config.gyro_noise_dps_per_sqrt_hz),
                                         math.radians(config.bias_walk_dps_per_sqrt_s))
                self.q = advance(self.q, omega, dt)
                self.P = Phi@self.P@Phi.T + Qd
                accepted, reason, nis, angle = self._correct_gravity(acc, norm)
            self.P = (self.P+self.P.T)/2
            if (not np.isfinite(self.q).all() or not np.isfinite(self.bias_rad_s).all()
                    or not np.isfinite(self.P).all() or np.linalg.eigvalsh(self.P)[0] < -1e-12):
                raise ValueError('EKF numerical/covariance failure')
            self.previous = (float(time_s), gyro)
            return dict(q=self.q.copy(), residual_bias_dps=np.degrees(self.bias_rad_s.copy()),
                        covariance_diag=np.diag(self.P).copy(), accel_update_accepted=accepted,
                        accel_update_reason=reason, nis=nis, innovation_deg=angle, acc_norm_g=norm)
        except (ValueError, TypeError, FloatingPointError, np.linalg.LinAlgError) as error:
            self.invalidate()
            raise ValueError(str(error)) from error


def estimate_ekf(t, acc, gyro_session_corrected_dps, config=None):
    t = np.asarray(t, dtype=float)
    acc = np.asarray(acc, dtype=float)
    gyro = np.asarray(gyro_session_corrected_dps, dtype=float)
    if t.ndim != 1 or len(t) < 2 or acc.shape != (len(t), 3) or gyro.shape != (len(t), 3):
        raise ValueError('Need >=2 matching samples, time vector and Nx3 arrays')
    if not all(np.isfinite(v).all() for v in (t, acc, gyro)):
        raise ValueError('Nonfinite EKF input')
    if np.any(np.diff(t) <= 0) or np.any(np.diff(t) > MAX_DT_S+1e-12):
        raise ValueError('EKF time gap >50 ms/nonpositive; no bridging')
    tracker = AttitudeEKF(config)
    states = [tracker.update(time, a, g) for time, a, g in zip(t, acc, gyro)]
    result = {key: np.asarray([state[key] for state in states])
              for key in ('q', 'residual_bias_dps', 'covariance_diag', 'accel_update_accepted',
                          'innovation_deg', 'acc_norm_g')}
    result['accel_update_reason'] = [s['accel_update_reason'] for s in states]
    result['nis'] = [s['nis'] for s in states]
    result['euler'] = to_euler(result['q'])
    return result
