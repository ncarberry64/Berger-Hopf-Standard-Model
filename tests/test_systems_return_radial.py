"""Verify the cap orbit using a different basis, clock and frame."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import eigh

from bhsm.systems import mixed_induction as mi
from bhsm.systems import return_radial as rr


ROOT = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
MIXED = json.loads((ROOT/"mixed_flow.json").read_text(encoding="utf8"))
PATH = json.loads((ROOT/"slice_path.json").read_text(encoding="utf8"))
MU = float(MIXED["results"]["induction"]["mR"])
R = np.exp(float(PATH["log_radius"][1]))
SCALE = np.sqrt(rr.CAP*R*rr.ZETA**2)


def orbit(n):
    lam, b = rr.modes(n)
    return rr.rotation(MU, lam/rr.ZETA**2, b/SCALE)


def test_another_radial_basis_and_normalization():
    # Direct monomials c, c²,... with a separate midpoint quadrature.
    x = (np.arange(4000)+.5)*np.pi/8000
    c, s = np.cos(x), np.sin(x)
    lam = 1-((2*x+np.sin(2*x))/np.pi)**2
    p = np.pi/8000*c*lam
    beta = 15*p*lam/(2*np.pi*rr.ZETA)
    j = np.arange(1, 6)[:, None]
    v, grad = c**j, -j*s*c**(j-1)
    mass = (v*p)@v.T
    stiff = (grad*p)@grad.T+4*(v*p/c**2)@v.T
    f, u = eigh(stiff, mass)
    b = u.T@v@beta
    o = orbit(12)
    assert abs(beta.sum()-1) < 2e-14
    assert abs(f[0]/rr.ZETA**2-o.d[0]) < 2e-9
    assert abs(abs(b[0])/SCALE-o.g[0]) < 2e-8
    assert abs(np.sum(b**2/f)-.37261540451) < 1e-10


def test_eigenfunctions_and_spectral_work():
    x, w, eig, b, modes, slopes = rr.basis(12)
    lam = 1-((2*x+np.sin(2*x))/np.pi)**2
    p = w*np.cos(x)*lam
    beta = 15*p*lam/(2*np.pi*rr.ZETA)
    np.testing.assert_allclose(modes@beta, b, atol=2e-14)
    np.testing.assert_allclose((modes*p)@modes.T, np.eye(len(eig)), atol=1.e-13)
    kinetic = (slopes*p)@slopes.T+4*(modes*p/np.cos(x)**2)@modes.T
    np.testing.assert_allclose(kinetic, np.diag(eig), atol=1.e-11)
    assert min(b) > 0 and 1.89 < b@b < 1.9
    assert 4.878 < eig[0] < 6.3 and eig[1] > 20.878
    assert b**2@eig/(b@b) < 5.82


def test_prior_sign_and_distributed_rotation():
    control = MIXED["results"]["induction"]
    o = orbit(12)
    gain = np.sum(o.g**2/(o.d-control["angular_frequency"]**2))
    assert gain*control["current_x"] < 0 < control["amplitude"]
    assert o.d[0] < o.omega**2 < o.d[0]+.017
    assert np.sqrt(o.d[1]) > 2*o.omega
    for angle in (0., .38, 3.1):
        axis = np.array([np.cos(angle), np.sin(angle), 0.])
        y = o.position[:, None]*axis
        v = o.omega*y@mi.TURN.T
        phase = np.diag(np.exp(-.5j*angle*np.diag(mi.S[2])))
        q = phase@o.delta@phase.conj().T
        h = mi.energy_operator(o.g@y, MU)-o.omega*mi.S[2]/2
        j = -mi.expect(q, mi.Q)
        np.testing.assert_allclose(h@q, q@h, atol=1e-14)
        np.testing.assert_allclose((o.d-o.omega**2)[:, None]*y, o.g[:, None]*j, atol=1e-14)
        np.testing.assert_allclose(np.cross(y, v).sum(axis=0)+mi.expect(q, mi.S)/2,
                                   np.zeros(3), atol=1e-14)


@pytest.mark.parametrize("eps", [-.01, .01])
def test_direct_parent_time_inertial_evolution(eps):
    # Use unscaled fields, parent conformal time and two spinors instead of Delta.
    o = orbit(5)
    ref = rr.disturb(o, eps)
    finer = rr.disturb(orbit(16), eps, tol=2e-12)
    assert abs(finer["final_relative_amplitude"]-ref["final_relative_amplitude"]) < 2e-8
    assert abs(finer["higher_mode_final_work"]-ref["higher_mode_final_work"]) < 1e-11
    _, vectors = np.linalg.eigh(o.delta)
    u, v = rr.launch(o, eps)
    initial = np.r_[vectors[:, -1], vectors[:, 0], u.ravel()/SCALE,
                    v.ravel()*rr.ZETA/SCALE]
    beta = o.g*SCALE
    eig = o.d*rr.ZETA**2

    def unpack(z):
        return z[:4], z[4:8], z[8:18].real.reshape(5, 2), z[18:].real.reshape(5, 2)

    def rhs(_, z):
        left, right, y, p = unpack(z)
        a = beta@y
        h = mi.energy_operator([*a, 0.], MU)*rr.ZETA
        j = np.array([np.vdot(right, op@right).real-np.vdot(left, op@left).real
                      for op in mi.Q[:2]])
        acc = -eig[:, None]*y+np.outer(beta, j)/(rr.CAP*R)
        return np.r_[-1j*h@left, -1j*h@right, p.ravel(), acc.ravel()]

    dt = 12*np.pi/(o.omega*rr.ZETA)
    sol = solve_ivp(rhs, (0., dt), initial, method="DOP853", rtol=2.e-12, atol=1.e-15)
    assert sol.success
    _, _, y, p = unpack(sol.y[:, -1])
    _, _, y0, p0 = unpack(initial)
    change = np.sum(p*p-p0*p0+eig[:, None]*(y*y-y0*y0), axis=1)*R*rr.CAP/2
    assert abs(change[1:].sum()-ref["higher_mode_final_work"]) < 1e-12
    rel = np.linalg.norm(beta@y)/(o.g@o.position)-1
    assert abs(rel-ref["final_relative_amplitude"]) < 1e-9


def test_conditional_scope_and_bounds():
    data = rr.audit(MIXED, PATH)
    assert not data["physical_prediction"] and not data["prior_rotation_matches"]
    assert not data["pointwise_gravity_solved"] and not data["permanent_loss_derived"]
    assert data["first_overlap_fraction"] > .96
    for run in data["disturbance"].values():
        assert run["minimum_sampled_electric_ratio"] > .98
        assert run["minimum_sampled_magnetic_ratio"] > .98
        assert abs(run["final_relative_amplitude"]) > .0099
    with pytest.raises(ValueError):
        rr.bounds(R, 2.2)
    with pytest.raises(ValueError):
        rr.bounds(.95, 2.0)


def test_rotating_energy_tangent_bound_allows_changed_occupation_and_phase():
    o = orbit(8)
    rng = np.random.default_rng(4713)
    u0, v0 = rr.launch(o, 0.)
    r = o.g@o.position
    B = mi.expect(o.delta, mi.Q[0])/r

    def energy(q, u, v):
        h = mi.energy_operator([*(o.g@u), 0.], MU)-o.omega*mi.S[2]/2
        field = .5*np.sum(o.d[:, None]*u*u+v*v)
        return mi.expect(q, h)+field-o.omega*np.sum(u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0])

    baseline = energy(o.delta, u0, v0)
    for angle in (.17, 1.6, -2.1):
        rot = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
        ref, speed = u0@rot.T, v0@rot.T
        for _ in range(12):
            du = rng.normal(size=u0.shape)*.002/np.sqrt(o.d[:, None])
            dv = rng.normal(size=u0.shape)*.002
            u, v = ref+du, speed+dv
            h = mi.energy_operator([*(o.g@u), 0.], MU)-o.omega*mi.S[2]/2
            _, vectors = np.linalg.eigh(h)
            q = (vectors*[-1., 0., 0., 1.])@vectors.conj().T
            norm2 = np.sum(o.d[:, None]*du*du+dv*dv, axis=1)
            gain = energy(q, u, v)-baseline
            angular = -o.omega*np.sum(du[:, 0]*dv[:, 1]-du[:, 1]*dv[:, 0])
            upper = .5*norm2.sum()+angular+B/2*np.linalg.norm(o.g@du)**2
            assert gain <= upper+2.e-14
            assert upper <= .5*(1+o.omega/np.sqrt(o.d))@norm2+np.linalg.norm(o.g@du)**2
