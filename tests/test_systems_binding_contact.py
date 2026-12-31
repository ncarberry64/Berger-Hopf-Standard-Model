"""Independent checks of the imposed current, stress, cut limits and driven comparison."""
import json
from pathlib import Path

import numpy as np
from scipy.integrate import quad, solve_ivp

from bhsm.systems import binding_contact as bc, binding_feedback as bf


def tubes():
    f = Path(__file__).resolve().parents[1]/"artifacts/systems/electron.json"
    return bc.Tubes(json.loads(f.read_bytes()))


def test_contact_separates_spatial_and_mass_legs():
    # Physical sign convention A = -3 K3 / 2. Spatial zero in the spin-down leg.
    x = np.array([[0, 1], [1, 0]])
    z = np.diag([1, -1])
    spin = np.array([0, 1.])
    phi = np.kron([1., 1.], spin)/np.sqrt(2)
    m = np.kron(x, np.eye(2))
    alpha3 = np.kron(z, z)
    d = np.kron(z, 1.5*(np.eye(2)+z))
    assert abs(phi@alpha3@phi) < 1.e-14
    assert np.count_nonzero(np.linalg.eigvalsh(d) == 0) == 2
    t = tubes()
    for n in (t.center, .6, 1., 2.):
        v = .3-t.mu*n
        np.testing.assert_allclose((d+n*t.mu*m+v*np.eye(4))@phi, .3*phi, atol=1.e-14)


def test_local_gauss_and_continuity_in_the_moving_return_region():
    t, s = tubes(), 1.3
    y = np.linspace(t.boundary(s)[0]+.0001, t.edge-.0001, 16)
    step, dt = 1.e-7, 1.e-5
    q, g, flux = t.current(y, s)
    hi, lo = t.current(y+step, s), t.current(y-step, s)
    diff = (t.lapse(y+step, s)-t.lapse(y-step, s))/(2*step)
    np.testing.assert_allclose(t.beta*bc.radial(y)*diff, q, atol=2.e-9)
    np.testing.assert_allclose((hi[0]-lo[0])/(2*step), 1-g, atol=2.e-6)
    np.testing.assert_allclose((t.current(y, s+dt)[0]-t.current(y, s-dt)[0])/(2*dt),
                               flux, atol=3.e-9)
    dg = (t.current(y, s+dt)[1]-t.current(y, s-dt)[1])/(2*dt)
    np.testing.assert_allclose(dg+(hi[2]-lo[2])/(2*step), 0., atol=2.e-6)
    assert np.max(abs(flux)/g/np.sqrt(bc.radial(y))) < .00646


def test_energy_and_local_pressure_differ():
    t, s = tubes(), 1.67
    left, mid, right = [t.snapshot(s+i*.001) for i in (-1, 0, 1)]
    assert abs((right["energy"]-left["energy"])/.002-mid["optical_power"]) < 1.e-8
    assert mid["optical_power"] < 0 < mid["max_normal_anisotropy"]
    assert t.snapshot(0.)["normal_stress_outer"] < mid["normal_stress_outer"]
    assert t.snapshot(0.)["inside_proper_volume"] == mid["inside_proper_volume"]
    assert mid["enclosed"] == .9375
    assert abs(t.snapshot(0.)["proper_volume"]-1) < 1.e-9


def test_static_minimum_fails_the_energy_constraint():
    t, h = tubes(), 1.e-5
    # Reflection about the midpoint and K(1/2)=1.
    lap = 2*(t.lapse(np.array([.5-h]), 0.)[0]-t.center)/h**2
    assert abs(lap*t.beta-1) < 2.e-6
    assert (3-2*lap/t.center)/t.center**2 < -53000
    assert 6/t.coupling > 1894.


def test_minimum_volume_sharpness_and_cut_bounds():
    t = tubes()
    d = bc.cut_limits(t.beta)
    a = d["two_tube_min_edge"]
    def lower(y):
        if y < a:
            return -np.log(4*a*(1-a))/8+np.log((1-a)/(1-y))/4
        return -np.log(4*y*(1-y))/8
    assert lower(0) > 0.
    vol = 2*quad(lambda y: (lower(y)/t.beta)**3, 0., .5, points=[a])[0]
    assert abs(vol-1) < 1.e-8
    assert bc.minimum_volume(a-.001) > t.beta**3 > bc.minimum_volume(a+.001)
    assert .52 < d["round_cap_upper"] < .521
    assert .767 < d["single_tube_upper"] < .768
    assert .9568 < d["clean_band_supremum"] < .9569


def test_comparison_dominates_continuous_positive_system():
    t = tubes()
    c, lam = np.pi/np.sqrt(6), t.coupling
    b = 3*t.edge/4
    grad = lam*(.5-b)/np.sqrt(4*b*(1-b))
    lap = lam*(1+.5*np.sqrt(20/(7*(t.edge/8))))
    def rhs(_, state):
        y, h, d, f, j = state
        u = 2+c*y
        return [2*(c*lap+grad)*y+lam+(1+4*c*y)*(4*lam*u*y/3+1.5*h),
                2*lam*(1+c*y)*y, lam+lam*u*d/3+.5*f, lam*u*d, lam*(2*y+4*c*y*y)]
    z = solve_ivp(rhs, (0., 6.284), np.zeros(5), t_eval=np.linspace(0., 6.284, 33),
                  rtol=1.e-12, atol=1.e-15).y.T
    coarse, fine = bf.enclosure(2048), bf.enclosure()
    assert np.all(z[1:] < fine[1:]) and np.all(fine[1:] < coarse[1:])
    y, h, d, f, j = fine[-1]
    assert d < .02047 and d*y < .000694
    assert 2*lam > grad+c*(np.sqrt(4/3)*2*lam*(1+c*y)*y+j)
    assert 8*lam**2 > 8*lam*j+2*j*j


def test_incident_wave_and_angular_bounds():
    # Coefficients in the curl +2 frame.
    for s in np.linspace(0., 2*np.pi, 9):
        a = np.array([np.cos(2*s), np.sin(2*s)])
        e = 2*np.array([np.sin(2*s), -np.cos(2*s)])
        assert abs(e@(2*e)-8.) < 1.e-12
        assert abs(e@a) < 1.e-12
    for n in range(60):
        for k in ([n+2, -n] if n >= 2 else [n+2]):
            assert abs(k) >= 2 and n+1 <= 1.5*abs(k)
            assert abs(k) <= 2*(n+1)**2
