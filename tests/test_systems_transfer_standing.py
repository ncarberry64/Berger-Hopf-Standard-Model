"""Independent angular and cycle checks of the standing-wave comparison."""
from fractions import Fraction
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import eval_jacobi

from bhsm.systems import transfer_standing as s


@pytest.fixture(scope="module")
def inputs():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    rows = json.loads((folder/"seed_patterns.json").read_bytes())["results"]["modes"]
    saved = json.loads((folder/"seed_routes.json").read_bytes())["results"]
    x = saved["pressure"]["radial_at_rest"]["archived"]["x"]
    eta = float(saved["distributed"]["stiffness"])/2
    return rows, eta, s.audit(rows, x, eta)


def test_support_and_symmetry(inputs):
    rows, _, record = inputs
    assert not record["nonlinear_pressure_return_proven"]
    assert not record["amplitudes_selected"]
    assert record["degree_seven_independent_by_size"] == [28, 248, 208, 145, 68]
    assert s.pure_phi([(1, -1, 2), (0, -2, 4)]) == 0
    assert record["pure_phi_order"] == 10
    # Include a generated zero-psi sine. Its psi average need not vanish.
    phi, psi = np.meshgrid(2*np.pi*np.arange(47)/47, 2*np.pi*np.arange(29)/29)
    w = np.sin(10*phi)
    for _, m, p in record["modes"]:
        w += np.sin(m*phi+p*psi)
    assert np.max(abs(w.mean(axis=0))) > .9
    for row in rows.values():
        q = np.array([r["q"] for r in row])
        phases = np.exp(1j*phi[:, :, None]*q)
        drift = np.einsum("abi,ab,abj->ij", phases.conj(), w, phases)/w.size
        np.testing.assert_allclose(drift, 0., atol=3e-15)


@pytest.mark.parametrize("case", ["round", "archived"])
def test_standing_cycle(inputs, case):
    rows, eta, record = inputs
    test = record["cases"][case]
    beta = np.array([float(Fraction(q)) for q in test["beta"]])
    target = np.array([float(Fraction(q)) for q in test["target"]])
    y, wt = np.polynomial.legendre.leggauss(25)
    y, wt = (1+y)/2, wt/2
    psi = 2*np.pi*np.arange(29)/29
    flow = np.zeros((len(y), len(psi)))
    side_energy = 0.
    for (j, m, p), b in zip(record["modes"], beta):
        h = y**(abs(m)/2)*(1-y)**(p/2)*eval_jacobi(j, p, abs(m), 2*y-1)
        h /= np.sqrt(wt@(h*h))
        phase = m*.71+p*psi
        q = m-p
        t = 1-q*q/100
        g = q*t/144
        # Unit carrier. Superpose opposite azimuthal directions of equal weight.
        amplitude = np.sqrt(2*b/eta)/abs(g)
        side_energy += amplitude**2*180*t
        flow -= np.sqrt(2)*amplitude*g*np.outer(h, np.sin(phase))
    np.testing.assert_allclose(flow.mean(axis=1), 0, atol=1e-13)
    load = eta*(flow**2).mean(axis=1)/2
    assert wt@load == pytest.approx(test["mean"])
    assert 32*np.pi**2*np.sqrt(side_energy) == pytest.approx(test["formal_field_minimum"])

    def intensity(name, i):
        v = rows[name][i]
        k, q = v["k"], v["q"]
        return (k+1)*y**q*eval_jacobi((k-q)//2, 0, q, 2*y-1)**2

    measured = [wt@(load*(intensity(u, i)-intensity(d, i)))
                for u, d in ("UD", "NE") for i in (1, 2)]
    measured.append(wt@(load*eval_jacobi(3, 0, 0, 2*y-1)))
    np.testing.assert_allclose(measured, target, atol=1e-9)
    times = np.arange(64)*np.pi/(8*64)
    rates = np.outer(2*np.sin(8*times)**2, measured)-target
    assert np.max(abs(rates[0])) > 80
    np.testing.assert_allclose(np.exp(-1j*rates.mean(axis=0)*np.pi/8), 1, atol=1e-10)


def test_fractional_contact():
    phases = 2*np.pi*(np.arange(16384)+.5)/16384
    load = 1-np.cos(phases)
    low, high = s.contact_bounds(.5)
    assert np.mean(load*(load > 1)) == pytest.approx(high, abs=1e-8)
    assert np.mean(load*(load < 1)) == pytest.approx(low, abs=1e-8)
    assert np.mean(load*(abs(load-1) < np.sqrt(.5))) == pytest.approx(.5)
    assert s.contact_bounds(0) == (0., 0.)
    assert s.contact_bounds(1) == (1., 1.)
