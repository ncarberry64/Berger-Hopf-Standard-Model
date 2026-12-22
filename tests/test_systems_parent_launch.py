"""Check the two-sided cap comparison independently of a bulk numerical grid."""
from fractions import Fraction as Q
import json

import pytest
import sympy as sp

from bhsm.systems.parent_launch import (
    audit, cap_data, compatible_jet, junction, onset, propagation_cubic, trace_rate, wall_potential,
)


def test_per_cap_trace_source_and_weight():
    # Tr_16 with one quark and one lepton doublet including all colors.
    t = 4*2*Q(1, 2)**2
    y = 6*Q(1, 6)**2+3*Q(2, 3)**2+3*Q(-1, 3)**2+2*Q(-1, 2)**2+1
    z, f = cap_data(2, "-3/5", 7)
    assert z == (7*t, 7*y)
    assert f == (Q(3, 20), Q(9, 20))
    assert trace_rate(z[0], f[0], 0, 0)/trace_rate(z[1], f[1], 0, 0) == Q(5, 9)
    assert cap_data(3, 0, 1)[1] == (0, 0)


def test_cubic_from_original_untransformed_radial_pde():
    x, t = sp.symbols("x t")
    r, rate = 3, Q(5, 7)
    rho = sp.pi/2-x/r
    sigma = -sp.Rational(1, 2)+rho/sp.pi-sp.sin(2*rho)/(2*sp.pi)
    p = (1-4*sigma**2)*sp.sin(rho)
    assert p.subs(x, 0) == 1 and sp.diff(p, x).subs(x, 0) == 0
    a, b = wall_potential(r)
    potential = 4*sp.sin(rho)**(-2)/r**2 + sp.diff(sp.sqrt(p), x, 2)/sp.sqrt(p)
    assert sp.simplify(potential.subs(x, 0)-a-b/sp.pi**2) == 0
    # Cubic inside the wave front. Zero normal derivative of the correction
    # at the wall, zero value of the full field at the moving front.
    c, d, e = sp.symbols("c d e")
    u = rate*(t-x)+c*t**3+d*t*x**2+e*x**3
    lap = sp.diff(u, t, 2)-sp.diff(u, x, 2)
    residual = lap + rate*x*sp.diff(p, x, 2).subs(x, 0)+4*rate*(t-x)/r**2
    result = sp.solve([residual.expand().coeff(t), residual.expand().coeff(x), c+d+e], [c, d, e])
    c0, c1 = propagation_cubic(r, rate)
    assert sp.simplify(result[c]-c0-c1/sp.pi**2) == 0


@pytest.mark.parametrize("n", [0, 1, 3])
def test_retarded_order_and_front_energy(n):
    z, f, m = 2, -5, 3
    (i, a), (j, b) = onset(z, f, m, n)
    x, t = sp.symbols("x t")
    u = a*(t-x)**i
    assert sp.expand(-2*z*sp.diff(u, x).subs(x, 0)) == f*t**n
    assert m*sp.diff(b*t**j, t, 2) == f*t**n
    assert j == i+1 == n+2
    # Both caps contribute to the energy. Angular gradients are higher order.
    energy = sp.integrate(z*(sp.diff(u, t)**2+sp.diff(u, x)**2), (x, 0, t))
    assert sp.simplify(sp.diff(energy, t)-f*t**n*sp.diff(u.subs(x, 0), t)) == 0


def test_incident_data_differ_from_smooth_transmission():
    z, force, df = 3, -7, 5
    assert junction(z, 0, 1, -1) == 0
    assert junction(z, force, 1, -1) == -force
    for acceleration in (0, Q(-2, 7), Q(1, 3)):
        (g, h, k), (G, H, K) = compatible_jet(z, force, df, acceleration, 1)
        assert g+G != 0 and -z*(g+G) == force
        assert -z*(h+H) == df and k == K == acceleration
        assert trace_rate(z, force, g, G) == 0
        assert trace_rate(z, df, h+k, H+K) == acceleration
        # Same incident data, sudden load jump.
        assert trace_rate(z, force, g, G)-trace_rate(z, 0, g, G) == Q(force, 2*z)


@pytest.mark.parametrize("args", [(1, 0, 1, 0), (0, 2, 1, 0), (1, 2, -1, 0),
                                  (1, 2, 1, -1), (1, 2, 1, True), (1.0, 2, 1, 0)])
def test_invalid_onset(args):
    with pytest.raises(ValueError):
        onset(*args)


def test_audit_is_exact_and_conditional():
    data = audit()
    assert json.loads(json.dumps(data, allow_nan=False)) == audit()
    assert data["empty_caps_energy_t1"] == "2/5"
    assert data["conditional_shape_work_conjugate_t1"] == "-2/5"
    assert data["controls"]["hypercharge"]["empty_caps_trace_t1"] == "-9/40"
    assert not any(data[k] for k in ("physical_prediction", "incident_data_selected",
                                     "physical_source_incidence_selected", "global_propagator_derived"))
