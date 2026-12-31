"""Check the projected release independently in the full direction and position variables."""
import json
from pathlib import Path

import numpy as np
from scipy.special import roots_legendre

from bhsm.systems import formation_gravity as grav
from bhsm.systems import formation_selection as sel


def test_great_circle_spectra():
    # Sample the actual cubic on three commuting rotations including flight.
    grid = np.arange(9)*2*np.pi/9
    t, p, q = np.meshgrid(grid, grid, grid, indexing="ij")
    for lat, v in ((.73, [.6, .48, .64]), (.03, [0., -.8, .6]), (.54, [.8, 0., -.6])):
        x, basis = grav.frame(lat, .72, -.6)
        pos = np.cos(t[..., None])*x+np.sin(t[..., None])*(v@basis)
        a = np.exp(1j*p)*(pos[..., 0]+1j*pos[..., 1])
        b = np.exp(1j*q)*(pos[..., 2]+1j*pos[..., 3])
        u, w = np.sqrt(lat)*v[1], np.sqrt(1-lat)*v[2]
        for m, n, field in [(1, 0, a*(3*abs(a)**2-2)), (3, 0, a**3), (2, 1, np.sqrt(3)*a*a*b)]:
            f = np.fft.fftn(field.real)/t.size
            for sign in (1, -1):
                for r in (1, 3):
                    exact = sel.power(sign*u, sign*w, m, n, r)
                    assert abs(abs(f[sign*r, m, n])**2-exact) < 1.e-14


def test_full_transport_weak_action_derivatives():
    # Differentiate observables P*G(X,Y) along perturbed characteristics.
    # Integrate against the *unaveraged* evolving linear sky. No orbital formulas here.
    times = [.22, 1.37, 3.7]
    release = [grav.release(t) for t in times]
    coef = np.array([s[2] for s in release]).T
    h, u, dh, du = sel.wave(times)
    tensor = grav.tensors()["hopf"]
    v, weights = grav.sky()
    y, w = roots_legendre(8)
    angles = np.arange(7)*2*np.pi/7
    mismatch = 0.
    for lat, weight in zip((1+y)/2, w/2):
        a, b = np.sqrt(lat), np.sqrt(1-lat)
        x, z = a*v[:, 1], b*v[:, 2]
        probes = np.array([0*x+1, x, z, x*x, x*z, z*z, x**4, x*x*z*z, z**4])
        dx = np.array([0*x, 0*x+1, 0*x, 2*x, z, 0*x, 4*x**3, 2*x*z*z, 0*x])
        dz = np.array([0*x, 0*x, 0*x+1, 0*x, x, 2*z, 0*x, 2*x*x*z, 4*z**3])
        direct = 0.
        for phi in angles:
            for psi in angles:
                pos, basis = grav.frame(lat, phi, psi)
                _, grad, _ = grav.geometry(pos, basis, tensor)
                sky = grav.harmonics(pos, v@basis, tensor)@coef/1.5
                deriv = (probes-x*dx-z*dz)*(v@grad)+dx*a*grad[1]+dz*b*grad[2]
                direct -= ((deriv*weights)@sky)*h/len(angles)**2
        expected = -5*h*dh/4+(x+z)[:, None]**2*(30*h*dh-60*h*du)/8
        mismatch += weight*(direct-(probes*weights)@expected)
    assert np.max(abs(mismatch)) < 2.e-12


def test_gravity_and_path_energy():
    t = np.linspace(.01, 113., 101)
    h, u, dh, du = sel.wave(t)
    d1, d3 = sel.changes(t)
    np.testing.assert_allclose((d1+d3)/8, (du*du+13*u*u)/4, atol=2.e-13)
    # Symmetric difference in the path-energy integral.
    def energy(s):
        return sel.changes(s).sum(axis=0)/8
    np.testing.assert_allclose((energy(t+1.e-5)-energy(t-1.e-5))/2.e-5, -2.5*h*du, atol=1.e-8)


def test_sector_contrast_and_shear():
    assert sel.verify_orbits() < 1.e-12
    t = np.array([.1, 1., 2., 3., 4.])
    h, u, dh, du = sel.wave(t)
    d1, d3 = sel.changes(t)
    for x, y in ((.1, .5), (.3, -.7), (0., 0.), (.99, -.005)):
        def response(i, j, z):
            return sum(d*sel.paired(x, z, i, j, r) for d, r in [(d1, 1), (d3, 3)])
        high = (response(3, 0, y)+response(2, 1, y))/2
        low = (response(1, 0, y)+response(2, 1, -y))/2
        cost = du**2+13*u**2
        np.testing.assert_allclose((high+low)/2, cost/4, atol=2.e-13)
        np.testing.assert_allclose(high, -5*h*h/8+(15*h*h+6*cost)*(x+y)**2/8, atol=2.e-13)


def test_projected_stress_and_path_inventory():
    v, weights = grav.sky()
    d = sel.sample(1.8, 1.)
    a, b = d["uniform_change"], d["preference"]
    for y in (.03, .5, .8):
        k = np.array([0., np.sqrt(y), np.sqrt(1-y)])
        f = a+b*(v@k)**2
        stress = v.T@((f*weights)[:, None]*v)
        expected = a*np.eye(3)/3+b*(np.eye(3)+2*np.outer(k, k))/15
        np.testing.assert_allclose(stress, expected, atol=2.e-14)
    r, w = roots_legendre(10)
    # Four triangles, each parametrized by |Y| and |X|/(1-|Y|).
    y = (1+r[:, None])/2
    x = (1-y)*(1+r)/2
    f = a+b*(x*x+y*y)
    unsigned = np.sum((1-y)*y*f*np.outer(w, w)/2)
    np.testing.assert_allclose(3*unsigned, d["unsigned_second_relative"], atol=2.e-14)


def test_pressure_window_and_passivity_condition():
    data = sel.means(.5173279058747)
    assert 4.03 < data["aligned_shape"]["hopf"] < 4.04 < data["aligned_shape"]["cube"]
    for p in (0., 4/9, .5, 13/22, 1.):
        both = []
        for h2, cost in ((1., 0.), (0., 1.)):
            k = sel.projected(h2, cost, 1.)["aligned_shape"]
            total = p*k["cube"]+(1-p)*k["mixed"]
            target = (3/16)*((180*p-80)*h2+(26-44*p)*cost)
            assert abs(total-target) < 1.e-14
            both.append(total)
        assert (min(both) > 1.e-12) == (p == .5)
    limit = 2/(data["preference"]-2*data["uniform_change"])
    assert abs(limit*data["preference"]-2*(1+limit*data["uniform_change"])) < 1.e-14


def test_single_meridian_release_and_synthetic_readout():
    d = json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems/formation_flow.json").read_bytes())
    assert d["additional_trips"] == 0 and not d["stability_proved"]
    r = d["results"]["readout"]
    s = r["contact_source"]
    np.testing.assert_allclose(s["rigid_gap"], [-45/48, 35/48])
    assert np.max(np.abs(s["matched_gap"])) < 1.e-13 and s["quadrature_error"] < 1.e-12
    assert len(r["cases"]) == len(s["cases"]) == 5
    for key, case in r["cases"].items():
        assert .23645 < s["cases"][key]["cube_share"] < .23647
        assert case["singular_values"][-1] > 1.e-6
        assert case["mean_coefficients"]["inversion_error"] < 1.e-10
