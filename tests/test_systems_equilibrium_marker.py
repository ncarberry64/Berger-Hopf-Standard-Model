"""Independent checks of the smooth first-angle response and its physical marker."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import equilibrium_marker as em


def read(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def stationary():
    return em.ec.build(read("electron"), read("circulation"))


def test_uniform_dipole_degeneracy():
    blocks = em.residues(None, 1., 4, 28)
    # For constant illumination each unit spatial harmonic has equal power
    # across its degree+1 allowed flight frequencies.
    for k, matrix in blocks.items():
        expected = [6.*k/(2*j+2) if abs(k) <= 2*j+1 else 0. for j in range(5)]
        np.testing.assert_allclose(matrix, np.diag(expected), atol=1.e-12)
    omega = .43+.19j
    chi = sum(m[0, 0]/(omega-k) for k, m in blocks.items())
    assert abs(6*(omega**2-1)*chi-36) < 1.e-11


def test_streams_retain_signed_rotation(stationary):
    from copy import copy
    a, state = stationary
    other = copy(state[3])
    other.odd = -other.odd
    x, y = [em.residues(f, a.lam/3, 4, 40) for f in (state[3], other)]
    for k in x:
        np.testing.assert_allclose(x[k], -y[-k], atol=2.e-10)
    assert np.max(abs(x[1]+x[-1])) > 1.


def test_lifted_residues_against_passing_operator(stationary):
    a, state = stationary
    parent = em.ec.Parent(a, state, 3)
    op, metric, scale, _ = em.pencil(parent, state, 34)
    n, k = len(parent.mode.D), len(parent.mode.omega)
    rays = slice(n+2*k, -10)
    weights = op[rays, -4:]/scale[-1]
    omega = 1.00018+.00018j
    reduced = weights.T@np.linalg.solve(omega*metric[rays, rays]-op[rays, rays], weights)
    blocks = em.residues(state[3], parent.gamma, 3, 34)
    np.testing.assert_allclose(reduced, sum(b/(omega-j) for j, b in blocks.items()),
                               rtol=1.e-10, atol=1.e-6)


def test_marker_unchanged_by_radial_relabeling():
    # A coordinate change x' = x + epsilon*d shifts the zero by d and
    # changes the Eulerian circumferential perturbation by -d at pi/4.
    d, q, u = -.31, .07, -.014
    x0 = np.pi/4
    eps = 1.e-6
    value = (1+eps*u)*np.sin(x0+eps*q)
    shifted = (1+eps*(u-d))*np.sin(x0+eps*(q+d))
    assert abs(shifted-value) < 1.e-12
    assert (shifted/np.sin(x0)-1.)/eps == pytest.approx(q+u, abs=1.e-6)


def test_growing_first_angular_distortion():
    r = em.audit(read("electron"), read("circulation"), read("selection"))
    json.dumps(r, allow_nan=False)
    assert 0.022 < r["growth_change_fraction"] < .023
    assert not r["physical_prediction"] and not r["full_instability_proved"]
    for x in (r["selected"], r["refinement"]):
        assert .00018099 < x["growth_rate"] < .000181
        assert .01152 < x["circumference_amplitude"] < .01153
        assert x["local_scale_amplitude"] < 1.e-7
        assert x["angular"][0] < 0 < x["angular"][2]
        assert abs(sum(x["angular"])) < 1.e-9
        assert max(x["errors"].values()) < 1.e-9
