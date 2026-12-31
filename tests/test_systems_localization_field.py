"""Check the Gauss form with independent cut and translation tests."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import axial_response as ar, localization_field as field
from bhsm.systems import renewal_profile as pr


@pytest.fixture(scope="module")
def sol():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    old, r, *_ = ar.inputs(*(json.loads((folder/(name+".json")).read_bytes())
                            for name in ("parent_return", "mixed_flow", "slice_path", "coupled")))
    return pr.form(old, r, n=40, order=288, shapes=28)


def test_haar_packets():
    _, a, aa = field.coefficients(32)
    _, b, bb = field.coefficients(32, True)
    assert abs(a[0]-1)+abs(b[0]-1) < 2.e-13
    assert abs(a@b) <= np.sqrt((aa-a@a)*(bb-b@b)) < 1.e-8
    assert np.isclose(b[1], -512/(105*np.pi))


def test_trial_space_and_tail(sol):
    small = field.green(sol, 10, 8)
    large = field.green(sol, 10, 32)
    assert np.min(large-small) > -2.e-15
    for n in range(1, 11):
        assert large[n].max()*n*(n+2) <= field.angular_ceiling(sol)
    assert np.all(large[0] == 0)


def test_collar_test_potential(sol):
    x, w = field.rule(np.pi/3, np.pi/2)
    gradient = -np.sqrt(3)/np.sin(x)**2
    h = sol.contact.samples()[0]
    angular = sol.contact.caps.weight@np.mean(h**-2, axis=1)
    norm = field.rc.radial.CAP*sol.contact.r*sol.contact.ratio**2
    assert np.isclose(2*norm*field.collar(sol)*angular*(w@gradient**2), 1.)
    assert field.collar(sol) > field.collar(sol, np.pi/3, 1.3)


def test_axial_translation(sol):
    table = field.green(sol, 20)
    _, a, _ = field.coefficients(20)
    _, b, _ = field.coefficients(20, True)

    def cost(t):
        energy = 0.
        for n in range(1, 21):
            k = np.arange(-n, n+1, 2)
            amp = a[n]-b[n]*np.exp(1j*k*t)
            energy += table[n, abs(k)]@abs(amp)**2/(2*(n+1))
        return energy
    dt = .001
    diff = (cost(dt)+cost(-dt)-2*cost(0))/dt**2
    assert np.isclose(diff, field.curvatures(table)[0][0, 1])
    assert cost(.1) < cost(0)
    assert np.isclose(cost(0), field.zonal_energies(table)[0].sum())
