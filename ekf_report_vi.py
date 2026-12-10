"""Vietnamese presentation only; numeric output and machine schemas stay unchanged."""
import html


CASES = {
    'static_residual_bias': (
        'Đứng yên, còn độ lệch gyro sau bù bias',
        'Board không quay nhưng gyro vẫn còn một độ lệch nhỏ sau hiệu chuẩn cố định. '
        'EKF tự ước lượng phần lệch còn dư theo từng mẫu, không được cung cấp bias thật.',
        'So độ trôi góc nghiêng của ba bộ lọc. Bias theo phương trọng lực vẫn có thể làm góc hướng trôi.'),
    'static_noise': (
        'Đứng yên, có nhiễu đo',
        'Thêm nhiễu trắng có bộ khởi tạo ngẫu nhiên cố định để chạy lại được cùng kết quả. '
        'Đây không phải đặc tính nhiễu BMI270 đã đo thực tế.',
        'Quan sát độ rung của các đường góc và so với đường chuẩn mô phỏng.'),
    'smooth_rotation_irregular_dt': (
        'Quay 3D chậm, khoảng đọc không đều',
        'Hướng quay và tốc độ quay có công thức giải tích; khoảng đọc xen kẽ 8 và 12 ms. '
        'Ba bộ lọc nhận cùng dữ liệu và cùng thời gian.',
        'Các đường ước lượng cần bám chuyển động chuẩn; xem cả sai lệch hướng 3D và sai lệch nghiêng.'),
    'horizontal_acceleration_pulse': (
        'Có xung gia tốc tịnh tiến theo phương ngang',
        'Board giữ nguyên hướng nhưng xuất hiện gia tốc ngang 0,35 g. Độ lớn accel vẫn nằm '
        'trong khoảng 0,9–1,1 g nên chỉ kiểm độ lớn là chưa đủ.',
        'Xem kiểm tra NIS có bỏ các mẫu accel không phù hợp hay không; trong ca này gyro không có sai lệch.'),
    'slow_false_gravity': (
        'Gia tốc chậm đánh lừa phép đo trọng lực',
        'Board không quay; gia tốc tịnh tiến tạo một hướng đo thay đổi chậm, với độ lớn luôn bằng 1 g. '
        'Bộ lọc có thể nhầm đó là trọng lực thật.',
        'Đây là ca cố ý cho thấy giới hạn: EKF có thể sai và kém bộ lọc bù. Không dùng độ lớn gần 1 g để kết luận đứng yên.'),
    'yaw_bias_unobservable': (
        'Độ lệch gyro làm góc hướng trôi',
        'Board đứng yên, bias gyro còn dư song song với trọng lực. Accel không quan sát được góc hướng tuyệt đối.',
        'Cả ba bộ lọc có thể trôi góc hướng; EKF không có lý do vật lý để kéo góc này về 0.'),
}

REASONS = {
    'INITIALIZED_FROM_ACCEL': 'Khởi tạo độ nghiêng từ accel',
    'GRAVITY_UPDATED': 'Chấp nhận accel để hiệu chỉnh theo trọng lực',
    'ACCEL_NORM_REJECTED': 'Bỏ cập nhật: độ lớn accel vượt ngưỡng',
    'ACCEL_DIRECTION_REJECTED': 'Bỏ cập nhật: hướng accel lệch quá xa dự báo',
    'ACCEL_NIS_REJECTED': 'Bỏ cập nhật: sai khác thống kê NIS vượt ngưỡng',
}

BACKENDS = {
    'gyro_only': 'Chỉ tích phân gyro',
    'complementary': 'Bộ lọc bù (Complementary)',
    'ekf': 'Bộ lọc Kalman mở rộng (EKF)',
}

CONFIG = {
    'gyro_noise_dps_per_sqrt_hz': ('Mật độ nhiễu gyro', '°/s/√Hz'),
    'bias_walk_dps_per_sqrt_s': ('Mức biến thiên ngẫu nhiên của bias', '°/s/√s'),
    'accel_direction_sigma': ('Độ lệch chuẩn giả định của hướng accel', 'không đơn vị'),
    'initial_tilt_std_deg': ('Độ lệch chuẩn góc nghiêng ban đầu', '°'),
    'initial_heading_std_deg': ('Độ lệch chuẩn góc hướng ban đầu', '°'),
    'initial_residual_bias_std_dps': ('Độ lệch chuẩn bias còn dư ban đầu', '°/s'),
    'accel_norm_tolerance_g': ('Sai khác độ lớn accel cho phép so với 1 g', 'g'),
    'max_innovation_deg': ('Góc lệch tối đa giữa accel và dự báo', '°'),
    'nis_limit': ('Ngưỡng kiểm tra thống kê NIS', 'không đơn vị'),
}


def escape(value):
    return html.escape(str(value), quote=True)


def number(value):
    if value is None:
        return 'Không có'
    if isinstance(value, (list, tuple)):
        return ' / '.join(number(x) for x in value)
    return format(float(value), '.5g').replace('.', ',')


def table(headings, rows):
    return ('<div class="table-wrap"><table><thead><tr>'
            + ''.join('<th scope="col">'+escape(x)+'</th>' for x in headings)
            + '</tr></thead><tbody>'
            + ''.join('<tr>'+''.join('<td>'+escape(x)+'</td>' for x in row)+'</tr>' for row in rows)
            + '</tbody></table></div>')


def metric_table(case):
    metrics = case['metrics']
    if case.get('angle_truth_available'):
        fields = ('rotation_rmse_deg', 'rotation_max_deg', 'tilt_rmse_deg', 'tilt_max_deg')
        return ('<p>Sai lệch so với chuẩn mô phỏng, đơn vị độ (°). Giá trị nhỏ hơn nghĩa là sai lệch nhỏ hơn '
                'trong riêng bài thử này. RMSE là căn trung bình bình phương sai lệch.</p>'
                + table(['Bộ lọc', 'RMSE hướng 3D', 'Sai lệch hướng 3D lớn nhất',
                         'RMSE góc nghiêng', 'Sai lệch nghiêng lớn nhất'],
                        [[BACKENDS[name], *[number(m[key]) for key in fields]] for name, m in metrics.items()]))
    return ('<p><strong>Chưa có góc chuẩn độc lập, vì vậy không tính RMSE hoặc độ chính xác góc.</strong> '
            'Mỗi ô ghi theo thứ tự góc quanh X / góc quanh Y / góc hướng. Độ lệch chuẩn theo thời gian '
            'trên đoạn đang chuyển động không phải độ nhiễu cảm biến. Góc cuối khác góc đầu không tự chứng minh trôi góc.</p>'
            + table(['Bộ lọc', 'Góc cuối trừ góc đầu (°)', 'Độ lệch chuẩn theo thời gian (°)'],
                    [[BACKENDS[name], number(m['final_minus_initial_euler_deg']),
                      number(m['temporal_euler_std_deg'])] for name, m in metrics.items()]))


def case_section(name, case, plots, synthetic):
    title, purpose, expectation = CASES.get(name, (
        'Dữ liệu một cảm biến I²C đã ghi',
        'Ba bộ lọc dùng cùng dữ liệu gốc, bias cố định theo phiên và thời gian bắt đầu đọc trên MCU.',
        'So sánh diễn biến góc; chưa có chuẩn ngoài để xác định bộ lọc nào chính xác hơn.'))
    image_name = name if synthetic else 'filter_comparison'
    picture = plots.get(image_name)
    image = ('<figure><img alt="'+escape('Biểu đồ '+title)+'" src="data:image/png;base64,'+picture+'">'
             '<figcaption>Ba hàng đầu: góc quay. Hàng cuối: bias gyro còn dư EKF đang ước lượng.'
             + (' Nét đứt đen là chuẩn mô phỏng.' if synthetic else ' Bản ghi này không có đường chuẩn góc độc lập.')
             + '</figcaption></figure>') if picture else '<p class="muted">Không tạo ảnh trong lượt chạy này (--no-plot).</p>'
    reasons = [[REASONS.get(key, key), str(value)] for key, value in case['ekf_update_reasons'].items()]
    bias = case['final_causal_residual_bias_dps']
    norms = [[BACKENDS[key], number(value['quaternion_norm_max_error'])] for key, value in case['metrics'].items()]
    return ('<section class="card" id="'+escape(name)+'"><h2>'+escape(title)+'</h2>'
            '<p>'+escape(purpose)+'</p><p><strong>Cần quan sát:</strong> '+escape(expectation)+'</p>'
            '<p class="muted">Số mẫu: '+str(case['records'])+' · Khoảng thời gian: '+number(case['span_s'])+' s</p>'
            + image + metric_table(case)
            + '<details><summary>Xem số lần hiệu chỉnh và bias còn dư</summary>'
            + table(['Xử lý phép đo accel', 'Số mẫu'], reasons)
            + '<p>NIS so sai khác giữa phép đo và dự báo với mức bất định giả định; '
              'vượt ngưỡng thì tạm bỏ cập nhật accel, vẫn dự báo hướng từ gyro.</p>'
            + table(['Bias còn dư ở cuối đoạn', 'Trục X (°/s)', 'Trục Y (°/s)', 'Trục Z (°/s)'],
                    [['EKF', *[number(v) for v in bias]]])
            + '<p>Đây là phần bias còn dư sau khi đã trừ bias cố định của phiên, '
              'không phải trừ lại cùng bias hai lần hoặc dùng dữ liệu tương lai để ép góc về 0.</p>'
            + '<p>Sai khác lớn nhất của độ dài quaternion so với 1 (kiểm số học, không phải sai lệch góc):</p>'
            + table(['Bộ lọc', 'Sai khác độ dài quaternion'], norms)+'</details></section>')


def render_report(summary, plots):
    """Return a standalone Vietnamese HTML page without altering its summary."""
    synthetic = summary['mode'] == 'SYNTHETIC'
    mode = 'CHỈ MÔ PHỎNG' if synthetic else 'MỘT CẢM BIẾN I²C — CHƯA CÓ GÓC CHUẨN'
    cases = summary['cases'] if synthetic else {'one_node_capture': summary}
    nav = '<nav aria-label="Các bài thử">'+''.join(
        '<a href="#'+escape(name)+'">'+escape(CASES[name][0] if name in CASES else 'Dữ liệu đã ghi')+'</a>'
        for name in cases)+'</nav>'
    content = ''.join(case_section(name, case, plots, synthetic) for name, case in cases.items())
    bank = summary.get('eight_node_pipeline')
    if bank:
        good = bank['valid_curve_status_counts'].get('OK', 0)
        insufficient = bank['dropout_status'] == 'INSUFFICIENT_NODES'
        content += ('<section class="card"><h2>Kiểm tra chuỗi xử lý tám cảm biến mô phỏng</h2>'
            '<p>Dữ liệu thô → đóng gói/giải mã CRC → tám EKF độc lập → dựng đường cong. '
            'Bias cố định, hướng gá, hướng chung và bảy khoảng cách 5 cm đều được biết trước trong mô phỏng.</p>'
            + table(['Nội dung', 'Kết quả'], [
                ['Số khung dựng được đường cong', str(good)],
                ['RMSE vị trí nút lớn nhất trong các khung (mm)', number(bank['max_discrete_node_rmse_mm'])],
                ['Khi mất cảm biến N3', 'Từ chối dựng: không đủ cảm biến' if insufficient else 'Trạng thái khác dự kiến'],
                ['Số điểm còn hiển thị sau khi mất N3', str(bank['dropout_points'])]])
            + '<p class="warning">Chỉ kiểm tích hợp phần mềm với mô hình hình học rời rạc; '
              'chưa chứng minh hệ tám SPI thật, đồng bộ ADC, gá trên da hoặc độ đúng đường cong thực tế.</p></section>')
    elif 'transport_pass' in summary:
        content += '<p>Đối chiếu truyền dữ liệu từ bốn file gốc: <strong>'+(
            'ĐẠT' if summary['transport_pass'] else 'KHÔNG ĐẠT')+'</strong>. Đây không phải chứng nhận độ chính xác góc.</p>'
    config_rows = [[label, number(summary['ekf_config'][key]), unit]
                   for key, (label, unit) in CONFIG.items()]
    content += ('<section class="card"><h2>Cách đọc và giới hạn</h2>'
        '<ul><li>Góc quanh X (roll), góc quanh Y (pitch), góc hướng (yaw) là cách biểu diễn hướng quay. '
        'Cần xem quaternion khi gần tư thế góc pitch ±90°.</li>'
        '<li>Accel là gia tốc kế; gyro là con quay đo tốc độ góc. Chỉ tích phân gyro dễ tích lũy độ lệch. '
        'Bộ lọc bù kết hợp gyro với hướng trọng lực; EKF còn ước lượng bias còn dư và covariance.</li>'
        '<li>Ba bộ lọc có cùng đầu vào và khởi tạo: độ nghiêng từ mẫu accel đầu, góc hướng đặt bằng 0 theo quy ước. '
        'IMU sáu trục không cung cấp chuẩn hướng tuyệt đối và vẫn có thể trôi góc hướng.</li>'
        '<li>Accel không luôn chỉ đo trọng lực. Gia tốc tịnh tiến chậm có thể qua các kiểm tra và làm EKF sai; '
        'EKF không bảo đảm tốt hơn bộ lọc bù trong mọi trường hợp.</li>'
        '<li>Thông số nhiễu/covariance là giả định kỹ thuật, chưa được hiệu chuẩn thành khoảng tin cậy thực. '
        'Chưa định lượng độ trễ, ảnh hưởng nhiệt, nhiễu tương quan hoặc kiểm đủ tám SPI thật.</li>'
        '<li>Bộ lọc không tự đo vị trí hoặc sửa xô dịch giữa da và cảm biến. Các ca mô phỏng là bài phát triển/hồi quy, '
        'không phải đánh giá mù trên dữ liệu chưa từng xem.</li></ul>'
        '<details><summary>Xem cấu hình bộ lọc</summary>'
        + table(['Tham số EKF', 'Giá trị', 'Đơn vị'], config_rows)
        + '<p>Hệ số hồi tiếp trọng lực của bộ lọc bù: '+number(summary['complementary_kp_per_s'])+' /s. '
          'Các thông số không được tự tối ưu để làm đoạn chấm phẳng hơn. '
          'Gain EKF được giới hạn để tránh hiệu chỉnh trực tiếp quanh trọng lực; '
          'đây không phải chứng minh đầy đủ về khả năng quan sát hoặc tính nhất quán covariance.</p>'
        '<p>Mã thuật toán: <code>'+escape(summary['backend'])+'</code>.</p></details>'
        '<p><a href="summary.json" download>Tải kết quả kỹ thuật gốc (JSON)</a>. '
        'Tên trường kỹ thuật trong JSON/CSV được giữ nguyên để đối chiếu và tái lập; '
        'các bảng ở trang này đã diễn giải bằng tiếng Việt.</p></section>')
    return ('<!doctype html><html lang="vi"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>B4.8 — So sánh bộ lọc EKF</title><style>'
        'body{font-family:system-ui,sans-serif;line-height:1.65;color:#172c42;background:#f3f6fa;margin:0}'
        'main{max-width:1160px;margin:auto;padding:24px}h1{line-height:1.3;font-size:1.9rem}'
        'h2{font-size:1.35rem;line-height:1.4}a{color:#145c9b}nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0}'
        'nav a{background:#e4edf7;padding:7px 12px;border-radius:8px;text-decoration:none}'
        '.card{background:white;padding:24px;border:1px solid #dce4ee;border-radius:12px;margin:20px 0}'
        '.badge{color:#174d76;background:#e0edf7;padding:5px 10px;border-radius:6px;display:inline-block;font-weight:700}'
        '.warning{background:#fff3d7;border-left:4px solid #c08817;padding:12px}.muted,figcaption{color:#526477}'
        'figure{margin:20px 0}img{display:block;width:100%;height:auto}figcaption{font-size:.9rem}'
        '.table-wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;margin:12px 0;font-size:.93rem}'
        'th,td{text-align:left;vertical-align:top;padding:10px;border-bottom:1px solid #dae3ed}th{background:#edf3f9}'
        'summary{cursor:pointer;font-weight:650}details{margin:16px 0}code{overflow-wrap:anywhere}'
        '@media(max-width:600px){main{padding:12px}.card{padding:14px}h1{font-size:1.5rem}}'
        '</style></head><body><main><header><span class="badge">'+mode+'</span>'
        '<h1>B4.8 — So sánh bộ lọc EKF</h1>'
        '<p>So sánh chỉ tích phân gyro, bộ lọc bù và bộ lọc Kalman mở rộng trên cùng dữ liệu. '
        'Đây là xử lý dữ liệu đã có trên PC, không kết nối COM hoặc nạp firmware.</p>'
        '<p class="warning">Biến thiên theo thời gian không đồng nghĩa với độ chính xác. '
        'Chỉ các bài mô phỏng có góc chuẩn mới được tính sai lệch so với chuẩn; '
        'bản ghi một cảm biến thật chưa có góc chuẩn độc lập.</p></header>'
        + nav + content + '</main></body></html>')
