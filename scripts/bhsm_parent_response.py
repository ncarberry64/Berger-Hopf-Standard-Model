"""Replay the parent and charged state comparison following 2f7c7200."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (parent_antipode, parent_dipole, parent_excited, parent_inventory, parent_location,
                          parent_material, parent_recoil, parent_slip, parent_transport, parent_work)

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"parent_response.json")
PINNED = {
    "finite_surface": "058809429bcaf1a296972841016d79db13f0e7b3721a852c996d01d566ed2d4d",
    "flow_support": "4cf53efb92cb744b027108402a4b251572df9a7cf274035b67ec443e0851493e",
    "knot_response": "84da4015913edc6806d16cb0d03538b51c55c2220c9730c5349aa5c62da185a6",
}


def inputs(root):
    data = []
    for key, digest in PINNED.items():
        raw = (root/(BASE+key+".json")).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != digest:
            raise ValueError("changed checkpoint input "+key)
        data.append(json.loads(raw))
    return data


def audit(root):
    saved = inputs(root)
    finite = saved[0]
    transport = parent_transport.audit(*saved)
    recoil = parent_recoil.audit(*saved)
    material = parent_material.audit(*saved)
    slip = parent_slip.audit(finite)
    excited = parent_excited.audit(finite, slip)
    return {
        "checkpoint": "2f7c7200123b9929c02517f95ad1a7ac9d5d6835",
        "baseline": finite["baseline"], "reference_action": finite["reference_action"],
        "inputs_sha256_lf": {BASE+k+".json": v for k, v in PINNED.items()},
        "scope": "Conditional recoil, reference preparation, winding location and parent stress",
        "results": {"review": transport, "recoil": recoil, "material": material,
                    "inventory": parent_inventory.audit(finite, recoil),
                    "location": parent_location.audit(finite, recoil),
                    "two_levels": excited, "two_level_slip": slip,
                    "work": parent_work.audit(finite, recoil, material, excited),
                    "gravity": parent_dipole.audit(finite, excited),
                    "antipodal": parent_antipode.audit(finite, excited)},
        "open": ["selection of an actual reference and spatial preparation",
                 "co-location of the winding and charged distribution",
                 "coupled normal and angular material response, momentum and energy return",
                 "same-state metric constraints, mass and current readout"],
        "parent_solved": False, "localized_electron_derived": False,
        "formal_promotion": False, "physical_prediction": False,
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true", help="replace only the parent response study")
    mode.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible parent response study")
        path = ROOT/OUTPUT
        if args.write:
            path.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not path.exists() or path.read_text(encoding="utf-8") != payload:
            raise SystemExit("Response record differs. Inspect assumptions and pinned inputs.")
        else:
            print("Verified", OUTPUT.as_posix())
    elif args.json:
        print(encode(report), end="")
    else:
        print(report["scope"])
        print("Read docs/BHSM_PARENT_RESPONSE.md or use --json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
