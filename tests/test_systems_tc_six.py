"""Sixth-order checks on the actual mean and on an invertible proper clock."""
from pathlib import Path
import json

import numpy as np
from bhsm.systems import tc_six, two_cap_charge as tc

PATH = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


def test_sixth_age_and_displacement_bound():
    p, q, r = (-1, 1), (-1, -1, 1, 1), (-1, -1, -1, 1, 1, 1)
    zs = np.array([1+.02j, -3+.02j, -1+.03j])
    rate = {(): 1.2, p: .3, q: 0.}
    parts = {k: np.zeros(3) for k in (*tc.MEANS, r) if k}
    parts[p] = np.ones(3)
    launch = np.array([16., 0., 0.])
    out = tc.assess(parts, zs, rate, launch, (r,))["cases"]["16"]
    z = 2*zs[0].imag*2*np.pi/rate[()]
    def avg(k):
        return np.expm1(k*z)/(k*z)
    expected = (rate[p]/rate[()])**2*(1.5*avg(3)-2*avg(2)+.5*avg(1))
    assert abs(out["6"]["first"][0]-expected) < 1.e-14
    bound = tc_six.sixth_envelope(parts, zs, rate, launch/16, 4*np.pi/rate[()])
    end = np.exp(2*z)
    assert bound[0] > (rate[p]/rate[()])**2*(1.5*end**3-2*end**2+.5*end)


def test_sixth_continuity_and_signed_changes():
    quartic = json.loads((PATH/"two_cap_charge.json").read_bytes())["results"]
    files = sorted(PATH.glob("tc_six_*.json"))
    assert {PATH/"tc_six_16.json", PATH/"tc_six_24.json"} <= set(files)
    for src in files:
        doc = json.loads(src.read_bytes())
        assert not doc["physical_prediction"] and not doc["formation_selected"]
        for n, r in doc["results"].items():
            assert r["grid"] == {"16": 50, "24": 62}[n]
            for label in ("narrow", "wide"):
                pair = r[label]
                for tag in ("high", "low"):
                    x = pair[tag]
                    assert x["continuity_6"] < x["flux_6"]*1.e-6
                    for key in ("16", "64"):
                        case = x["cases"][key]
                        old = quartic[n][label][tag]["cases"][key]
                        for d in ("2", "4"):
                            np.testing.assert_allclose(case[d]["change"], old[d]["change"],
                                                       rtol=1.e-8, atol=2.e-23)
                        assert abs(case["6"]["change"][2]) < .1*case["4"]["change"][2]
                    total = sum(np.array(x[f"absolute_envelope_{k}"]) for k in (2, 4, 6))
                    assert max(total[1:]/abs(np.array(x["stationary"]))) < 1.e-5
                for tests in pair["loss_tests"].values():
                    assert sum(tests["low_pure_loss_2_4_6"][1]) < 0
                    for region in ("high", "combined"):
                        assert min(v["floor"] for v in tests[region].values()) > 0
                for k, name in enumerate(("charge", "current"), 1):
                    initial = pair["high"]["cases"]["64"]
                    high = pair["extended_losses"][name]["high"]
                    np.testing.assert_allclose(high["nominal_first"],
                                               [-initial[d]["first"][k] for d in ("2", "4", "6")],
                                               rtol=1.e-9, atol=1.e-23)
                    for v in pair["extended_losses"][name].values():
                        assert v["pairs"] == 194 and v["excess_floor"] > 0
                        assert v["nominal_minimum_increase"] > .001
