"""Global smoothness, orientation and adverse controls for the route lift."""
import json
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import mixed_paths as mp


def frame(w):
    eye = np.eye(3)
    return np.column_stack((-w[1:], w[0]*eye-np.cross(eye, w[1:])))


def points():
    rng = np.random.default_rng(208)
    samples = rng.normal(size=(40, 4))
    # Include both polar degeneracies of the earlier angular chart.
    return np.vstack((np.eye(4), -np.eye(4), samples/np.linalg.norm(samples, axis=1)[:, None]))


def derivative(fn, w, tangent):
    dt = 1.e-5
    p, m = np.cos(dt)*w, np.sin(dt)*tangent
    return (fn(p+m)-fn(p-m))/(2*dt)


def test_spinor_texture_and_current():
    for w in points():
        u, x, y, z = w
        a, b = u-1j*z, y-1j*x
        q = 2*a.conjugate()*b
        n = mp.texture(w)
        np.testing.assert_allclose(n, [q.real, q.imag, abs(a)**2-abs(b)**2], atol=1.e-14)
        assert n@n == pytest.approx(1.)
        np.testing.assert_allclose(frame(w)[:, 1:]@n, [y, -x, u], atol=1.e-14)
    with pytest.raises(ValueError):
        mp.texture([0, 0, 0, 0])


def test_reflection_and_current_reversal_have_different_signs():
    for w in points():
        u, x, y, _ = w
        for reflection in (1, -1):
            def current(a):
                return frame(a)[:, 1:]@mp.texture(a*[reflection, 1., 1., 1.])
            v = current(w)
            dv = np.array([derivative(current, w, tangent) for tangent in frame(w)])
            curl = np.cross(np.eye(3), dv).sum(axis=0)-2*v
            expected = -2*reflection*(x*x+y*y+2*u*u)
            for sign in (1, -1):
                assert (sign*v)@(sign*curl) == pytest.approx(expected, abs=2.e-9)


@pytest.mark.parametrize("a,b", [(1., 0.), (-2., 3.), (0., -1.), (4., 99.)])
def test_global_three_profiles_and_pairwise_twist(a, b):
    def paths(w):
        return np.array(mp.three_paths(w, a, b))
    for w in points():
        u, x, y, _ = w
        weights = paths(w)[0]
        assert min(weights) > 0
        dk, dp = np.array([derivative(paths, w, t) for t in frame(w)]).transpose(1, 2, 0)
        pieces = weights[:, None]*dp
        current = pieces.sum(axis=0)
        curl = np.cross(dk, dp)
        v, g = np.array([y, -x, u]), np.array([y, -x, -u])
        np.testing.assert_allclose(current, a*v+b*g, atol=1.e-8)
        np.testing.assert_allclose((pieces*curl).sum(axis=1), 0, atol=1.e-9)
        assert current@curl.sum(axis=0) == pytest.approx(current@(-3*a*(v-g/3)), abs=2.e-6)


def test_global_four_profiles_for_corrected_current():
    # Smooth test correction in the ambient basis with nontrivial u component.
    # Only this identity is tested. The function is not an assumed leg error.
    def inputs(w):
        u, x, y, z = w
        r = .001*np.array([u*z, u*x, z*y, x*y])
        rot = .001*np.array([x*z, y*z, z*z-u*u])
        return 3.4*mp.texture(w), r, rot

    def paths(w):
        return mp.four_paths(w, *inputs(w))
    for w in points():
        n, r, _ = inputs(w)
        weights, _ = paths(w)
        assert min(weights) > 0
        obtained = np.array([weights@derivative(lambda a: paths(a)[1], w, t) for t in frame(w)])
        np.testing.assert_allclose(obtained, frame(w)@(np.r_[0., n]+r), atol=2.e-9)
    with pytest.raises(ValueError, match="allowance"):
        mp.four_paths(np.eye(4)[0], np.ones(3)*10, np.zeros(4), np.zeros(3))


def test_derivative_bound_and_prior_scope():
    base = Path(__file__).resolve().parents[1]/"artifacts/systems"
    spikes, inverse = (json.loads((base/(n+".json")).read_bytes()) for n in ("spikes", "redistribution"))
    result = mp.audit(spikes, inverse)
    assert result["leading_minimum_global_weighted_gradients"] == 3
    assert not result["physical_prediction"]
    err, curl = Q(".00402"), Q(".455")
    positive, negative = mp.contrast(err, curl)
    assert negative > 1900**2*positive
    # Direct quadrature of the positive part of the upper envelope.
    p = np.linspace(0., .1, 5001)
    envelope = float(err*curl)+float(4*curl+16*err)*p-float(32*mp.B**2)*p*p
    mass = np.sum(np.maximum(envelope, 0)*p*p/np.sqrt(1-p*p))*(4/np.pi)*p[1]
    assert mass < float(positive)
    spikes["results"]["knot"]["endpoint_curl_error_below"] = ".46"
    with pytest.raises(ValueError, match="envelope"):
        mp.audit(spikes, inverse)


def test_whole_cycle_bound_and_separation_of_transverse_drive():
    cycle, longitudinal = mp.mean_bounds(Q(".00402"), Q(".455"))
    assert cycle < Q("-6.72") and longitudinal < Q("-.00056")
    n = 12
    tau = np.arange(1, 50001)/50000
    omega = .99999995
    frequency = 2*np.pi*n
    d = .99999999
    for amplitude in (-.5, 0., .5):
        x = frequency*tau
        transverse = 4*d*amplitude*(9*(np.sin(x)-.5*np.sin(2*x))/frequency
                                    -frequency*(np.sin(x)-2*np.sin(2*x)))/3
        a = 4*d*omega*np.sin(omega*tau)+transverse
        worst = -2*a*a+2*np.sqrt(6)*abs(a)*.00402+.00402*.455
        assert worst.mean() < -6.72
        if amplitude == 0:
            assert max(worst[tau >= .01]) < -.00056
