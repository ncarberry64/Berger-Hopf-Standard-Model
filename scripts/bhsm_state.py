"""Reproduce the matched particle, current and stress response from compact records."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bhsm.systems import (enclosure_balance, paired_source, radial_bounds, shared_higgs,
                          slice_bounds, slice_current, slice_stress, spin_transport)
from bhsm.systems.phase_bounds import check

SYSTEMS = Path("artifacts/systems")
OUTPUT = SYSTEMS / "state_response.json"
PINNED = {
    "baseline": "94e834f4cd266ebeada4572267946599643694c462f35b21cae7cceadd049dbe",
    "environment": "43f9b48de31dcc0d7f3808c628c131df624c2af85b58f27d969c5b0a258ed754",
    "slice_path": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
}


def audit(root):
    hashes = {}

    def source(key):
        path = SYSTEMS / (key+".json")
        raw = (root/path).read_bytes().replace(b"\r\n", b"\n")
        digest = sha256(raw).hexdigest()
        check(digest == PINNED[key], "review changed checkpoint input " + key)
        hashes[path.as_posix()] = digest
        return json.loads(raw)

    baseline, old, path = map(source, PINNED)
    check(old["action"] == baseline["results"]["action"] == "BHSM-AE-4.0.0"
          and old["baseline"] == baseline["milestone"] == "bhsm-systems-2026-12-15"
          and path["environment_sha256_lf"] == PINNED["environment"]
          and path["checkpoint"] == "09d10312ddd4356a358cc5301a5918037270edb6"
          and old["results"]["carrier"]["proper_duration"] == path["duration"]
          and old["results"]["carrier"]["nonlinear_transfer"] is False
          and not old["common_physical_state_selected"], "scope mismatch")
    family = baseline["results"]["family"]["kernel"]
    bounds = slice_bounds.audit(path)
    transport = spin_transport.audit(path, family, bounds)
    return {
        "checkpoint": path["checkpoint"], "action": old["action"], "baseline": old["baseline"],
        "inputs_sha256_lf": hashes,
        "scope": "conditional Lorentzian propagation of a finite Dirac occupation change",
        "formation": "local preparation followed by continuous evolution",
        "assumptions": ["positive n=0 Killing spinor, local positive leg and complementary reference",
                        "fixed proper duration, prescribed affine radius response",
                        "fixed mass comparison and distinct shared scalar response",
                        "no physical radiative dressing or interacting metric solve"],
        "physical_prediction": False, "common_physical_state_selected": False,
        "empirical_reference": None, "relative_error": None,
        "results": {
            "bounds": bounds,
            "transport": transport,
            "linear_background": radial_bounds.audit(path),
            "shared_background": shared_higgs.audit(path, family, transport),
            "enclosure": enclosure_balance.audit(),
            "inverse": paired_source.audit(),
            "current": slice_current.audit(),
            "stress": slice_stress.audit(family),
        },
        "open": ["selected interacting covariance and state preparation",
                 "mass and clock calibration, full interacting Higgs and gauge response",
                 "physical photon normalization and renormalized transverse vertex",
                 "remaining conserved stress, metric field equations and boundary data"],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="replace only the state response record")
    group.add_argument("--json", action="store_true")
    group.add_argument("--section", help="print a single result")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible state response")
        target = ROOT / OUTPUT
        if args.write:
            target.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("State record differs. Inspect assumptions and inputs.")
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
        print("Read docs/BHSM_STATE.md or select --section", ", ".join(report["results"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
