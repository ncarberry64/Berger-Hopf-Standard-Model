"""Independent checks of a geodesic kick, the transported sky and exchange through a pulse."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from bhsm.systems import selection_rays as sr


@pytest.fixture(scope="module")
def population():
    base = Path(__file__).resolve().parents[1]/"artifacts/systems"
    a = sr.Linked(json.loads((base/"electron.json").read_bytes()), 5)
    _, _, target, flux, _ = sr.response(a, a.lam/3)
    bath = 4.5/a.lam
    return flux, bath, sr.coefficients(a, target, bath)


def test_population_gradient_matches_direct_invariant_variation(population):
    flux, bath, amps = population
    a, b = np.array([.1, .3, -.4]), np.array([.34, -.1, .56])
    p, u, v = sr.intensity(flux, bath, a, b)
    for x, y, grad in [(1., 0., u), (0., 1., v), (1., 1., u+v)]:
        h = 1.e-5
        diff = (flux.signed(a-h*x, b-h*y)-flux.signed(a+h*x, b+h*y))/(2*h)
        np.testing.assert_allclose(diff, grad, rtol=3.e-7, atol=1.e-7)


def test_direct_direction_kick_then_forward_transport(population):
    # Push the initial rays rather than pull a distribution back from a cut.
    flux, bath, amps = population
    sky, weight = sr.sky(22)
    v, p, q = sky
    nodes, weights = np.polynomial.legendre.leggauss(22)
    times = [0., .43, np.pi/2, 2.7, np.pi]
    kernel = np.zeros(len(times), dtype=complex)
    for y, dy in zip((1+nodes)/2, weights/2):
        x, z = np.sqrt(y), np.sqrt(1-y)
        wt = dy*weight*(bath-flux.signed(x*p, z*q))/2
        for phase in (1., 1j):
            a, b = x*phase, z
            c, d = (z*v+1j*p)*phase, -x*v+1j*q
            h = 2*(a*b).real
            rate = 2*(b*c+a*d.conj()).real
            # Hamiltonian impulse H=P h changes X,V and P, with V of unit length.
            da, db = h*c, h*d
            dc, dd = h*a-2*b+rate*c, h*b-2*a+rate*d
            for k, time in enumerate(times):
                co, si = np.cos(time), np.sin(time)
                x1, x2 = co*a+si*c, co*b+si*d
                v1, v2 = co*da+si*dc, co*db+si*dd
                kernel[k] += wt@(2*((v1-rate*x1)*x2.conj()+x1*v2.conj()))
    expected = 1j*np.exp(1j*np.outer(times, sr.FREQUENCIES))@amps
    np.testing.assert_allclose(kernel, expected, rtol=0., atol=5.e-9)
    assert abs(kernel[0]-kernel[-1]) < 1.e-9


def test_local_sky_trace_and_recurring_pressure(population):
    flux, bath, _ = population
    for y in (.03, .5, .84):
        rays = sr.local(flux, bath, y)
        np.testing.assert_allclose(rays[0], rays[[4, 7, 9]].sum(axis=0), atol=1.e-9)
        np.testing.assert_allclose(rays, sr.local(flux, bath, y, 30), atol=1.e-9)
    eq = sr.local(flux, bath, .5)
    assert -3031 < eq[4, 2].real < -3030
    assert abs(eq[4, 0].imag+eq[4, 1].imag) < 1.e-10


@pytest.mark.parametrize("rate", [0, 2, -2, 6])
def test_pulse_momentum_and_work_by_direct_time_integration(population, rate):
    _, _, amps = population
    expected = sr.pulse(amps, rate)
    def rhs(t, z):
        signal = np.sin(t)**2*np.exp(1j*rate*t)
        velocity = np.sin(2*t)*np.exp(1j*rate*t)+1j*rate*signal
        y = z[:3].sum()
        return np.r_[1j*(sr.FREQUENCIES*z[:3]+amps*signal),
                     (signal.conjugate()*y).imag, (velocity.conjugate()*y).real]
    end = solve_ivp(rhs, [0., np.pi], np.zeros(5, complex), method="DOP853",
                    rtol=1.e-11, atol=1.e-12).y[:, -1]
    assert abs(end[3]-expected["first_momentum"]) < 1.e-7
    assert abs(end[4]-expected["optical_work"]) < 1.e-7
    assert expected["first_momentum"] == -expected["second_momentum"]
    if rate == 6:
        assert np.linalg.norm(end) < 1.e-7
    else:
        assert expected["optical_work"] > 0


def test_fourfold_global_channels_by_finite_initial_kick(population):
    # Independent sky integration using the position and velocity, no conserved-ratio Hessian.
    flux, bath, amps = population
    coef = sr.fourfold_channels(flux, bath)
    (v, p, q), w = sr.sky(24)
    nodes, weights = np.polynomial.legendre.leggauss(24)
    times = np.arange(9)*np.pi/9
    history = np.zeros(len(times), dtype=complex)
    for y, dy in zip((1+nodes)/2, weights/2):
        x, z = np.sqrt(y), np.sqrt(1-y)
        wt = dy*w*(bath-flux.signed(x*p, z*q))/2
        for angle in (0., np.pi/8):
            pos = x*np.exp(1j*angle)
            vel = (z*v+1j*p)*np.exp(1j*angle)
            h = (pos**4).real
            rate = 4*(pos**3*vel).real
            dpos = h*vel
            dvel = 3*h*pos-4*pos.conjugate()**3+rate*vel
            for i, t in enumerate(times):
                u = pos*np.cos(t)+vel*np.sin(t)
                du = dpos*np.cos(t)+dvel*np.sin(t)
                history[i] += wt@(4*u**3*du-rate*u**4)
    expected = 1j*np.exp(1j*np.outer(times, sr.FOURFOLD))@coef
    np.testing.assert_allclose(history, expected, atol=1.e-8, rtol=0.)


def test_forced_growing_mode_and_angular_sign(population):
    flux, bath, _ = population
    pole = 4.000362586+.000173040j
    result = sr.fourfold(flux, bath, pole)
    amplitudes = np.asarray(result["amplitudes"])
    # Each first-order oscillator is forced by i A h, with h=exp(i omega* t).
    driven = amplitudes/(pole.conjugate()-sr.FOURFOLD)
    np.testing.assert_allclose(1j*pole.conjugate()*driven, 1j*(sr.FOURFOLD*driven+amplitudes))
    assert np.allclose(result["first_momentum_rate"], 4*driven.imag.sum(), rtol=5.e-6)
    assert np.allclose(result["kinetic_gain"], sr.FOURFOLD@driven.imag/(2*pole.imag), rtol=5.e-6)
    assert all(x >= 0 for x in result["kinetic_power_by_channel"])
    assert result["angular_rate_by_channel"][0] < 0 < result["angular_rate_by_channel"][-1]
    assert result["hamiltonian_power"] > result["kinetic_power"]
    assert 0 < result["linear_intensity_positivity_sufficient_below"] < 1.e-6
    with pytest.raises(ValueError):
        sr.fourfold(flux, bath, pole.real)
