"""Checks independent of the saved table and of the rotating-coordinate implementation."""
import json

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import depth_bounds as bd, depth_evolution as e, depth_local as m
from scripts import bhsm_depth_response as driver


@pytest.fixture(scope="module")
def setup():
    old = driver.load(driver.ROOT, next(iter(driver.INPUTS)))["results"]
    c = m.grid(old["radial"]["radius"], float(old["radial"]["mR_intrinsic"]), 8, 16, 81)
    orbit = m.balance(c)
    budget = m.ZETA*old["contact"]["pulses"]["out"]["impulse_energy"]
    return c, orbit, budget, e.launches(c, orbit, budget)


def test_reference_and_independent_variation(setup):
    c, orbit, _, _ = setup
    psi, y, v, omega, occ = orbit
    u = m.reconstruct(c, psi)
    q, j, _ = m.densities(c, u, occ)
    assert np.linalg.norm(m.rhs(c, orbit)(0., m.pack(psi, y, v))) < 1.e-10
    assert abs(omega-2.229) < .0001 and .46 < occ[1] < .47
    assert abs(c.w@q) < 1.e-12
    assert np.linalg.norm(m.field_force(c, j)-c.eig[:, None]*y-v@(omega*m.TURN.T)) < 1.e-10
    assert abs(sum(m.load_gap(c, psi, occ, y))) < 1.e-9
    result = e.local(c, psi, y, v, occ)
    assert abs(c.w@result["axial"]) < 1.e-9
    assert -.258 < (c.w*c.s**2)@result["axial"] < -.257


def test_stress_and_charge_in_complex_state(setup):
    c, orbit, _, starts = setup
    _, path = m.follow(c, orbit, starts["shift_plus"], steps=3, stop=.71)
    p, y, v = m.unpack(c, path[-1])
    occ = orbit[-1]
    u = m.reconstruct(c, p)
    q, j, flux = m.densities(c, u, occ)
    for direct, fast in zip((q, j), m.charge_and_current(c, u, occ)):
        np.testing.assert_allclose(direct, fast, atol=1.e-13)
    assert np.max(abs(flux)) > .01
    a = m.field_force(c, j)-c.eig[:, None]*y
    rate = e.AXIS@((v*v+y*a).sum(axis=0))
    stress = e.local(c, p, y, v, occ)
    assert abs(c.w@stress["axial"]+rate-sum(m.load_gap(c, p, occ, y))) < 1.e-10
    # Energy trace in four space directions. Separate the mass and Maxwell terms.
    mass = c.mu*((abs(p[0])**2-abs(p[1])**2).sum(axis=(0, 1))@occ)
    # Maxwell pressure trace in four spatial dimensions is twice the electric energy.
    diff = c.w@(stress["radial"]+stress["angular"]-2*stress["electric"])-np.sum(v*v)
    assert abs(diff+mass-m.budget(c, p, y, v, occ)[0][0]) < 1.e-10


def test_charge_conjugation_with_planar_drive(setup):
    c = setup[0]
    rng = np.random.default_rng(91)
    psi = m.starting(c).astype(complex)
    psi += .03*(rng.normal(size=psi.shape)+1j*rng.normal(size=psi.shape))
    y = rng.normal(size=(len(c.eig), 3))
    turn = expm(-1j*np.pi*c.total[2])@expm(-1j*np.pi*c.total[1])

    def conjugate(p):
        return (turn@p.conj().reshape(2, 10, -1)).reshape(p.shape)*np.array([1, -1])[:, None, None, None]

    from dataclasses import replace
    reverse = replace(c, mu=-c.mu)
    q = rng.normal(size=len(c.w))
    h = m.action(c, psi, m.reconstruct(c, psi), y, q)
    ch = m.action(reverse, conjugate(psi), conjugate(m.reconstruct(c, psi)), y*[1, 1, -1], -q)
    np.testing.assert_allclose(ch, -conjugate(h), atol=1.e-12)
    paired = np.concatenate((psi[..., :2], conjugate(psi[..., :2])), axis=-1)
    q, j, flux = m.densities(c, m.reconstruct(c, paired), m.weights(.4))
    assert max(np.max(abs(z)) for z in [q, j[:, 2], flux]) < 1.e-12
    assert np.linalg.norm(j[:, :2]) > .1


def test_energy_gradient_with_gauss_feedback(setup):
    c, orbit, _, starts = setup
    psi, y, v = m.unpack(c, starts["shift_minus"])
    occ = orbit[-1]
    q, j, _ = m.densities(c, m.reconstruct(c, psi), occ)
    rng = np.random.default_rng(74)
    dp = rng.normal(size=psi.shape)+1j*rng.normal(size=psi.shape)
    dy = rng.normal(size=y.shape)
    h = m.action(c, psi, m.reconstruct(c, psi), y, q)
    slope = 2*np.vdot(dp, h*occ).real+np.sum(dy*(c.eig[:, None]*y-m.field_force(c, j)))

    def energy(t):
        return m.budget(c, psi+t*dp, y+t*dy, v, occ)[0].sum()

    step = 1.e-6
    assert abs(slope-(energy(step)-energy(-step))/(2*step)) < 2.e-8


def test_launch_invariants_and_comparison(setup):
    c, orbit, excess, starts = setup
    p, y, v, _, occ = orbit
    reference = m.budget(c, p, y, v, occ)[0].sum()
    for name, start in starts.items():
        assert np.iscomplexobj(start)
        energy, angular = m.budget(c, *m.unpack(c, start), occ)
        assert abs(energy.sum()-reference-excess) < 1.e-11
        assert np.linalg.norm(angular) < 1.e-10
    assert bd.comparison(c, orbit, starts)["separation_above"] == .0008


def test_transport_and_twist_contract(setup):
    c, orbit, _, starts = setup
    z = e.report(c, orbit, starts["shift_plus"])
    assert max(abs(z["energy"]-z["energy"][0])) < 1.e-10
    assert max(abs(z["momentum_defect"])) < 1.e-7 and max(abs(z["north_defect"])) < 1.e-7
    assert max(abs(z["electric_defect"])) < 1.e-12
    assert min(z["overtone"]) > .02
    assert z["north"][0] < -.022 and z["north"][128] > .022 and z["north"][-1] < -.022
    assert abs(z["crossing"][64]) > .0226 and abs(z["north"][64]) < .00004


def test_record_and_parent_pins():
    data = json.loads((driver.ROOT/driver.OUTPUT).read_bytes())
    for key in driver.INPUTS:
        driver.load(driver.ROOT, key)
    assert data["inputs_sha256_lf"] == driver.INPUTS
    assert data["checkpoint"].startswith("c4f94f88")
    assert not any(data[k] for k in ("physical_prediction", "formal_promotion",
                                     "physical_electron_derived", "FULL_BHSM_COMPLETE"))
    t = data["results"]["transport"]
    assert t["peak_ratio"] > 300000 and t["maximum_coulomb_fraction"] < 8.5e-9
    assert t["energy_rH"] > 3*t["prior_rH"]
    assert all(t["continuous"][k]["conditional_on_finite_coefficients"] for k in ("in", "out"))
    assert not t["restoration_established"]
