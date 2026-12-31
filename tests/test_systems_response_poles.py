"""Check the charged residue and magnetic projections by independent evaluations."""
from copy import deepcopy
from fractions import Fraction as Q
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import response_poles as rp


def inputs():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"
    op = json.loads((folder/"operation_muon_family_pauli_20261215.json").read_bytes())
    charged = json.loads((folder/"charged_channels.json").read_bytes())["results"]
    return op, charged


def test_common_datasets_and_bounds():
    op, result = inputs()
    audit = rp.audit(op, result)
    assert audit == json.loads(json.dumps(rp.audit(op, result)))
    assert audit["physical_anomalies"] is None and not audit["physical_prediction"]
    t, r = audit["tree_ratios"], audit["archived_ratios"]
    assert Q(t["electron_ward_ceiling"][1]) < Q("0.00059476")
    assert Q(r["electron_transverse_floor"][0]) > Q("0.00058430")
    assert Q(r["electron_fraction_floor"][0]) > Q("0.5038")
    assert Q(r["electron_gap_mass_ceiling_if_no_remainder"][1]) < Q(".497")
    assert Q(r["muon_gap_mass_ceiling_if_no_remainder"][1]) < 103
    assert Q(audit["joint_low_centers"]["muon_transverse_floor_if_tau_slope_zero"][0]) > Q(".0032056")
    with pytest.raises(ValueError, match="original charged slots"):
        rp.audit(dict(op, anomaly_input=True), result)
    other = deepcopy(result)
    other["joint"]["before_comparison"]["vertex_weight"] = ["0", "0"]
    with pytest.raises(ValueError, match="same two vertices"):
        rp.audit(op, other)
    with pytest.raises(ValueError, match="held-out"):
        rp.audit(dict(op, post_comparison={"inputs_to_projection": True}), result)


def test_breit_spin_flip_and_residue_with_unequal_chiral_slopes():
    """The Breit current sees both spin and orbit. Use the charge to normalize it."""
    x, z = np.array([[0., 1.], [1., 0.]]), np.diag([1., -1.])
    ident = np.eye(2)
    g0 = np.kron(z, ident)
    gx = g0@np.kron(x, x)
    g5 = np.kron(x, ident)
    m, left, right, odd, extra = .72, .041, .086, -.17, .006
    row = rp.soft(m, left, right, odd, extra)
    slopes = ((left+right)*np.eye(4)+(right-left)*g5)/2
    temporal = g0+2*m*(m*g0@slopes-m*odd*np.eye(4))
    rest = np.array([1., 0., 0., 0.])
    norm = rest@g0@temporal@rest
    assert row["inverse_residue"] == pytest.approx(norm)
    for step in (1.e-2, 1.e-4):
        energy = np.hypot(m, step)
        ratio = step/(energy+m)
        bra = np.array([1., 0., ratio, 0.])@g0
        ket = np.array([0., 1., 0., ratio])
        transfer = 2*step
        # i sigma^(1 nu) q_nu equals +gamma^1 gamma^3 times the spatial transfer.
        spin = transfer*gx@g0@np.kron(x, z)/(2*m)
        flip = (bra@(gx+extra*spin)@ket)/(bra@gx@ket)
        assert flip/norm-1 == pytest.approx(row["anomaly"], abs=1.e-13)
    scaled = rp.soft(10*m, left/100, right/100, odd/100, extra)
    assert scaled["anomaly"] == pytest.approx(row["anomaly"])
    with pytest.raises(ValueError, match="normalization"):
        rp.soft(1., 0., 0., .5, 0.)


def test_both_signs_of_the_spectral_bound_are_sharp_for_one_leg():
    m, gap = .31, 1.84
    for phase in (1., -1.):
        k = 1/(gap**2-m**2)
        result = rp.soft(m, k, k, phase*gap*k/m, 0.)
        expected = 2*m/(gap-m) if phase == 1 else -2*m/(gap+m)
        assert result["ward"] == pytest.approx(expected)


def test_complex_shared_measure_and_mass_triangle_estimates():
    rng = np.random.default_rng(614)
    for _ in range(80):
        gap = rng.uniform(1.2, 7.)
        lam = (gap+rng.random(7))**2
        x = rng.normal(size=(2, 7, 3))+1j*rng.normal(size=(2, 7, 3))
        kin = np.sum(abs(x)**2, axis=2)
        mixed = np.sum(x[0].conj()*x[1], axis=1)
        for m in (.0003, .061, 1.):
            s = m*m
            k = rng.random(2)+kin@(1/(lam-s))
            kl, kr = kin@(1/(lam-s)**2)/k
            n = m*np.sqrt(np.prod(k))*np.exp(1j*rng.uniform(-3., 3.))
            delta = s*np.sum(mixed/(np.sqrt(lam)*(lam-s)))
            slope = np.sum(np.sqrt(lam)*mixed/(lam-s)**2)
            row = rp.soft(m, kl, kr, (slope/n).real, 0.)
            assert -2*m/(gap+m) <= row["ward"] <= 2*m/(gap-m)
            h, u = row["kinetic_slope"], 1-row["inverse_residue"]
            assert abs(delta/n)**2 <= h/2
            assert abs((s*slope-delta)/n) <= m*h/(2*gap)
            if m == 1:
                assert abs(1-delta/n) >= 1-(u+(1+1/gap)*h)/2
            else:
                assert abs(1-delta/n) <= 1-u/2
