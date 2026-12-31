"""Independent time, constraint, and tensor checks for the charged phase release."""
from pathlib import Path
import json

import numpy as np
import pytest
from scipy.linalg import expm
from scipy.special import roots_legendre

from bhsm.systems import formation_phase as fp, formation_shear as fs


def load(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def launch():
    a, state = fp.ec.build(load("electron"), load("circulation"))
    r = fp.Release(a, state, (12, 19, 45, 44))
    v, weights, _, _ = r.initial()
    return a, state, r, v, weights


def test_phase_invisible_in_charge_and_incoming_flow(launch):
    a, state, r, v, weights = launch
    h, k, mom, _ = fp.profiles(a, state, r.p.gamma)
    f = a.sources(state[-1])[0]
    s = 1+r.p.gamma*state[1][0]
    # Direct longitudinality of the canonical momentum, with radial derivatives
    # evaluated independently on the reconstructed polynomial coefficients.
    def dy(values):
        return np.polynomial.Legendre.fit(a.y, values, 30, domain=[0., 1.]).deriv()(a.y)
    b = dy(f/s**2)
    assert max(abs((h@weights)*b+(k@weights)*b[::-1])) < 1.e-8
    assert np.linalg.norm(mom@weights) > .1
    assert np.linalg.norm(r.p.mode.R@v[:r.n]) < 1.e-11
    assert np.linalg.norm(r.p.mode.B@v[:r.n]) < 1.e-11
    assert np.all(v[r.n:-2*r.j] == 0.)
    assert np.linalg.norm(r.constraints@v) < 1.e-11


def test_retarded_evolution_by_matrix_exponential(launch):
    _, _, r, v, _ = launch
    freq, modes, basis, vec, _ = r.modes()
    coeff = np.linalg.solve(vec, basis.T@v)
    t = .831
    point = expm(-1j*t*r.generator)@v
    via_modes = modes[r.dyn]@(coeff*np.exp(-1j*t*freq))
    np.testing.assert_allclose(point, via_modes, atol=1.e-10, rtol=0)
    assert np.linalg.norm(point[r.end:-2*r.j]) > .001
    assert np.linalg.norm(r.constraints@point) < 1.e-10
    assert np.linalg.norm(r.p.mode.R@point[:r.n]) > .1


def test_tensor_normalization_and_geodesic_contraction():
    s, w = roots_legendre(32)
    y, w = (1+s)/2, w/2
    norm = w@((1-y)*((1-y)+(1-5*y)**2)/2)
    assert abs(norm-fs.NORM) < 1.e-13
    # A generic unit tangent on the optical sphere with nonzero momentum on both axes.
    t = np.linspace(0., 2*np.pi, 32, endpoint=False)
    p = np.sqrt([.43, .57])
    v = np.array([p[1]*.6+.48j, -p[0]*.6+.64j])
    z = np.cos(t[:, None])*p+np.sin(t[:, None])*v
    dz = np.cos(t[:, None])*v-np.sin(t[:, None])*p
    y = abs(z[:, 0])**2
    dy = 2*(z[:, 0].conj()*dz[:, 0]).real
    x, b = (z.conj()*dz).imag.T
    direct = 2*b*(z[:, 0]/np.sqrt(y))*(-1j*dy/(4*np.sqrt(y))+(1-5*y)*x/(2*np.sqrt(y)))
    np.testing.assert_allclose(direct, b*(-1j*dz[:, 0]-5*x*z[:, 0]), atol=1.e-13)
    fft = np.fft.fft(direct)
    assert max(abs(np.delete(fft, [1, 31]))) < 1.e-12


def test_independent_shear_path_integral_and_recoil():
    forces, direct = fs.spectrum()
    assert abs(direct-.07386739) < 1.e-8
    assert set(forces) == {-15, 15}
    T = 2*np.pi
    y, w = roots_legendre(96)
    t = (1+y)*T/2
    times = np.r_[t, T]
    result, err = fs.response(forces, times, fs.spectrum(transitions=True))
    assert err < 1.e-10
    # Duhamel solution for coupled shape and sky, independent of the driven-mode formula.
    op = np.array([[0, 1, 0, 0], [-15, 0, -.8, 0], [0, 1, 0, -1], [0, 0, 1, 0]])
    force = sum(v*np.exp(-1j*k*t) for k, v in forces.items())
    response = T*sum(wi*fi*expm((T-ti)*op)[:, 1] for ti, wi, fi in zip(t, w, force, strict=True))
    assert abs(abs(response[0])-result["shear"][-1]) < 1.e-13
    assert abs(.4*abs(response[2])-result["pressure"][-1]) < 1.e-13
    assert abs(result["charged_angular"][-1]) > 1.e-8


def test_joint_record_and_status():
    out = load("evolving_flow")
    assert out["additional_trips"] == 0 and out["turns"] == 1432
    assert not any(out[k] for k in ("stability_proved", "formation_selected", "full_gravity_solved",
                                   "physical_prediction", "FULL_BHSM_COMPLETE"))
    p = out["results"]["phase"]
    assert p["momentum_moment"] > 4.
    row = p["refined"]
    assert 3.e-7 < row["pole_magnitude"] < 5.e-7
    assert row["end"]["sky_density"] > .7*row["peak"]["sky_density"]
    assert row["end"]["circumference"] < .003*row["peak"]["circumference"]
    assert row["other_max_growth"] < 1.e-8
    assert max(p["refinement"].values()) < 1.e-8
    assert max(row["errors"].values()) < 1.e-8
