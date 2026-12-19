"""Regression checks for the finite surface research checkpoint."""
from fractions import Fraction as Q
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import finite_balance as fb, finite_transport as ft
from scripts import bhsm_finite_surface as study


def test_replay_and_limits():
    result = study.audit(study.ROOT)
    assert result == json.loads((study.ROOT/study.OUTPUT).read_bytes())
    assert not any(result[k] for k in ("physical_prediction", "formal_promotion",
                                       "parent_solved", "localized_electron_derived"))
    assert all(not r["physical_prediction"] for r in result["results"].values())
    assert result["results"]["transport"]["saved_launch"]["sequence"] == [-1, 0, 1, -1]


@pytest.mark.parametrize("args", [(3, Q(1, 1000), Q(1), ft.LAUNCH_CAP),
                                  (12, Q(0), ft.ANGLE, ft.ANGLE*ft.RETURN_RATIO)])
def test_majorant_against_time_integration(args):
    a, b, c, top = map(float, ft.comparison(*args))
    sol = solve_ivp(lambda _, y: [a+b*y[0]+c*y[1], y[0]], [0, args[0]], [0, 0],
                    rtol=1.e-12, atol=1.e-16)
    assert sol.success and sol.y[0, -1] == pytest.approx(top, rel=1.e-8)
    assert 0 < top < args[-1]


def test_two_cap_ward_reconstruction():
    moment = fb.integral(lambda x: fb.factors(x)[2]*fb.factors(x)[4])
    assert abs(fb.integral(lambda x: fb.radial(x, moment)[1])) < 1.e-11
    assert fb.integral(lambda x: fb.radial(x, moment)[0]) == pytest.approx(.1354713569)
    for x in (.1, .45, .9, 1.3):
        h = 1.e-5
        row = fb.split(x, moment, 1.2, .84)
        np.testing.assert_allclose(np.add(row["reaction"], row["projected"]), row["total"])
        slope = (fb.radial(x+h, moment)[0]-fb.radial(x-h, moment)[0])/(2*h)
        assert slope == pytest.approx(-np.tan(x)*fb.factors(x)[1], abs=2.e-9)
