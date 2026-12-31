"""Independent pressure, work, angular charge and direction checks."""
import json
from fractions import Fraction as Q
from math import cos, pi, sin, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import mixed_stress as ms
from bhsm.systems.redistribution_current import components

RECORDS = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


def test_scope_and_charge_floor():
    spikes, old = [json.loads((RECORDS/(name+".json")).read_bytes())
                   for name in ("spikes", "redistribution")]
    report = ms.audit(spikes, old)
    assert not report["physical_mass_selected"] and not report["applies_to_reference_deficits"]
    assert not report["cold_start_longitudinal_lorentz_force_sufficient"]
    assert report["stock_limited"]["initial_kinetic_plus_other_work_above"] == "0.09021"
    spikes["results"]["knot"]["twist_per_v_squared_below"] = "-6"
    with pytest.raises(ValueError, match="pressure direction"):
        ms.audit(spikes, old)
    with pytest.raises(ValueError):
        ms.lower_cost(100, 100)
    with pytest.raises(ValueError):
        ms.field_allowance(11, Q(".00402"))


def test_opposite_fluxes_cancel_momentum_but_not_pressure():
    kinetic, momentum, stress = ms.cold_load(0., [3., 0., 0.], 5., mass=1.)
    assert kinetic == pytest.approx(1.25)
    np.testing.assert_allclose(momentum, 0.)
    np.testing.assert_allclose(stress, np.diag([2.25, 0., 0.]))
    with pytest.raises(ValueError):
        ms.cold_load(1., [4., 0., 0.], 5.)


def test_exact_split_stress_and_principal_direction():
    rng = np.random.default_rng(513)
    for _ in range(20):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        j = rng.normal(size=3)
        total, signed = np.linalg.norm(j)+3., -.75
        k, momentum, stress = ms.cold_load(signed, j, total, 1.)
        # Direct sum of two future mass shells, with rest densities recovered
        # by taking the invariant norm of each number four-current.
        currents = [np.r_[total+sign*signed, sign*j]/2 for sign in (1, -1)]
        tensor = sum(np.outer(q, q)/sqrt(q[0]**2-q[1:]@q[1:]) for q in currents)
        np.testing.assert_allclose(tensor[0], np.r_[total+k, momentum], atol=5.e-15)
        np.testing.assert_allclose(tensor[1:, 1:], stress, atol=5.e-15)
        e = j/np.linalg.norm(j)
        np.testing.assert_allclose(stress@n, np.trace(stress)*(e@n)*e, atol=1.e-14)


def test_first_turn_representative_kinetic_load():
    # Evaluate the leading free-leg comparison over the whole sphere.
    # This sample does not replace the analytic error allowance in the proof.
    grid, weights = np.polynomial.legendre.leggauss(64)
    m, flux, energy, pressure = np.zeros(4)
    tau = 1/48
    for node, weight in zip(grid, weights):
        chi = (node+1)*pi/2
        t, p = cos(chi), sin(chi)
        stock = 4*sqrt(t*t+(8*pi*p)**2)+4.01
        for u, w in zip(grid, weights):
            g = np.array([p*sqrt(1-u*u), 0., -u*p])
            v = g*np.array([1., 1., -1.])
            j = -32*pi*g+4*sin(tau)*v
            sigma = -4*cos(tau)*t
            kinetic, _, tensor = ms.cold_load(sigma, j, stock)
            measure = p*p*weight*w/2
            m += measure*stock
            flux -= measure*(g@j)/p
            energy += measure*kinetic
            pressure += measure*(g@tensor@g)/(p*p)
    assert 85.30 < flux < m < 89.38
    assert energy > .09234 and pressure > .11992
    g2, pref, trace = ms.lower_cost(flux, m, float(ms.MU))
    assert energy >= pref*(sqrt(g2)-1)
    assert pressure >= trace*sqrt(g2)


@pytest.mark.parametrize("n,b", [(12, -.5), (12, 0.), (12, .5), (16, .28)])
def test_energy_against_direct_source_work(n, b):
    gram = np.array([.75, 2/3])
    lam = 1/(32*pi*pi)

    def field(t):
        _, d, magnetic, _, j = components(t, n, b, 1.)
        photon = gram@(np.square(d)+np.square(magnetic))/(2*lam)
        # In the free-leg comparison v=h+g/3.
        extra = np.asarray(j)+4*sin(t)*np.array([1/3, 1.])
        return photon, (gram*extra)@d, (gram*j)@d

    stop = 1/(4*n)
    energy = field(0.)[0]-field(stop)[0]
    assert quad(lambda t: field(t)[2], 0, stop)[0] == pytest.approx(energy, abs=1.e-14)
    work = quad(lambda t: field(t)[1], 0, stop)[0]
    assert work < float(ms.field_allowance(n, Q(".00402"))) < .00213
