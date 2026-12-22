"""Check linked charge, circulation, transfer and stability from one BHSM surface state."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import mpmath as mp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (bubble_correction, bubble_geometry, bubble_joint, bubble_transport,
                          coupled, electron_stability, rotor_selection, skin_stability)
from bhsm.systems.phase_bounds import check

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"bubble.json")
PINNED = {
    BASE+"baseline.json": "94e834f4cd266ebeada4572267946599643694c462f35b21cae7cceadd049dbe",
    BASE+"slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    BASE+"electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    BASE+"surface_flow.json": "d34e12e0e7667645f3507f30517bbf2e186814bb0a4edfa903c69020807e5c59",
    "artifacts/BHSM_aether_post_cut_child_cap_reconstruction_v15_46.json":
        "a9932799b8a7c8f7ca95282a9b15b352af2729f45e7e096cc8a2e1319dca9223",
    "artifacts/BHSM_aether_post_cut_self_similar_persistence_v15_47.json":
        "120aaade4aff79ed284a4ee807d25ea3b1622cbf897066f538715108f62c7489",
}


def inputs(root):
    def source(name):
        raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
        check(sha256(raw).hexdigest() == PINNED[name], "changed checkpoint input "+name)
        return json.loads(raw)

    baseline, path, electron, prior, cap, scan = map(source, PINNED)
    check(prior["checkpoint"] == "579747cb3a8d14ff4efb693f2ed62057834f25ca"
          and prior["reference_action"] == baseline["results"]["action"] == "BHSM-AE-4.0.0"
          and prior["baseline"] == baseline["milestone"] == "bhsm-systems-2026-12-15"
          and all(prior["inputs_sha256_lf"][key] == PINNED[key]
                  for key in (BASE+"baseline.json", BASE+"slice_path.json", BASE+"electron.json"))
          and not prior["physical_spin_derived"] and not prior["physical_prediction"]
          and not electron["physical_electron_derived"] and not electron["pole_balance_established"],
          "changed surface flow or electron controls")
    return baseline, path, electron, prior, cap, scan


def audit(root):
    baseline, path, electron, prior, cap, scan = inputs(root)
    with mp.workdps(52):
        p = coupled.parameters(path, baseline["results"]["family"]["kernel"])
        results = {
            "transport": bubble_transport.audit(p, prior),
            "geometry": bubble_geometry.audit(p, prior),
            "joint": bubble_joint.audit(p, prior),
            "correction": bubble_correction.audit(p),
            "rotation": rotor_selection.audit(),
            "internal": electron_stability.audit(p, electron),
            "cap": skin_stability.audit(cap, scan),
        }
    return {
        "checkpoint": "4f774d3bdbfd7f5c2e1a26df736188228364dbe5",
        "baseline": prior["baseline"], "reference_action": prior["reference_action"],
        "inputs_sha256_lf": PINNED,
        "scope": "surface geometry, circulation, displacement and transmission in conditional BHSM controls",
        "assumptions": [
            "polar spinor pair with one occupied state and an orthogonal reference deficit",
            "lowest smooth source profiles and one ordinary spin orientation at a time",
            "separate fixed-slice, linear scalar and stationary axial metric tests",
            "internal fixed-shape dynamics and parent cap radius are separate comparisons",
        ],
        "physical_prediction": False, "full_parent_solution": False,
        "physical_spin_derived": False, "stable_electron_bubble_established": False,
        "physical_electron_derived": False, "pole_balance_established": False,
        "empirical_reference": None, "relative_error": None, "results": results,
        "open": [
            "select the physical rotation domain, preparation and compensating state",
            "solve polar and angular redistribution with the same current, metric and stress",
            "derive material transmission and normal pressure from the responsive background",
            "test linear and nonlinear stability including the boundary and radiation",
        ],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="replace only the bubble study record")
    group.add_argument("--json", action="store_true")
    group.add_argument("--section", help="print a single result")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible bubble response")
        target = ROOT/OUTPUT
        if args.write:
            target.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("Bubble record differs. Inspect assumptions and inputs.")
        else:
            print("Verified", OUTPUT.as_posix())
    elif args.section is not None:
        if args.section not in report["results"]:
            parser.error("choose from " + ", ".join(report["results"]))
        print(encode(report["results"][args.section]), end="")
    elif args.json:
        print(encode(report), end="")
    else:
        print(report["scope"])
        print("Read docs/BHSM_BUBBLE.md or select --section", ", ".join(report["results"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
