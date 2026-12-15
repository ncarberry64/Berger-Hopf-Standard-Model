"""Conditional matter identities, each with its own negative control."""
import json
from fractions import Fraction as Q

import pytest

from bhsm.systems.matter import (
    Balance, bridge, current, energy_residual, material_charge, radiative_capture,
    static_boost, transverse_stress,
)
from hypercharge import derive_hypercharges


def generators():
    y = derive_hypercharges()
    t = Q(1, 2)
    q = (y["Q"] + t, y["Q"] - t, y["L"] - t, y["L"] + t)
    assert q[:3] == tuple(-y[field] for field in ("u_c", "d_c", "e_c"))
    return q


def test_charge_transport_from_hypercharge_to_ions_and_molecules():
    record = bridge(*generators())
    assert json.loads(json.dumps(record)) == record
    assert record["status"] == "conditional" and not record["physical_prediction"]
    assert record["charges"]["proton"] == "1"
    assert record["charges"]["neutron"] == record["capture_residual"] == "0"
    assert record["hydrogen"] == record["hydrogen_molecule"] == "0"
    assert record["singly_ionized_helium_4"] == "1"
    for z in range(6):
        for n in range(4):
            for count in range(6):
                assert material_charge(record, protons=z, neutrons=n, electrons=count) == z - count
    with pytest.raises(ValueError):
        material_charge(record, protons=1, neutrons=0, electrons=-1)


def test_charge_scale_is_free_but_relative_signs_and_ratios_are_fixed():
    assert bridge("4/3", "-2/3", "-2")["charges"]["proton"] == "2"
    with pytest.raises(ValueError):
        bridge("2/3", "-1/3", "1")
    with pytest.raises(ValueError):
        bridge("2/3", "-1/3", "-1", "1/10")
    # Equal capture charges alone do not guarantee neutral atoms.
    with pytest.raises(ValueError):
        bridge(1, 0, -1)
    with pytest.raises(ValueError):
        bridge(0, 0, 0)
    with pytest.raises(TypeError):
        bridge(2/3, "-1/3", -1)


def test_neutrality_does_not_determine_the_current():
    q = bridge(*generators())["charges"]
    v, w = (Q(1, 5), 0, 0), (-Q(1, 5), 0, 0)
    p, e = q["proton"], q["electron"]
    assert current([(p, v), (e, v)]) == (0, (0, 0, 0))
    assert current([(p, v), (e, w)]) == (0, (Q(2, 5), 0, 0))
    with pytest.raises(ValueError):
        current([(p, (1, 0, 0))])


def test_one_quantum_binding_and_reabsorption_match_the_full_system():
    q = bridge(*generators())
    initial = Balance("matched box", q["hydrogen_molecule"], 10)
    molecule, photon = radiative_capture(initial, 1)
    assert photon.invariant_squared == 0 and photon.energy == Q(19, 20)
    assert molecule.invariant_squared == 9**2 and molecule.energy == Q(181, 20)
    assert (initial - molecule - photon).balanced
    # A calorimeter with the right energy and omitted momentum fails the test.
    assert not (initial - molecule - Balance(initial.frame, 0, photon.energy)).balanced
    bath = Balance(initial.frame, 0, 5)
    assert molecule + (bath + photon) == initial + bath
    assert (molecule + bath + photon).invariant_squared == 15**2
    assert not (initial - molecule - photon - photon).balanced


def test_recoil_rejects_unmatched_frame_and_threshold():
    p = Balance("observer A", 0, 10)
    with pytest.raises(ValueError):
        _ = p + Balance("observer B", 0, 10)
    for delta in (0, 11):
        with pytest.raises(ValueError):
            radiative_capture(p, delta)
    with pytest.raises(ValueError):
        radiative_capture(Balance("observer A", 0, 10, (1, 0, 0)), 1)


def diagonal(a, b, c):
    return ((a, 0, 0), (0, b, 0), (0, 0, c))


def test_static_pressure_and_support_recover_complete_boost_response():
    # Three units of radiation with integrated isotropic stress E/3 per axis.
    gas = static_boost(3, diagonal(1, 1, 1))
    wall = static_boost(5, diagonal(-1, -1, -1))
    assert gas == diagonal(4, 4, 4)
    total = tuple(tuple(a+b for a, b in zip(u, v)) for u, v in zip(gas, wall))
    assert total == static_boost(8, diagonal(0, 0, 0))
    # A traceless net stress would still change directional inertia.
    assert static_boost(8, diagonal(1, -1, 0)) != total
    with pytest.raises(ValueError):
        static_boost(2, ((0, 1, 0), (0, 0, 0), (0, 0, 1)))


def test_static_stress_cancels_only_at_zero_wavenumber():
    assert transverse_stress((0, 0, 0), 3) == diagonal(0, 0, 0)
    assert transverse_stress((0, 0, 2), "1/8") == diagonal(Q(1, 2), Q(1, 2), 0)
    k = (1, -2, 3)
    stress = transverse_stress(k, Q(1, 7))
    assert all(sum(x*y for x, y in zip(k, row)) == 0 for row in stress)
    assert sum(stress[i][i] for i in range(3)) == 4


def test_local_exchange_can_cancel_in_the_global_balance():
    # Synthetic two-component comoving cell, integrated work and transfers.
    a, b = (8, 5, 1), (3, 4, 1)
    assert energy_residual(*a, -2) == energy_residual(*b, 2) == 0
    assert energy_residual(11, 9, 2, 0) == 0
    assert energy_residual(*a, 0) == -2 and energy_residual(*b, 0) == 2
    assert energy_residual(11, 9, 0, 0) != 0
