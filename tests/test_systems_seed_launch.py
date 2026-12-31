"""Checks at the contact, on the individual rays and in the released scalar sector."""
import numpy as np
from scipy.special import roots_legendre

from bhsm.systems import seed_launch as launch
from bhsm.systems.forward_tube import flight, sky


def direct(order, cells, speed, index, degree=24):
    """Reconstruct every in-flight intensity from the actual last departure and prior hits."""
    m, n = launch.PAIRS[index]
    mu, u, v, w = sky(order)
    mu, w = np.broadcast_to(mu, u.shape), np.broadcast_to(w, u.shape)
    times = np.arange(len(speed))/cells
    t = times[-1]
    x, wt = roots_legendre(degree)
    total = np.zeros(4)
    energy = overlap = 0.
    rate = .1540922598685
    for side, (tau, p, q) in zip((-1., 1.), flight(.5, mu, u, v)[1:]):
        # Independent cubic evaluation by sampling the departing great circles.
        ell = np.arange(8)[:, None, None]*np.pi/4
        a = np.cos(ell)/np.sqrt(2)+(-side*mu/np.sqrt(2)+1j*u)*np.sin(ell)
        b = np.cos(ell)/np.sqrt(2)+(side*mu/np.sqrt(2)+1j*v)*np.sin(ell)
        harm = (a*(3*abs(a)**2-2), a**3, np.sqrt(3)*a*a*b)[index]
        spec = np.fft.fft(harm, axis=0)/8
        phase = np.conj(p**m*q**n)
        stop = np.minimum(t, tau)
        cutoff = t % tau
        for start, end in ((np.zeros_like(tau), cutoff), (cutoff, stop)):
            for xx, ww in zip(x, wt):
                age = start+(end-start)*(1+xx)/2
                remaining = t-age
                f = np.zeros_like(phase)
                # At a given flight age, include exactly the visits since release.
                for j in range(int(t/np.min(tau))+1):
                    mask = remaining > 0
                    if not mask.any():
                        break
                    f[mask] += phase[mask]**j*np.interp(remaining[mask], times, speed)
                    remaining -= tau
                f *= 8*side*mu
                vol = w*mu*ww*(end-start)/2
                target = -8*side*mu*rate*np.exp(rate*age)/(1-np.exp(rate*tau)*phase)
                overlap += (vol*f*target.conj()).real.sum()/4
                energy += (vol*abs(f)**2).sum()/8
                for i, r in enumerate((1, 3)):
                    positive = spec[r]*np.exp(1j*r*age)
                    negative = spec[-r]*np.exp(-1j*r*age)
                    total[i] += 12*(vol*f*np.conj(positive+negative)).real.sum()
                    total[i+2] += 12*(vol*f*np.conj(1j*(positive-negative)/r)).real.sum()
    return total, energy, overlap


def test_direct_age_integration_and_wall_energy():
    order, cells = 32, 384
    for j, k in enumerate(launch.K):
        kernel = launch.memory(j, order, cells, 2)
        x, v, drag, err = launch.layer(kernel, k, 4., cells)
        assert err < 1.e-12
        expected = launch.stream(kernel, v, cells)[-1]
        measured, radiation, overlap = direct(order, cells, v, j)
        np.testing.assert_allclose(measured, expected, atol=1.e-4, rtol=0)
        if j == 0:
            r = .1540922598685
            expected_projection = 2*x[-1]+r*v[-1]-2*np.exp(2*r)
            assert abs(4*overlap-expected_projection) < 1.e-4
        assert abs(4*radiation+.5*(v[-1]**2+k*(x[-1]**2-1))) < 2.e-4


def test_normal_transfer_and_impulse_matrix():
    for j in range(3):
        mu, u, v, w = sky(12)
        jumps = launch.jumps(j, mu, u, v)
        np.testing.assert_allclose(192*(jumps*w*mu**2).sum(axis=(1, 2)),
                                   launch.pulse()[j], atol=1.e-12)
    _, _, a, b = launch.initial(launch.pulse())
    np.testing.assert_allclose(a, -launch.GRAD-launch.NORMAL/5, atol=1.e-12)
    np.testing.assert_allclose(b, .8*launch.GRAD, atol=1.e-12)


def test_contact_selects_spatial_weights():
    for s in (.05, .1, .15, .2):
        a = launch.tests_of_shape(s)
        assert a["positive_test"] == (s <= .15)
        np.testing.assert_allclose(a["phase_mean"], sum(a["coefficients"][:2])/2
                                   -2*a["coefficients"][3], atol=1.e-12)
    check = launch.width_test()
    assert .15421 < check["critical_width"] < .15423
    assert .15438 < check["initial_sign_change"] < .15440
    assert not launch.tests_of_shape(.1543)["positive_test"]
    assert launch.tests_of_shape(.1543)["local_growth"] > 0


def test_two_phase_identity_and_return_obstruction():
    t = np.arange(0., 200., .27)
    u, v = np.outer(launch.OM, t)
    h, k = np.sin(u), np.sin(v)
    a, b = np.cos(u), np.cos(v)
    values = launch.orbit(launch.pulse(), t)
    for width in (.05, .15, .3):
        p, q, r, s = launch.tests_of_shape(width)["coefficients"]
        gram = (p-s)*h*h+(q-s)*k*k+2*r*h*k-s*(a-b)**2
        np.testing.assert_allclose(gram, values@launch.weights(width), atol=1.e-10)
        assert (gram.min() < -1.e-3) == (width > .2)


def test_energy_and_velocity_integrators_agree_on_matched_launch():
    for i in range(3):
        kernel = launch.memory(i, 16, 128, 3)
        k = launch.K[i]
        x = launch.layer(kernel, k, 4, 128)[0]
        alt = launch.integrated(kernel, k, 4, 128, 1., 0.)
        np.testing.assert_allclose(x, alt, atol=1.e-12, rtol=0.)
        if i:
            assert max(abs(x)) <= 1.
        else:
            assert x.min() >= 1.


def test_dual_and_mistiming():
    r = .1540922598685
    trial = launch.template(r, 4.)
    assert trial["minimum_energy"] > 1
    assert trial["initial_acceleration"] < 0
    # Two visits of an analytic decaying solution satisfy the scattering jump independently.
    mu, u, v, w = sky(64)
    cost = 0.
    for tau, p, _ in flight(.5, mu, u, v)[1:]:
        transfer = np.exp(r*tau)*p.conj()
        outgoing = -8*mu*r/(1-transfer)
        np.testing.assert_allclose((outgoing-transfer*outgoing)/mu, -8*r, atol=1.e-12)
        cost += (w*mu*abs(outgoing)**2*np.expm1(2*r*tau)/(8*r)).sum()
    scale = trial["template_multiple"]
    for offset in (0., .05, -.05):
        mismatch = 4*(scale+offset)*cost-2
        assert (abs(mismatch) < 1.e-7) == (offset == 0.)


def test_short_launch_and_shape_source():
    rates = {4.: .1540922598685}
    result = launch.response(24, 512, 1, rates, rates)[4.]
    first = result[2, :, 3:7]
    approximate = -launch.K[:, None]*launch.pulse()*(2/512)**2/4
    np.testing.assert_allclose(first[:, 2:], approximate[:, 2:], atol=1.e-9, rtol=.02)
    avg, rate = launch.launch(result, .1)
    assert avg[-1] > 0 and rate[-1] > 0
    assert result[-1, 0, 0] > 1 > result[-1, 0, -1] > 0
