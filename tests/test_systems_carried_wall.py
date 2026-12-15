"""Check the multiplier at amplitude level and its weak Neumann response."""
import json

import mpmath as mp
import pytest
import sympy as sp

from bhsm.systems import carried_wall as wall, wall_measure


@pytest.fixture(scope="module")
def report():
    return wall.audit()


def test_normalization_and_moments_in_chi(report):
    with mp.workdps(50):
        # Start on the retained half in its original coordinate. Form the
        # bilinear of the transported spinor before cancelling the Jacobian.
        def lam(chi):
            sigma = -mp.mpf("0.5")+2*chi/mp.pi-mp.sin(4*chi)/(2*mp.pi)
            return 1-4*sigma**2

        def raw(chi):
            J = mp.sin(2*chi)**3
            u = mp.sin(chi)/mp.sqrt(J)
            return J*(lam(chi)*u)**2

        def integrate(fn):
            return mp.quad(fn, [0, mp.pi/4])

        total = integrate(raw)
        norm = (mp.pi-2)/8
        assert abs(total/norm-wall.normalization()) < mp.mpf("1e-45")
        overlap = integrate(lambda c: mp.sin(c)**2*lam(c))/norm
        assert abs(overlap-wall.normalization(1)) < mp.mpf("1e-45")
        assert 0 < overlap**2 < total/norm < overlap < 1
        for j, g in enumerate(wall.moments(4)):
            expected = integrate(lambda c: raw(c)*mp.sin(2*c)**(2*j-1))/total
            assert abs(g-expected) < mp.mpf("1e-45")
            assert abs(g-mp.mpf(report["spatial_moments"][j])) < mp.mpf("1e-28")
        assert abs(2*mp.mpf(report["coefficients"]["one_raw_restricted_half_norm_squared"])
                   -total/norm) < mp.mpf("1e-28")
        assert not report["restriction_alone_produces_companion"]


def test_normal_equation_defect_and_single_power_control(report):
    with mp.workdps(45):
        pole = mp.pi/2
        # In units R=1, multiply by sqrt(J) to work in ordinary d rho.
        def v(rho):
            return mp.sin(rho/2)*(1-((mp.pi-2*rho+mp.sin(2*rho))/mp.pi)**2)

        def defect(rho):
            return mp.diff(v, rho)-mp.cot(rho/2)*v(rho)/2

        n2 = mp.quad(lambda r: v(r)**2, [0, pole])
        residual = mp.sqrt(mp.quad(lambda r: defect(r)**2, [0, pole])/n2)
        c = report["coefficients"]
        assert abs(residual-mp.mpf(c["dimensionless_normal_residual_norm"])) < mp.mpf("1e-28")
        assert residual > 1
        assert 1 < wall.moment(0) < mp.mpf(c["single_power_spatial_control"]) < 2*mp.log(2)/(mp.pi-2)
        assert not report["historical_normal_zero_mode_preserved"]
        x = mp.pi/6
        assert mp.almosteq(wall.p(x)*wall.normalization(),
                           wall_measure.p(x)*wall.carrier(x)**2)
        assert not mp.almosteq(wall.p(x), wall_measure.p(x)*wall.carrier(x)/wall.normalization(1))


def test_reflection_cusp_and_pole_order(report):
    with mp.workdps(58):
        jump = mp.diff(lambda y: wall.p(abs(y))/2, 0, direction=1)*2
        assert mp.almosteq(jump, -wall.p(0))
        assert mp.almosteq(mp.diff(wall.acceleration, 0, direction=1), jump)
        assert mp.almosteq(wall.carrier(0), 1) and wall.carrier(mp.pi/2) == 0
        assert wall.acceleration(mp.pi/2) == 0
        rho = mp.mpf("1e-25")
        x = mp.pi/2-rho
        c, d = 8/(3*mp.pi), 1/((mp.pi-2)*wall.normalization())
        for value, exponent, coefficient in ((wall.carrier(x), 3, c), (wall.p(x), 8, d*c**2),
                                             (wall.spatial(x), 7, d*c**2),
                                             (wall.acceleration(x), 3, d*c)):
            assert abs(value/rho**exponent-coefficient) < mp.mpf("1e-30")
        assert report["amplitude_transport"]["acceleration_in_kinetic_space"]
        assert not report["acceleration_in_neumann_operator_domain"]


def test_independent_energy_coefficients_and_boundary_reaction(report):
    with mp.workdps(42):
        def lam(x):
            return 1-((2*x+mp.sin(2*x))/mp.pi)**2

        def inertia(x):
            return mp.cos(x)*lam(x)

        def r(x):
            return 2*lam(x)/((mp.pi-2)*wall.normalization()*(1+mp.sin(x)))

        def integral(fn):
            return mp.quad(fn, [0, mp.pi/2])

        gain = integral(lambda x: inertia(x)*r(x)**2)
        form = integral(lambda x: inertia(x)*(mp.diff(r, x)**2+4*(r(x)/mp.cos(x))**2))
        # Pair with cos² x. This regular test has unit trace and vanishes at the pole.
        flux = lambda x: inertia(x)*mp.diff(r, x)
        weak = integral(lambda x: -flux(x)*mp.sin(2*x))
        bulk = integral(lambda x: -mp.diff(flux, x)*mp.cos(x)**2)
        assert abs(weak-bulk+mp.diff(r, 0)) < mp.mpf("1e-35")
        for key, expected in (("energy_t2", gain/2), ("energy_t4", -form/24),
                              ("energy_abs_t5", (weak-bulk)**2/120),
                              ("projected_kinetic_gain", gain/wall.moment(0)**2)):
            assert abs(mp.mpf(report["coefficients"][key])-expected) < mp.mpf("1e-28")


def test_fifth_order_sign_in_an_exact_flat_neumann_comparison():
    # The even continuation of exp(-x) has the same unit slope defect.
    # Compute E'' by free wave translation on the two sides of x=t.
    x, t = sp.symbols("x t", positive=True)
    e = sp.exp
    response = (sp.integrate(e(-x)*e(-x-t), (x, 0, sp.oo))
                + sp.integrate(e(-x)*e(x-t), (x, 0, t))
                + sp.integrate(e(-x)*e(-x+t), (x, t, sp.oo)))/2
    assert sp.simplify(response-(1+t)*e(-t)/2) == 0
    energy = sp.integrate(sp.integrate(response, (t, 0, t)), (t, 0, t))
    assert sp.series(energy, t, 0, 6).removeO() == t**2/4-t**4/48+t**5/120


def test_scope_guards_and_precision_cache(report):
    with mp.workdps(20):
        wall.normalization()
        wall.moment(0)
        assert json.dumps(report, sort_keys=True) == json.dumps(wall.audit(), sort_keys=True)
    assert not report["physical_source_selected"] and not report["physical_prediction"]
    for fn, arg in ((wall.p, -1), (wall.carrier, 2), (wall.normalization, 3),
                    (wall.moment, -1), (wall.moments, False)):
        with pytest.raises(ValueError):
            fn(arg)
