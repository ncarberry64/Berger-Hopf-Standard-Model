"""Independent material variation, field virial and extremal phase tests."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest
from scipy.integrate import solve_bvp

from bhsm.systems import distributed_fields
from bhsm.systems.electromagnetic_pressure import (
    audit, coefficients, driven_coefficients, electric_gain, periodic_bound, standing, virial_weight,
)


SAVED = json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/
                    "distribution.json").read_text(encoding="utf8"))


def _integral(fn):
    return mp.quadgl(fn, [0, mp.pi/2], maxdegree=6)


def _f(x):
    return (2*x+mp.sin(2*x))/mp.pi


def test_pole_moment_from_fixed_momentum_energy_variation():
    with mp.workdps(46):
        e, m = coefficients(distributed_fields.Basis(1))
        # At fixed canonical momentum P and amplitude q, perturb F to
        # (1+delta)F. The derivative at zero is -M_g. Differentiate the
        # integrals at zero, avoiding a finite motion of the singular pole.
        for q, P in ((1, 0), (0, 1), (2, -3)):
            def mass(delta):
                return _integral(lambda x: (1-((1+delta)*_f(x))**2)*mp.cos(x)**5)

            def stiffness(delta):
                def density(x):
                    u = mp.cos(x)**2
                    return ((1-((1+delta)*_f(x))**2)*mp.cos(x)
                            *(mp.sin(2*x)**2+4*u))

                return _integral(density)

            energy = lambda d: P**2/(2*mass(d))+q*q*stiffness(d)/2
            direct = -mp.diff(energy, 0)
            assert abs(direct-(m*q*q*stiffness(0)/2-e*P**2/(2*mass(0)))) < mp.mpf("1e-34")


def test_cycle_phase_and_kinetic_extremum():
    with mp.workdps(46):
        basis = distributed_fields.Basis(6)
        e, m = coefficients(basis)
        energy = mp.mpf("2.47")
        assert standing(e, m, energy, 0) > 0 > standing(e, m, energy, mp.pi/2)
        mean = mp.quad(lambda x: standing(e, m, energy, x), [0, mp.pi])/mp.pi
        assert mp.almosteq(mean, energy*(m-e)/2) and mean > 0
        limit, v = electric_gain(basis, 6)

        def gain(vector):
            def density(x):
                mode = sum(a*mp.cos(x)**(2*i) for i, a in enumerate(vector, 1))
                return mp.cos(x)*mode**2

            return (2*_integral(lambda x: _f(x)**2*density(x))
                    /_integral(lambda x: (1-_f(x)**2)*density(x)))

        assert abs(gain(v)-limit) < mp.mpf("1e-31")
        assert 0 < gain([1, -2, 3, -4, 5, -6]) < limit
        with pytest.raises(ValueError):
            electric_gain(basis, 7)


def test_continuum_virial_on_a_forced_standing_profile():
    with mp.workdps(46):
        # u=cos²x cos(omega eta), a forced wave, C=1.
        omega = mp.mpf("2.9")

        def density(x):
            f = _f(x)
            p, w = (1-f*f)*mp.cos(x), f*f/(1-f*f)
            u, g = mp.cos(x)**2, -mp.sin(2*x)
            px = -(1-f*f)*mp.sin(x)-8*f*mp.cos(x)**3/mp.pi
            # d = (p u')' - p V u + omega² p u for this amplitude.
            d = px*g-2*p*mp.cos(2*x)-4*p+omega**2*p*u
            _, derivative = virial_weight(x)
            # Compare the cycle averages, including the sign of the source.
            direct = w*p*(g*g+4*u-omega**2*u*u)/2
            return direct-derivative*u*u/4+w*d*u/2

        assert abs(_integral(density)) < mp.mpf("1e-33")
        for x in (0, mp.pi/6, mp.pi/3, mp.pi/2-mp.mpf("1e-6")):
            value, derivative = virial_weight(x)
            assert derivative > 0 and 0 <= value < 3
            assert abs(mp.diff(lambda y: 8*_f(y)*mp.cos(y)**3/(mp.pi*(1-_f(y)**2)), x)
                       -derivative) < mp.mpf("1e-18")


def test_reciprocal_A_and_analytic_exclusion():
    with mp.workdps(44):
        zeta, A, B = driven_coefficients()
        # Recover A using material labels, independently of the covariance.
        integral = _integral(lambda x: _f(x)*(1-_f(x)**2)**2*mp.sin(x)/mp.cos(x)**2)
        assert abs(A-15*integral/(8*zeta)) < mp.mpf("1e-33")
        assert mp.pi**2/(112*zeta) < A < 5*mp.pi/32
        assert 1 < B/(2*A) < 2
        report = periodic_bound()
        assert Fraction(report["ratio_strict_rational_upper_bound"]) < 75
        assert Fraction(report["mean_total_moment_over_A_lower_bound_for_these_means"]) == Fraction(219, 200)
        assert not report["periodic_means_inferred_from_initial_values"]


def test_projected_periodic_drive_and_completed_square():
    # Solve a nonresonant manufactured periodic problem, u=a(rho) cos(eta),
    # d=beta cos(eta), C=1. Compare cycle averages in two independent forms.
    with mp.workdps(40):
        zeta, A, B = map(float, driven_coefficients())

    def profile(rho):
        s = np.sin(rho)
        t = rho**2
        series = rho**3*(4/3+t*(-4/15+t*(8/315-4*t/2835)))
        tail = np.where(rho < 0.03, series, 2*rho-np.sin(2*rho))/np.pi
        F, W = 1-tail, tail*(2-tail)
        tau = 4*s**2/np.pi
        beta = 15*s*W**2/(2*np.pi*zeta)
        return s, F, W, tau, beta

    def ode(rho, state):
        s, F, W, tau, beta = profile(rho)
        a, derivative = state
        lap = (4/s**2-1)*a+beta/(W*s)-(2*F*tau/W+1/np.tan(rho))*derivative
        return np.vstack((derivative, lap))

    nodes, weights = np.polynomial.legendre.leggauss(120)
    for cut in (0.002, 0.001):
        grid = np.linspace(cut, np.pi/2, 180)
        boundary = lambda l, r: np.array((l[0]-cut*l[1], r[1]))
        sol = solve_bvp(ode, boundary, grid, np.zeros((2, grid.size)), tol=1e-8, max_nodes=2400)
        assert sol.success
        rho = (nodes+1)*(np.pi/2-cut)/2+cut
        dx = weights*(np.pi/2-cut)/2
        s, F, W, tau, beta = profile(rho)
        w = F**2/W
        hp = 8*s**3/(np.pi*W)*(tau*(1+F**2)/W-3*F/np.tan(rho))
        a, derivative = sol.sol(rho)
        assert np.max(a) < 0
        field = dx @ (F**2*s*(derivative**2+(4/s**2-1)*a**2))/2
        # Choose a constant matter trace of two in comparison units.
        matter = 2*A+2*dx @ (beta*w*(a-dx @ (beta*a)))
        bound = 2*A-B/4
        square = dx @ (hp*(a+beta*(3*w-1-A)/hp)**2)/4
        assert field+matter > bound > 0
        # Keep both integration-by-parts terms at the truncated pole.
        left, slope = sol.sol(cut)
        s0, f0, w0, *_ = profile(np.asarray(cut))
        edge = -f0**2*s0*left*slope/2-2*f0*s0**3*left**2/(np.pi*w0)
        assert abs(field+matter-bound-square-edge) < 2e-9


def test_saved_state_separates_pressure_and_energy_without_stepping(monkeypatch):
    def no_evolution(*args, **kwargs):
        raise AssertionError("the time evolution is already stored")

    monkeypatch.setattr(distributed_fields, "integrate", no_evolution)
    data = audit(SAVED)
    assert json.loads(json.dumps(data, allow_nan=False)) == data
    end = data["saved_nine_mode_endpoint"]
    assert 0 < float(end["fraction_cancelled"]) < 1e-9
    assert -1.94 < float(end["radial_pressure_over_rho_squared"]) < -1.93
    assert float(end["field_moment"]) < 0 < float(end["residual_moment"])
    trials = data["instantaneous_round_trial_spaces"]
    energies = [float(trials[str(n)]["minimum_field_energy"]) for n in (1, 3, 6, 9)]
    assert 3 > energies[0] > energies[1] > energies[2] > energies[3] > .01
    assert not data["physical_prediction"] and not data["full_parent_solution"]
    invalid = deepcopy(SAVED)
    invalid["results"]["reciprocal"]["evolution"]["modes"]["9"]["state"][17] = "0.25"
    with pytest.raises(ValueError):
        audit(invalid)
