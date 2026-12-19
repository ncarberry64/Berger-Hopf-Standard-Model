"""Check the obstacle comparison against the archived interval and full diamond."""
import json

import mpmath as mp
import numpy as np
import pytest

from bhsm.interface.completion.boundary_triple_heat_semigroup_v14_65 import (
    global_vertex_dtn, local_edge_dtn,
)
from bhsm.systems import surface_casimir as sc


@pytest.mark.parametrize("total", [None, 4.0])
def test_isolated_obstacle_subtraction_and_virtual_work(total):
    k, a, u, v = 0.8, 1.25, 0.3, 2.6

    def ratio(gap):
        if total is None:
            K = local_edge_dtn(gap, k)+k*np.eye(2)
        else:
            b = total-gap
            K = global_vertex_dtn(dict(e_8p=gap/3, e_p4=2*gap/3, e_8m=b/4, e_m4=3*b/4), k)
        U, V = np.zeros_like(K), np.zeros_like(K)
        U[0, 0], V[-1, -1] = u, v
        det = np.linalg.det
        return (det(K+U+V)*det(K)/(det(K+U)*det(K+V))).real

    D, f = sc.interaction(k, a, u, v, other_path=None if total is None else total-a)
    h = 0.0001
    assert abs(D-ratio(a)) < 2e-14
    assert abs(f+(np.log(ratio(a+h))-np.log(ratio(a-h)))/(2*h)) < 1e-9


def test_second_route_and_transmission_limits():
    with mp.workdps(42):
        d, f = sc.interaction(1, 2, 3, 4)
        far = sc.interaction(1, 2, 3, 4, other_path=100)
        assert max(abs(d-far[0]), abs(f-far[1])) < mp.mpf("1e-38")
        assert sc.interaction(1, 2, 0, 7, other_path=1) == (1, 0)
        _, ideal = sc.interaction(1, 2, mp.inf, mp.inf, other_path=1)
        assert mp.almosteq(ideal, mp.coth(1)-mp.coth(2))
        assert sc.interaction(1, 2, 1, 4)[1] > f > sc.interaction(1, 2, 8, 4)[1]
    with pytest.raises(ValueError, match="nonnegative"):
        sc.interaction(1, 2, -1, 3)


def test_fixed_physical_loads_during_separation_change():
    with mp.workdps(30):
        h = mp.mpf("1e-8")
        e1 = sc.plane(1+h, 2, 3)[0]
        e0 = sc.plane(1-h, 2, 3)[0]
        e, p = sc.plane(1, 2, 3)
        assert abs(p+(e1-e0)/(2*h)) < mp.mpf("1e-17")
        assert abs(p-3*e) > mp.mpf(".0001")


def test_external_ideal_limit_and_scope():
    with mp.workdps(32):
        e, p = sc.plane(2, mp.inf, mp.inf)
        assert mp.almosteq(2*e, -mp.pi**2/(720*8))
        assert mp.almosteq(2*p, -mp.pi**2/(240*16))
        report = sc.audit()
    assert json.loads(json.dumps(report, allow_nan=False)) == sc.audit()
    assert not any(report[k] for k in ("bhsm_obstacle_law_derived", "physical_prediction",
                                       "additional_force_claimed", "classical_flow_sufficient"))
