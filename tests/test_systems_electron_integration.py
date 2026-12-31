"""Run the integration checks on the new saved results without replaying histories."""
import json

from scripts import bhsm_electron_integration as entry


def _saved():
    return json.loads((entry.ROOT/entry.OUTPUT).read_bytes())


def test_reuse_and_scope():
    d = _saved()
    assert set(entry.inputs()) == set(d["inputs_sha256_lf"])
    assert d["turns"] == 1432 and d["additional_trips"] == 0
    assert not any(d[k] for k in ("FULL_BHSM_COMPLETE", "formation_selected", "physical_prediction",
                                  "stability_proved", "encapsulation_proved", "formal_promotion"))
    assert len(d["results"]["separate_optical_histories"]["cases"]) == 5


def test_same_stress_different_recovery():
    d = _saved()["results"]
    r = d["relative_response"]
    assert d["sky"]["local_moment_error"] < 1.e-9
    assert set(r["trials"]) == set(d["sky"]["populations"]) == {"least_variance", "max_inventory"}
    assert not r["second_order_release_established"]
    old = r["archived"]
    assert old["frequency"] < 0 and old["growth"] > .001
    for trial in r["trials"].values():
        assert trial["growth_change"] < 2.e-9 and trial["marker_change"] < 2.e-5
        for row in trial["scan"]:
            assert row["frequency"] > 0 and row["growing_count"] >= 1
            assert 6 < old["growth"]/row["growth"] < 6.2
            assert 0 < row["relative"]["energy"] < old["relative"]["energy"]
            assert max(row["checks"].values()) < 1.e-8
            assert max(row["reconstruction"].values()) < 1.e-8
            assert max(row["relative"][k] for k in ("boost_error", "relabel_error")) < 1.e-10
