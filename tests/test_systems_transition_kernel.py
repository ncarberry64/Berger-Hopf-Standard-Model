"""Independent checks of the charged mode projections and cap boundary response."""
from fractions import Fraction as Q
import json
from math import pi, sqrt
from pathlib import Path

from flint import arb
import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import transition_kernel as kernel


def saved():
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems/weak.json").read_text())


@pytest.mark.parametrize("h", [Q(0), Q(1, 20), Q(-1, 7), Q(-700)])
def test_current_projection_direct_solve(h):
    w, t = Q(301, 100), Q(-7, 2)
    row = kernel.projected(w, h, t)
    assert kernel.infer(w, row) == (h, t)
    n = sqrt(3)
    electric = np.array([n, -1j*float(w)])
    a = np.diag([1., -1.])+float(h)*np.outer(electric.conj(), electric)
    assert abs(electric @ np.array([-1j*float(w), -n])) < 1.e-13
    j = np.array([[1, 1], [-1j*n, 1j*n]])
    matrix = j.conj().T @ np.linalg.solve(a, j)
    expected = [[float(row["hh"]), float(row["hl"])], [float(row["hl"]), float(row["ll"])]]
    np.testing.assert_allclose(matrix, expected, atol=1.e-11, rtol=1.e-11)
    assert (row["hh"]/(-2)-1)*(row["ll"]/(-2)-1) == 4*(row["hl"]/4-1)**2


def test_response_guards():
    for h, t in ((Q(1, 6), 1), (-1, 0)):
        with pytest.raises(ValueError):
            kernel.projected(3, h, t)
    p = kernel.projected(3, -1, 1)
    p["hh"] += Q(1, 10**30)
    with pytest.raises(ValueError):
        kernel.infer(3, p)
    with pytest.raises(ValueError):
        kernel.enclosure(8, 10)


def test_regular_extension_at_zero():
    l, n = kernel.shooting(0., .0001, .01)
    assert n == pytest.approx(1.679557832021269, rel=1e-10)
    assert l > 0
    # Static Gauss solve directly in the potential coordinate.
    def gauss(x, y):
        s = np.sin(x)
        sigma = -.5 + (x-.5*np.sin(2*x))/pi
        dlog = -16*sigma*s*s/(pi*(1-4*sigma*sigma))
        return y[1], 3*y[0]/s**2-(3/np.tan(x)+dlog)*y[1]

    eps = .0005
    solution = solve_ivp(gauss, (eps, pi/2), (1., (sqrt(37)-5)/(2*eps)),
                         rtol=1.e-10, atol=1.e-12, max_step=.005)
    assert solution.success
    assert solution.y[1, -1]/(3*solution.y[0, -1]) == pytest.approx(l, rel=1.e-9)


def test_longitudinal_ratio_zero_and_dressed_root():
    assert kernel.certificate()["dressed_longitudinal_pole_q2_open"] == ["3", "8.8"]
    for q, sign in [("8.6", 1), ("8.8", -1)]:
        f, _ = kernel.enclosure(q, q)
        assert sign*f > 0
    f0, _ = kernel.enclosure(3, 3)
    f1, _ = kernel.enclosure("8.8", "8.8")
    assert f0 > 0 and f1 < 0
    for scale in [arb(1)/100, arb(1), arb(100)]:
        assert 3*f0 > 0 > 3*f1+scale*(3-arb(88)/10)


def test_on_shell_residue_numerator_and_current_orientation():
    w = Q(5, 2)
    for delta in (Q("1e-6"), Q("-1e-6")):
        # D = delta in the projection. Extract the pole numerators.
        h = (1-delta)/(w*w-3)
        row = kernel.projected(w, h, 1)
        assert (delta*row["hh"] + 2*delta)/h == -3*(w+1)**2
        assert (delta*row["ll"] + 2*delta)/h == -3*(w-1)**2


def test_sign_range_and_transverse_pole():
    result = kernel.audit(saved())
    assert not result["physical_prediction"]
    for row in result["channels"].values():
        w, g, c, d = (Q(row[k]) for k in ("omega_R", "four_over_vR_squared", "c", "d"))
        l, n = map(Q, row["shooting_L_N"])
        left, right = map(Q, row["transverse_pole_parent_factor_open"])
        assert left < -1/(g*n) < right
        for scale in (Q(1, 100000), Q(1), Q(1000000)):
            projected = kernel.projected(w, g*scale*l, 1+g*scale*n)
            factor = projected["hl"]/4
            assert c/d < factor < 1
            assert factor == (1-c*scale*l)/(1-d*scale*l)
            assert projected["opposite_curl_cross"] == 1


def test_wrong_channel_refused():
    weak = saved()
    weak["results"]["levels"]["channels"]["tau_e"]["first_MR_squared"] = "18"
    with pytest.raises(ValueError, match="frequency"):
        kernel.audit(weak)
