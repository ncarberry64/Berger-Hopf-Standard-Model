"""Independent signed-generator, shell and longitudinal electric-energy tests."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.interpolate import CubicSpline

from bhsm.systems import axial_response, differential_charge as dc, mixed_induction as mi
from bhsm.systems import renewal_profile, return_contact as rc


def saved(name):
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    return json.loads((folder/(name+".json")).read_bytes())


@pytest.fixture(scope="module")
def sol():
    old, r, *_ = axial_response.inputs(*map(saved, ("parent_return", "mixed_flow",
                                                    "slice_path", "coupled")))
    return renewal_profile.form(old, r, 40, 288, 28)


def test_source_reversal_and_local_spin(sol):
    delta = rc.unpack(sol.contact.pose)[0]
    spin, current, split = dc.coefficients(sol)
    # Recover the two unsigned occupations from the signed operator alone.
    a = (delta@delta+delta)/2
    b = (delta@delta-delta)/2
    for d in (-1., 0., 1.):
        state = (1-split[0]*d)*a-(1+split[1]*d)*b
        assert -np.trace(state) == pytest.approx(d, abs=1.e-10)
        ds = mi.expect(state-delta, mi.S)/2
        dj = -mi.expect(state-delta, mi.Q)
        np.testing.assert_allclose(ds, -d*split@spin, atol=1.e-11)
        np.testing.assert_allclose(dj, d*split@current, atol=1.e-11)
        assert abs(ds[2]) < 1.e-11
        assert ds[0] == pytest.approx(-.026914*d, abs=1.e-6)
        assert dj[2] == pytest.approx(-.99855*d, abs=1.e-6)


def test_signed_mass_and_primitive(sol):
    m = sol.material
    u = dc.mass(m.F)
    np.testing.assert_allclose(u+dc.remainder(m.F), 1., atol=1.e-13)
    # Push forward to the unit mass coordinate. Its moments must be uniform.
    for k in (1, 2, 7):
        assert sol.dx@(m.P*u**k) == pytest.approx(1/(k+1), abs=1.e-9)
    for value in (.02, .5, .996):
        assert dc.mass(dc.inverse(value)) == pytest.approx(value, abs=1.e-11)


def test_gauss_split_and_direct_energy(sol):
    pat = sol.contact
    check = dc.audit(saved("renewal"), sol)["negative_charge_bounds"]
    R = pat.ratio*pat.r
    lam = CubicSpline(pat.caps.x, sol.material.lam)
    # On each side D=twice the enclosed cap charge in the parent clock.
    def energy(fraction):
        dl, dr = 2*fraction, 2*(1-fraction)
        h = (dl**2+dr**2)/(4*rc.radial.CAP*R)
        cost = quad(lambda x: h/(lam(x)*np.cos(x)**3), np.pi/8, np.pi/4)[0]
        return cost/pat.ratio
    assert energy(.5) == pytest.approx(check["unit_collar_energy"], abs=2.e-10)
    assert energy(1.) == pytest.approx(2*energy(.5))
    assert energy(.33) > energy(.5)


def test_unit_separation_has_no_plateau(sol):
    data = dc.audit(saved("renewal"), sol)
    check = data["negative_charge_bounds"]
    x = sol.contact.caps.x
    cut = check["unique_unit_cut"]
    cdf = CubicSpline(x, dc.mass(sol.material.F))
    assert cdf(cut) == pytest.approx(data["split"][1], abs=1.e-8)
    assert check["fixed_axial_unit_energy"] > check["fixed_axial_unit_floor"] > data["budget"]
    assert check["fixed_axial_collar_bound"] < .08
    assert check["fixed_axial_cut_bound"] < .66


def test_shifted_triangles_pay_at_least_the_bound(sol):
    c = sol.contact
    x = c.caps.x
    m = sol.material
    norm = c.ratio**2*c.r*rc.radial.CAP
    u = dc.mass(m.F)
    # Integrate in physical depth, with a marginally larger bound on F'.
    for q in (.4, .7, .9):
        bound = dc.floor(q, .5, 1.05, norm)
        for origin in (0., (1-q)/2, 1-q):
            height = np.maximum(q-2*abs(u-origin-q/2), 0.)
            energy = sol.dx@(height**2/(2*norm*m.lam*np.cos(x)**3))
            assert bound < energy


def test_any_cut_bound_is_monotone():
    args = (.5, 1.05, 250.64)
    assert dc.floor(0., *args) == 0.
    assert min(np.diff([dc.floor(q, *args) for q in np.linspace(0., 1., 20)])) > 0
    with pytest.raises(ValueError):
        dc.floor(1.1, *args)
