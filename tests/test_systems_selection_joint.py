"""Independent lapse constraint, ray elimination and signed energy checks."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import eig

from bhsm.systems import circulation_moving as moving, circulation_streams as streams
from bhsm.systems import selection_joint as joint, selection_modes as modes, selection_rays as rays


def saved(key):
    p = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(key+".json")
    return json.loads(p.read_bytes())


@pytest.fixture(scope="module")
def branch():
    a = moving.Linked(saved("electron"), saved("circulation")["results"]["moving"]["first_above_95"])
    response = streams.response(a, a.lam/3)
    return modes.Spectrum(a, response, 4, order=12, photon=32), response


def growing(mode, response, count, order=40):
    """Identify by region only. Work in original coordinates after solving the scaled pencil."""
    h, g, s = joint.coupled(mode, response, count, order=order)
    values, vectors = eig(h, g)
    target = (abs(values-4) < 1.e-3) & (values.imag > 1.e-6)
    assert target.sum() == 1
    omega = values[target][0]
    assert np.min(abs(values-omega.conjugate())) < 1.e-10
    v = vectors[:, target][:, 0]
    assert np.linalg.norm(h@v-omega*(g@v)) < 1.e-9
    v = v/np.linalg.norm(v[:len(mode.D)])
    return omega, s*v, h/np.outer(s, s), g/np.outer(s, s)


@pytest.fixture(scope="module")
def six(branch):
    return growing(*branch, 6)


def test_single_profile_matches_independent_fourfold_orbit_inversion(branch):
    mode, response = branch
    flux, bath = response[3], 4.5/mode.a.lam
    table = dict(joint.kernels(flux, bath, 1))
    assert list(table) == list(rays.FOURFOLD)
    # The unit profile is sqrt(5) z1^4. The real probe uses half a complex amplitude.
    expected = rays.fourfold_channels(flux, bath, order=32)
    raw = np.array([table[k][0, 0] for k in rays.FOURFOLD])
    np.testing.assert_allclose(raw, 10*expected, rtol=1.e-11, atol=1.e-9)
    freq, couplings, signs = joint.ray_blocks(flux, bath, 1)
    np.testing.assert_allclose(freq, rays.FOURFOLD)
    np.testing.assert_allclose(signs*couplings[:, 0]**2, raw, rtol=1.e-12)


def test_canonical_lapse_bracket_needs_all_three_matter_terms(branch):
    mode, response = branch
    count = 8
    h, g, _ = joint.coupled(mode, response, count)
    n, k = len(mode.D), len(mode.omega)
    assert np.max(abs(h-h.T)) < 1.e-10
    assert np.max(abs(g-g.T)) < 1.e-13
    assert np.all(g[-count:] == 0.)
    # In the scaled variables the canonical Maxwell block exchanges its two rows.
    col = h[:-count, -count:]
    a, b, d, r, q, speed = np.split(col, [n, n+k, n+2*k, len(h)-3*count, len(h)-2*count])
    assert np.linalg.norm(q) > 1 and np.linalg.norm(speed) == 0
    matter = a.T@(mode.sign[:, None]*a)
    em = b.T@d+d.T@b
    sign = np.diag(g)[n+2*k:-3*count]
    sky = r.T@(sign[:, None]*r)
    assert min(np.linalg.norm(row) for row in (matter, em, sky)) > 1.e-6
    assert np.max(abs(matter+em+sky)) < 1.e-10
    assert np.max(abs(col.T@np.linalg.solve(g[:-count, :-count], col))) < 1.e-10


def scalar_geometry(mode, response, count):
    """Recover strong-form variations by moving all derivatives onto known eigenfunctions."""
    a = mode.a
    gamma = a.lam/3
    u, _, lap, delta = response[1]
    s, ell = 1+gamma*u, 1.5+gamma*delta
    profiles = a.y[:, None]**2*moving.basis(a.y, 4, 0, count)[0]
    def term(value):
        return profiles.T@((a.w*value)[:, None]*profiles)
    d = 4+2*np.arange(count)
    ev = d*(d+2)
    mixed = np.diag(2*ev/gamma)+3*term(lap)+(3*ev[:, None]-ev[None, :])*term(u)
    stiff = (np.diag(6*ev+6)-12*ell*term(s*s))/gamma
    mass_vertex = np.array(mode.vertices)[:, 1, :]@(a.w[:, None]*profiles)
    return mixed, stiff, mass_vertex


def test_mixed_constraint_orientation_and_scale_equation(branch, six):
    mode, response = branch
    count = 6
    omega, vec, h, g = six
    scale, speed, lapse = np.split(vec[-3*count:], 3)
    mass = 18/mode.a.lam
    mixed, stiff, vertex = scalar_geometry(mode, response, count)
    observed = -h[-3*count:-2*count, -count:]
    # The O(1e-7) antisymmetric part is small compared with the diagonal.
    assert np.max(abs(mixed-mixed.T)) > 1.e-8
    assert np.max(abs((observed-observed.T)-(mixed-mixed.T))) < 5.e-10
    np.testing.assert_allclose(observed, mixed, rtol=1.e-11, atol=2.e-8)
    np.testing.assert_allclose(g[-3*count:-2*count, -2*count:-count], -mass*np.eye(count))
    assert np.linalg.norm(omega*scale-speed) < 1.e-11
    lhs = vertex.T@vec[:len(mode.D)]+mass*omega*speed-stiff@scale-mixed@lapse
    assert np.linalg.norm(lhs) < 1.e-8


def test_ray_elimination_recovers_retarded_constraint(branch, six):
    mode, response = branch
    count = 6
    omega, v, h, _ = six
    cut = len(mode.D)+2*len(mode.omega)
    lapse, scale = v[-count:], v[-3*count:-2*count]
    mixed = scalar_geometry(mode, response, count)[0]
    # Independently integrate the sky at higher order, retaining the unsplit residues.
    blocks = joint.kernels(response[3], 4.5/mode.a.lam, count, order=46)
    rays_back = sum(matrix@lapse/(omega-k) for k, matrix in blocks)
    assert np.linalg.norm(rays_back) > 1.
    assert np.linalg.norm(h[-count:, cut:-3*count]@v[cut:-3*count]-rays_back) < 2.e-7
    residual = h[-count:, :cut]@v[:cut]+rays_back-mixed.T@scale
    assert np.linalg.norm(residual) < 2.e-7


def test_canonical_energy_and_angular_transfer_from_physical_amplitudes(branch, six):
    mode, response = branch
    count = 6
    omega, v, h, g = six
    lam, n, k = mode.a.lam, len(mode.D), len(mode.omega)
    particle, field, velocity = v[:n], v[n:n+k], v[n+k:n+2*k]
    scale, speed, lapse = np.split(v[-3*count:], 3)
    mass = 18/lam
    _, stiff, vertex = scalar_geometry(mode, response, count)
    blocks = joint.kernels(response[3], 4.5/lam, count, order=44)
    action = {j: np.vdot(lapse, b@lapse).real/abs(omega-j)**2 for j, b in blocks}
    angular = 4*np.array([mode.sign@abs(particle)**2, 2*np.vdot(field, velocity).real/lam,
                          sum(action.values()), -2*mass*np.vdot(scale, speed).real])
    assert angular[0] < -.1 and angular[2] > .1
    assert angular[1] > 1.e-4 and angular[3] < 0.
    assert abs(sum(angular)) < 2.e-8
    assert abs(4*np.vdot(v, g@v)) < 1.e-8
    # The lapse multiplies a vanishing constraint. Keep both remaining interactions once.
    material = ((mode.sign*mode.D)@abs(particle)**2+
                lam*(1/mode.L)@abs(mode.R@particle)**2)
    em = ((mode.omega**2)@abs(field)**2+np.linalg.norm(velocity)**2)/lam
    em -= 2*np.vdot(mode.B@particle, field).real
    parent = sum(j*x for j, x in action.items())
    geometry = -np.vdot(scale, stiff@scale).real-mass*np.linalg.norm(speed)**2
    geometry += 2*np.vdot(particle, vertex@scale).real
    assert parent > .1 and material < -.1
    assert abs(material+em+parent+geometry) < 2.e-8
    assert abs(np.vdot(v, h@v)) < 1.e-8


def test_convergence_of_growing_root_with_resolved_matter_and_rays(branch, six):
    mode, response = branch
    first, coarse, last = [growing(mode, response, j)[0] for j in (1, 3, 8)]
    mid = six[0]
    fine = modes.Spectrum(mode.a, response, 4, order=16, photon=38)
    root, _, h, g = growing(fine, response, 10, order=44)
    assert abs(first-root) > abs(coarse-root) > abs(mid-root)
    assert abs(mid-root) < 1.e-9
    assert abs(last-root) < 1.e-10
    assert abs(root-(4.00035696768+.00015774775j)) < 1.e-9
    # Raising scalar resolution without also raising the spin cutoff can spoil this check.
    b = h[:-10, -10:]
    assert np.max(abs(b.T@np.linalg.solve(g[:-10, :-10], b))) < 1.e-8
