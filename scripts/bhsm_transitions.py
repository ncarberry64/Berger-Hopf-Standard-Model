"""Formation, persistence and decay from the saved BHSM weak channels."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (transition_crossing, transition_kernel, transition_medium,
                          transition_motion, transition_shells, transition_survival)
from bhsm.systems.gap_metric import require

SOURCE = Path("artifacts/systems/weak.json")
DIGEST = "594d5788a3564ef4e2c7eed888c8e9262f60363b889765bd9008b0f4522c0e67"
OUTPUT = Path("artifacts/systems/transitions.json")
SECTIONS = ("shells", "survival", "motion", "medium", "kernel", "crossing", "joint")


def integrate(weak, results):
    """Only compare results with the same meanings and explicitly guard transfers."""
    controls = weak["results"]
    channels = controls["rates"]["channels"]
    motion, medium = results["motion"], results["medium"]
    kernel, crossing = results["kernel"], results["crossing"]
    require(set(channels) == set(motion["centers"]) == set(results["shells"]["channels"])
            == set(kernel["channels"]) == set(medium["loss_ratios_to_spontaneous_channel"])
            == {"mu_e", "tau_e", "tau_mu"}, "inconsistent family maps")
    require(not any(v["physical_prediction"] for v in results.values())
            and not kernel["parent_factor_determined"]
            and not motion["omitted_channel_leakage_controlled"]
            and not medium["all_channels_included"]
            and not results["survival"]["infinite_cutoff_at_fixed_contact_authorized"],
            "review promotion and validity domains")
    # Compare the interval of frozen charged response to the *entire* prescribed
    # contact passage, not to an inferred decay time or a fitted physical unit.
    order = {}
    for key, row in channels.items():
        parent = key.split("_")[0]
        v = Q(controls["rates"]["inputs_Y"][parent])
        lo, hi = crossing["heavy_longitudinal_crossing_vR_open"][parent]
        start = Q(controls["levels"]["channels"][key]["initial_MR"])
        x = Q(controls["levels"]["channels"][key]["first_MR_squared"])
        require(2*start**2 < (lo*v)**2 and (hi*v)**2 < 2*x*Q(".999")**2,
                "frozen level ordering")
        # Rounded values are only secondary controls. The motion audit checks
        # the center and window enclosures before displaying them.
        center = motion["centers"][key]["+"]
        require(abs(Q(center["relative_center_shift"])) < Q("1e-6")
                and Q(center["total_parent_coupling_at_center"]) < Q("1e-6"),
                "contact comparison outside intended range")
        ratios = medium["loss_ratios_to_spontaneous_channel"][key]
        require(Q(ratios["lowest_seventh_loss_ratio"][1]) < 1
                < Q(ratios["highest_seventh_loss_ratio"][0]), "occupation test")
        require(row["partial_width_over_M"] ==
                results["shells"]["channels"][key]["saved_width_over_M"], "wrong width")
        order[key] = {"reference_below_charged_band": True,
                      "charged_band_precedes_free_equality": True,
                      "same_neutrino_count_can_reverse_loss_order": True}
    return {"pair_checks": order, "common_normalization": "P_L pair C=2/v^2 in local contact only",
            "cap_response_inserted_as_constant_contact": False,
            "universal_irreversible_decay_assumed": False, "physical_prediction": False}


def audit(root=ROOT):
    raw = (root/SOURCE).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == DIGEST, "saved weak record changed")
    weak = json.loads(raw)
    require(not weak["physical_prediction"] and not weak["formal_promotion"]
            and len(weak["requirements"]) == 18
            and all(row["classification"] == "OPEN_INTERNAL_BLOCKER"
                    for row in weak["requirements"].values()), "review release state")
    results = {
        "shells": transition_shells.audit(weak),
        "survival": transition_survival.audit(weak),
        "motion": transition_motion.audit(weak),
        "medium": transition_medium.audit(weak),
        "kernel": transition_kernel.audit(weak),
    }
    results["crossing"] = transition_crossing.audit(weak, results["kernel"])
    results["joint"] = integrate(weak, results)
    return {
        "checkpoint": "32e74675eeb455f7652bc067afb5aa7918d16801",
        "inputs_sha256_lf": {SOURCE.as_posix(): DIGEST},
        "scope": "conditional AE3.1 contact and separate charged boundary calculation",
        "results": results, "physical_prediction": False, "formal_promotion": False,
        "empirical_reference": None, "relative_error": None,
        "open": ["attached moving charged propagator and its state",
                 "formation history and energy transfer including the parent field",
                 "other channels, normalization, ultraviolet response and physical lifetime"],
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
        require(raw == encode(audit()), "transition results changed between runs")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "transition record")
        print("Verified", OUTPUT.as_posix())
    if args.section:
        print(encode(data["results"][args.section]).decode())
    elif not (args.check or args.write):
        print("Conditional results:", ", ".join(SECTIONS))
        print("No physical lifetime or release promotion.")


if __name__ == "__main__":
    main()
