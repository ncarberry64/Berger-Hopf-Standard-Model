"""Independent curvature, consistency and one-field obstruction checks."""
from fractions import Fraction as Q
from itertools import product

import mpmath as mp
import sympy as sp

from bhsm.systems import axis_gravity as axis


def _einstein(A, C, h, k, dh, dk):
    """Construct Ricci directly from all commutators in the 4D unit frame."""
    dims = range(4)
    metric = (-1, 1, 1, 1)
    bracket = {ijk: sp.S.Zero for ijk in product(dims, repeat=3)}
    for i, rate in enumerate((h, h, k), 1):
        bracket[0, i, i], bracket[i, 0, i] = -rate, rate
    for i, j, l, scale in ((1, 2, 3, C/A**2), (2, 3, 1, 1/C), (3, 1, 2, 1/C)):
        bracket[i, j, l], bracket[j, i, l] = -2*scale, 2*scale
    gamma = {}
    for i, j, l in bracket:
        gamma[i, j, l] = (bracket[i, j, l]
                          +metric[l]*(metric[j]*bracket[l, i, j]-metric[i]*bracket[j, l, i]))/2

    def derivative(i, a):
        if i:
            return 0
        return a.diff(A)*h*A+a.diff(C)*k*C+a.diff(h)*dh+a.diff(k)*dk

    def ricci(j, l):
        trace = 0
        for i in dims:
            trace += derivative(i, gamma[j, l, i])-derivative(j, gamma[i, l, i])
            for n in dims:
                trace += (gamma[j, l, n]*gamma[i, n, i]-gamma[i, l, n]*gamma[j, n, i]
                          - bracket[i, j, n]*gamma[n, l, i])
        return sp.expand(trace)

    ric = sp.Matrix(4, 4, lambda j, l: ricci(int(j), int(l)))
    eta = sp.diag(*metric)
    return (ric-eta*(eta*ric).trace()/2).applyfunc(sp.factor)


def test_complete_four_dimensional_orthonormal_curvature():
    A, C, h, k, rho, pt, pl, kap, lam = sp.symbols("A C h k rho pt pl kap lam")
    dh, dk = axis.rhs(A, C, h, k, rho, pt, pl, kap, lam)
    G = _einstein(A, C, h, k, dh, dk)
    residual = G+lam*sp.diag(-1, 1, 1, 1)-kap*sp.diag(rho, pt, pt, pl)
    expected = sp.diag(axis.constraint(A, C, h, k, rho, kap, lam), 0, 0, 0)
    assert (residual-expected).applyfunc(sp.simplify) == sp.zeros(4)
    rt, rl = axis.spatial_ricci(A, C)
    assert sp.simplify(dk-dh+(2*h+k)*(k-h)+rl-rt-kap*(pl-pt)) == 0


def test_constraint_propagation_detects_missing_work():
    A, C, h, k, rho, pt, pl, kap, lam, leak = sp.symbols("A C h k rho pt pl kap lam leak")
    F = axis.constraint(A, C, h, k, rho, kap, lam)
    dh, dk = axis.rhs(A, C, h, k, rho, pt, pl, kap, lam)
    drho = -2*h*(rho+pt)-k*(rho+pl)+leak
    dF = sum(F.diff(x)*dx for x, dx in ((A, h*A), (C, k*C), (rho, drho), (h, dh), (k, dk)))
    assert sp.simplify(dF+(2*h+k)*F+kap*leak) == 0


def test_closed_round_limit_and_exact_types():
    r, h, rho, p, kap, lam = map(Q, ("7/3", "2/9", 2, "5/4", "1/3", "1/20"))
    assert axis.spatial_ricci(r, r) == (2/r**2, 2/r**2)
    assert axis.constraint(r, r, h, h, rho, kap, lam) == 3*(h*h+1/r**2)-kap*rho-lam
    expected = (lam-kap*p-3*h*h-1/r**2)/2
    assert axis.rhs(r, r, h, h, rho, p, p, kap, lam) == (expected, expected)
    assert axis.audit()["off_constraint_residual"] == "-2/7"


def test_no_loss_of_complex_derivative():
    with mp.workdps(60):
        A, C = mp.mpf(2), mp.mpf(3)
        eps = mp.mpf("1e-32")
        a = A+mp.j*eps
        F = axis.constraint(a, C, 0, 0, 1, 1)
        assert abs(mp.im(F)/eps - (-8/A**3 + 4*C**2/A**5)) < mp.mpf("1e-52")
        dh, _ = axis.rhs(a, C, 0, 0, 1, 1, 1, 1)
        assert abs(mp.im(dh)/eps - (4/A**3 - 6*C**2/A**5)) < mp.mpf("1e-52")


def test_round_compatibility_and_field_free_launch():
    t, N, J = sp.symbols("t N J", positive=True)
    a = sp.Function("a")(t)
    current = N*(a.diff(t, 2)+4*a)
    stress = axis.round_stress(a, a.diff(t), current, N)
    assert sp.simplify(2*stress+N*((a*a).diff(t, 2)+16*a*a)) == 0
    # Exact forced oscillator with constant current and zero initial field.
    driven = J*(1-sp.cos(2*t))/(4*N)
    response = axis.round_stress(driven, driven.diff(t), J, N)
    assert response.subs(t, 0) == 0
    assert sp.simplify(response.diff(t, 2).subs(t, 0)/2+3*J**2/(2*N)) == 0
    assert axis.audit()["field_free_launch"]["VR_pressure_difference_quadratic_coefficient"] == "-2"


def test_short_nonzero_round_profile_is_not_excluded():
    t, N = sp.symbols("t N", positive=True)
    # Only a compatibility check. No claim of an actual matter current.
    a = sp.sqrt(sp.cos(4*t))
    current = N*(a.diff(t, 2)+4*a)
    assert sp.trigsimp(axis.round_stress(a, a.diff(t), current, N)) == 0
