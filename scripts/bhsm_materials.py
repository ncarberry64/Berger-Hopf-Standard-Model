"""Work backward from carbon registry, magnetic spectra and strain measurements."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (dtn_response, graphene_registry, material_strain, site_exchange,
                          spin_spacing, titanium_spectrum)

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"materials.json")
PINNED = {
    BASE+"knot_spacing.json": "b2b6dfa8a38f3628f302d627ff3cff163a12358de0b1a26285405e41494b304b",
    BASE+"graphene_measurements.json": "2a9750a693d000cbe3f709b9da4b8abf29490603dd3c973d57d9b1ff3efcb499",
}


def audit(root, directory=None):
    def source(name):
        raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != PINNED[name]:
            raise ValueError("changed checkpoint input "+name)
        return json.loads(raw)

    knot, measurements = map(source, PINNED)
    if not (knot["checkpoint"].startswith("0dcb7060") and not knot["stable_spacing_derived"]
            and not knot["material_exchange_derived"] and not knot["physical_spin_derived"]):
        raise ValueError("incompatible held-profile comparison")
    if directory is not None and graphene_registry.extract(directory) != measurements:
        raise ValueError("workbook extraction differs")
    return {
        "checkpoint": "f29a0352600b63d29039d3f7515a11dd3cd052dc",
        "baseline": knot["baseline"], "reference_action": knot["reference_action"],
        "inputs_sha256_lf": PINNED,
        "scope": "structural and magnetic inversions, conditional geometry and response tests",
        "results": {
            "graphene_registry": graphene_registry.audit(measurements),
            "titanium_spectrum": titanium_spectrum.audit(),
            "spin_spacing": spin_spacing.audit(),
            "site_exchange": site_exchange.audit(),
            "material_strain": material_strain.audit(),
            "dtn_response": dtn_response.audit(),
        },
        "physical_prediction": False, "electron_knot_selected": False,
        "physical_spin_derived": False, "material_exchange_derived": False,
        "stable_spacing_derived": False, "reference_action_fitted": False,
        "open": ["current and stress of the physical excitation in its host",
                 "independent loading and gap response of each interface in the same stack",
                 "moment and force at held filling across controlled offsets and field reversal"],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graphene-source", type=Path, metavar="DIR",
                        help="verify Fig4.xlsx and supplement.xlsx against saved measurements")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="replace only the study record")
    group.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = audit(ROOT, args.graphene_source)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT, args.graphene_source)):
            raise SystemExit("Non-reproducible materials response")
        target = ROOT/OUTPUT
        if args.write:
            target.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("Materials record differs. Inspect assumptions and inputs.")
        else:
            print("Verified", OUTPUT.as_posix())
        if args.graphene_source is not None:
            print("Verified source workbooks and all three scan summaries")
    elif args.json:
        print(encode(report), end="")
    else:
        print(report["scope"])
        print("Read docs/BHSM_MATERIALS.md or use --json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
