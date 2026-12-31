"""Independent orbit, response and common-geometry tests at checkpoint a61eac07."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.special import eval_legendre

from bhsm.systems import forward_spectra as fs, forward_tube as ft


ROOT = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


def get(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


def test_actual_great_circles_both_sides():
    for a in (.07, .5, .964):
        mu, u, v, _ = ft.sky(15)
        c, b = np.sqrt(a), np.sqrt(1-a)
        span, inside, outside = ft.flight(a, mu, u, v)
        for sign, (t, p, q) in zip((1, -1), (inside, outside)):
            for radius, speed, angle in ((c, sign*b*mu+1j*u, p), (b, -sign*c*mu+1j*v, q)):
                hit = radius*np.cos(t)+speed*np.sin(t)
                np.testing.assert_allclose(hit, radius*angle, atol=2.e-14)
                vel = -radius*np.sin(t)+speed*np.cos(t)
                np.testing.assert_allclose(vel*angle.conj(), -speed.conj(), atol=2.e-14)
            assert np.min(sign*(abs(c*np.cos(t/2)+(sign*b*mu+1j*u)*np.sin(t/2))**2-a)) > 0
        np.testing.assert_allclose(span**2, (1-(c*u+b*v)**2)*(1-(c*u-b*v)**2), atol=1.e-15)


def test_fourth_moment_leaves_all_local_stresses_unchanged():
    mu, u, v, w = ft.sky(14)
    for a in (.05, .3, .5, .9):
        x, y = np.sqrt(a)*u, np.sqrt(1-a)*v
        h, hx, hy = ft.fourth(x, y)
        np.testing.assert_allclose(h, (eval_legendre(4, x+y)+eval_legendre(4, x-y))/2, atol=1.e-14)
        np.testing.assert_allclose(x*hx, ft.fourth(x+1.e-18j, y)[0].imag/1.e-18, atol=1.e-14)
        np.testing.assert_allclose(y*hy, ft.fourth(x, y+1.e-18j)[0].imag/1.e-18, atol=1.e-14)
        for f in (1, u, v, mu*mu, u*u, v*v, u*v):
            assert abs(np.sum(w*h*f)) < 1.e-14
        assert np.sum(w*h*h) > .01


def test_static_slope_from_the_two_actual_returns():
    mu, u, v, w = ft.sky(23)
    for a in (.5, .88):
        c, b = np.sqrt(a), np.sqrt(1-a)
        x, y = c*u, b*v
        span, inside, outside = ft.flight(a, mu, u, v)
        f, hx, hy = ft.fourth(x, y)
        for i, slope, tang, factor in ((1, x*hx, u, b), (2, y*hy, v, c)):
            direct = sum(2*np.sum(w*mu**3*ft.response_one(0, side[0], side[i], 0., slope))
                         for side in (inside, outside))
            expected = 2*np.sum(w*mu**2*span*slope/(tang*factor))
            np.testing.assert_allclose(direct, expected, atol=2.e-12)


def test_shape_response_uses_future_hits_and_is_passive_for_the_control():
    mu, u, v, w = ft.sky(9)
    x, y = u/np.sqrt(2), v/np.sqrt(2)
    # I=3, D=5, sigma=1. The test is dimensionless, independent of any measured mass.
    h = 12+30*(x*x+y*y)
    for t, p, _ in ft.flight(.5, mu, u, v)[1:]:
        for s in (.7, 1.+.3j, .1+3j):
            a = ft.response_one(s, t, p, h, 10*x)
            b = ft.response_one(s, t, p.conj(), h, -10*x)
            k = ft.response_one(0., t, p, h, 10*x).real
            assert np.min(((.5*(a+b)-k)/s).real) > -1.e-10
        r = np.exp(-2*t)/p
        explicit = sum(r**n for n in range(1, 401))
        np.testing.assert_allclose(ft.response_one(2., t, p, h, 10*x),
                                   (2*h+10j*x)*(1+2*explicit), atol=1.e-9)


def test_shift_of_intensity_at_a_moving_and_tilted_hit():
    # Backtrace one outgoing four-momentum by a Lorentz reflection in the wall normal.
    c, b = np.sqrt(.37), np.sqrt(.63)
    u, v = .34, -.54
    mu = np.sqrt(1-u*u-v*v)
    velocity, slope1, slope2 = -.31, .2, .44
    def incoming(z):
        n = np.array([velocity*z, 1., -slope1*z/c, -slope2*z/b])
        k = np.array([1., -mu, u, v])
        metric = np.diag([-1, 1, 1, 1])
        k = k-2*(k@metric@n)/(n@metric@n)*n
        return (1+((c*k[2])**2+(b*k[3])**2)/k[0]**2)/k[0]**4
    predicted = -2*mu*((4+6*((c*u)**2+(b*v)**2))*velocity+2*c*u*slope1+2*b*v*slope2)
    np.testing.assert_allclose(incoming(1.e-18j).imag/1.e-18, predicted, atol=1.e-13)


def test_clock_fold_laplacian_and_einstein_constraints():
    z = np.linspace(.01, .99, 99)
    h = np.sqrt(z)*(3*z-2)
    dh = (9*z-2)/(2*np.sqrt(z))
    ddh = (9*z+2)/(4*z**1.5)
    np.testing.assert_allclose(4*z*(1-z)*ddh+4*(1-2*z)*dh-h/z, -15*h, atol=1.e-12)
    g = fs.gravity(15)
    scale, lapse = g["spatial_change"], g["clock_change"]
    density = g["required_energy"]
    assert abs(density+15*lapse) < 1.e-14
    assert abs(2*(15-3)*scale-density) < 1.e-14
    assert abs(g["free_radiation_energy"]/density-.4) < 1.e-13
    # Static conservation in the background where gamma*(rho+p)=2.
    assert abs(density/3+g["traceless_stress_hessian_multiplier"]*(2-2*15/3)+2*lapse) < 1.e-13


def test_faraday_and_current_quadratures():
    restart = get("particle_identity_history")
    column = restart["trials"]["e"]
    l = fs.model(get("electron"), column["model"]["mu"]).layer
    j, e, err = fs.rates(l, column["state"])
    assert err < 1.e-12
    y = l.r.a.y
    shape = np.sqrt(y)*(3*y-2)
    angle = 2*np.pi*np.arange(32)/32
    k = np.fft.fftfreq(32)*32
    def sine_derivative(f):
        df = np.fft.ifft(1j*k*np.fft.fft(f)).real
        return 2*np.mean(df*np.sin(angle), axis=-1)
    delta = shape[:, None]*np.cos(angle)
    signed = sine_derivative(delta*e[:, None])/np.sqrt(y)
    np.testing.assert_allclose(signed, -(3*y-2)*e, atol=1.e-13)
    np.testing.assert_allclose(-sine_derivative(delta*j[:, None]), shape*j, atol=1.e-13)


def test_report_and_conditional_scope():
    report = get("forward_pressure")
    for key, digest in report["inputs_sha256_lf"].items():
        blob = (ROOT/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
        assert sha256(blob).hexdigest() == digest
    assert report["checkpoint"].startswith("a61eac07") and report["additional_trips"] == 0
    assert not any(report[k] for k in ("stability_proved", "FULL_BHSM_COMPLETE", "formal_promotion"))
    for result in report["results"].values():
        assert not result["physical_prediction"] and result["assumptions"]
    tube = report["results"]["tube"]
    assert 3.86 < tube["central_angular_per_tension_threshold"] < 3.87
    c = tube["controls"]["central"]
    assert c["aligned"][2] < 0 and c["plus"][2] < -98 and c["minus"][2] > 95
    assert c["uniform"][2] == 0 and c["uniform"][1] > 0
    assert max(tube["fourth_center_bounds"]) < -.33
    assert min(item["exponent"] for item in tube["isotropic_growth"]) > .03
    for row in report["results"]["spectra"]["cuts"].values():
        assert row["modes"]["phi"]["magnetic_rate_rms"] > .005
        assert row["modes"]["psi"]["charge_rate_rms"] > 2.95


def test_whole_spectrum_against_polynomial_derivatives_and_normalization():
    from scipy.special import jacobi
    y, w = np.polynomial.legendre.leggauss(40)
    a = (1+y)/2
    for r, row in enumerate(get("forward_pressure")["results"]["spectra"]["spectrum"], 1):
        # Scalar amplitude sqrt(a)*P(a), normalized with the Haar measure da.
        f = np.poly1d(jacobi(r, 0, 1).coef)
        p, d, dd = f(y), 2*np.polyder(f)(y), 4*np.polyder(f, 2)(y)
        k = (2*r+1)*(2*r+3)
        np.testing.assert_allclose(4*a*(1-a)*dd+4*(2-3*a)*d-3*p, -k*p, atol=1.e-9)
        np.testing.assert_allclose(.5*w@(a*p*p), 1/(2*r+2))
        np.testing.assert_allclose(row["source"]["eigenvalue"], k)
        np.testing.assert_allclose(row["source"]["free_radiation_energy"],
                                   row["source"]["required_energy"]*row["free_fraction"])
        assert row["source"]["traceless_stress_norm"] > 0 and 0 < row["free_fraction"] < 1


def test_higher_angular_modes_are_absent_from_the_uniform_rest_stress():
    # Size is affected by uniform illumination. Its first azimuthal response is zero.
    for a in (.5, .8):
        e = np.polynomial.Chebyshev([0.])
        b, h, d, unit = ft.controls(a, 28, e, 3.)
        np.testing.assert_allclose(b, 3*unit, atol=1.e-12)
        np.testing.assert_allclose(d[0], 1/15, atol=1.e-13)
        assert min(d[2:]) > 0 and h[2] < 0
        assert b[1] > 0 and b[2] == b[3] == 0
