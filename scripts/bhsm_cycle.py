"""Pressure transfer, rest-block singularity and return tests after 664eeb27."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import cycle_material, cycle_rank, cycle_return, cycle_width
from bhsm.systems.gap_metric import require

BASE = Path("artifacts/systems")
OUTPUT = BASE/"cycle.json"
SAVED = "e48ab3d6c95c817a3a265d0e5e20fc9d9b187c35b06afc4027146135dfdf0bd8"


def inputs(root):
    digests = {}

    def read(key, digest):
        rel = BASE/(key+".json")
        raw = (root/rel).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == digest, "changed input "+key)
        digests[rel.as_posix()] = digest
        return json.loads(raw)

    saved = read("recovery", SAVED)
    earlier = [read(k, saved["inputs_sha256_lf"][(BASE/(k+".json")).as_posix()])
               for k in ("restoration", "induction", "parent_response", "finite_surface")]
    return (saved, *earlier), digests


def bridge(width, rank, mu, saved):
    """Use R_effective=R_parent/zeta only as a conditional homogeneous projection."""
    ratio = Q(width["inverse_zeta_ratio_below_on_log_width_interval"])
    remainder = Q(".000036")
    bound = Q(".000014")
    initial = saved["results"]["combined_launch"]["continuum"]
    require(Q(mu)*max(Q(1, 128), ratio*Q(129, 128)-1) < bound
            and remainder+bound <= Q(rank["Dirac_budget"]), "width projection to rest mass")
    require(Q(initial["nonlinear_initial_Dirac_budget_below"]) < remainder
            and Q(initial["nonlinear_initial_Maxwell_metric_budget_below"]) < Q(rank["metric_budget"]),
            "initial bounds fit, time evolution still required")
    require(Q(rank["interval_open"][1]) < 1 and rank["upper_block_rank_loss_within_budget"],
            "obstruction before the prescribed breathing return")
    return {
        "assumptions": ["same preparation, time and norm conditions as the temporal gauge rank test",
                        "homogeneous angular ruler R_parent/zeta, fixed local mass for this contribution",
                        "log width in [-0.2,0] from zero, relative parent radius change at most 1/128"],
        "homogeneous_mass_drift_below": str(bound),
        "other_Dirac_terms_at_most": str(remainder),
        "metric_budget": rank["metric_budget"],
        "width_and_radius_alone_can_prevent_rank_loss_in_this_test": False,
        "later_bounds_derived_from_initial_data": False,
        "physical_parent_selected": False,
    }


def audit(root):
    items, hashes = inputs(root)
    saved = items[0]
    width = cycle_width.audit(*items)
    material = cycle_material.audit(*items)
    rank = cycle_rank.audit(*items)
    pattern = cycle_return.audit(*items)
    homogeneous = bridge(width, rank, items[2]["mu0"], saved)
    require(not width["round_pressure"]["periodic_momentum_from_these_terms_alone"]
            and not material["smooth_cycle_with_only_the_tested_terms"]
            and not pattern["winding_established_by_moments"], "keep comparison domains separate")
    return {
        "checkpoint": "664eeb27bd36e2f0f413df86008e188ad8a2cde6",
        "inputs_sha256_lf": hashes, "reference_action": saved["reference_action"],
        "scope": "Separate conditional tests of width, pressure, rank and exact pattern return",
        "results": {"fixed_material": width, "moving_material": material,
                    "rank": rank, "homogeneous_projection": homogeneous, "pattern": pattern},
        "open": ["common normal state and metric variation including both regular tip forces",
                 "radial momentum and energy balance with all angular work counted once",
                 "actual time-dependent parent, scalar and electromagnetic response on the same preparation",
                 "two invertible occupied rest blocks throughout recovery and comparison to the moving reference"],
        "parent_solved": False, "physical_electron_derived": False, "formal_promotion": False,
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
        require(encode(ROOT) == payload, "nonrepeatable cycle record")
        if args.write:
            (ROOT/OUTPUT).write_bytes(payload)
        require((ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n") == payload, "cycle record differs")
        print("Verified", OUTPUT.as_posix())
    else:
        print(payload.decode(), end="")
