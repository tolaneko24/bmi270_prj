"""Lightweight local Tk canvas: orthographic 3D view of the existing curve frames.

Optional damping affects only canvas coordinates, never exported data.
Canvas update completion and read-clock lag are diagnostics, not display latency.
Tk is loaded only when the operator selects the optional fast GUI.
"""
import math
import time


def project(points, azimuth, elevation, length, width, height):
    """Orthographic orbit around N0. Coordinates are metres in the supplied frame."""
    if not math.isfinite(length) or length <= 0 or width <= 0 or height <= 0:
        raise ValueError("Invalid projection dimensions")
    ca, sa = math.cos(azimuth), math.sin(azimuth)
    ce, se = math.cos(elevation), math.sin(elevation)
    scale = .44 * min(width, height) / length
    result = []
    for x, y, z in points:
        if not all(math.isfinite(v) for v in (x, y, z)):
            raise ValueError("Nonfinite curve point")
        u = -sa*x + ca*y
        v = -se*(ca*x + sa*y) + ce*z
        result.append((width*.5 + scale*u, height*.5 - scale*v))
    return result


def drawable(state, now, failed, pelvis=True, allow_preview=False):
    """Reject invalid, absent or stale frames instead of holding an old curve."""
    frame = state.get("frame")
    latest = state.get("latest_read_us")
    arrival = state.get("arrival")
    allowed = ("OK", "PREVIEW_ONLY") if allow_preview and pelvis else ("OK",)
    if failed or not isinstance(frame, dict) or frame.get("status") not in allowed or latest is None or arrival is None:
        return False
    t = frame.get("t_eval_us")
    if t is None or not 0 <= now-arrival <= .5 or not 0 <= latest-t <= 150_000:
        return False
    for key in (("pelvis_points_m", "pelvis_baseline_points_m") if pelvis else ("points_m", "baseline_points_m")):
        points = frame.get(key)
        if not isinstance(points, (tuple, list)) or len(points) != 8:
            return False
        try:
            if not all(len(p)==3 and all(math.isfinite(v) for v in p) for p in points):
                return False
        except (TypeError, ValueError):
            return False
    return True


def damp_frame(previous, current, tau_ms):
    """EMA in display space only. Never smooth across a gap or a change in quality."""
    if previous is None or not tau_ms or previous["status"] != current["status"]:
        return current
    dt_ms = (current["t_eval_us"]-previous["t_eval_us"])/1000
    if not 0 < dt_ms <= 150:
        return current
    alpha = -math.expm1(-dt_ms/tau_ms)
    view = current.copy()
    for key in ("pelvis_points_m", "pelvis_baseline_points_m"):
        view[key] = [[a + alpha*(b-a) for a,b in zip(left,right)]
                     for left,right in zip(previous[key],current[key])]
    return view


class FastViewer:
    """Tk (main thread only). Orbit with drag; never keep rejected data visible."""
    def __init__(self, length, pelvis=True):
        try:
            import tkinter as tk
        except ImportError as exc:
            raise ValueError("Tkinter is unavailable. Install Python with Tcl/Tk or use --record-only.") from exc
        self.tk = tk
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            raise ValueError("Cannot open Tk window; use --record-only if no desktop display.") from exc
        self.root.title("BMI270 — Live 3D")
        self.root.geometry("900x680")
        self.root.minsize(560, 450)
        self.root.configure(bg="#101820")
        self.length = length
        self.pelvis = pelvis
        self.closed = False
        self.azimuth = math.radians(-62)
        self.elevation = math.radians(27)
        self.frame = None
        self.signature = None
        self.drag = None
        self.dirty = True
        self.status = tk.StringVar(value="Đang kết nối — giữ yên")
        self.detail = tk.StringVar(value="Chưa có đường cong hiện hành")
        tk.Label(self.root, textvariable=self.status, bg="#101820", fg="#e5edf4", font=("Segoe UI",12),
                 anchor="w", justify="left", wraplength=850).pack(fill="x", padx=16, pady=(14,3))
        tk.Label(self.root, textvariable=self.detail, bg="#101820", fg="#becbd5", font=("Segoe UI",10),
                 anchor="w", justify="left", wraplength=850).pack(fill="x", padx=16, pady=(0,8))
        self.canvas = tk.Canvas(self.root, bg="#101820", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        footer = tk.Frame(self.root,bg="#101820")
        footer.pack(fill="x",padx=16,pady=12)
        tk.Label(footer,text="● MEKF",fg="#52d3b2",bg="#101820").pack(side="left",padx=(0,20))
        tk.Label(footer,text="– – Complementary",fg="#8cacfc",bg="#101820").pack(side="left",padx=(0,20))
        tk.Label(footer,text="Kéo chuột để xoay góc nhìn · đơn vị m",fg="#becbd5",bg="#101820").pack(side="left")
        tk.Button(footer,text="Đặt lại góc nhìn",command=self.reset).pack(side="right")
        self.canvas.bind("<ButtonPress-1>", self.press)
        self.canvas.bind("<B1-Motion>",self.motion)
        self.canvas.bind("<Configure>",lambda _: self.invalidate())
        self.root.protocol("WM_DELETE_WINDOW",self.close)
        self.root.update_idletasks()

    damping_ms = 0
    preview_rendered = 0

    def enable_damping(self):
        self.damping_ms = 80
        self.root.title("BMI270 — Live 3D · Làm mượt hiển thị 80 ms")

    def show_bias_policy(self):
        title = "BMI270 — Live 3D · MEKF thử nghiệm · Giữ bias dư sau VERIFY"
        if self.damping_ms:
            title += f" · Làm mượt {self.damping_ms} ms"
        self.root.title(title)

    def invalidate(self):
        self.dirty = True

    def reset(self):
        self.azimuth = math.radians(-62)
        self.elevation = math.radians(27)
        self.dirty = True

    def press(self,event):
        self.drag = (event.x,event.y,self.azimuth,self.elevation)

    def motion(self,event):
        if self.drag is not None:
            x,y,a,e=self.drag
            self.azimuth=a+(event.x-x)*.009
            self.elevation=max(-math.pi/2+.02,min(math.pi/2-.02,e+(event.y-y)*.009))
            self.dirty=True

    def close(self):
        self.closed=True

    def destroy(self):
        try:
            self.root.destroy()
        except self.tk.TclError:
            pass

    def redraw(self):
        c=self.canvas
        width,height=max(1,c.winfo_width()),max(1,c.winfo_height())
        def screen(points):
            return project(points,self.azimuth,self.elevation,self.length,width,height)
        c.delete("scene")
        origin=(0.,0.,0.)
        axis_length=self.length*.72
        for label,color,point in (("X","#b8c5d0",(axis_length,0,0)),("Y","#b8c5d0",(0,axis_length,0)),("Z","#b8c5d0",(0,0,axis_length))):
            p,q=screen([origin,point])
            c.create_line(*p,*q,fill="#536371",width=1,arrow="last",tags="scene")
            c.create_text(q[0]+12,q[1]-8,text=label,fill=color,tags="scene")
        if self.frame is None:
            return
        keys=("pelvis_points_m","pelvis_baseline_points_m") if self.pelvis else ("points_m","baseline_points_m")
        for key,color,dash in ((keys[1],"#8cacfc",(5,5)),(keys[0],"#52d3b2",None)):
            points=screen(self.frame[key])
            options=dict(fill=color,width=2 if dash else 3,tags="scene")
            if dash:options["dash"]=dash
            c.create_line(*(v for p in points for v in p),**options)
            if dash:continue
            for i,(x,y) in enumerate(points):
                c.create_oval(x-4,y-4,x+4,y+4,fill=color,outline="#101820",tags="scene")
                c.create_text(x+12,y-11,text=f"N{i}",fill="#e5edf4",tags="scene")

    def tick(self,state,failed=False):
        """Return seq and read-clock lag only for genuinely new valid canvas updates."""
        if self.closed:return None
        try:
            self.root.update()
            if self.closed:return None
            now=time.monotonic()
            good=drawable(state,now,failed,self.pelvis,allow_preview=bool(self.damping_ms))
            frame=state.get("frame") if good else None
            signature=frame["frame_seq"] if frame else None
            changed=signature!=self.signature
            if frame and self.damping_ms:
                frame=damp_frame(self.frame,frame,self.damping_ms) if changed else self.frame
            cue=state.get("cue","")
            if self.status.get()!=cue:self.status.set(cue)
            if frame:
                lag=(state["latest_read_us"]-frame["t_eval_us"])/1000
                detail=f"MCU {frame['t_s']:.2f}s | lag nhịp đọc {lag:.1f}ms | hệ {'N0' if self.pelvis else 'gá chung'} | không yaw tuyệt đối"
                if frame["status"]=="PREVIEW_ONLY":
                    detail=f"CHỈ XEM TRƯỚC · {frame['t_s']:.2f}s · Bão hòa, góc có thể sai · QC FAIL"
            elif not failed and (state.get("frame") or {}).get("status")=="SHOCK_HOLD":
                detail="Bão hòa " + state["frame"]["detail"] + " · Đang chờ hết xung"
            else:
                detail="Chờ dữ liệu hợp lệ — không giữ đường cong cũ"
            if self.detail.get()!=detail:self.detail.set(detail)
            self.frame=frame
            self.signature=signature
            if changed or self.dirty:
                self.redraw()
                self.dirty=False
                self.root.update_idletasks()
                if changed and frame:
                    if frame["status"]=="PREVIEW_ONLY":
                        self.preview_rendered += 1
                        return None
                    return signature,lag
        except self.tk.TclError:
            self.closed=True
        return None
