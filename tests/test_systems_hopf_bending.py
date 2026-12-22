"""Test the signed angular source and the inverse field for a held spatial zero."""
import mpmath as mp
import pytest
import sympy as sp

from bhsm.systems import hopf_bending as hb


def test_spinor_kinetic_momentum_angular_fraction():
    x, y, z, r = sp.symbols("x y z r", real=True)
    d = 1+x*x+y*y+z*z
    u = sp.Matrix([1+sp.I*z, -y+sp.I*x])/(sp.pi*d**sp.Rational(3, 2))
    gen = -sp.I*(x*u.diff(y)-y*u.diff(x))
    a_phi = 6*(x*x+y*y)/d**2
    kinetic = sp.factor(sp.re((u.conjugate().T*(gen-a_phi*u))[0])/2)
    assert sp.simplify(kinetic-(x*x+y*y)*(d-6)/(2*sp.pi**2*d**4)) == 0
    # Canonical orbital plus spin rotation has eigenvalue +1/2.
    assert (gen+sp.diag(1, -1)*u/2-u/2).applyfunc(sp.simplify) == sp.zeros(2, 1)
    with mp.workdps(45):
        for t in map(mp.mpf, (".01", ".25", "1", "5")):
            row = hb.profile(t)
            dj = mp.diff(lambda v: hb.profile(v)["hopf_mechanical_J"], t)
            assert mp.almosteq(dj, 4*t**4*(t*t-5)/(3*mp.pi*(1+t*t)**4))
            dc = mp.diff(lambda v: hb.profile(v)["hopf_canonical_J"], t)
            assert abs(dc-dj-2*row["derivative"]*row["seed_q_a"]/3) < mp.mpf("1e-43")
            dt = mp.diff(lambda v: hb.profile(v)["hopf_total_J_with_seed"], t)
            da = mp.diff(lambda v: hb.profile(v)["seed_q_a"], t)
            assert abs(dt-dj+2*row["fraction"]*da/3) < mp.mpf("1e-43")


def test_required_shift_singular_and_wrong_tail_at_arbitrary_size():
    r, L, q, Z = sp.symbols("r L q Z", positive=True)
    x = r/L
    a = 6*x**2/(q*(1+x**2)**2)
    Q = q*2*(sp.atan(x)-x/(1+x**2))/sp.pi
    lhs = sp.factor(-a.diff(r, 2)+2*a/r**2)
    twist = -4*sp.pi*Z*lhs/Q
    assert sp.limit(r*twist, r, 0) == -360*sp.pi**2*Z/(L*q**2)
    assert sp.limit(r**4*twist, r, sp.oo) == 96*sp.pi*Z*L**2/q**2
    assert sp.limit(r*a, r, sp.oo) == 0
    assert sp.integrate(q*L*lhs, (r, 0, sp.oo)) == 3*sp.pi
    with mp.workdps(40):
        for t in [mp.mpf("0.3"), mp.mpf(3)]:
            row = hb.profile(t)
            assert mp.almosteq(row["seed_q_L_squared_operator"], 2*row["seed_q_a"]/t**2
                               -mp.diff(lambda v: hb.profile(v)["seed_q_a"], t, 2))


@pytest.mark.parametrize("coordinate_fixed", [False, True])
def test_dipole_from_independent_frame_dragging_solution(coordinate_fixed):
    with mp.workdps(45):
        # Unit L=G=q and spin 1/2. Use omega=F/r³ directly, not the angular flux.
        def source(r):
            row = hb.profile(r)
            w = row["fraction"]/r**3
            dw = mp.diff(lambda x: hb.profile(x)["fraction"]/x**3, r)
            return -row["fraction"]*dw-(w*row["derivative"] if coordinate_fixed else 0)
        mu = mp.quad(lambda t: t*t*source(t)/3, [0, 1, mp.inf])
        ref = mp.quad(lambda t: hb.kernel(t, "aligned_J", coordinate_fixed), [0, 1, mp.inf])
        assert abs(mu-ref) < mp.mpf("1e-37")
        assert mp.almosteq(mu*mp.pi, mp.mpf(2)/3 if coordinate_fixed else mp.mpf(5)/6)


def test_common_profile_compactness_and_exterior_field():
    # Vary the density away from the Hopf profile. F=r³/(1+r²)^(3/2).
    with mp.workdps(42):
        def F(t):
            return t**3/(1+t*t)**mp.mpf("1.5")
        def g(t):
            return F(t)*(F(t)-t*mp.diff(F, t)/3)/t**4
        compact = mp.quad(lambda t: (F(t)/t)**2, [0, 1, mp.inf])
        assert compact < mp.quad(lambda t: mp.diff(F, t)/t, [0, 1, mp.inf])
        assert mp.almosteq(2*mp.quad(lambda t: t*t*g(t), [0, 1, mp.inf]), 5*compact/3)
        # Outside a compact source with G=q=J=4πZ=1 and a free dipole C.
        r, C = sp.symbols("r C", positive=True)
        a = C/r-sp.Rational(3, 2)/r**2
        assert sp.simplify(-a.diff(r, 2)+2*a/r**2-6/r**4) == 0
