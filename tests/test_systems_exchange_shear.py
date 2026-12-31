"""Independent shear checks without integration of the charged trajectory."""
from fractions import Fraction as Q

import numpy as np
import pytest

from bhsm.systems import exchange_shear as shear
from bhsm.systems.organize_flow import environment
from bhsm.systems.preparation_waves import Waves
from scripts import bhsm_recurrence as driver


@pytest.fixture(scope="module")
def electron():
    return driver.saved.load(driver.ROOT, driver.saved.ELECTRON)


@pytest.fixture(scope="module")
def weights(electron):
    return Waves(environment(electron, 5, 5, 7))


def age_matrices(w, n):
    """Integrate the trace, then the interior moments from that trace."""
    x, v = np.polynomial.legendre.leggauss(56)
    mask = w.split > 0
    face = w.q[mask][:, mask]

    def vertex(age):
        return (w.rotation(age) @ w.k)[mask][:, [1, 3]]

    def from_zero(r):
        t = (x+1)*r/2
        rows = np.array([vertex(s) for s in t])
        return (1j*n*r/2)*np.einsum("t,tij->ij", v*np.exp(1j*n*(t-r)), rows)

    end = from_zero(shear.T)
    d = np.diag(w.freq2[[1, 3]]-n*n).astype(complex)
    trace = np.zeros((2, 6), complex)
    for r, weight in zip(np.pi*(1+x), v/2):
        k = vertex(r)
        d += weight * k.T @ face @ (from_zero(r)-k)
        trace += weight * np.exp(-1j*n*r) * k.T @ face
    return end, face, d, trace


@pytest.mark.parametrize("n", [0, 1, 2, 3, 4, 5, 7, 11])
def test_response_and_work(n, weights, electron):
    end, face, d, trace = age_matrices(weights, n)
    pressure = np.array([-.8+.7j, 1.2-1.1j])
    for eps in (.07, .25, .5, .85):
        q = 1-2*eps
        g = end/(1-q)
        dynamic = d + q*trace@g
        strain = np.linalg.solve(dynamic, -weights.scale*pressure)
        loss = (1-q*q)*np.vdot(g@strain, face@(g@strain)).real
        work = 2*weights.scale*n*shear.T*np.vdot(pressure, strain).imag
        assert abs(loss-work) < 1.e-11
        if n in (2, 4):
            reduced = dynamic[1, 1] - dynamic[1, 0]*dynamic[0, 1]/dynamic[0, 0]
            assert reduced == pytest.approx(shear.impedance(n, eps), abs=1.e-10)
            mismatch = shear.mismatch(n, pressure)
            price = shear.coefficients(electron, eps)[n//2-1] * abs(mismatch)**2
            assert loss == pytest.approx(price, abs=1.e-12)
            locked = np.array([1., dynamic[1, 0].real/dynamic[0, 0].real])
            assert abs(shear.mismatch(n, locked)) < 1.e-12
            assert np.linalg.norm(g@np.linalg.solve(dynamic, locked)) < 1.e-11
        else:
            assert np.linalg.norm(g) < 1.e-11 and abs(loss) < 1.e-20


def test_exact_reduction_and_rank_one_cost(electron):
    assert shear.schur_real(2) == Q(4780445, 108108)
    assert shear.schur_real(4) == Q(5302285, 162162)
    cost = shear.coefficients(electron)
    assert cost == pytest.approx([4.838780735e-5, 1.760384665e-4])
    u = np.array([1+1j, 0.])
    v = np.array([0., -2j])
    assert shear.replay(cost, u, v) == pytest.approx(cost*np.array([2., 4.]))
    for eps in (.0, 1., np.nan):
        with pytest.raises(ValueError, match="partial reflection"):
            shear.coefficients(electron, eps)
    with pytest.raises(ValueError, match="two shear"):
        shear.mismatch(3, np.ones(2))
    with pytest.raises(ValueError, match="finite pressure"):
        shear.replay(cost, np.inf, 1.)


def test_archive_and_transient_caveat(electron):
    record = driver.load_history()
    row = shear.audit(electron, record)
    assert not row["lower_bound_on_each_transient"] and not row["physical_prediction"]
    overall = row["all"]
    assert overall["replay_larger"] == 148 and overall["replay_smaller"] == 104
    assert overall["actual"] == pytest.approx(.0183930301)
    assert overall["sum_of_independent_replays"] == pytest.approx(.0184246933)
    assert overall["count"] == 252
    record["late"]["periods"][-1]["turn"] = 287
    with pytest.raises(ValueError, match="ordered return history"):
        shear.audit(electron, record)
