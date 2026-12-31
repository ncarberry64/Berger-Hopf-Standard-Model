"""Test whether the parent supplies the clock required for charged recovery."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"

from bhsm.systems import (parent_clock, parent_mean, parent_pressure,
                          parent_residence, parent_timing)
from bhsm.systems.gap_metric import require

WEAK = "artifacts/systems/weak.json"
PASSAGE = "artifacts/systems/passage.json"
MEAN = "artifacts/BHSM_aether_post_cut_self_similar_persistence_v15_47.json"
CYCLE = "artifacts/BHSM_aether_one_cycle_joint_residues_v15_86.json"
SCALE = "artifacts/BHSM_aether_cycle_scale_renormalization_v15_89.json"
INPUTS = {
    WEAK: "594d5788a3564ef4e2c7eed888c8e9262f60363b889765bd9008b0f4522c0e67",
    PASSAGE: "a3d8a9950e948a13208f8e79a0ef0ae7ee7e677031c3f5d372f46a912264a431",
    MEAN: "120aaade4aff79ed284a4ee807d25ea3b1622cbf897066f538715108f62c7489",
    CYCLE: "53af85b4e42b133132e759779e8005b258c53fe842984ac65b064cce2693e52c",
    SCALE: "dc488b37ca654b72f9426626490a302965985053ec204fdadd18aeb18b7ade90",
}
OUTPUT = Path("artifacts/systems/motion.json")
SECTIONS = ("clock", "mean", "pressure", "residence", "timing", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed motion input "+name)
    return json.loads(raw)


def integrate(passage, mean, data):
    """Ask for a stationary hold at a dynamic encounter, then test actual return."""
    require(not any(v["physical_prediction"] for v in data.values())
            and not data["mean"]["turn_with_nonnegative_added_energy"], "scope of tests")
    law = parent_mean.Join.saved(mean)
    runs = data["timing"]["runs"]
    prior = passage["results"]["cycle"]["runs"]
    table = {}
    for h in ("tau", "mu"):
        loaded = runs[h+"_loaded_delayed"]
        arrival = loaded["stations"]["launch"]
        end = loaded["stations"]["finish"]
        target = float(prior[h+"_1"]["half_cycle_pause"]["heavy_probability_at_finish"])
        bound = loaded["conditional_join_bound"]["heavy_probability_at_most"]
        require(end["heavy"] < bound < target, "test return against saved state")
        expansion = runs[h+"_expand"]
        field = expansion["stations"]["out_field"]
        extra = law.static_deficit(field["radius"], field["energy"], field["trace"])
        require(extra[0] < 0 and field["scale_speed"] > 0 and
                runs[h+"_contract"]["stations"]["launch"]["scale_speed"] < 0,
                "orientation and static test")
        saved = data["residence"]["runs"][h+"_1"]
        table[h] = {
            "field_match_expanding_tau": field["tau"],
            "time_in_relative_1e_minus_4_bracket": field["bracket_time"],
            "minimum_half_load_time_from_empty_fixed_scalar": saved["minimum_conformal_time_to_half_load"],
            "extra_energy_for_instantaneous_rest": extra[0],
            "extra_trace_for_instantaneous_rest": extra[1],
            "heavy_probability_on_inward_arrival": arrival["heavy"],
            "heavy_probability_after_free_contraction": end["heavy"],
            "conditional_upper_for_any_phase_at_this_occupation": bound,
            "prior_held_final_heavy_probability": target,
        }
    return {"runs": table, "bound_requires_scalar_above_fraction": .99,
            "averaged_join_selects_return_trip": False, "full_parent_clock_derived": False,
            "physical_prediction": False}


def audit(root=ROOT):
    weak, passage, mean, cycle, scale = [load(root, k) for k in (WEAK, PASSAGE, MEAN, CYCLE, SCALE)]
    require(passage["inputs_sha256_lf"][WEAK] == INPUTS[WEAK] and not passage["formal_promotion"]
            and not passage["physical_prediction"] and len(weak["requirements"]) == 18
            and all(r["classification"] == "OPEN_INTERNAL_BLOCKER"
                    for r in weak["requirements"].values()), "review passage and release state")
    results = {
        "clock": parent_clock.audit(passage, cycle, scale),
        "mean": parent_mean.turning_test(mean),
        "pressure": parent_pressure.audit(weak, passage),
        "residence": parent_residence.audit(passage),
        "timing": parent_timing.audit(weak, passage, mean),
    }
    results["joint"] = integrate(passage, mean, results)
    return {
        "checkpoint": "30ba033580d5f4fdb0dbacc987b2521f19570f1c",
        "inputs_sha256_lf": INPUTS,
        "scope": "conditional round dynamics, independent constraints and return tests",
        "results": results, "physical_prediction": False, "formal_promotion": False,
        "empirical_reference": None, "relative_error": None,
        "open": ["nonround parent, material and charged junction on one clock",
                 "formation, neutralization, incident fields and physical normalization",
                 "survival or recovery with remaining spin and frequency channels"],
        "FULL_BHSM_COMPLETE": False,
    }


def encode(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    ap.add_argument("--section", choices=SECTIONS)
    args = ap.parse_args()
    data = audit()
    if args.check or args.write:
        raw = encode(data)
        require(raw == encode(audit()), "motion results changed between runs")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "motion record")
        print("Verified", OUTPUT.as_posix())
    if args.section:
        print(encode(data["results"][args.section]).decode())
    elif not (args.check or args.write):
        print("Conditional results:", ", ".join(SECTIONS))
        print("No physical lifetime or release promotion.")


if __name__ == "__main__":
    main()
