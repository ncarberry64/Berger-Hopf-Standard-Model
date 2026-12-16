"""Check the kernel by integrating fields and by independent shape derivatives."""
from dataclasses import replace
import json
from math import inf, pi, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import gap_stack as st
from bhsm.systems.gap_series import series
from bhsm.systems.graphene_registry import AB, SP, period_nm, star

REG = json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems/materials.json")
                 .read_bytes())["results"]["graphene_registry"]


def pattern(order):
    return st.Pattern.saved(REG["offset_test"]["two_shell_models"][str(order)], order)


@pytest.mark.parametrize("order", [3, 4])
@pytest.mark.parametrize("screen", [0., 2., inf])
def test_charge_recursion_and_screening(order, screen):
    p = pattern(order)
    result = st.outcomes(p, 1., screen)
    for offset in (st.ZERO, AB, SP):
        row = st.response(p, 1., offset, g=screen)
        coeff = series(p, 1., offset, screen)
        assert abs(coeff[1]) < 1e-18
        assert coeff[:3].sum() == pytest.approx(row["C_F_per_m2"], abs=3e-17)
        assert np.allclose(coeff, series(p, 1., offset, screen, size=36),
                           atol=2e-18, rtol=1e-8)
    if screen == inf:
        assert result["saddle_over_bond_changes"] is None
        assert all(float(v) == 0. for v in result["bond_minus_aligned"].values())
    else:
        assert float(result["bond_minus_aligned"]["pressure_Pa"]) > 0


@pytest.mark.parametrize("angle,screen", [(1., 0.), (2.8, 3.), (1., inf)])
def test_field_energy_integral(angle, screen):
    p = pattern(3)
    # Integrate the squared lateral field in both half-gaps. Obtain the middle
    # potential by a separate three-coefficient matching solve for each endpoint.
    total = 0.
    half = p.H/2
    for order, c in ((1, p.first), (p.order, p.second)):
        k = 4*pi*sqrt(order/3)/period_nm(angle)
        # lower solution cosh(kz) + L sinh(kz), upper R sinh(k(H-z)).
        C, S = np.cosh(k*half), np.sinh(k*half)
        rhs = -k*S
        if screen == inf:
            L, R = -C/S, 0
        else:
            L, R = np.linalg.solve([[S, -S], [k*C, k*C+screen*S]], [-C, rhs])
        def f(z):
            return np.cosh(k*z)+L*np.sinh(k*z) if z <= half else R*np.sinh(k*(p.H-z))
        def average(z):
            return k*k*c*c*(1.5*(f(z)**2+f(p.H-z)**2)-star(AB, order)*f(z)*f(p.H-z))
        total += quad(average, 0, p.H, points=[half])[0]
    expected = st.EPSILON_0*st.TEST_V**2*total/(2*st.NM*p.H**2)
    result = st.response(p, angle, AB, g=screen)
    assert result["transverse_J_per_m2"] == pytest.approx(expected, rel=1e-10, abs=1e-23)


@pytest.mark.parametrize("g", [0., 1.7, inf])
def test_work_current_and_torque(g):
    p = pattern(4)
    t, theta, v = .38, 2., .12
    def measure(t=t, angle=theta, H=p.H, v=v):
        return st.response(replace(p, H=H), angle, AB, t, g, v)
    def value(**changes):
        return measure(**changes)["C_F_per_m2"]*v*v/2
    row = measure()
    dt, dh, da = 1e-4, 1.e-5, 1.e-3
    f = (value(t=t+dt)-value(t=t-dt))/(2*dt)
    length = st.NM*st.A_NM/sqrt(3)
    assert f/length == pytest.approx(row["slide_traction_Pa"], rel=3e-6, abs=1e-6)
    assert 2*f/v == pytest.approx(row["charge_per_t_C_per_m2"], rel=3e-6)
    pressure = (value(H=p.H+dh)-value(H=p.H-dh))/(2*dh*st.NM)
    assert pressure == pytest.approx(row["pressure_Pa"], rel=1e-8)
    torque = (value(angle=theta+da)-value(angle=theta-da))/(2*da*pi/180)
    assert torque == pytest.approx(row["twist_torque_J_per_m2_per_radian"], rel=2e-6)
    assert row["charge_C_per_m2"] == -measure(v=-v)["charge_C_per_m2"]
    assert row["signed_metric_muB_per_nm2"] == measure(v=-v)["signed_metric_muB_per_nm2"]
    actual = quad(lambda x: measure(t=x)["charge_per_t_C_per_m2"], 0, 1)[0]
    change = measure(t=1)["charge_C_per_m2"]-measure(t=0)["charge_C_per_m2"]
    assert actual == pytest.approx(change, abs=5.e-18)


def test_flat_limit():
    flat = st.Pattern(.7, 0., 0., 3)
    row = st.response(flat, 1, AB)
    assert row["pressure_Pa"] == pytest.approx(-st.EPSILON_0*(st.TEST_V/(.7*st.NM))**2/2)
    assert row["transverse_J_per_m2"] == row["signed_metric_muB_per_nm2"] == 0.
    with pytest.raises(ValueError):
        st.response(flat, 1, g=-1)
    with pytest.raises(ValueError):
        st.Pattern(.1, .1, 0, 3)
    with pytest.raises(ValueError):
        series(flat, 1, AB, n=5, size=20)
