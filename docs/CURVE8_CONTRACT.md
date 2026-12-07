# Hợp đồng hướng8node → đường cong, B4.7

## Nguồn và quy ước

curve_pipeline.py nhận frame schema tung.orientation8.v1 và layout schema
tung.curve8.layout.v1. Mode bắt buộc SYNTHETIC hoặc MEASURED, nhất quán giữa
frame/layout/từngnode. Flagnguồn không là xác thực nguồn gốc phầncứng.

NodeIDlà vịtrí logic, không phải chipID/I²Caddress/GPIOCS. node_order chỉ định
thứtự dọcchuỗi, mặc địnhN0→N7; packetorder không quyết định vịtrí.
Bảy distances_m là khoảng dọc vật liệu giữa hai tâm gá, đơn vịmét, không dây cung
khi đang cong và không dùng lạiL/h của bài kê góc.

## Hệ trục và thứ tự quaternion

Hamilton[w,x,y,z], phépquay chủđộng, R_AB biếnvectorB→A.
- S_i: trục sensor.
- B_i: hệ tham chiếu riêng của bộlọc node i, chưa mặcđịnh cùngheading.
- C_i: hệ gắn, +X_C là tiếp tuyến dọc A→B.
- W: hệ chung của chuỗi, cố định trongphiên.

q_WC_i = q_WB_i ⊗ q_BS_i ⊗ q_SC_i.
q_BS_i lấy từ bộlọc; q_WB_i đưa B_i vàoW; q_SC_i đưa trụcgá vào sensor.
Không đổi thứtự nhân hoặc thay bằng inverse tùy ý.
Demo dùng alignment3D biết trước để kiểm toán học; điều đó không chứng minh đã
có cách hiệu chuẩn heading/gá cho phầncứng sáu trục.

q_WB vàq_SC phải được xác định theo gá/mốc biết trước. Mỗi bộlọc tựđặt yaw0 khi
khởi động tùy ý chưa tạo chungW. Không ép mọi qbanđầu thànhidentity khi môhình đang
cong. Các q này là input của bước này, chưa có thuật toán hiệu chuẩn thực.

## Frame và layout

Frame có: schema,mode,frame_seq,boot_id,session_id,clock_domain=mcu_read_us,
t_eval_us,quaternion_convention=Hamilton_wxyz_active_S_to_B,nodes.
Mỗi node: node_id,mode,status. NodeOK còn cóq_bs,t_read_us,orientation_epoch.
Status:OK/OFFLINE/STALE/INVALID. N0hiệncó và7OFFLINE không đủ để dựng8điểm.

Layout có:
- node_order: permutation0…7; world_frame_id khôngrỗng; session_id/boot_id khớp.
- distances_m,distances_confirmed,distances_source:synthetic hoặcmeasured đúngmode.
- mount_ready/heading_ready:8cờ; q_sc_by_node/q_wb_by_node:8quaternion.
- orientation_epochs:8nhãnkhớp từngfilter để không tái dùng alignment sau reset.
- max_age_us,max_read_skew_us,max_adjacent_angle_deg:guardkỹthuật khaibáo rõ.

VớiMEASURED chưa có sốđo thật, helper layout để distances_m=None vàcácready=False,
không tự điền35cm hoặcheadingidentity. Cờready=True vẫn không chứng minh giátrị
hiệu chuẩn đúng; cần kiểm môhình/mốc vật lý riêng.

## Thời gian và chuỗi

t_eval vàt_read cùng clockMCU. Nodekhông được ở tươnglai; age=t_eval-t_read.
Readspan=max(t_read)-min(t_read) bịgiới hạn vídụ5ms, agevídụ20ms.
Không dùng thờiđiểmPCnhận làm timestampADC. Các guard không chứng minh sample-skew,
groupdelay hoặc đồngbộADC támnode.

Frame_seq phải tiếp nối (cówrap32bit); t_eval tăng; boot/session giữđúngcontext.
Gap/clockreset/bootchange làm phầncòn lại STREAM_BLOCKED, cần mởcontext mới rõràng.
Thiếunode trong mộtframe làmframeđó mấtcurve; framehợplệtiếpsau cùngcontext
được tính mới từ hướng hiện tại, không nội suy hoặc dùng điểm cũ.

## Hình học

t_i = rotate(q_WC_i,[1,0,0]).
p_0=[0,0,0] ở node đầu cấu hình, không là vịtrí tuyệtđối đo được.
p_(i+1)=p_i+d_i(t_i+t_(i+1))/2. Tái dùng baselineB5, không spline làmđẹp.
Với độcong, dâycung cóthểnhỏ hơn khoảng dọc vậtliệu. Sparseorientation không xác
định duy nhất mọi hình giữa cácnode; sai lệch tíchphân có thể tồn tại cả hướng lý tưởng.

## Đầu ra và từ chối

OK trả points_m[8],tangents[8],node_order,origin,readspan vàthôngtinphạmvi.
Mọi trạngthái từchối trả points_m=[]/tangents=[], không giữcurve cũ.
Các mã chính:INSUFFICIENT_NODES,MIXED_SOURCE,LAYOUT_NOT_READY,INVALID_NODE_IDS,
STALE_TIMESTAMPS,READ_SKEW_EXCEEDED,CALIBRATION_EPOCH_MISMATCH,
BOOT_OR_SESSION_CHANGE,FRAME_SEQUENCE_GAP,NONINCREASING_TIME,STREAM_BLOCKED.

curve8.py process nhận input schema tung.orientation8.sequence.v1 gồm mode và
frames, cùng một layoutJSON. Đây là adapterhướng, chưa đọcRAW8 của8sensor hoặc
chạy8AHRS. Chỉ có nhánhcheck-one hiện nhận6filecủalogger mộtnode đã kiểm.
