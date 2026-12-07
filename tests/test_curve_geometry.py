import copy
import math
import unittest
from curve_geometry import (make_frame, reconstruct, error_metrics, qaxis, qmul,
                            qconjugate, rotate, reference)


class GeometryTests(unittest.TestCase):
    def assertPoints(self, a, b, tol=1e-11):
        self.assertEqual(len(a), len(b))
        self.assertLess(max(math.dist(x, y) for x, y in zip(a, b)), tol)

    def test_straight_matches_known_positions(self):
        f = make_frame('straight')
        self.assertPoints(reconstruct(f['nodes'], f['distances_m'])['points_m'],
                          [(i*.05, 0, 0) for i in range(8)])

    def test_constant_curvature_error_matches_analytic_trapezoid(self):
        f = make_frame('C')
        points = reconstruct(f['nodes'], f['distances_m'])['points_m']
        alpha = math.radians(100)
        h = alpha/7
        shrink = (h/2)/math.tan(h/2)
        expected = [(x*shrink, y*shrink, z) for x, y, z in f['truth_nodes_m']]
        self.assertPoints(points, expected)
        self.assertGreater(error_metrics(points, f['truth_nodes_m'])['endpoint_error_mm'], 0)

    def test_smaller_bend_reduces_c_integration_error(self):
        errors = []
        for amount in (.25, .5, 1):
            f = make_frame('C', amount)
            p = reconstruct(f['nodes'], f['distances_m'])['points_m']
            errors.append(error_metrics(p, f['truth_nodes_m'])['endpoint_error_mm'])
        self.assertLess(errors[0], errors[1])
        self.assertLess(errors[1], errors[2])

    def test_s_closed_form_midpoint_endpoint(self):
        L = .35
        beta = math.radians(85)
        k = 2*beta/L
        p, _ = reference('S', L, L)
        self.assertPoints([p], [(2*math.sin(beta)/k, 2*(1-math.cos(beta))/k, 0)])
        eps = 1e-7
        left = reference('S', L/2-eps, L)[0]
        right = reference('S', L/2+eps, L)[0]
        derivative = tuple((b-a)/(2*eps) for a, b in zip(left, right))
        self.assertPoints([derivative], [(math.cos(beta), math.sin(beta), 0)], 1e-6)

    def test_reference_derivative_is_orientation_tangent(self):
        for case in ('straight', 'C', 'S', 'helix'):
            for s in (.03, .12, .23):
                eps = 1e-7
                before = reference(case, s-eps, .35)[0]
                after, q = reference(case, s, .35)
                after = reference(case, s+eps, .35)[0]
                derivative = tuple((b-a)/(2*eps) for a, b in zip(before, after))
                self.assertPoints([derivative], [rotate(q, (1, 0, 0))], 1e-8)

    def test_common_rotation_equivariance(self):
        f = make_frame('helix')
        a = reconstruct(f['nodes'], f['distances_m'])['points_m']
        q = qaxis((1, 2, 3), 1.13)
        for node in f['nodes']:
            node['q_ws'] = qmul(q, node['q_ws'])
        b = reconstruct(f['nodes'], f['distances_m'])['points_m']
        self.assertPoints(b, [rotate(q, p) for p in a])

    def test_known_world_rotation(self):
        f = make_frame('straight')
        for n in f['nodes']:
            n['q_ws'] = qaxis((0, 0, 1), math.pi/2)
        p = reconstruct(f['nodes'], f['distances_m'])['points_m']
        self.assertPoints(p, [(0, i*.05, 0) for i in range(8)])

    def test_mounted_90_deg_corrected_in_right_order(self):
        f = make_frame('helix')
        expected = reconstruct(f['nodes'], f['distances_m'])['points_m']
        mount = qaxis((0, 0, 1), math.pi/2)
        node = f['nodes'][3]
        node['q_ws'] = qmul(node['q_ws'], qconjugate(mount))
        node['q_sc'] = mount
        self.assertPoints(reconstruct(f['nodes'], f['distances_m'])['points_m'], expected)
        node['q_sc'] = (1, 0, 0, 0)
        wrong = reconstruct(f['nodes'], f['distances_m'])['points_m']
        self.assertGreater(math.dist(wrong[-1], expected[-1]), .01)

    def test_quaternion_sign_and_normalization(self):
        f = make_frame('S')
        expected = reconstruct(f['nodes'], f['distances_m'])['points_m']
        for n in f['nodes']:
            n['q_ws'] = [-12*v for v in n['q_ws']]
        self.assertPoints(reconstruct(f['nodes'], f['distances_m'])['points_m'], expected)

    def test_twist_around_tangent_does_not_change_centerline(self):
        f = make_frame('helix')
        expected = reconstruct(f['nodes'], f['distances_m'])['points_m']
        for n in f['nodes']:
            n['q_ws'] = qmul(n['q_ws'], qaxis((1, 0, 0), .25*n['node_id']))
        self.assertPoints(reconstruct(f['nodes'], f['distances_m'])['points_m'], expected)

    def test_unequal_distances(self):
        d = [.03, .04, .05, .06, .07, .04, .06]
        f = make_frame('straight', distances_m=d)
        p = reconstruct(f['nodes'], d)['points_m']
        self.assertPoints(p, [(sum(d[:i]), 0, 0) for i in range(8)])

    def test_input_order_is_not_node_identity(self):
        f = make_frame('S')
        expected = reconstruct(f['nodes'], f['distances_m'])['points_m']
        self.assertPoints(reconstruct(list(reversed(f['nodes'])), f['distances_m'])['points_m'], expected)
        f['nodes'][1]['node_id'], f['nodes'][4]['node_id'] = 4, 1
        changed = reconstruct(f['nodes'], f['distances_m'])['points_m']
        self.assertGreater(max(math.dist(a, b) for a, b in zip(changed, expected)), .001)

    def test_bad_frames_rejected(self):
        f = make_frame('straight')
        bad = []
        bad.append(f['nodes'][:-1])
        for field, value in [('node_id', 0), ('node_id', True), ('valid', False),
                             ('q_ws', [0, 0, 0, 0]), ('q_ws', [1, float('nan'), 0, 0])]:
            nodes = copy.deepcopy(f['nodes'])
            nodes[1][field] = value
            bad.append(nodes)
        nodes = copy.deepcopy(f['nodes'])
        nodes[-1]['q_ws'] = qaxis((0, 0, 1), math.pi)
        bad.append(nodes)
        for nodes in bad:
            with self.subTest(nodes=nodes):
                with self.assertRaises(ValueError):
                    reconstruct(nodes, f['distances_m'])

    def test_bad_lengths_rejected(self):
        f = make_frame('straight')
        for d in ([.05]*6, [0]+[.05]*6, [-.1]+[.05]*6,
                  [float('inf')]+[.05]*6, [float('nan')]+[.05]*6):
            with self.assertRaises(ValueError):
                reconstruct(f['nodes'], d)


if __name__ == '__main__':
    unittest.main(verbosity=2)
