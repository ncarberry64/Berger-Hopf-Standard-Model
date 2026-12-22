"""Check the minimum electromagnetic state, charged family count and material reaction."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import mpmath as mp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (coupled, electron_equilibrium, electron_families,
                          electromagnetic_pressure, hopf_zero, surface_minimum)
from bhsm.systems.phase_bounds import check

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"electron.json")
PINNED = {
    BASE+"baseline.json": "94e834f4cd266ebeada4572267946599643694c462f35b21cae7cceadd049dbe",
    BASE+"slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    BASE+"coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119",
    BASE+"distribution.json": "4a36d39ef7ab6e2177409740843d06d40151fbba8c59186d806b3c9a871e1373",
}


def inputs(root):
    def source(name):
        raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
        check(sha256(raw).hexdigest() == PINNED[name], "changed checkpoint input "+name)
        return json.loads(raw)

    baseline, path, saved, spread = map(source, PINNED)
    check(saved["checkpoint"] == "aad0a86ea9aea0312d1a509c64bd91ea905f9a9f"
          and saved["reference_action"] == baseline["results"]["action"] == "BHSM-AE-4.0.0"
          and saved["baseline"] == baseline["milestone"] == "bhsm-systems-2026-12-15"
          and all(saved["inputs_sha256_lf"][key] == PINNED[key]
                  for key in (BASE+"baseline.json", BASE+"slice_path.json"))
          and not saved["physical_prediction"] and not saved["physical_parent_solution"]
          and not saved["results"]["comparison"]["smooth_unsourced_junction_compatible_with_this_source"],
          "changed parent scope")
    check(spread["checkpoint"] == "ade9db5b3abf8d3910d666a6acdd477801bbde73"
          and spread["reference_action"] == saved["reference_action"]
          and spread["inputs_sha256_lf"] == {k: v for k, v in PINNED.items()
                                            if k != BASE+"distribution.json"}
          and not spread["physical_source_selected"] and not spread["full_parent_solution"],
          "changed distribution scope")
    return baseline, path, saved, spread


def audit(root):
    baseline, path, saved, spread = inputs(root)
    initial = saved["results"]["parent"]["responding"]["initial"]
    with mp.workdps(52):
        p = coupled.parameters(path, baseline["results"]["family"]["kernel"])
        results = {
            "surface": surface_minimum.audit(),
            "hopf": hopf_zero.audit(p),
            "families": electron_families.audit(baseline),
            "electron": electron_equilibrium.audit(p, initial, spread),
            "pressure": electromagnetic_pressure.audit(spread),
        }
        coefficients = results["pressure"]["projected_periodic_source"]["quadrature_witness"]
        check(abs(mp.mpf(coefficients["A"])-mp.mpf(results["electron"]["moment_per_trace"]))
              < mp.mpf("1e-15"), "inconsistent material reaction")
    return {
        "checkpoint": "10e302317f9c0a520be017f2eb34455d5ddbf98d", "baseline": saved["baseline"],
        "reference_action": saved["reference_action"], "inputs_sha256_lf": PINNED,
        "scope": "conditional electromagnetic minimum and pressure on the reciprocal differential",
        "assumptions": [
            "round spatial slice with magnetic connection in the signed charge convention",
            "a spatial Dirac zero is one proposed rest criterion, with the spinor already supplied",
            "the three retained charged family slots and their mass inputs are historical",
            "one occupation and its deficit in the static parent experiment, fixed material and geometry",
            "periodic bound requires the projected current law on the fixed round profile",
        ],
        "physical_electron_derived": False, "physical_three_family_count_derived": False,
        "pole_balance_established": False, "full_parent_solution": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
        "results": results,
        "open": [
            "charged spinorial state, electromagnetic normalization and a stable physical size",
            "origin and exclusion rule for the internal family slots",
            "joint normal spinor and material response including fiber and metric variations",
        ],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="replace only the electron study record")
    group.add_argument("--json", action="store_true")
    group.add_argument("--section", help="print a single result")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible electron response")
        target = ROOT/OUTPUT
        if args.write:
            target.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("Electron record differs. Inspect assumptions and inputs.")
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
        print("Read docs/BHSM_ELECTRON.md or select --section", ", ".join(report["results"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
