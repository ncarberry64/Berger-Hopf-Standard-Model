"""Derive and check distributed parent sources from the saved particle state."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import mpmath as mp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (carried_wall, coupled, distributed_fields, material_reaction,
                          normal_balance, normal_domain, source_inverse, volume_source, wall_measure)
from bhsm.systems.phase_bounds import check

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"distribution.json")
PINNED = {
    BASE+"baseline.json": "94e834f4cd266ebeada4572267946599643694c462f35b21cae7cceadd049dbe",
    BASE+"slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    BASE+"coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119",
}


def inputs(root):
    def source(name):
        raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
        check(sha256(raw).hexdigest() == PINNED[name], "changed checkpoint input "+name)
        return json.loads(raw)

    baseline, path, saved = map(source, PINNED)
    check(saved["checkpoint"] == "aad0a86ea9aea0312d1a509c64bd91ea905f9a9f"
          and saved["reference_action"] == baseline["results"]["action"] == "BHSM-AE-4.0.0"
          and saved["baseline"] == baseline["milestone"] == "bhsm-systems-2026-12-15"
          and all(saved["inputs_sha256_lf"][key] == PINNED[key]
                  for key in (BASE+"baseline.json", BASE+"slice_path.json"))
          and not saved["physical_prediction"] and not saved["physical_parent_solution"]
          and not saved["results"]["comparison"]["smooth_unsourced_junction_compatible_with_this_source"],
          "changed parent scope")
    return baseline, path, saved


def audit(root):
    baseline, path, saved = inputs(root)
    initial = saved["results"]["parent"]["responding"]["initial"]
    with mp.workdps(46):
        p = coupled.parameters(path, baseline["results"]["family"]["kernel"])
        check(abs(p.duration-mp.mpf(saved["results"]["parent"]["duration"])) < mp.mpf("1e-20"),
              "saved interval changed")
        results = {
            "historical_wall": wall_measure.audit(), "carrier": carried_wall.audit(),
            "domain": normal_domain.audit(), "inverse": source_inverse.audit(),
            "normal_balance": normal_balance.audit(), "static_support": normal_balance.saved_launch(initial),
            "material": material_reaction.reciprocal_launch(initial),
        }
        for name, carried, reciprocal in (("bare", False, False), ("transported", True, False),
                                          ("reciprocal", True, True)):
            results[name] = {
                "inverse": volume_source.audit(saved, p, carried, reciprocal),
                "evolution": distributed_fields.audit(p, saved, carried, reciprocal),
            }
        a = results["transported"]
        b = results["carrier"]
        check(abs(mp.mpf(a["evolution"]["launch"]["frozen_continuum_gain"])-
                  mp.mpf(b["coefficients"]["projected_kinetic_gain"])) < mp.mpf("1e-17")
              and abs(mp.mpf(a["inverse"]["round_spatial_moment"])-
                      mp.mpf(b["spatial_moments"][0])) < mp.mpf("1e-17"),
              "independent amplitude transport calculations disagree")
    return {
        "checkpoint": "ade9db5b3abf8d3910d666a6acdd477801bbde73", "baseline": saved["baseline"],
        "reference_action": saved["reference_action"], "inputs_sha256_lf": PINNED,
        "scope": "conditional volume sources for both reflected caps and one projected matter state",
        "assumptions": [
            "single intrinsic matter Hamiltonian applied to five projected Dirac coefficients",
            "identical reflected sides with one total unit probability and no second boundary copy",
            "zero incoming field, unit lapse, identity material profile and no shift",
            "projected Einstein comparison at kappa=8, KF5 initially one, fifth-power radius law",
            "reciprocal test uses an oriented squared operator and advected material labels",
        ],
        "physical_source_selected": False, "full_parent_solution": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
        "results": results,
        "open": [
            "joint normal spinor domain and response to varying material and geometry",
            "material, fiber and metric equations including compensating pressure at the poles",
            "fully resolved parent evolution and localized material envelope",
        ],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="replace only the distribution study record")
    group.add_argument("--json", action="store_true")
    group.add_argument("--section", help="print a single result")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible distribution response")
        target = ROOT/OUTPUT
        if args.write:
            target.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("Distribution record differs. Inspect assumptions and inputs.")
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
        print("Read docs/BHSM_DISTRIBUTION.md or select --section", ", ".join(report["results"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
