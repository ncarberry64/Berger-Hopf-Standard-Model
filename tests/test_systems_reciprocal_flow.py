"""Cross-resolution checks on the saved constrained release and its interpretation."""
import json

from scripts import bhsm_reciprocal_flow as driver


def read():
    return json.loads((driver.ROOT/driver.OUTPUT).read_bytes())


def test_chain_and_claims():
    record = read()
    assert len(driver.inputs()) == len(record["inputs_sha256_lf"]) == 13
    assert record["inputs_sha256_lf"] == driver.INPUTS
    assert record["checkpoint"] == driver.BASE
    assert record["turns"] == 1432 and record["additional_trips"] == 0
    assert not any(record[key] for key in (
        "physical_prediction", "formal_promotion", "full_nonlinear_solution", "formation_selected",
        "physical_seed_identified", "stability_proved", "encapsulation_proved", "FULL_BHSM_COMPLETE"))
    other = record["results"]["populations"]
    assert not other["same_reversible_history"] and not other["stationary_branch_selected"]
    assert record["results"]["formation"]["minimum_excess"] > 0.


def test_energy_compensation_and_relative_motion():
    cases = read()["results"]["cases"]
    for case in cases.values():
        assert max(case["frequency_change"][:2]) < 1.e-9
        rows = case["resolutions"]
        for i, row in enumerate(rows):
            assert row["targeted"] == (i == len(rows)-1)
            first, second = row["modes"][:2]
            assert first["growth"] > second["growth"] > .00019
            assert first["frequency"] < 0 < second["frequency"]
            assert first["balance"]["energy"]["pair_over_passing"][0] > .03
            assert second["balance"]["energy"]["total_over_passing"] < .005
            assert second["relative"]["energy"] > .35
            for mode in row["modes"]:
                assert mode["phase_circumference"] > 1.e-8
                assert mode["phase_charge_at_flow_level"] > 1.e-7
                assert mode["balance"]["energy"]["closure_error"] < 1.e-7
                assert mode["balance"]["frame_relabel_error"] < 1.e-9
                assert max(mode["checks"].values()) < 1.e-6


def test_shear_bounds_and_controlled_exception():
    for case in read()["results"]["cases"].values():
        rows = case["resolutions"]
        for row in rows:
            h = row["release"]["shear"]
            e = row["release"]["shear_maxwell"]
            assert h["cost_fraction"] > 1.10 and h["lower_bound"] > .04
            assert .34 < e["cost_fraction"] < .38
            assert e["example"]["smallest_row_normalized_singular"] > .4
            assert max(e["example"]["errors"].values()) < 1.e-9
        assert len(rows[0]["modes"]) == 2
        for row in rows[-2:]:
            third = row["modes"][2]
            assert abs(third["frequency"]+3) < .001
            assert third["growth"] > 7.e-5
            release = row["release"]
            other = release["other_individual"][0]
            ratio = release["shear_maxwell"]["example"]["remaining_projection_ratios"][0]
            assert .999 < other["lower_bound"] <= ratio
            assert other["cost_fraction"] > 1.e6
        assert abs(rows[-1]["modes"][2]["growth"]-rows[-2]["modes"][2]["growth"]) < 2.e-6
