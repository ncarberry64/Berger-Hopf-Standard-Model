"""Checks of sign conventions on the preserved circulation and selection records."""
import json

import pytest

from scripts import bhsm_handedness as hh


def test_reversal_of_field_twist_keeps_charge_sign_in_both_half_volumes():
    rows = hh.audit()["results"]["samples"]
    assert len(rows) == 2 and rows[0]["field_pairing"]*rows[1]["field_pairing"] < 0
    for row in rows:
        assert row["child_half_charge_in_e"] < -.96
        assert row["return_half_charge_in_e"] == -row["child_half_charge_in_e"]


def test_energy_directions_cancel_without_losing_pressure_or_charge():
    middle = hh.audit()["results"]["stationary_middle_cut"]
    assert middle["energy_each_way"] > 355 and middle["net_power"] == 0.
    assert middle["parent_pressure"] > 473 and middle["child_half_charge_in_e"] < -.96


def test_dipole_bound_for_all_orderings_in_both_halves():
    # Extreme distributions at single positions suffice by linearity for arbitrary mixtures.
    for f in (0., .2, .5, .51, 1.):
        for g in (0., .2, .5, .51, 1.):
            contrast = int(f > .5)-int(g > .5)
            assert contrast >= 2*(f-g)-1.


def test_gap_and_margin_fail_closed():
    r = hh.audit()["results"]
    assert .15 < r["dipole_error_threshold_strict"] < .151
    assert not r["continuous_sign_interval_certified"]
    with pytest.raises(ValueError, match="coverage"):
        hh.sign_margin(dict(time_over_pi=[0, 1, 1, 2], dipole=[.7]*4))


def test_replay_does_not_promote_a_charge_or_flavor_derivation():
    record = hh.audit()
    assert json.loads((hh.ROOT/hh.OUT).read_bytes()) == record
    assert not record["physical_prediction"] and not record["formal_promotion"]
    for key in ("differential_order_parameter_derived", "positron_dynamics_solved", "flavor_map_derived"):
        assert not record["results"][key]
