"""Free selection checks and instantaneous Maxwell identities, without replay."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import recurrence_maxwell as rm
from bhsm.systems.directional_vertices import Rotation
from bhsm.systems.loop_launch import Overlap
from bhsm.systems.preparation_force import Stresses


@pytest.fixture(scope="module")
def electron():
    root = Path(__file__).resolve().parents[1]
    return json.loads((root/"artifacts/systems/electron.json").read_bytes())


@pytest.mark.parametrize("winding", [1, 3, 5, 7])
def test_all_transition_supports(electron, winding):
    r = Overlap(electron, 6, winding=winding)
    n = r.a.m
    levels, modes = np.linalg.eigh(r.base[:n, :n])
    delta = abs(levels[:, None]-levels)
    same = levels[:, None]*levels > 0
    current = modes.T@r.p[:, :n, :n]@modes
    for l, matrix in enumerate(current):
        # Same-sign currents vanish at and above resonance, mixed ones at and below it.
        mask = (same & (delta > 2*(l+1)-.1)) | (~same & (delta < 2*(l+1)+.1))
        assert np.max(abs(matrix[mask]), initial=0.) < 1.e-10
    for j in range(1, 7):
        spin = modes.T@Rotation(r, j).t[:n, :n]@modes
        assert np.max(abs(spin[same & (delta > 2*j+.1)]), initial=0.) < 1.e-10
    assert np.linalg.norm(rm.correctors(r)[0], 2) == pytest.approx(1/np.sqrt(2))


@pytest.mark.parametrize("massive", [False, True])
def test_maxwell_rotation_and_phase_independence(electron, massive):
    layer = rm.environment(electron, 5, 4, 6)
    r = layer.r
    state = np.random.default_rng(203).normal(size=layer.size)
    x, y, p, speed = r.unpack(state)
    state[:2*r.size] /= np.linalg.norm(x+1j*y)
    p *= 1.e-4
    speed *= .003
    c = x+1j*y
    source = layer.sources(state)
    a, b = np.arange(1, 5)/30, np.arange(4, 0, -1)/15
    d = np.array([.0002, -.0001, .0005, .0003])
    _, ds = Stresses(layer, subtract_reference=False).evaluate(state, d)
    dx = layer.rate(state, source, (a-b)/layer.unit)+ds
    rx, ry, dp, dv = r.unpack(dx)
    dc = rx+1j*ry
    omega = np.sqrt(r.omega2)
    z = speed+1j*omega*p
    dz = dv+1j*omega*dp
    terms = rm.forcing(layer, state, source, a, b, ds)
    assert np.all(np.linalg.norm(terms, axis=1) > 1.e-8)
    assert np.max(abs(dz-1j*omega*z-terms.sum(axis=0))) < 1.e-12

    free = r.base.copy()
    if not massive:
        n = r.a.m
        free[:n, n:] = free[n:, :n] = 0.
    D = rm.correctors(r, massive=massive)
    corrected = z+1j*r.a.lam*(c.conj()@D@c)
    def derivative(v):
        return 1j*r.a.lam*(v.conj()@D@c+c.conj()@D@v)
    direct = dz+derivative(dc)-1j*omega*corrected
    delta = dc+1j*free@c
    projected = delta-c*np.vdot(c, delta)
    assert np.max(abs(direct-terms[1:].sum(axis=0)-derivative(projected))) < 1.e-12
    if not massive:
        assert abs(derivative(projected)[0]) <= np.sqrt(2)*r.a.lam*np.linalg.norm(projected)


def test_scope(electron):
    result = rm.audit(electron)
    assert result["matrix_check"]["excluded_even_free_matter_frequencies"] == list(range(2, 14, 2))
    assert result["matrix_check"]["massive_gap_bound"] > .9999999
    assert not result["coupled_recurrence_established"]
