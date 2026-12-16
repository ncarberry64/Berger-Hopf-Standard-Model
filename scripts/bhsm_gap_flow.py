"""Compare charging, metric magnetism and pressure in changing carbon gaps."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (gap_counterflow, gap_metric, gap_observations, gap_orbit,
                          gap_reciprocity, gap_series, gap_stack)

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"gap_flow.json")
PINNED = {
    BASE+"materials.json": "33db93e739eff1099776dc79ff09edfaa685f76f6075fdcc1d7c8850fdc4683b",
    BASE+"surface_flow.json": "d34e12e0e7667645f3507f30517bbf2e186814bb0a4edfa903c69020807e5c59",
}


def audit(root):
    def source(name):
        raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != PINNED[name]:
            raise ValueError("changed checkpoint input "+name)
        return json.loads(raw)

    materials, flow = map(source, PINNED)
    registry = materials["results"]["graphene_registry"]
    cell = registry["magnetic_cell"]
    if not (materials["checkpoint"].startswith("f29a0352")
            and materials["reference_action"] == flow["reference_action"]
            and flow["results"]["twist"]["charge_or_spin_reversal_flips_field"]
            and not flow["physical_moment_derived"] and not registry["spacetime_compression_measured"]
            and not materials["reference_action_fitted"]):
        raise ValueError("incompatible studies")
    return {
        "checkpoint": "e65d04a1b7e40342501117357091a848f3affb99",
        "baseline": materials["baseline"], "reference_action": materials["reference_action"],
        "inputs_sha256_lf": PINNED,
        "scope": "polarized vector constraint, changing gaps, orbital probe and mechanical work",
        "results": {
            "metric": gap_metric.audit(cell),
            "counterflow": gap_counterflow.audit(),
            "stack": gap_stack.audit(registry),
            "shape_check": gap_series.audit(registry),
            "orbit": gap_orbit.audit(registry),
            "reciprocity": gap_reciprocity.audit(),
            "observations": gap_observations.audit(cell),
        },
        "physical_prediction": False, "reference_action_fitted": False,
        "electron_knot_selected": False, "carbon_state_derived": False,
        "metric_origin_of_observed_moment_established": False,
        "steady_terminal_current_derived": False, "full_parent_solution": False,
        "open": ["derive charged carbon states, screening and polarization with their supports",
                 "include the direct current, momentum feedback and all stress in the same state",
                 "test current, magnetic texture and force in one stack on a reversible branch"],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="replace only the study record")
    group.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible gap flow response")
        target = ROOT/OUTPUT
        if args.write:
            target.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("Gap flow record differs. Inspect assumptions and inputs.")
        else:
            print("Verified", OUTPUT.as_posix())
    elif args.json:
        print(encode(report), end="")
    else:
        print(report["scope"])
        print("Read docs/BHSM_GAP_FLOW.md or use --json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
