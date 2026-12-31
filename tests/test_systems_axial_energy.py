import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import axial_energy as energy, depth_domain, depth_local as local

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def data():
    def read(name):
        return json.loads((ROOT/"artifacts/systems"/(name+".json")).read_bytes())

    depth, parent, coupled = map(read, ["depth_response", "parent_return", "coupled"])
    r, mu, _, angular, _, cap = depth_domain.prior_targets(parent, coupled)
    c = local.grid(r, mu/local.ZETA, *depth["results"]["transport"]["grid"])
    old = sum(parent["results"]["contact"]["energies"])
    params, state = energy.prepare(c, old, angular)
    return c, state, params, old, angular, cap, depth["results"]["transport"]


def test_field_floor(data):
    c, _, _, _, angular, cap, prior = data
    purity = np.sum(local.weights(prior["occupation"])**2)
    floor = energy.budget_floor(c, angular, purity, cap)
    assert cap < floor["sea_fixed_L_rH"] < floor["pure_rH"] < floor["pure_fixed_L_rH"]
    assert 1.81 < floor["continuum_A_threshold"] < 1.83
    r = np.linspace(.04, 6., 10000)
    cost = .5*(r*r+c.eig[0]*angular**2/r**2)-2*floor["coupling_norm"]*r
    assert abs(min(cost)-floor["field_floor_RH"]) < 2.e-7


def test_filled_reference_and_coherence():
    # Rotated occupied projector, with and without mixing into a mixed state.
    rng = np.random.default_rng(167)
    real = rng.normal(size=(6, 6))
    turn = expm(real-real.T)
    h = np.diag([-8., -7., -5., 5., 6., 7.])
    sea = (h < 0).astype(float)
    for size in [.5, 1.]:
        change = size*(turn@sea@turn.T-sea)
        cost = np.trace(h@change)
        purity = np.trace(change@change)
        assert cost >= 5*purity > 0.
        assert abs(np.trace(np.sign(h)@change)-purity/size) < 1.e-12


def test_signed_preparation_is_another_state(data):
    c, state, params, old, angular, _, prior = data
    psi, y, v, omega, occ = state
    row = energy.readings(c, state)
    assert abs(row["matter_Lz"]-angular) < 1.e-10
    assert abs(row["energy_rH"]-old) < 1.e-10
    assert abs(row["axial_gap_RH"]) < 1.e-9
    assert abs(row["weighted_gap_RH"]+.06671128) < 1.e-7
    assert 0.36 < params[1] < 0.37
    assert np.max(abs(psi.reshape(-1, 12).T@psi.reshape(-1, 12)-np.eye(12))) < 1.e-11
    assert np.sum(local.weights(prior["occupation"])**2) > 1. > occ@occ
    # Positive change in a filled negative-energy direction violates 0 <= sea+Delta <= 1.
    reverse = energy.seed(c)[..., 1]
    e = np.hypot(6, c.mu)
    assert np.linalg.norm(local.radial_action(c, reverse[..., None])[..., 0]+e*reverse) < 1.e-12
    proj = reverse.ravel()@psi.reshape(-1, 12)
    assert (proj**2)@occ > .28
    assert np.linalg.norm(v[:, 2]) == 0 and np.linalg.norm(y[:, 2]) > 5.e-11
    np.testing.assert_allclose(v, y@(omega*local.TURN.T), atol=1.e-13)


def test_stationary_action_independently(data):
    c, state, _, _, _, _, _ = data
    psi, y, v, omega, occ = state
    q, j, flux = local.densities(c, local.reconstruct(c, psi), occ)
    assert abs(c.w@q) < 1.e-12 and np.max(abs(flux)) < 1.e-13
    matrix = local.matrix(c, c.poisson@q, y, omega)
    cols = psi.reshape(-1, 12)
    delta = (cols*occ)@cols.T
    assert np.linalg.norm(matrix@delta-delta@matrix) < 1.e-10
    force = local.field_force(c, j)
    np.testing.assert_allclose(force, c.eig[:, None]*y+v@(omega*local.TURN.T), atol=1.e-10)
    assert abs(sum(local.load_gap(c, psi, occ, y))) < 1.e-9


def test_axial_response_by_operator_trace(data):
    c, state, _, _, _, _, prior = data
    psi, y, v, _, occ = state
    excess = prior["budgets_RH"]["out"]
    dv = energy.kick(c, state, excess)
    assert np.linalg.norm(np.cross(y, dv).sum(axis=0)) < 1.e-12
    assert abs(np.sum((v+dv)**2-v*v)/2-excess) < 1.e-12
    # Project both Pauli multipliers as full complex matrices before taking the commutator.
    identity = np.eye(2*c.level.size).reshape(2, *c.level.shape, -1)
    u = local.reconstruct(c, identity)

    def project(coeff):
        row = (c.field@coeff)/np.sqrt(c.norm)/c.s[:, None]
        block = np.einsum("ita,tk,kij,jtb->ab", u[0], row*c.w[:, None], c.spin, u[1], optimize=True)
        return block+block.T.conj()

    probe = np.zeros_like(y)
    probe[:, 2] = c.field.T@(c.w*c.s*c.t*c.weight)
    driver = project(dv)
    reader = -project(probe)
    p = psi.reshape(-1, 12)
    rate = np.trace((p*occ)@p.T@(1j*(driver@reader-reader@driver))).real
    assert abs(rate-energy.axial_rate(c, state, dv)) < 1.e-18
    assert 2.81e-12 < rate < 2.83e-12


def test_pressure_control_derivative(data):
    c, state, _, _, _, _, prior = data
    _, y, v, omega, _ = state
    dv = energy.kick(c, state, prior["budgets_RH"]["out"])
    obs = energy.pressure_control(c, state, dv)
    b = obs["component_y"]
    perturbation = dv[:, 1, None]*[np.sqrt(1-b*b), b, 0.]

    def moment(t, shift):
        pos = y+t*(v+shift)
        vel = v+shift+t*(v@(omega*local.TURN.T))
        return (c.w*(1-c.weight))@((c.slope@pos)**2+4*(c.field@pos)**2/c.s[:, None]**2
                                    -(c.field@vel)**2).sum(axis=1)

    def increment(t):
        return moment(t, perturbation)-moment(t, 0.)

    assert abs(increment(0.)) < 1.e-11
    assert abs((increment(.001)-increment(-.001))/.002-obs["derivative_RH"]) < 1.e-8
    assert obs["fourth_times_1e14"] > 3
