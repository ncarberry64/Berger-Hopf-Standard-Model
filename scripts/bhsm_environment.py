"""Check the environmental response on the three records saved at 32c760d1."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from bhsm.systems import (carrier_response as carrier, environment, magnetic_binding,
                          pole_inertia, signed_modes, stress_gravity)

SOURCE = "artifacts/systems/shared_response.json"
OUTPUT = Path("artifacts/systems/environment.json")
PINNED = {
    SOURCE: "3fc16fa9ce4ce7828f38d5bf73ca4c2806dfa602ab9d6e1304936e343677640f",
    carrier.GAUGE: "ef1b9a54204b2c4b47240d4899afddb1ed32f550a26a55e91dd9461613765c8b",
    carrier.PARTICLE: "04f705318a594498fdf3568793a7c7cf198982c9ada03e14c4e6b1087a6da4d1",
}


def audit(root):
    data = {}
    for path, expected in PINNED.items():
        raw = (root / path).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != expected:
            raise ValueError("checkpoint input differs, review before transferring " + path)
        data[path] = json.loads(raw, parse_float=str)
    source = data[SOURCE]
    if (source["common_physical_state_selected"] or source["physical_prediction"]
            or source["action"] != carrier.ACTION):
        raise ValueError("changed status or action")
    saved = source["results"]
    poles = pole_inertia.audit(saved)
    binding = magnetic_binding.audit(saved)
    return {
        "checkpoint": "32c760d1b0cd1e1ac0ac2ffb5fa06e0799a8f4a6",
        "action": source["action"], "baseline": source["baseline"],
        "inputs_sha256_lf": PINNED.copy(), "common_physical_state_selected": False,
        "physical_prediction": False,
        "scope": "archived affine comparison, conditional transfers and exact controls",
        "results": {
            "carrier": carrier.audit(data[carrier.GAUGE], data[carrier.PARTICLE], PINNED[carrier.GAUGE]),
            "joint": environment.audit(saved, poles, binding),
            "pole_inertia": poles,
            "signed_modes": signed_modes.audit(),
            "magnetic_binding": binding,
            "stress_gravity": stress_gravity.audit(saved),
        },
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="update only the environmental record")
    group.add_argument("--json", action="store_true")
    group.add_argument("--section", help="show one calculation")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        text = encode(report)
        if text != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible environmental calculation")
        target = ROOT / OUTPUT
        if args.write:
            target.write_bytes(text.encode("utf-8"))
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != text:
            raise SystemExit("Environmental record differs. Inspect before regenerating.")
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
        print("Read docs/BHSM_ENVIRONMENT.md or select --section", ", ".join(report["results"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
