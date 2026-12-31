"""Independent folded checks on current, work, moving forms and the angular virial."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import axial_response, circulation_material as cm, renewal_profile
from bhsm.systems import relaxation_material, return_contact, mixed_induction


def saved(key):
    p = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(key+".json")
    return json.loads(p.read_bytes())


@pytest.fixture(scope="module")
def setup():
    c, r, *_ = axial_response.inputs(*map(saved, ("parent_return", "mixed_flow", "slice_path", "coupled")))
    sol = renewal_profile.form(c, r, n=40, order=288, shapes=28)
    model = relaxation_material.Material(sol, limit=2, levels=2)
    data = cm.audit(saved("binding"), saved("relaxation"), sol)
    return model, data["launch_width"], data["launch_shear"], data


def test_original_angular_response_matches_new_motion_matrices(setup):
    model, _, _, _ = setup
    pat = model.sol.contact
    q, y, p, *_ = return_contact.unpack(pat.pose)
    j = -mixed_induction.expect(q, mixed_induction.Q)
    f = cm.forms(model, 0., 0., 0)
    k, v, g = cm.matrices(pat.caps, f)
    _, connection, readings = pat.samples()
    assert abs(f.connection-connection) < 1.e-10
    assert np.linalg.norm(g-readings[0][:, 0]) < 1.e-10
    assert np.linalg.norm(k@y[:, 0]-g*j[0]-pat.omega*p[:, 1]) < 1.e-9
    assert np.linalg.norm(v@p[:, 1]-pat.omega*y[:, 0]) < 1.e-10
    assert abs(2*y[:, 0]@p[:, 1]+mixed_induction.expect(q, mixed_induction.S[2])) < .001


@pytest.mark.parametrize("i", [0, 2])
def test_enclosures_bound_actual_extrema_and_dual_norm(setup, i):
    model, w, b, _ = setup
    caps = model.sol.contact.caps
    launch = cm.forms(model, w, b, i)
    lo, hi = cm.envelope(model, w, b, i)
    c = cm.estimates(caps, launch, lo, hi)
    k, _, g = cm.matrices(caps, launch)
    u = np.linalg.solve(k, g)
    for x in np.linspace(-1., 1., 5):
        for y in (-1., 0., 1.):
            f = cm.forms(model, w+x*cm.WIDTH, b+y*cm.SHEAR, i)
            for name in vars(f):
                assert np.all(getattr(lo, name) <= getattr(f, name))
                assert np.all(getattr(f, name) <= getattr(hi, name))
            k, v, g = cm.matrices(caps, f)
            delta = g-k@u
            assert delta@np.linalg.solve(k, delta) <= c["residual"]**2
            assert g@np.linalg.solve(k, g) <= c["magnetic"]
            assert g@v@g <= c["speed"]
            assert abs(u@g) <= c["current"]
            assert u@np.linalg.solve(v, u) <= c["momentum"]**2


@pytest.mark.parametrize("i,key", [(0, "planar"), (2, "axial")])
def test_stationary_work_uses_the_same_loaded_profile(setup, i, key):
    model, w, b, data = setup
    def energies(a, q):
        f = cm.forms(model, a, q, i)
        k, _, g = cm.matrices(model.sol.contact.caps, f)
        chi = g@np.linalg.solve(k, g)
        return np.array([-2*chi, f.connection**2/(2*chi)])
    for name, a, q in (("width", 1.e-5, 0.), ("shear", 0., 1.e-5)):
        forces = (energies(w-a, b-q)-energies(w+a, b+q))/2.e-5
        old = data[key]["static_work"][name]
        np.testing.assert_allclose(forces, [old["fixed_two_unit_force"], old["target_total_force"]],
                                   atol=1.e-9, rtol=2.e-7)


def test_virial_is_the_energy_derivative_in_the_actual_frame(setup):
    model, w, b, _ = setup
    caps = model.sol.contact.caps
    lam, P = model.material(w)[:2]
    h = np.exp((model.sol.contact.strain+b*model.s**2)[:, None]*np.array([-1., -1., 2.]))
    rng = np.random.default_rng(7153)
    y = rng.normal(size=(40, 3))/np.arange(1, 41)[:, None]**2
    p = rng.normal(size=(40, 3))/np.arange(1, 41)[:, None]
    j = np.array([.25, -.75, .8])
    def work(q):
        total = 0.
        for i in range(3):
            f = cm.frame(model, lam, P, h*np.exp(q*np.array([-1., -1., 2.])), i)
            k, v, g = cm.matrices(caps, f)
            total += (y[:, i]@k@y[:, i]+p[:, i]@v@p[:, i])/2-j[i]*(g@y[:, i])
        return total
    rhs = 0.
    for i, sign in enumerate([-1., -1., 2.]):
        f = cm.frame(model, lam, P, h, i)
        k, v, g = cm.matrices(caps, f)
        dy, dp = v@p[:, i], j[i]*g-k@y[:, i]
        rhs += sign*(dy@p[:, i]+y[:, i]@dp+2*f.magnetic@(caps.basis.T@y[:, i])**2)
    assert abs((work(1.e-5)-work(-1.e-5))/2.e-5-rhs) < 2.e-7


def test_open_endpoint_and_frequency_allowances(setup):
    _, _, _, data = setup
    for key in ("planar", "axial"):
        row = data[key]
        assert row["cyclic_contact_ceiling"] < row["open_interval_contact_ceiling"] < .061
        assert row["cyclic_required_peak_energy"] > row["open_interval_required_peak_energy"] > 26000
        assert row["magnetic_energy_floor"] > 600
    row = data["planar"]
    x = row["launch_steady_contact_ceiling"]
    c = row["comparison_constants"]
    assert abs(x**2/c["chi"]-2*x-c["speed0"]/x**2) < 2.e-7
    assert row["box_angular_required_at_saved_rate"] > 700
