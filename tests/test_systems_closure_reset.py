"""Independent resolvent quadrature and transported-observable checks."""
import json
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp
from scipy.linalg import expm

from bhsm.systems import closure_reset as study


BASE = Path(__file__).resolve().parents[1]/"artifacts/systems"


def average(f):
    return quad(lambda z: 2*np.sin(z)**2*f(np.cos(z))/np.pi, 0., np.pi, epsabs=2.e-13)[0]


@pytest.mark.parametrize("x", [.125, .278, -.33, .64])
def test_free_spectral_measures(x):
    c, b = np.cos(1.), np.sin(1.)
    dipole, current = .58, -.1
    a = 1+x*x
    integral = average(lambda t: (1+c*t)/(a-2*x*t))
    speed = average(lambda t: (a-2*x*b*(1-t*t))/(a*a-4*x*x*(1-t*t)))
    assert (a-x*dipole/2)*integral == pytest.approx(
        study.dipole_overlap(abs(x), np.sign(x)*dipole, np.sign(x)*c), abs=1.e-12)
    assert (a-1.5*x*current)*speed == pytest.approx(
        study.current_overlap(abs(x), np.sign(x)*current, np.sign(x)*b), abs=1.e-12)


def test_resolvent_bound_attainable_on_one_moment():
    c, x = np.cos(1.), .125
    w = lambda t: (1+c*t)/(1+x*x-2*x*t)**2
    norm_sq = average(w)
    target = 4*average(lambda t: t*w(t))/norm_sq
    overlap_sq = average(lambda t: (1+x*x-2*x*t)*w(t))**2/norm_sq
    assert study.dipole_overlap(x, target, c) == pytest.approx(overlap_sq, abs=2.e-13)


def test_time_dependent_signed_identity_and_two_projective_bounds():
    # Noncommuting piecewise generators including an arbitrary global phase.
    f = np.array([1, 1j, 2])/np.sqrt(6)
    H = np.diag([1.5, 2.5, -1.5])
    O = np.diag([.95, -.82, .35])
    X = np.array([[0., 1j, .3], [-1j, .1, 0.], [.3, 0., -.1]])
    Y = np.array([[.3, 0., -.1j], [0., -.7, .5], [.1j, .5, -.2]])+3*np.eye(3)
    unitary = lambda h, t: expm(-1j*t*h)
    def exact(t):
        return unitary(H+Y, max(0, t-.3))@unitary(H+X, min(.3, t))@f
    free = lambda t: unitary(H, t)@f
    z = np.vdot(free(1.), exact(1.))
    phase = np.conj(z)/abs(z)
    delta = phase*exact(1.)-free(1.)
    m = np.vdot(free(1.), O@free(1.)).real
    shift = O-m*np.eye(3)
    correction, lengths = 0., np.zeros(2)
    for a, b, v in [(0., .3, X), (.3, 1., Y)]:
        def signed(t):
            back = unitary(H, t-1)@shift@free(1.)
            return np.vdot(back, phase*v@exact(t)).imag
        correction += quad(signed, a, b)[0]
        for i, path in enumerate([free, exact]):
            def speed(t):
                state = path(t)
                return np.linalg.norm(v@state-np.vdot(state, v@state)*state)
            lengths[i] += quad(speed, a, b)[0]
    actual = np.vdot(exact(1.), O@exact(1.)).real-m
    assert actual == pytest.approx(2*correction+np.vdot(delta, shift@delta).real, abs=1.e-13)
    assert min(lengths) > np.arccos(abs(z))


def test_reset_checks_and_input_guards():
    data = [json.loads((BASE/(name+".json")).read_bytes()) for name in
            ("redistribution", "cycle", "recovery", "restoration", "induction",
             "parent_response", "finite_surface")]
    row = study.audit(*data)
    assert not row["physical_prediction"] and not row["sufficient_for_return"]
    assert row["targets"]["dipole"]["projective_length_above"] == "0.12149"
    with pytest.raises(ValueError):
        study.costs(Q(".00001"))
    with pytest.raises(ValueError):
        study.current_overlap(1, 0, .8)
    data[5]["results"]["antipodal"]["phase_on_both_deficits"] = "0"
    with pytest.raises(ValueError):
        study.audit(*data)


def test_pulse_gain_for_curl_modes():
    # Independent transverse Maxwell impulse at different phases of one rise and fall.
    peak = 31.
    def z(t):
        return 1+(peak-1)*np.sin(np.pi*t)**2
    for launch in (.08, .5, .66):
        def rhs(t, pair):
            d, b = pair
            return [3*z(t)*b, -3*d/z(t)]
        times = np.linspace(launch, 1., 201)
        sol = solve_ivp(rhs, (launch, 1.), [1., 0.], t_eval=times, method="DOP853",
                        rtol=1.e-11, atol=1.e-14)
        assert sol.success
        assert np.max(abs(sol.y[0])) <= peak/z(launch)+1.e-11
    for theta, required in ((.12149, 490000), (.41489, 1670000)):
        assert .00367/8000+.00317*1.25/8000*required/2+.0001 < theta
