"""Joint pressure, normal variation and electromagnetic tests starting at 7b63deca."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (redistribution_contraction as contraction,
                          redistribution_current as current,
                          redistribution_geometry as geometry,
                          redistribution_neutral as neutral,
                          redistribution_normal as normal,
                          redistribution_tip as tip)
from bhsm.systems.gap_metric import require

BASE = Path("artifacts/systems")
OUTPUT = BASE/"redistribution.json"
SAVED = "aaefa7448b5b72c46d48f4c0f52211ec54fb625a5d26ed05c838c9ec9457c44d"


def inputs(root):
    digests = {}

    def read(key, digest):
        rel = BASE/(key+".json")
        raw = (root/rel).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == digest, "changed input "+key)
        digests[rel.as_posix()] = digest
        return json.loads(raw)

    saved = read("cycle", SAVED)
    earlier = [read(k, saved["inputs_sha256_lf"][(BASE/(k+".json")).as_posix()])
               for k in ("recovery", "restoration", "induction", "parent_response", "finite_surface")]
    return (saved, *earlier), digests


def projection(cycle, shape, charged):
    """Feed the same angular inverse length into the full round charged evolution."""
    width = cycle["results"]["fixed_material"]
    zeros = shape["common_angular_taper"]
    q = Q(".55")
    require(width["log_width_interval"] == ["-0.2", "0"]
            and Q(zeros["zero_at_release_q_open"][0]) > -q
            and Q(zeros["zero_at_log_width_minus_point_two_q_open"][1]) < 0
            and Q(zeros["necessary_minimum_median_radius_over_parent_below"]) == Q(".697"),
            "cover both inverse pressure comparisons")
    lo, hi = map(Q, charged["radius_ratio_between_inclusive"])
    require(Q(127, 128)/contraction.exp_upper(q) > lo
            and Q(129, 128)*Q(width["inverse_zeta_ratio_below_on_log_width_interval"]) < hi,
            "taper and width within charged radius domain")
    # Full variation, including phases when the pressure and radius oppose.
    variation = Q(".032")+2*q+Q(".107")*Q(".4")
    require(variation < Q("1.175") < Q(charged["log_radius_total_variation_at_most"])
            and charged["upper_block_rank_loss_with_neutral_feedback"]
            and Q(charged["through"]) < 1, "variation and time domain")
    return {
        "scope": "single narrowing and return with angular taper on fixed material",
        "assumptions": ["round angular projection only, unit lapse, same canonical launch",
                        "no additional force, angular connection or difference source",
                        "closed excursion in conformal time one, initial log width and taper zero"],
        "log_width_interval": ["-0.2", "0"], "taper_interval": ["-0.55", "0"],
        "parent_radius_relative_excursion_at_most": "1/128",
        "total_variation_maxima": {"log_parent_radius": ".032", "log_width": ".4", "taper": "1.10"},
        "angular_radius_inside": charged["radius_ratio_between_inclusive"],
        "angular_log_variation_below": "1.175",
        "rank_loss_interval_open": charged["rank_loss_interval_open"],
        "preserves_winding_for_full_period": False,
        "pressure_balance_guaranteed": False,
        "all_parent_responses_excluded": False,
    }


def audit(root):
    items, hashes = inputs(root)
    cycle = items[0]
    shape = geometry.audit(*items)
    material = tip.audit(*items)
    profile = normal.audit(*items)
    response = neutral.audit(*items)
    charged = contraction.audit(*items)
    inverse = current.audit(*items)
    combined = projection(cycle, shape, charged)
    require(not material["smooth_geometry_alone_sufficient"]
            and not profile["nonzero_stationary_state_with_only_these_two_readings"]
            and inverse["relative_degree_throughout_inverse_test"] == -1
            and not inverse["extra_current_supplied_by_parent"]
            and not inverse["complete_recovery"], "different inverse and action tests")
    return {
        "checkpoint": "7b63decaadc7b14639fcd2ace775bcac1de7f651",
        "inputs_sha256_lf": hashes, "reference_action": cycle["reference_action"],
        "scope": "conditional pressure, charged evolution and inverse field return tests",
        "results": {"geometry": shape, "material": material, "independent_profile": profile,
                    "neutral": response, "contraction": charged, "joint_projection": combined,
                    "inverse_current": inverse},
        "open": ["one action for the normal state, material force and regular radial stress",
                 "operator response beyond a common round angular radius",
                 "closed energy, charge and momentum inventory for any additional carriers",
                 "preserved winding and recovery relative to a moving reference on one derived trajectory"],
        "physical_electron_derived": False, "parent_solved": False, "formal_promotion": False,
        "physical_prediction": False, "full_recovery_with_preserved_winding": False,
    }


def encode(root):
    return (json.dumps(audit(root), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    payload = encode(ROOT)
    if args.check or args.write:
        require(encode(ROOT) == payload, "nonrepeatable redistribution record")
        if args.write:
            (ROOT/OUTPUT).write_bytes(payload)
        require((ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n") == payload, "redistribution record differs")
        print("Verified", OUTPUT.as_posix())
    else:
        print(payload.decode(), end="")
