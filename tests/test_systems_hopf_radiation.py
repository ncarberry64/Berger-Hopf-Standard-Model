"""Coordinate Maxwell and moving-volume checks independent of the transfer formulas."""
from fractions import Fraction as Q
from itertools import combinations

import pytest
import sympy as sp

from bhsm.systems.enclosure_balance import crossing
from bhsm.systems.hopf_radiation import audit, integrated, local, tube


def test_signed_hopf_curls_and_outward_orientation():
    r = sp.symbols("r", real=True)
    a, b = sp.cos(r), sp.sin(r)
    metric = sp.diag(1, a*a, b*b)
    m = sp.Matrix([0, 1, 1])
    p = sp.Matrix([0, 1, -1])
    for v, eigen in ((p, 2), (m, -2)):
        one = metric*v
        curl = sp.Matrix([0, -one[2].diff(r), one[1].diff(r)])/(a*b)
        assert (curl-eigen*v).applyfunc(sp.simplify) == sp.zeros(3, 1)
    D = (metric*p).dot(m)
    cross = (metric*p).cross(metric*m)/(a*b)
    assert sp.simplify(cross[0]+D.diff(r)/2) == 0
    assert sp.simplify(cross[0]**2+D**2) == 1


def test_full_coordinate_maxwell_and_stress_on_expanding_round_metric():
    eta, r, alpha, beta = q = sp.symbols("eta r alpha beta", real=True)
    R = sp.Function("R", positive=True)(eta)
    a, b = sp.cos(r), sp.sin(r)
    g = R**2*sp.diag(-1, 1, a*a, b*b)
    vol = R**4*a*b
    # E_i=F_i0 and F_ij=epsilon_ijk B^k on unit conformal slices.
    F = sp.zeros(4)
    F[3, 0] = -2*b*b*sp.sin(2*eta)
    F[1, 3] = -2*a*b*sp.cos(2*eta)
    F = F-F.T
    raised = g.inv()*F*g.inv()
    for i, j, k in combinations(range(4), 3):
        assert sp.simplify(F[i, j].diff(q[k])+F[j, k].diff(q[i])+F[k, i].diff(q[j])) == 0
    for i in range(4):
        assert sp.simplify(sum((vol*raised[j, i]).diff(q[j]) for j in range(4))) == 0
    T = raised*g*raised.T-g.inv()*sp.trace(F.T*raised)/4
    # Use the mixed index divergence so the connection enters only through dg.
    for i in range(4):
        derivative = sum((vol*(T*g)[j, i]).diff(q[j]) for j in range(4))
        correction = vol*sp.trace(T*g.diff(q[i]))/2
        assert sp.trigsimp(sp.simplify(derivative-correction)) == 0
    # cos r=3/5, sin r=4/5, cos(2 eta)=4/5, sin(2 eta)=3/5.
    values = {a: sp.Rational(3, 5), b: sp.Rational(4, 5), R: 2,
              sp.cos(2*eta): sp.Rational(4, 5), sp.sin(2*eta): sp.Rational(3, 5)}
    frame = R*sp.diag(1, 1, a, b)
    physical = (frame*T*frame).subs(values)
    row = local("-7/25", "7/25", "24/25", R=2)
    assert physical[0, 1] == row["radial_flux_coefficient"]*Q(24, 25)
    for i, key in enumerate(("density", "radial_pressure", "alpha_pressure", "beta_pressure")):
        assert physical[i, i] == row[key]


def test_crossing_at_a_moving_cut_in_an_expanding_geometry():
    d, c, s, R = Q(3, 5), Q(-7, 25), Q(24, 25), Q(2)
    hh, dd = Q(1, 6), Q(-16, 25)
    data = tube(d, c, s, R=R, hubble=hh, cut_rate=dd)
    wall = local(d, c, s, R)
    root = Q(4, 5)
    speed, area = -dd/(2*root), 2*R**2*root
    flux = wall["radial_flux_coefficient"]*root
    energy = crossing((0, 0, flux), (0, 0, wall["density"]), speed)[2]
    assert area*energy == data["net_crossing_out"] == Q(544, 3125)
    assert data["proper_energy_rate"]+data["net_crossing_out"]+hh*data["energy"] == 0
    assert data["proper_energy_rate"]+data["poynting_out"]+hh*data["energy"] != 0
    assert data["proper_energy_rate"]+data["net_crossing_out"] != 0


def test_transfer_integral_and_double_count():
    # The second tube uses reversed D and the complementary phase.
    for d in (Q(-2, 3), Q(0), Q(1, 3)):
        c, s = Q(3, 5), Q(4, 5)
        inside = tube(d, c, s, R=3)
        outside = tube(-d, -c, -s, R=3)
        assert inside["energy"]+outside["energy"] == Q(2, 3)
        assert inside["poynting_out"]+outside["poynting_out"] == 0
        lost = tube(d, 1, 0)["energy"]-3*inside["energy"]
        assert lost == integrated(d, 1, c) > 0
    data = audit()["half_volume_R_one"]
    assert data["eta_0"]["electric"] == data["eta_pi_over_4"]["magnetic"] == "0"
    assert data["eta_pi_over_8"]["poynting_out"] == "2"
    assert data["residual_if_flux_counted_twice"] == "-1"
    assert data["net_transfer_0_to_pi_over_2"] == "0"


def test_null_front_and_regularity():
    row = local("3/5", "-3/5", "4/5")
    assert row["density_squared_minus_flux_squared"] == 0
    assert row["density"] == Q(4, 5)*row["radial_flux_coefficient"]
    assert local(1, 1, 0)["density"] == 2
    assert local(-1, 1, 0)["density"] == 0
    with pytest.raises(ValueError, match="timelike"):
        tube(0, 0, 1, cut_rate=2)
    with pytest.raises(ValueError, match="regular"):
        tube(1, 0, 1)
    with pytest.raises(ValueError, match="phase"):
        tube(0, 1, 1)
    with pytest.raises(ValueError, match="positive"):
        local(0, 0, 1, R=0)
