"""Gauge variation, causal speed and independent field energy checks."""
from fractions import Fraction
import json
from math import cos, pi, sin
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import closure_source as study
from bhsm.systems.redistribution_current import components


def integrate(f):
    return quad(f, 0, 1, epsabs=2e-13)[0]


def weights(u, x):
    v = .3-u/2
    return (1+u*(2*x-1), 1+v*(2*x-1),
            1-x+u*x*(1-x), 1-x+v*x*(1-x))


def test_current_is_variation_of_radial_gauge_reading_and_conserved():
    # A_x variation u(1-u)sin(2x) t, integrated from the median.
    def variation(u, x):
        P, beta, _, _ = weights(u, x)
        line = sin(x)**2
        return -line*(cos(u)*P*(1-2*u)-sin(u)*beta*u*(1-u))

    def flux(u, x):
        _, _, p, b = weights(u, x)
        return study.radial_flux(cos(u), -sin(u), p, b, x*(1-x))

    direct = integrate(lambda u: integrate(lambda x: variation(u, x)))
    paired = integrate(lambda u: integrate(lambda x: flux(u, x)*u*(1-u)*sin(2*x)))
    assert direct == pytest.approx(paired, abs=1e-14)
    u = .47
    for x in (0., .2, .6, 1.):
        P, beta, _, _ = weights(u, x)
        local = cos(u)*(2*x-1)-sin(u)*(P-beta)
        assert ((flux(u, x+1e-5)-flux(u, x-1e-5))/2e-5+local) == pytest.approx(0., abs=1e-10)
    assert flux(u, 0.) == flux(u, 1.) == 0.


def test_moving_field_includes_radial_and_mixed_spatial_curvatures():
    # A_tau=x*u*t, A_i=x² sin(u) g_i, A_x=x cos(u) t.
    def potentials(u, x):
        P, beta, _, _ = weights(u, x)
        return P*(x*u+x*x*sin(u)/2), beta*x*x*(sin(u)-cos(u)/2)

    def field(u, x):
        _, beta, p, b = weights(u, x)
        return study.field_reading(.75*(x*u-x*x*cos(u)), .25*(u+x*sin(u)),
                                   .75*(2*x*sin(u)-x*cos(u)), beta, p-b, -.5*x*(1-x))

    for u in (.13, .56, .92):
        value = integrate(lambda x: potentials(u, x)[0])
        velocity = integrate(lambda x: (potentials(u+1e-5, x)[1]-potentials(u-1e-5, x)[1])/2e-5)
        assert integrate(lambda x: field(u, x)) == pytest.approx(.75*(value-velocity), abs=2e-10)


def test_local_spin_speeds_from_one_occupied_column():
    mu = .000445936596847630147
    k = np.array([1.5, 2.5])
    E = np.hypot(k, mu)
    a = np.stack([np.sqrt((1+mu/E)/2), -np.sqrt((1-mu/E)/2)]).T
    for s in (-mu/30, 0., mu/30):
        for phase in (-1j, 1j):
            coeff = np.array([np.sqrt((1+s)/2), phase*np.sqrt((1-s)/2)])
            psi, velocity = coeff@a, (-1j*E*coeff)@a
            rho = np.vdot(psi, psi).real
            angular = np.vdot(psi, psi[::-1]).real
            drho = 2*np.vdot(psi, velocity).real
            assert rho == pytest.approx(1.)
            assert (angular**2+(drho/8)**2)/rho**2 > 1.0156


def test_reversal_and_hidden_energy_constraint():
    for n in (12, 15, 57):
        for b in (-.5, .27, .5):
            e = components(1/(3*n), n, b, .99999999)[1]
            assert e[0] > 0 and abs(e[1]) < 1e-16
    # Solve the constrained kinetic minimization with independent anisotropic data.
    K = np.array([[2., .3, 0], [.3, 3., 0], [0, 0, 1.]])
    G, L = np.array([1., 0., 0.]), np.array([.75, .2, -.4])
    d, read = .91, .002
    rows = np.stack([K@G, L])
    M = np.block([[K, rows.T], [rows, np.zeros((2, 2))]])
    state = np.linalg.solve(M, [0, 0, 0, -d, read])[:3]
    floor = study.energy_floor(d, read, G@K@G, L@np.linalg.solve(K, L))
    assert state@K@state/2 == pytest.approx(floor, rel=2e-14)
    with pytest.raises(ValueError):
        study.energy_floor(d, read, 1., 9/16)


def test_interval_bound_against_direct_round_quadrature():
    def carrier(y):
        z = (2*y-sin(2*y))/pi
        return z*(2-z)

    def ordinate(f):
        return quad(f, 0, pi/2)[0]

    k = 1/ordinate(lambda y: carrier(y)**2*sin(y))
    zeta = 15/(2*pi*k)
    mass = ordinate(lambda y: carrier(y)*sin(y))
    angular = ordinate(lambda y: k**2*carrier(y)**3*sin(y))

    def radial(y):
        tail = quad(lambda u: k*carrier(u)**2*sin(u)*(zeta*sin(u)-1), 0, y)[0]
        return 3*tail**2/(carrier(y)*sin(y)**3)

    ratio = mass*(angular+ordinate(radial))
    assert 1.0943 < ratio < float(study.round_overlap()) < 1.0954
    def weight(y):
        return sin(y)*(1+cos(y)**2/6)
    def slope(y):
        return cos(y)*(1+(3*cos(y)**2-2)/6)
    norm = ordinate(lambda y: weight(y)*k*zeta*carrier(y)**2*sin(y)**2)
    weighted = ordinate(lambda y: carrier(y)*sin(y)*(weight(y)**2+sin(y)**2*slope(y)**2/3))
    stronger = ratio*weighted/(mass*norm**2)
    assert 1.0591 < stronger < float(study.round_overlap(weighted=True)) < 1.06
    with pytest.raises(ValueError):
        study.bounds(Fraction(".00044"), 11)


def test_saved_constraints_and_claims():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems"
    result = study.audit(*(json.loads((path/(key+".json")).read_bytes()) for key in
                           ("redistribution", "cycle", "recovery", "restoration",
                            "induction", "parent_response", "finite_surface")))
    assert result["tests"]["identity_stationary_field_cost_over_intrinsic_launch_above"] == 19
    assert result["tests"]["distributed_stationary_field_cost_over_intrinsic_launch_above"] == 30
    assert not result["all_moving_cap_readings_excluded"]
    assert not result["signed_current_alone_subject_to_single_leg_speed_bound"]
    assert not result["physical_prediction"]
