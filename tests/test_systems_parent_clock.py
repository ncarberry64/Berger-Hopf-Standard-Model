"""Local constraints against the retained cap action and the saved cycle."""
from fractions import Fraction as Q
import json
from math import log, pi
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import parent_clock as clock


def inputs():
    base = Path(__file__).resolve().parents[1]/"artifacts"
    return tuple(json.loads((base/(k+".json")).read_bytes()) for k in (
        "systems/passage", "BHSM_aether_one_cycle_joint_residues_v15_86",
        "BHSM_aether_cycle_scale_renormalization_v15_89"))


def test_witness_and_signed_energy_floor():
    witness = clock._lapse_test()
    a = np.array(list(map(float, clock.PROBE)))

    def probe(chi):
        return a@np.cos(4*chi*np.arange(1, 4))

    def density(chi):
        s = -.5+2*chi/pi-np.sin(4*chi)/(2*pi)
        return (np.cos(chi)*np.sin(chi))**3*(1-4*s*s)

    den = quad(density, 0, pi/4)[0]
    num = quad(lambda chi: density(chi)*probe(chi), 0, pi/4)[0]
    assert num/den == pytest.approx(float(Q(witness["fraction_of_localized_lapse_energy"])))
    assert 4*num/(3*den) == pytest.approx(float(Q(witness["positive_bulk_energy_fraction_floor"])))
    assert num > 0 and abs(probe(pi/4)) < 1.e-15
    # Every extremum of p on -1 <= cos(4 chi) <= 1.
    for x in [1., -1., *np.roots([81, 32, -19])]:
        assert -.75 < probe(np.arccos(x)/4) <= 1.


@pytest.mark.parametrize("radius,speed,tilt", [(2., .125, 0.), (.55, -3., 0.), (2.6, .3, .12)])
def test_saved_action_gradients(radius, speed, tilt):
    from bhsm.interface.aether_n3_exact_full_local_action_jet_v17_60 import (
        HOPF_ORBIT_VOLUME, RADIUS0, exact_full_action_jet_at_state)
    assert clock.ORBIT == pytest.approx(HOPF_ORBIT_VOLUME)
    q, v, m = np.zeros(37), np.zeros(37), np.zeros(24)
    q[0], v[0] = log(radius/RADIUS0), speed
    m[:3] = [tilt, -tilt/2, tilt/3]
    result = exact_full_action_jet_at_state(12, q, v, m, points=96)
    lapse = result.gradient[74:86]
    shift = result.gradient[86:]
    if not tilt:
        test = clock._station(radius, 1.)
        measured = lapse[:3]@np.array(list(map(float, clock.PROBE)))
        assert measured == pytest.approx(test["retained_cap_lapse_variation"], rel=1.e-11)
        assert measured < -.75*test["extra_positive_bulk_floor_normalized_per_cap"]
        assert np.max(abs(shift)) < 1.e-10
    else:
        # delta beta = sin(theta) [3 cos^2(theta)+cos(theta)-2]/32.
        w = np.array([-.5, 1., 1.5])/32
        z, weights = np.polynomial.legendre.leggauss(96)
        chi = (1+z)*pi/8
        basis = np.cos(np.outer(np.arange(1, 4), 4*chi))
        p = np.array(list(map(float, clock.PROBE)))@basis
        density = (np.sin(chi)*np.cos(chi))**3*np.exp(-m[:3]@basis)
        expected = 6*speed*radius**7*(pi/8)*(weights@(density*p))
        assert abs(expected) > 1.e-4
        assert shift[:3]@w == pytest.approx(expected, abs=1.e-11)


def test_archived_excursion_and_distinct_energy_units():
    result = clock.audit(*inputs())
    assert not result["physical_prediction"]
    assert json.loads(json.dumps(result, allow_nan=False)) == result
    sample = result["nonround_sample"]
    assert sample["interpolated_radius_factor"] == pytest.approx(1.0192337741)
    assert sample["last_controlled_coordinate_time"] < sample["extended_coordinate_time"]
    for run in result["runs"].values():
        assert not run["sample_excursion_reaches_first_at_fixed_v"]
        assert run["first_match_factor_divided_by_sample_span"] > 2
        launch = run["round_station_tests"]["launch"]
        field = run["round_station_tests"]["field"]
        q = field["cap_radius"]/launch["cap_radius"]
        # r^7 volume times r^-14 for an arbitrarily tuned initial shear.
        deficit = (launch["retained_cap_lapse_variation"]*q**-7
                   - field["retained_cap_lapse_variation"])
        fraction = field["eta_fraction_still_required_after_launch_tuned_frozen_shear"]
        assert fraction > .987
        assert deficit >= .75*fraction*field["extra_positive_bulk_floor_normalized_per_cap"]
        for row in run["round_station_tests"].values():
            assert (0 < row["cap_radius"] <= 100 and row["retained_cap_lapse_variation"] < 0)
            assert row["extra_positive_bulk_floor_orbit_integrated_per_cap"] == pytest.approx(
                (2*pi**2)**2*row["extra_positive_bulk_floor_normalized_per_cap"])


def test_incompatible_sample_scale_and_control_refused():
    passage, cycle, scale = inputs()
    cycle["cycle_sample_rows"][1]["R4"] *= 1.001
    with pytest.raises(ValueError, match="log mean"):
        clock.audit(passage, cycle, scale)
    passage, cycle, scale = inputs()
    passage["results"]["cycle"]["runs"]["mu_1"]["initial_alpha"] = 1.
    with pytest.raises(ValueError, match="round launch"):
        clock.audit(passage, cycle, scale)
