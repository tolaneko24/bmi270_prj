"""Incremental equivalent of attitude_core. No online fit, yaw reset or gap bridging."""
import math
import numpy as np
from attitude_core import advance, from_euler, to_euler, up_in_body


class AttitudeTracker:
    def __init__(self, config, bias_dps, boot_id, kp=2.):
        self.acc_scale=config['accel_counts_per_g'];self.gyro_scale=config['gyro_counts_per_dps']
        self.bias=np.asarray(bias_dps,dtype=float);self.boot=boot_id;self.kp=kp
        if (self.bias.shape!=(3,) or not np.isfinite(self.bias).all() or not math.isfinite(kp) or kp<0
                or not math.isfinite(self.acc_scale) or self.acc_scale<=0
                or not math.isfinite(self.gyro_scale) or self.gyro_scale<=0):
            raise ValueError('Invalid live filter configuration/bias')
        self.q=None;self.pure=None;self.previous=None;self.origin=None
        self.last_yaw=None;self.yaw=None;self.last_pure_yaw=None;self.pure_yaw=None;self.count=0

    def update(self, frame):
        if frame.synthetic or frame.boot_id!=self.boot:
            raise ValueError('Attitude boot/source changed; no merge')
        node=next(n for n in frame.nodes if n.node_id==0)
        if node.status!=0:raise ValueError('N0 invalid; live attitude stopped')
        acc=np.asarray(node.axes[:3],dtype=float)/self.acc_scale
        gyro=np.asarray(node.axes[3:],dtype=float)/self.gyro_scale-self.bias
        norm=float(np.linalg.norm(acc))
        if norm<1e-8:raise ValueError('Zero acceleration vector')
        if self.previous is None:
            if not .9<=norm<=1.1:raise ValueError('Begin at rest near 1 g')
            self.origin=node.t_read_us
            self.q=from_euler(math.atan2(acc[1],acc[2]),math.atan2(-acc[0],math.hypot(acc[1],acc[2])))
            self.pure=self.q.copy()
        else:
            oldseq,oldts,oldacc,oldgyro,oldnorm=self.previous
            if node.read_seq!=oldseq+1:raise ValueError('Attitude read sequence gap/reset')
            dt=(node.t_read_us-oldts)*1e-6
            if not 0<dt<=.05:raise ValueError('Attitude timestamp gap >50 ms/nonpositive')
            omega=np.radians((oldgyro+gyro)*.5)
            feedback=np.zeros(3)
            if .9<=oldnorm<=1.1:feedback=self.kp*np.cross(oldacc/oldnorm,up_in_body(self.q))
            self.q=advance(self.q,omega+feedback,dt)
            self.pure=advance(self.pure,omega,dt)
        euler=to_euler(self.q[None,:])[0];pure_euler=to_euler(self.pure[None,:])[0]
        for key,last_key,angle in [('yaw','last_yaw',euler),('pure_yaw','last_pure_yaw',pure_euler)]:
            value=float(angle[2]);last=getattr(self,last_key);total=getattr(self,key)
            if last is None:total=value
            else:
                delta=(value-last+180)%360-180
                if delta==-180 and value-last>0:delta=180
                total+=delta
            setattr(self,last_key,value);setattr(self,key,total);angle[2]=total
        self.previous=(node.read_seq,node.t_read_us,acc,gyro,norm);self.count+=1
        return dict(boot_id=self.boot,frame_seq=frame.frame_seq,read_seq=node.read_seq,
                    t_read_us=node.t_read_us,t_s=(node.t_read_us-self.origin)*1e-6,
                    q=self.q.copy(),q_gyro=self.pure.copy(),euler=euler,euler_gyro=pure_euler,
                    acc=acc,gyro=gyro,norm=norm)
