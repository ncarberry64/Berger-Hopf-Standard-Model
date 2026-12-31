"""Check individual orientations against charged waves and unpaired orbit responses."""
import json
from pathlib import Path

import numpy as np
from scipy.special import roots_legendre

from bhsm.systems import formation_selection as orbit
from bhsm.systems import seed_tilt as seed
from bhsm.systems.forward_tube import flight, sky


def test_charged_beats_on_the_full_sphere():
    v, weights = roots_legendre(12)
    y = (1+v[:, None, None])/2
    angle = np.exp(2j*np.pi*np.arange(19)/19)
    a, b = np.broadcast_arrays(np.sqrt(y)*angle[:, None], np.sqrt(1-y)*angle)
    x = .786
    z = np.sqrt(x)*a+np.exp(.83j)*np.sqrt(1-x)*b
    basis = np.array([2*a**3, np.sqrt(12)*a*a*b, np.sqrt(12)*a*b*b, 2*b**3])

    def mean(f):
        return f.mean(axis=(-1, -2))@(weights/2)

    for n in (2, 8):
        row = seed.beat(n, .52)
        lo, hi = row["levels"]
        waves = []
        for k in (lo, hi):
            _, vec = np.linalg.eigh([[k+1.5, .52], [.52, -k-1.5]])
            waves.append(np.sqrt(k+1)*vec[:, 1, None, None, None]*z**k)
        cross = waves[0].conj()*waves[1]
        rho = mean(basis.conj()*cross.sum(axis=0))
        current = mean(basis.conj()*(cross[0]-cross[1]))
        np.testing.assert_allclose(abs(rho)**2, row["density"]**2*seed.powers(x), atol=1.e-13)
        np.testing.assert_allclose(3*current, row["frequency"]*rho, atol=1.e-13)
        fraction = (abs(rho)**2).sum()/mean(abs(cross.sum(axis=0))**2)
        assert abs(row["cubic_power_fraction"]-fraction) < 1.e-13
    np.testing.assert_allclose(seed.powers((1+v)/2)@weights/2, .25, atol=1.e-14)


def test_unpaired_pressure_from_ray_derivatives():
    mu, u, v, weights = sky(16)
    span = flight(.5, mu, u, v)[0]
    x, y = u/np.sqrt(2), v/np.sqrt(2)
    for t in (-.71, 0., 1/np.sqrt(3), 1.):
        coeff = seed.powers((1+t)/2)

        def field(a, b):
            values = []
            for r in (1, 3):
                pure = orbit.imprint(a, b, 3, 0, r)
                mix = orbit.imprint(a, b, 2, 1, r)
                other = orbit.imprint(b, a, 2, 1, r)
                swapped = orbit.imprint(b, a, 3, 0, r)
                values.append(sum(k*w for k, w in zip(coeff, (pure, mix, other, swapped))))
            d1, d3 = values
            return np.array([5*(d1-d3), 3*d3-d1])

        step = .0001
        actual = []
        for dx, dy, coordinate in ((step, 0., x), (0., step, y)):
            def f(j):
                return field(x+j*dx, y+j*dy)

            grad = (8*(f(1)-f(-1))-f(2)+f(-2))/(12*step)
            actual.append(np.sum(2*weights*mu**2*span*grad/coordinate, axis=(1, 2)))
        expected = seed.slopes(seed.moments(16), t)
        np.testing.assert_allclose(actual, expected, rtol=0., atol=1.e-9)


def test_orientation_interval_and_detuning():
    root = Path(__file__).resolve().parents[1]
    row = seed.audit(json.loads((root/"artifacts/systems/electron.json").read_bytes()))
    json.dumps(row, allow_nan=False)
    assert min(min(x["detuning"]) for x in row["beats"]) > .1475
    np.testing.assert_allclose(row["positive_absolute_imbalance"], [.52863429, .58870518], atol=1.e-8)
    for x in (.1, .221, .5, .77, 1.):
        passing = any(lo < x < hi for lo, hi in row["positive_alignment_intervals"])
        assert passing == (np.min(seed.slopes(row["moments"], 2*x-1)) > 0)
    assert not row["orientation_selected"] and not row["source_transfer_derived"]
