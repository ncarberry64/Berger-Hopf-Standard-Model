"""Angular source restrictions independently checked in continuous flight age."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import cycle_source as cs


@pytest.fixture(scope="module")
def skin():
    return cs.Skin(cs.model(None, 1/(96*np.pi**2), degree=5, rigid_only=True))


@pytest.mark.parametrize("n", [1, 2, 4, 6, 9, 10, 12, 21])
def test_age_equations_and_both_moment_constraints(skin, n):
    m = skin.m
    h = cs.harmonic(skin, n)
    j, r = len(m.a), h.rank
    z = np.exp(1j*.71*np.arange(r))
    first = np.r_[z, np.zeros(j-r)]
    assert r == (j if n % 2 else min(j, n//2-1))
    b = h.source@z
    v = h.velocity@z
    pos = (v+skin.c@first)/(1j*n)
    assert np.linalg.norm(1j*n*v+skin.k2*pos) < 1.e-11 and v[0] == 0
    ages = 2*np.pi*np.arange(67)/67
    k = np.array([m.rotation(t)@m.k for t in ages])
    sky = sum(np.exp(1j*a*ages[:, None])*(coef@z) for a, coef in h.sky.items())
    derivative = sum(1j*a*np.exp(1j*a*ages[:, None])*(coef@z) for a, coef in h.sky.items())
    assert np.linalg.norm(sky[0]-skin.u@v) < 1.e-11
    assert np.max(abs(derivative+1j*n*sky+(m.rot@k)@first)) < 1.e-10

    def moment(data):
        return np.einsum("tij,ti->j", k, data@m.q)/len(ages)

    assert np.linalg.norm(first/m.a-b-moment(sky)-skin.c.T@v/48) < 1.e-11
    # Construct the transparent sky separately by FFT, then enforce the remaining rows.
    second = np.r_[-np.linalg.solve(h.transparent, b[:r]), np.zeros(j-r)]
    modes = np.fft.fft(k, axis=0)/len(ages)
    bare = np.zeros_like(sky)
    for a in range(-2*j, 2*j+1):
        if a != -n:
            bare += np.exp(1j*a*ages[:, None])*(-a/(n+a))*(modes[a]@second)
    if j > r:
        rows = modes[-n, :, r:]
        free = rows@np.linalg.solve(rows.conj().T@m.q@rows,
                                    (second/m.a+b-moment(bare))[r:])
        bare += np.exp(-1j*n*ages[:, None])*free
    assert np.linalg.norm(second/m.a+b-moment(bare)) < 1.e-11


def test_low_frequency_and_instantaneous_work(skin):
    assert np.array_equal(cs.harmonic(skin, 2).residual(np.ones(5)), np.ones(5))
    h = cs.harmonic(skin, 4)
    b = h.source[:, 0]
    assert b[:2] == pytest.approx([89/105, 17*np.sqrt(6)/630], abs=1.e-12)
    assert abs(h.residual(np.eye(5)[0])[1]) == pytest.approx(17*np.sqrt(6)/534)
    assert h.differential()[0, 0]*b[0] == pytest.approx(9/98, abs=1.e-12)
    t = np.linspace(0, 2*np.pi, 256, endpoint=False)
    rate = -4*b[0]*np.cos(4*t)*np.sin(4*t)
    assert abs(rate.mean()) < 1.e-14 and max(rate) == pytest.approx(2*89/105)


def test_tail_converges_from_above(skin):
    first, summed = cs.tail(skin)
    assert min(np.linalg.eigvalsh(summed)) > 0
    previous = None
    for n in (12, 20, 40, 80, 160):
        h = cs.harmonic(skin, n)
        current = n*n*(np.linalg.inv(h.active)-np.diag(skin.m.a))
        assert min(np.linalg.eigvalsh(current-first)) > 0
        if previous is not None:
            assert min(np.linalg.eigvalsh(previous-current)) > 0
        previous = current
    assert np.linalg.norm(n*n*h.differential()-summed) < .002*np.linalg.norm(summed)


def test_audit():
    root = Path(__file__).resolve().parents[1]
    electron = json.loads((root/"artifacts/systems/electron.json").read_bytes())
    data = cs.audit(electron)
    assert data["allowed_source_dimensions"][1::2] == list(range(8))
    assert data["field_sum_positive_counts"][::2] == [0, 0, 1, 2, 3, 4, 5, 6]
    assert not data["charged_cycle_established"]
