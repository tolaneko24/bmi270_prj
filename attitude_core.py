"""Six-axis quaternion complementary baseline from the earlier Tung angle pilot.

Hamilton [w,x,y,z], active body-to-world, world +Z up; Rz(yaw)Ry(pitch)Rx(roll).
Fixed per-session bias is subtracted by the caller exactly once. P-only gravity
feedback with kp=2/s by default; no integral bias fit, magnetometer or EKF.
Conceptual reference: Mahony et al., DOI 10.1109/TAC.2008.923738.
This original project pilot is not the full published observer implementation.
"""
import math
import numpy as np


def multiply(q, p):
    w,x,y,z = q
    a,b,c,d = p
    return np.array([w*a-x*b-y*c-z*d, w*b+x*a+y*d-z*c,
                     w*c-x*d+y*a+z*b, w*d+x*c-y*b+z*a])


def from_euler(roll, pitch, yaw=0.0):
    cr,sr = math.cos(roll/2),math.sin(roll/2)
    cp,sp = math.cos(pitch/2),math.sin(pitch/2)
    cy,sy = math.cos(yaw/2),math.sin(yaw/2)
    return np.array([cr*cp*cy+sr*sp*sy, sr*cp*cy-cr*sp*sy,
                     cr*sp*cy+sr*cp*sy, cr*cp*sy-sr*sp*cy])


def up_in_body(q):
    w,x,y,z = q
    return np.array([2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)])


def advance(q, omega_rad_s, dt):
    rotation = np.asarray(omega_rad_s)*dt
    angle = np.linalg.norm(rotation)
    scale = math.sin(angle/2)/angle if angle > 1e-12 else 0.5
    dq = np.r_[math.cos(angle/2), rotation*scale]
    result = multiply(q,dq)
    return result/np.linalg.norm(result)


def to_euler(qs):
    w,x,y,z = qs.T
    roll = np.arctan2(2*(w*x+y*z), 1-2*(x*x+y*y))
    pitch = np.arcsin(np.clip(2*(w*y-z*x),-1,1))
    yaw = np.unwrap(np.arctan2(2*(w*z+x*y), 1-2*(y*y+z*z)))
    return np.degrees(np.column_stack([roll,pitch,yaw]))


def estimate(t, acc, gyro_dps, kp=2.0):
    t,acc,gyro_dps = np.asarray(t),np.asarray(acc),np.asarray(gyro_dps)
    if len(t)<2 or acc.shape!=(len(t),3) or gyro_dps.shape!=(len(t),3):
        raise ValueError("Need at least 2 samples with matching Nx3 sensor arrays.")
    if not all(np.isfinite(v).all() for v in (t,acc,gyro_dps)):
        raise ValueError("Non-finite input.")
    dt = np.diff(t)
    if np.any(dt<=0) or np.any(dt>0.05):
        raise ValueError("Time must increase, with no gap greater than 50 ms.")
    if not math.isfinite(kp) or kp<0:
        raise ValueError("kp must be finite and nonnegative.")
    norm = np.linalg.norm(acc,axis=1)
    if not 0.9<=norm[0]<=1.1:
        raise ValueError("Start at rest near 1 g to initialize tilt.")
    if np.any(norm<1e-8):
        raise ValueError("Zero acceleration vector in input; inspect data.")
    roll0 = math.atan2(acc[0,1],acc[0,2])
    pitch0 = math.atan2(-acc[0,0],math.hypot(acc[0,1],acc[0,2]))
    init = from_euler(roll0,pitch0)
    fused = np.empty((len(t),4)); pure = np.empty_like(fused)
    fused[0]=init; pure[0]=init
    # A broad norm gate is only a heuristic. It does NOT establish stillness
    # or remove acceleration that changes direction while keeping norm near 1 g.
    eligible = (norm>=0.9)&(norm<=1.1)
    innovation = np.zeros(len(t))
    for i in range(1,len(t)):
        omega = np.radians((gyro_dps[i-1]+gyro_dps[i])*0.5)
        feedback = np.zeros(3)
        predicted = up_in_body(fused[i-1])
        measured = acc[i-1]/norm[i-1]
        innovation[i-1]=math.degrees(math.acos(float(np.clip(measured@predicted,-1,1))))
        if eligible[i-1]:
            feedback = kp*np.cross(measured,predicted)
        fused[i]=advance(fused[i-1],omega+feedback,dt[i-1])
        pure[i]=advance(pure[i-1],omega,dt[i-1])
    innovation[-1]=math.degrees(math.acos(float(np.clip(
        (acc[-1]/norm[-1])@up_in_body(fused[-1]),-1,1))))
    return dict(q=fused, q_gyro=pure, euler=to_euler(fused),
                euler_gyro=to_euler(pure),acc_norm=norm,
                gravity_correction_eligible=eligible,innovation_deg=innovation)
