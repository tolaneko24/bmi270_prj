"""B4.6.2: live CRC N0 attitude, raw evidence recorder and bounded GUI snapshots.

Serial, filter and derived CSV run in one worker. Matplotlib runs on the main
thread. Display refresh never selects which raw/derived samples are saved.
"""
import argparse
from collections import deque
import csv
import hashlib
import json
import math
from pathlib import Path
import threading
import time

import numpy as np

from attitude_live import AttitudeTracker
from capture_crc import capture

DERIVED_HEADER=['boot_id','frame_seq','read_seq','t_read_us','t_s','qw','qx','qy','qz',
                'roll_deg','pitch_deg','yaw_initial_zero_deg',
                'roll_gyro_deg','pitch_gyro_deg','yaw_gyro_deg','acc_norm_g']


def output_paths(raw):
    raw=Path(raw)
    if raw.suffix.lower()!='.csv':raise ValueError('--out must end in .csv')
    return [raw,raw.with_suffix('.serial.bin'),raw.with_suffix('.events.jsonl'),
            raw.with_suffix('.metadata.json'),raw.with_suffix('.attitude.csv'),raw.with_suffix('.live.json')]


def check_paths(raw):
    paths=output_paths(raw)
    if any(p.exists() for p in paths):raise FileExistsError('Output exists; choose a new name for all six files')
    return paths


def motion_cue(elapsed,seconds):
    if elapsed<5:return 'GIỮ YÊN — khởi tạo và xem hướng ban đầu'
    if seconds==60:
        if elapsed<20:return 'NGHIÊNG CHẬM QUANH X — thao tác nhẹ, không thả rơi'
        if elapsed<25:return 'ĐẶT YÊN — chờ chuyển sang bài Y'
        if elapsed<40:return 'NGHIÊNG CHẬM QUANH Y — thao tác nhẹ, không thả rơi'
        return 'GIỮ YÊN ĐẾN KHI LƯU XONG'
    if elapsed>=seconds-10:return 'GIỮ YÊN ĐẾN KHI LƯU XONG'
    return 'Có thể nghiêng chậm; đây là kiểm chức năng, không có chuẩn góc'


class Mailbox:
    """Only a bounded recent display window; all accepted rows are saved elsewhere."""
    def __init__(self):
        self.lock=threading.Lock();self.phase='opening';self.progress=0;self.latest=None
        self.history=deque(maxlen=3000);self.arrival=None;self.done=False;self.summary=None;self.gui_error=None
    def state(self,event):
        with self.lock:
            if event['phase']=='progress':self.progress=event['count']
            else:self.phase=event['phase'];self.progress=0
    def sample(self,state):
        with self.lock:
            self.latest=state;self.arrival=time.monotonic();self.history.append((state['t_s'],state['euler'].copy()))
    def finish(self,summary):
        with self.lock:self.done=True;self.phase='done';self.summary=summary
    def snapshot(self,now=None):
        now=time.monotonic() if now is None else now
        with self.lock:
            stale=self.phase=='recording' and self.arrival is not None and now-self.arrival>1
            return dict(phase=self.phase,progress=self.progress,latest=self.latest,history=list(self.history),
                        done=self.done,summary=self.summary,stale=stale,error=self.gui_error)


class Recorder:
    def __init__(self,raw,mailbox,kp=2.):
        if not math.isfinite(kp) or kp<0:raise ValueError('Invalid gain')
        self.paths=check_paths(raw);self.mailbox=mailbox;self.kp=kp
        self.tracker=None;self.count=0;self.latest=None;self.error=None
        self.paths[4].parent.mkdir(parents=True,exist_ok=True)
        self.file=self.paths[4].open('x',encoding='utf-8',newline='')
        self.writer=csv.writer(self.file,lineterminator='\n');self.writer.writerow(DERIVED_HEADER)
    def on_state(self,event):
        if event['phase']=='recording':
            if self.tracker is not None:raise ValueError('Do not reset tracker inside a session')
            self.tracker=AttitudeTracker(event['configuration'],event['bias_dps'],event['boot_id'],self.kp)
        self.mailbox.state(event)
    def on_frame(self,frame,received):
        try:
            if self.tracker is None:raise ValueError('Validated run_start required before attitude')
            state=self.tracker.update(frame)
            self.writer.writerow([state['boot_id'],state['frame_seq'],state['read_seq'],state['t_read_us'],
                                  *[format(float(v),'.12g') for v in [state['t_s'],*state['q'],*state['euler'],
                                                                    *state['euler_gyro'],state['norm']]]])
            self.count+=1;self.latest=state
            if self.count%1000==0:self.file.flush()
            self.mailbox.sample(state)
        except Exception as error:
            self.error=str(error);raise
    def finish(self,metadata):
        self.file.close()
        raw_count=metadata.get('qc',metadata.get('partial_capture',{})).get('frames',0)
        status=metadata.get('status','failed')
        error=self.error or self.mailbox.snapshot()['error']
        if status=='complete' and (self.count!=raw_count or error):
            status='failed';error=error or 'Derived/raw row count mismatch'
        if error:status='failed'
        summary=dict(schema='tung.crc_attitude.live.v1',status=status,raw_status=metadata.get('status'),
                     raw_error=metadata.get('error'),filter_error=error,processed_rows=self.count,raw_frames=raw_count,
                     processed_equals_saved_raw_frames=self.count==raw_count,
                     transport_pass=metadata.get('qc',{}).get('pass_transport_pilot',False),
                     run_end_reason=metadata.get('run_end',{}).get('reason'),kp_per_s=self.kp,
                     mode='PC live filter; one N0; no auto reconnect',online_bias_adaptation=False,
                     derived_csv_sha256=hashlib.sha256(self.paths[4].read_bytes()).hexdigest(),
                     limits=['Display is decimated; raw and derived accepted frames are not decimated',
                             'Snapshots use wall time for stale indication, not ADC time or latency truth',
                             'MCU read-begin time integrates the filter; no gap bridging or yaw recentering',
                             'No absolute yaw, independent angle truth, EKF or 8-node SPI validation',
                             'Operator-stop/GUI-close is cancelled; STOP sent without waiting for ACK'])
        if self.latest is not None:
            summary['last_euler_deg']=self.latest['euler'].tolist();summary['span_s']=self.latest['t_s']
        with self.paths[5].open('x',encoding='utf-8') as f:json.dump(summary,f,indent=2,ensure_ascii=False,allow_nan=False)
        self.mailbox.finish(summary)
        return summary


def run_worker(port,out,seconds,notes,kp,mailbox,stop,serial_factory=None):
    recorder=None;connection=None
    try:
        recorder=Recorder(out,mailbox,kp)
        if serial_factory is None:
            import serial
            serial_factory=serial.Serial
        connection=serial_factory(port,460800,timeout=.1,write_timeout=2)
        stop.wait(2)  # startup after possible auto-reset, not a validated thermal warmup
        metadata=capture(connection,out,seconds,notes,on_state=recorder.on_state,
                         on_frame=recorder.on_frame,stop_event=stop)
    except Exception as error:
        metadata=dict(status='failed',error=str(error),phase='opening')
    finally:
        if connection is not None:
            try:connection.close()
            except Exception:pass
    if recorder is None:
        mailbox.finish(dict(status='failed',raw_status='failed',raw_error=metadata['error'],processed_rows=0))
        return
    try:
        summary=recorder.finish(metadata)
    except Exception as error:
        mailbox.finish(dict(status='failed',raw_status=metadata.get('status'),raw_error=str(error),processed_rows=recorder.count))
        print('ERROR saving live summary:',error)
        return
    print(json.dumps({k:summary[k] for k in ('status','raw_status','processed_rows','raw_frames',
                                            'transport_pass','raw_error','filter_error')},ensure_ascii=False,indent=2))
    print('SAVED: da dong cong va cac file da tao; co the dong cua so.')


def rotation_matrix(q):
    w,x,y,z=q
    return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
                     [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
                     [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])


class Dashboard:
    def __init__(self,mailbox,stop,seconds):
        import matplotlib.pyplot as plt
        from matplotlib.widgets import Button
        from mpl_toolkits.mplot3d.art3d import Poly3DCollection
        self.plt=plt;self.mailbox=mailbox;self.stop=stop;self.seconds=seconds;self.closed=False
        self.fig=plt.figure(figsize=(12,8));self.fig.subplots_adjust(top=.78,bottom=.14,left=.07,right=.97,wspace=.3,hspace=.35)
        self.fig.suptitle('BMI270 / LIVE CRC / N0 thật, N1…N7 OFFLINE',fontsize=15,y=.98)
        self.status=self.fig.text(.06,.93,'Đang kết nối — giữ board yên',fontsize=11,va='top')
        self.values=self.fig.text(.06,.82,'Roll —     Pitch —     Yaw —',fontsize=12)
        grid=self.fig.add_gridspec(3,2,width_ratios=[1,1.25])
        self.ax3d=self.fig.add_subplot(grid[:,0],projection='3d')
        self.ax3d.set(xlim=(-1.7,1.7),ylim=(-1.7,1.7),zlim=(-1.7,1.7),xlabel='Xw',ylabel='Yw',zlabel='Zw ↑')
        self.ax3d.set_box_aspect([1,1,1]);self.ax3d.view_init(elev=24,azim=-55)
        self.vertices=np.array([[-1,-.6,-.08],[1,-.6,-.08],[1,.6,-.08],[-1,.6,-.08],
                                [-1,-.6,.08],[1,-.6,.08],[1,.6,.08],[-1,.6,.08]])
        self.faces=np.array([[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
        self.poly=Poly3DCollection(self.vertices[self.faces],facecolors='#86c2b5',edgecolors='#456b6d',alpha=.25)
        self.ax3d.add_collection3d(self.poly)
        self.axis_lines=[];self.axis_text=[];self.axes=[];self.lines=[]
        colors=['#c94646','#25814e','#2668bc']
        for k in range(3):
            line,=self.ax3d.plot([],[],[],color=colors[k],lw=2.5);self.axis_lines.append(line)
            self.axis_text.append(self.ax3d.text(0,0,0,'XYZ'[k],color=colors[k],alpha=0,fontweight='bold'))
            ax=self.fig.add_subplot(grid[k,1]);ax.grid(alpha=.2)
            ax.set(xlim=(0,20),ylim=(-5,5),ylabel=('Roll','Pitch','Yaw tương đối')[k]+' (°)')
            line,=ax.plot([],[],color=colors[k]);self.axes.append(ax);self.lines.append(line)
        self.axes[-1].set_xlabel('MCU read time từ mẫu đầu (s)')
        self.fig.text(.06,.07,'Khối chỉ minh họa hướng, tâm cố định. Yaw không có chuẩn tuyệt đối; không có EKF ở bước này.',fontsize=9)
        button_ax=self.fig.add_axes([.77,.015,.2,.04]);self.button=Button(button_ax,'Dừng và lưu (hủy phiên)')
        self.button.on_clicked(self.request_stop);self.fig.canvas.mpl_connect('close_event',self.on_close)
        self.timer=self.fig.canvas.new_timer(interval=50);self.timer.add_callback(self.tick)
    def request_stop(self,_=None):
        if not self.mailbox.snapshot()['done']:self.stop.set()
    def on_close(self,_=None):
        self.closed=True;self.stop.set();self.timer.stop()
    def render(self,snap=None):
        if self.closed:return
        snap=self.mailbox.snapshot() if snap is None else snap
        phase=snap['phase'];summary=snap['summary'] or {};state=snap['latest'];color='#285b7a'
        if snap['done']:
            status=summary.get('status','failed')
            detail=summary.get('filter_error') or summary.get('raw_error') or (
                'operator stop' if status=='cancelled' else summary.get('run_end_reason') or 'xem metadata/QC')
            message=('ĐÃ LƯU HOÀN CHỈNH — có thể đóng cửa sổ' if status=='complete' else
                     'ĐÃ DỪNG / '+status+': '+str(detail))
            if status!='complete':color='#b33a3a'
        elif snap['error']:message='LỖI GUI: '+str(snap['error']);color='#b33a3a'
        elif self.stop.is_set():message='Đang dừng và lưu — chờ SAVED'
        elif snap['stale']:message='MẤT DỮ LIỆU MỚI >1s — giữ hình cuối, chờ logger báo lỗi';color='#b33a3a'
        elif phase in ('bias','verify'):
            name='LẤY BIAS' if phase=='bias' else 'KIỂM CHỨNG BIAS'
            message=f'GIỮ YÊN — {name} 60s (sau chờ 3s) | {snap["progress"]} mẫu'
        elif phase=='recording' and state is not None:
            message=f'LIVE {state["t_s"]:.1f}/{self.seconds}s — '+motion_cue(state['t_s'],self.seconds)
        elif phase=='recording':message='LIVE — giữ yên 5s đầu, chờ mẫu N0'
        else:message='Đang kết nối/khởi tạo — giữ board yên'
        self.status.set_text(message);self.status.set_color(color)
        if state is not None:
            self.values.set_text('Roll %.2f°    Pitch %.2f°    Yaw %.2f°'%tuple(state['euler']))
            matrix=rotation_matrix(state['q']);self.poly.set_verts((self.vertices@matrix.T)[self.faces])
            self.poly.set_alpha(.25 if snap['stale'] or summary.get('status') in ('failed','cancelled','qc_failed') else .85)
            for k in range(3):
                end=1.4*matrix[:,k];self.axis_lines[k].set_data_3d([0,end[0]],[0,end[1]],[0,end[2]])
                self.axis_text[k].set_position_3d(tuple(end*1.05));self.axis_text[k].set_alpha(1)
            self.ax3d.set_title('X đỏ · Y xanh lá · Z xanh lam')
            visible=[p for p in snap['history'] if p[0]>=state['t_s']-20]
            t=np.array([p[0] for p in visible]);angles=np.array([p[1] for p in visible])
            for k,(ax,line) in enumerate(zip(self.axes,self.lines)):
                line.set_data(t,angles[:,k]);right=max(20,state['t_s']);ax.set_xlim(max(0,right-20),right)
                ax.set_ylim(min(-5,float(angles[:,k].min())-2),max(5,float(angles[:,k].max())+2))
        self.fig.canvas.draw_idle()
    def tick(self):
        try:
            snap=self.mailbox.snapshot();self.render(snap)
            if snap['done']:self.timer.stop()
        except Exception as error:
            with self.mailbox.lock:self.mailbox.gui_error=str(error)
            self.stop.set();self.timer.stop()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',required=True);parser.add_argument('--out',required=True,type=Path)
    parser.add_argument('--seconds',type=int,default=60);parser.add_argument('--kp',type=float,default=2.)
    parser.add_argument('--notes',default='B4.6.2 live CRC one I2C node; functional slow X/Y tilt, no angle reference')
    args=parser.parse_args()
    if not 1<=args.seconds<=600:parser.error('seconds must be 1..600')
    if not math.isfinite(args.kp) or args.kp<0:parser.error('kp must be finite and nonnegative')
    check_paths(args.out)
    import matplotlib
    import matplotlib.pyplot as plt
    if matplotlib.get_backend().lower() in ('agg','pdf','svg','ps','template','pgf','cairo','module://matplotlib_inline.backend_inline'):
        parser.exit(1,'ERROR: Interactive GUI backend required; use desktop Terminal/Python with Tk or Qt support\n')
    mailbox=Mailbox();stop=threading.Event();app=Dashboard(mailbox,stop,args.seconds)
    thread=threading.Thread(target=run_worker,args=(args.port,args.out,args.seconds,args.notes,args.kp,mailbox,stop),name='CRC capture + attitude')
    thread.start();app.timer.start()
    try:plt.show()
    except KeyboardInterrupt:stop.set();plt.close(app.fig)
    finally:
        stop.set();app.timer.stop()
        while thread.is_alive():thread.join(.1)
    snap=mailbox.snapshot()
    if (snap['summary'] or {}).get('status')!='complete':raise SystemExit(1)


if __name__=='__main__':
    try:main()
    except (OSError,ValueError) as error:raise SystemExit('ERROR: '+str(error))
