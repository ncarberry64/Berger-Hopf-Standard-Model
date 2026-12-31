"""Independent controls on the coherent, finite spatial return test."""
import json

import numpy as np
import pytest
from scipy.linalg import expm

from scripts import bhsm_fourth_action as fa
from bhsm.systems import fourth_contrast, shape_return as sr, triad as tr


@pytest.fixture(scope="module")
def sample():
    r, _, _, _, columns, _ = fa.inputs(16)
    comp = sr.Compare(r)
    rng = np.random.default_rng(129)
    def trial(n):
        return 1.e-6*(rng.normal(size=n) + 1j*rng.normal(size=n))
    data = {}
    for m in range(4):
        test, trans = comp.sector(m)
        w, v = trial(test.ix.size), trial(test.ix.size)
        y = trial(len(trans.diag))
        if m == 0:
            # Only a real scale displacement with real time derivative.
            w[test.ix.h.start:] = 0.
            w, v, y = w.real, 1j*w.real, 0*y
        data[m] = (w, v, y)
    return comp, data, columns


def test_common_rotation_and_independent_phase_slip(sample):
    comp, state, _ = sample
    start = comp.prepare(state)
    angle = .713
    moved = {m: tuple(x*np.exp(1j*m*angle) for x in args) for m, args in state.items()}
    same = comp.measure(start, moved)
    json.dumps(same, allow_nan=False)
    assert abs(same["rotation"] + angle) < 1.e-10
    assert max(same["residuals"].values()) < 2.e-14
    assert abs(same["volume"] - start.volume) < 1.e-14
    assert min(same["norms"].values()) > 1.e-8
    # A second harmonic with a different shift must spoil the common return.
    moved[2] = tuple(x*np.exp(.61j) for x in moved[2])
    changed = comp.measure(start, moved)
    assert min(changed["residuals"].values()) > 1.e-8
    assert np.allclose(changed["numbers"], start.numbers, atol=1.e-14, rtol=0.)
    # Independently changing the speed must register even at the same shape.
    w, v, y = state[1]
    fast = comp.measure(start, {**state, 1: (w, 4*v, y)})
    assert fast["lower"]["rate"] > 1.e-8
    assert fast["residuals"]["charge"] < 1.e-14
    for name, bound in fast["lower"].items():
        assert bound <= fast["residuals"][name] + 1.e-14


def test_both_sidebands_and_physical_fields(sample):
    comp, _, c = sample
    bg = comp.bg
    test, trans = comp.sector(1)
    w, y = c["wave_0"], c["matter_0"]
    wave = tr.df.synthesize(test, w)
    tr.dm.attach(wave, trans, y)
    _, obs = fourth_contrast.shapes(bg, {(1,): wave})
    eps = 2.e-6
    finite = comp.prepare({1: (eps*w, 0*w, eps*y)})
    for j in range(2):
        extra = sum(bg.w @ (abs(z[j].rows)**2).sum((1, 2)) for z in (wave.ket, wave.bra))
        initial = bg.w @ (abs(bg.ket[j].rows)**2).sum((1, 2))
        assert abs(finite.numbers[j] - initial - eps**2*extra) < 2.e-15
    for name in ("charge", "shear", "electric", "magnetic"):
        first = (obs["em"][(1,)][..., ("electric", "magnetic").index(name)]
                 if name in ("electric", "magnetic") else obs[name][(1,)])
        expected = first.reshape(len(bg.w), -1)*np.sqrt(bg.w*bg.S**3)[:, None]
        error = finite.signals[name][1]/eps - expected.ravel()
        assert sr._norm(error) < 2.e-6*sr._norm(expected)


def test_normal_rate_and_spin_gauge():
    rng = np.random.default_rng(421)
    def symmetric():
        x = rng.normal(size=(3, 3))
        return .1*(x + x.T)
    q = symmetric()
    g = dict(qt=symmetric(), dq=np.stack([symmetric() for _ in range(3)]),
             st=.3, b=rng.normal(size=3), ds=rng.normal(size=3), db=rng.normal(size=(3, 3)))
    s, lapse = np.array(1.1), np.array(.98)
    lam, frame = np.linalg.eigh(q)
    actual = sr._normal_rate(g, s, lapse, lam, frame)
    # Differentiate the metric matrix along the normal, including the
    # pullback of the coordinate basis by the shift.
    def metric(dt):
        J = np.eye(3) - dt*g["db"]
        ds = g["st"] - g["b"] @ g["ds"]
        dq = g["qt"] - np.einsum("i,ijk->jk", g["b"], g["dq"])
        return (s + dt*ds)**2*J @ expm(q + dt*dq) @ J.T
    inverse = expm(-.5*q)/s
    dt = 1.e-5
    expected = inverse @ (metric(dt) - metric(-dt)) @ inverse/(4*dt*s*lapse)
    assert np.allclose(actual, expected, rtol=0., atol=2.e-9)
    psi = rng.normal(size=(4, 2, 2)) + 1j*rng.normal(size=(4, 2, 2))
    other = psi*np.exp(1j*rng.normal(size=(4, 1, 1)))
    assert np.allclose(sr._projector(psi), sr._projector(other), rtol=0., atol=5.e-15)
