"""Synthetic eight-site geometry; Hamilton [w,x,y,z], active sensor -> world.

No sensor, serial transport, AHRS, or calibration is implemented here.
"""
import math

NODE_COUNT = 8
DEFAULT_DISTANCES_M = (0.05,) * 7  # Synthetic dimensions only.


def finite_vector(values, count, label):
    if len(values) != count:
        raise ValueError(f'{label}: expected {count} values')
    values = tuple(float(v) for v in values)
    if not all(math.isfinite(v) for v in values):
        raise ValueError(f'{label}: nonfinite value')
    return values


def qnormalize(q):
    q = finite_vector(q, 4, 'quaternion')
    # Scaling first avoids overflow/underflow for otherwise finite inputs.
    scale = max(abs(v) for v in q)
    if scale == 0:
        raise ValueError('quaternion: zero norm')
    q = tuple(v / scale for v in q)
    norm = math.sqrt(sum(v * v for v in q))
    return tuple(v / norm for v in q)


def qmul(a, b):
    w, x, y, z = a
    v, i, j, k = b
    return (w*v-x*i-y*j-z*k, w*i+x*v+y*k-z*j,
            w*j-x*k+y*v+z*i, w*k+x*j-y*i+z*v)


def qconjugate(q):
    return (q[0], -q[1], -q[2], -q[3])


def qaxis(axis, angle_rad):
    axis = finite_vector(axis, 3, 'axis')
    n = math.sqrt(sum(v*v for v in axis))
    if n == 0 or not math.isfinite(angle_rad):
        raise ValueError('invalid rotation')
    s = math.sin(angle_rad/2) / n
    return (math.cos(angle_rad/2), *(v*s for v in axis))


def rotate(q, vector):
    q = qnormalize(q)
    v = finite_vector(vector, 3, 'vector')
    return qmul(qmul(q, (0, *v)), qconjugate(q))[1:]


def lengths(distances_m):
    d = finite_vector(distances_m, 7, 'distances_m')
    if any(v <= 0 for v in d) or not math.isfinite(sum(d)):
        raise ValueError('distances_m must be positive with finite total')
    return d


def reconstruct(nodes, distances_m, max_angle_deg=120.0):
    """Fail closed for an incomplete frame; no bridging a missing node.

    p[i+1] = p[i] + d[i] * (t[i] + t[i+1]) / 2.
    d is material arc spacing, not reconstructed chord length.
    max_angle_deg is an engineering guard, not a validated accuracy limit.
    """
    d = lengths(distances_m)
    if not math.isfinite(max_angle_deg) or not 0 < max_angle_deg < 180:
        raise ValueError('invalid angle guard')
    if len(nodes) != NODE_COUNT:
        raise ValueError('need all 8 nodes; frame rejected')
    by_id = {}
    for node in nodes:
        identity = node.get('node_id')
        if type(identity) is not int or identity not in range(NODE_COUNT):
            raise ValueError('NodeID must be integer 0..7')
        if identity in by_id or node.get('valid') is not True:
            raise ValueError('duplicate or invalid node')
        by_id[identity] = node
    tangents = []
    for identity in range(NODE_COUNT):
        node = by_id[identity]
        qwc = qmul(qnormalize(node['q_ws']), qnormalize(node['q_sc']))
        tangents.append(rotate(qwc, (1, 0, 0)))
    points = [(0.0, 0.0, 0.0)]
    angles = []
    for i, distance in enumerate(d):
        dot = sum(a*b for a, b in zip(tangents[i], tangents[i+1]))
        angle = math.degrees(math.acos(max(-1.0, min(1.0, dot))))
        if angle >= max_angle_deg:
            raise ValueError(f'near-opposed/large tangent change at interval {i}: {angle:.2f} deg')
        angles.append(angle)
        points.append(tuple(points[-1][j] + distance *
                            (tangents[i][j] + tangents[i+1][j])/2
                            for j in range(3)))
    if not all(math.isfinite(v) for p in points for v in p):
        raise ValueError('nonfinite reconstructed point')
    return {'points_m': points, 'tangents': tangents,
            'adjacent_angle_deg': angles, 'origin': 'anchored_N0_not_measured'}


def reference(case, s, total, amount=1.0):
    """Closed-form arc-length-parameterized references, independent of integrator.

    S consists of two circular arcs with opposite signed curvature and continuous
    tangent; curvature jumps at total/2. Helix has constant 25-deg elevation.
    Returns exact position and exact mounting-frame orientation in W.
    """
    if case not in ('straight', 'C', 'S', 'helix'):
        raise ValueError('unknown case')
    if not (math.isfinite(total) and total > 0 and
            math.isfinite(s) and 0 <= s <= total and
            math.isfinite(amount) and 0 <= amount <= 1):
        raise ValueError('invalid reference parameter')
    if case == 'straight' or amount == 0:
        return (s, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0)
    pitch = 0.0
    if case in ('C', 'helix'):
        alpha = math.radians(100 if case == 'C' else 120) * amount
        k = alpha / total
        theta = k*s
        pitch = math.radians(25)*amount if case == 'helix' else 0.0
        position = (math.cos(pitch)*math.sin(theta)/k,
                    math.cos(pitch)*(1-math.cos(theta))/k,
                    math.sin(pitch)*s)
    else:
        beta = math.radians(85)*amount
        k = 2*beta/total
        if s <= total/2:
            theta = k*s
            position = (math.sin(theta)/k, (1-math.cos(theta))/k, 0.0)
        else:
            theta = beta-k*(s-total/2)
            position = ((2*math.sin(beta)-math.sin(theta))/k,
                        (1-2*math.cos(beta)+math.cos(theta))/k, 0.0)
    # Rz(theta) Ry(-pitch): body +X follows the reference tangent.
    qwc = qmul(qaxis((0, 0, 1), theta), qaxis((0, 1, 0), -pitch))
    return position, qwc


def make_frame(case, amount=1.0, distances_m=DEFAULT_DISTANCES_M):
    d = lengths(distances_m)
    total = sum(d)
    arc = [0.0]
    for value in d:
        arc.append(arc[-1]+value)
    nodes, truth_nodes = [], []
    for identity, s in enumerate(arc):
        point, q = reference(case, s, total, amount)
        truth_nodes.append(point)
        nodes.append({'node_id': identity, 'valid': True,
                      'q_ws': q, 'q_sc': (1, 0, 0, 0)})
    return {'mode': 'SYNTHETIC', 'case': case, 'amount': amount,
            'distances_m': d, 'nodes': nodes, 'truth_nodes_m': truth_nodes,
            'truth_curve_m': [reference(case, total*i/200, total, amount)[0]
                              for i in range(201)]}


def error_metrics(points, truth):
    if len(points) != 8 or len(truth) != 8:
        raise ValueError('metrics need 8 corresponding points')
    errors = [math.dist(a, b) for a, b in zip(points, truth)]
    return {'node_rmse_mm': 1000*math.sqrt(sum(v*v for v in errors)/8),
            'node_max_error_mm': 1000*max(errors),
            'endpoint_error_mm': 1000*errors[-1]}
