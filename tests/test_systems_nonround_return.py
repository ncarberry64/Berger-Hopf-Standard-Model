"""Test transferred charge, passive mixing and the N12 trace comparison."""
import json
from math import cos, cosh, pi, sin, sinh, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import eigh, expm

from bhsm.systems import nonround_return as nr
from bhsm.systems.nonround_field import exchange
from bhsm.systems.nonround_source import Source

BASE = Path(__file__).resolve().parents[1]/"artifacts"
N12 = BASE/"n12_direct_checkpoint"


def read(path):
    return json.loads(path.read_bytes())


@pytest.fixture(scope="module")
def records():
    with np.load(N12/"BHSM_N12_COMPLETE_PERSISTENT_CHILD_STATE.npz") as arrays:
        packed = arrays["state"]
    return (
        read(BASE/"systems/passage.json"),
        read(N12/"BHSM_N12_POSITIVE_DURATION_PERSISTENCE_WITNESS.json"),
        read(N12/"BHSM_N12_COMPLETE_PERSISTENT_CHILD_CERTIFICATE.json"),
        packed, read(BASE/"systems/motion.json"),
    )


@pytest.mark.parametrize("family", ["tau", "mu"])
def test_signed_generator_from_real_coordinate_evolution(records, family):
    """Compare every column of the real Source flow, including the negative signs."""
    passage, witness, _, state, _ = records
    _, end = nr.endpoints(witness, state)
    weak = read(BASE/"systems/weak.json")
    src = Source(end, weak, passage, family, "delayed")
    a = src.start.copy()
    a[0] = 3.e-6
    h = nr._signed_matrix(src, end, a)
    block = src.block(end, 1+a[0])[0]
    transform = np.block([[src.qref, src.qref], [-1j*src.pref, 1j*src.pref]])
    sigma = np.r_[np.ones(src.n+src.o), -np.ones(src.o)]
    e = np.sqrt(2.25+2*block.m*src.yukawa**2)
    e[0] += 2*(1-1.5/e[0])/(8*pi*pi*block.m)
    e[1:] += 3
    derivative = -1j*(sigma[:, None]*h+block.clock*np.diag(np.r_[e, np.full(2*src.o, 1.5)]))
    def actual(vector):
        physical = np.r_[vector[:src.n], transform@vector[src.n:]]
        test = np.r_[a[:2], physical.view(float)]
        rhs = src.evaluate(end, test, False)[2][2:].view(complex)
        return np.r_[rhs[:src.n], np.linalg.solve(transform, rhs[src.n:])]
    columns = np.column_stack([actual(z) for z in np.eye(len(h))])
    np.testing.assert_allclose(columns, derivative, atol=2.e-11)
    rates = nr.signed_rates(src, end, a)
    assert rates["heavy_to_rest"] == pytest.approx(np.linalg.norm(columns[0, 1:]))
    cut = src.n+src.o
    assert rates["positive_to_negative"] == pytest.approx(
        np.linalg.norm(columns[cut:, :cut], ord=2))
    # Use the actual saved delayed incoming phase with the scalar perturbation.
    data = a[2:].view(complex)
    initial = np.r_[data[:src.n], np.linalg.solve(transform, data[src.n:])]
    dt = .0006
    after = expm(dt*columns)@initial
    budget = nr.signed_budget(abs(initial[0])**2, np.linalg.norm(initial[cut:])**2,
                              dt*rates["heavy_to_rest"], dt*rates["positive_to_negative"])
    assert np.linalg.norm(after[cut:])**2 <= budget["negative_population_ceiling"] < .00004
    assert budget["heavy_charge_floor"] < abs(after[0])**2 < budget["heavy_charge_ceiling"]
    assert abs(after[0])**2 < .51


def test_active_pair_production_and_unitary_mixing():
    r, t = .2, .75
    # Hyperbolic two-mode squeezing saturates the negative-charge estimate.
    result = nr.signed_budget(cosh(r)**2, sinh(r)**2, t, t)
    assert result["negative_population_ceiling"] == pytest.approx(sinh(r+t)**2)
    assert result["heavy_charge_ceiling"] == pytest.approx(cosh(r+t)**2)
    with pytest.raises(ValueError):
        nr.signed_budget(.5, -.01, .1, .1)


@pytest.mark.parametrize("a", [209.93, 433.65, 6669.63])
def test_signed_longitudinal_and_transverse_residues(records, a):
    _, witness, _, state, _ = records
    start, _ = nr.endpoints(witness, state)
    normal, shifted, (mt, kt, b) = nr._forms(start, a, 12)
    row = nr.traces(start, a)
    assert row["shifted_negative_directions"] == (np.linalg.eigvalsh(shifted.H) < 0).sum() == 5
    assert np.linalg.eigvalsh(normal.H)[0] > 0
    # Partial fractions at signed poles, including the instantaneous contact.
    lam, x = eigh(normal.stiffness, normal.mass)
    sq, u = eigh(kt, mt)
    scale = (normal.grid.trace@x)**2/(2*normal.m*np.sqrt(lam))
    curl = normal.m*(b@u)**2/(2*np.sqrt(sq))
    for w in (0., 1.7, -3.):
        response = 1+3*normal.m*normal.contact[1, 1]
        transverse = 0.
        for sign in (-1, 1):
            pole = sign*np.sqrt(lam)
            response += ((1+pole)**2*sign*scale/(w-pole)).sum()
            transverse += (sign*curl/(sign*np.sqrt(sq)-w)).sum()
        assert response == pytest.approx(exchange(normal, w)[0, 0].real, abs=1.e-11)
        assert transverse == pytest.approx(normal.m*b@np.linalg.solve(kt-w*w*mt, b))
    assert row["longitudinal_both_signs"] == pytest.approx((2*(1+lam)*scale).sum())
    assert row["transverse_both_signs"] == pytest.approx(2*sum(curl))


def test_both_spin_sums():
    # Any unit incident spin, either normalized spectator spin basis.
    x = np.array([.5-.5j, .5+.5j])
    pauli = np.array([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
    assert sum(abs(b@x)**2 for b in np.eye(2)) == pytest.approx(1.)
    assert sum(abs(b@s@x)**2 for s in pauli for b in np.eye(2)) == pytest.approx(3.)
    # Both spinors at the pair vertex and the two independent spectator choices.
    assert 2*sum(abs(b@x)**2 for b in np.eye(2) for x in np.eye(2)) == 4
    assert 2*sum(abs(b@s@x)**2 for s in pauli for b in np.eye(2) for x in np.eye(2)) == 12


def test_conditional_tube_and_inverse_costs(records):
    report = nr.audit(*records)
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    assert not report["physical_prediction"] and not report["shifted_hessian_positive"]
    assert not report["survival_counts_as_recovery"] and not report["repeated_windows_derived"]
    _, witness, _, state, _ = records
    tube = report["tube"]
    assert not tube["continuous_containment_certified"]
    start = nr.endpoints(witness, state)[0]
    rng = np.random.default_rng(86)
    for family in report["comparison"].values():
        assert family["empty_launch"]["heavy_loss_probability_ceiling"] < 9.e-18
        row = family["loaded_arrival"]
        assert row["heavy_probability_ceiling"] < .5 < .94 < row["target_heavy_probability"]
        assert row["minimum_perfectly_accumulated_windows"] > 325000000
        assert row["minimum_reset_cross_amplitude"] > .51
        assert row["available_field_angle_ceiling"] < 4.e-9 < .54 < row["required_field_unloading_angle"]
        for _ in range(4):
            z = start.copy()
            for part, key in ((slice(37), "configuration_distance"),
                              (slice(74, 86), "log_lapse_coefficient_distance")):
                v = rng.normal(size=z[part].shape)
                z[part] += tube[key]*v/np.linalg.norm(v)
            scale = nr.boundary(z)["R4"]/nr.boundary(start)["R4"]
            direct = nr.traces(z, row["launch_vR"]*scale)
            for sector in ("longitudinal", "transverse"):
                name = sector+"_both_signs"
                assert direct[name] < row[name+"_ceiling"]


def test_sharp_reset_and_no_passive_gain_by_discarding():
    initial, target, cost = .48, .94, .01
    data = nr.restore(initial, target, 1., cost)
    before = nr.angle(initial)+cost
    state = np.array([sin(before), cos(before)])
    d = data["missing_heavy_angle"]
    reset = np.array([[cos(d), sin(d)], [-sin(d), cos(d)]])
    assert reset[0, 1] == pytest.approx(data["minimum_reset_cross_amplitude"])
    assert (reset@state)[0]**2 == pytest.approx(target)
    # Discarding the complement preserves the unconditioned heavy weight.
    assert np.linalg.norm(np.diag([1., 0.])@state)**2 == pytest.approx(
        data["heavy_probability_ceiling"])
    with pytest.raises(ValueError):
        nr.restore(.99, .99, 2., cost)
