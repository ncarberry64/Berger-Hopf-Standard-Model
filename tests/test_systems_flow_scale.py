"""Check the weak shift directly on the contact spinor and vary its shape."""
from math import pi

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems.flow_scale import Chart, profile

C = 842.207035/(32*pi*pi)


def test_shear_jet_from_cumulative_source():
    for y in (1.e-5, .1, 1, 30):
        h, d, d2, d3 = (a[0] for a in profile(np.array([float(y)])))
        def direct(t):
            return 4/pi*quad(lambda z: z*z/(1+(y*np.exp(t)*z)**2)**2, 0, 1)[0]
        step = .001
        assert h == pytest.approx(direct(0), abs=1.e-13)
        assert d == pytest.approx((direct(step)-direct(-step))/(2*step), abs=2.e-7)
        assert d2 == pytest.approx((direct(step)-2*h+direct(-step))/step**2, abs=3.e-7)
        assert d3 == pytest.approx((direct(2*step)-2*direct(step)+2*direct(-step)
                                    -direct(-2*step))/(2*step**3), abs=4.e-6)


def test_direct_cartesian_momentum_at_oblique_tilt():
    # Directly differentiate the spinor and n times its polarization. Use
    # the vorticity of the latter, without integrating by parts.
    sigma = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
    xi = np.array([1, 2j])/np.sqrt(5)
    unit = np.einsum("i,kij,j->k", xi.conj(), sigma, xi).real
    c, u = 1.7, 1.3
    z, weights = np.polynomial.legendre.leggauss(6)
    phi = np.arange(8)*pi/4
    t = np.sqrt(1-z*z)[:, None]
    sphere = np.stack([t*np.cos(phi), t*np.sin(phi), z[:, None]+0*phi], -1).reshape(-1, 3)

    def state(x):
        r2 = (x*x).sum(axis=1)
        vec = np.einsum("ji,iab,b->ja", x, sigma, xi)
        w = ((c*c-r2)[:, None]*xi+2j*c*vec)/(c*c+r2)[:, None]
        # Include an independent smooth common phase.
        psi = w*(np.exp(.4j*(x@unit)/(1+r2))/(pi*(1+r2)))[:, None]
        return psi, np.einsum("ia,kab,ib->ik", psi.conj(), sigma, psi).real

    def shell(x):
        r = sphere*x
        psi = state(r)[0]
        h = 1.e-5*(1+x)
        orbital, spin = [], []
        for direction in np.eye(3):
            a, b = state(r+h*direction)
            d, e = state(r-h*direction)
            orbital.append((psi.conj()*(a-d)).sum(axis=1).imag/(2*h))
            spin.append(np.cross(direction, b-e)/(2*h))
        mom = np.array(orbital).T+sum(spin)/4
        ang = np.cross(r, mom)[:, 2].reshape(-1, 8).mean(axis=1)
        return 2*pi*x*x*(weights@ang)*profile(np.array([x*u]))[0][0]

    point = Chart(18, 160).sample(np.log([u, 1., c]), C, 16)
    assert quad(shell, 0, np.inf, epsabs=2.e-9)[0] == pytest.approx(unit[2]*point["J"], abs=2.e-9)


def test_equations_for_phase_and_additional_shape():
    chart = Chart(32, 200)
    x, p = chart.x, chart.p
    u, v, c = 1.4, 1.9, 2.1
    r = chart.sample(np.log([u, v, c]), C, 16)
    g, dg = r["coeff"]@chart.B, r["coeff"]@chart.B1
    f = 2*np.arctan(x/c)
    df = 2*c/(x*x+c*c)
    h, h1, *_ = profile(u*x)
    for b, db in zip(chart.B, chart.B1):
        assert abs(p@((df+dg)*db+(np.sin(2*f)+2*g)*b/x**2)) < 1.e-11

    def energy(t):
        a = f+t*np.sin(2*f)/2
        da = df*(1+t*np.cos(2*f))
        kinetic = .5+p@(da*da+2*(np.sin(a)/x)**2
                        +(dg*dg+2*dg*da+2*g*(g+np.sin(2*a))/x**2)/3)
        return kinetic/(2*u*u)-16*p@(h/2+h1*np.cos(2*a)/6)

    estimated, work = chart.residual(np.log([u, v, c]), 16, r["coeff"])
    assert 0 < estimated < .0001
    assert work == pytest.approx((energy(1.e-5)-energy(-1.e-5))/2.e-5, abs=1.e-9)


def test_log_derivatives_and_relaxed_parent_cost():
    ch = Chart(36, 240)
    loc = np.log([1.1, 2., 1.5])
    point = ch.sample(loc, C, 16)
    for i, e in enumerate(np.eye(3)):
        a, b = (ch.sample(loc+t*e, C, 16) for t in (1.e-5, -1.e-5))
        assert (a["energy"]-b["energy"])/2.e-5 == pytest.approx(point["grad"][i], abs=1.e-8)
        np.testing.assert_allclose((a["grad"]-b["grad"])/2.e-5, point["hessian"][i], atol=1.e-8)
    step = .0001
    left, r, right = (ch.solve(C*np.exp(t), 16*np.exp(-t)) for t in (-step, 0, step))
    a, b = left["energy"]*np.exp(2*step), right["energy"]*np.exp(-2*step)
    assert (b-a)/(2*step) == pytest.approx(-r["parent_log_slope"], abs=2.e-7)
    assert (a+b-2*r["energy"])/step**2 == pytest.approx(-r["parent_log_curvature_floor"], abs=3.e-6)


def test_radial_shape_unfreezes_and_keeps_contact():
    ch = Chart(44, 320)
    zero, r = ch.solve(C), ch.solve(C, 16)
    assert 11.81 < zero["H"] < 11.82
    assert r["smallest_curvature"] > 0 and r["additional_shape_slope"] < 0
    a, b = (ch.relax(16, 16, C, r, linked) for linked in (True, False))
    assert b["energy"] < a["energy"] < r["energy"]
    assert a["first_half_turn_over_R"] > 10 and 1.4 < a["R_over_D"] < 1.5
    assert min(a["slip"], a["tilt"], a["electric"]) > 0


def test_winding_insertion_with_no_charge_or_axis_change():
    # Smooth at both ends through two derivatives. The constant phase g=0
    # is an upper trial before the phase is minimized.
    def costs(L):
        def integrate(j):
            def shell(t):
                x = L*t
                f = pi*(t-1)**3*(10-15*(t-1)+6*(t-1)**2)
                df = 30*pi*(t-1)**2*(2-t)**2/L
                p = 4*x*x/(pi*(1+x*x)**2)
                h1 = profile(np.array([x]))[1][0]
                return L*p*(df**2+2*(np.sin(f)/x)**2 if j == 0 else -h1*np.sin(f)**2/3)
            return quad(shell, 1, 2)[0]
        return np.array([integrate(j) for j in range(2)])
    np.testing.assert_allclose(costs(1000.)/costs(2000.), [8, 16], rtol=.001)
