"""Replay the finite moving surface checkpoint following bcdd8296."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import finite_balance, finite_link, finite_pressure, finite_state, finite_transport

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"finite_surface.json")
PINNED = {
    "flow_support": "4cf53efb92cb744b027108402a4b251572df9a7cf274035b67ec443e0851493e",
    "knot_response": "84da4015913edc6806d16cb0d03538b51c55c2220c9730c5349aa5c62da185a6",
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
}


def audit(root):
    inputs = []
    for key, digest in PINNED.items():
        raw = (root/(BASE+key+".json")).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != digest:
            raise ValueError("changed checkpoint input "+key)
        inputs.append(json.loads(raw))
    prior, knot, electron = inputs
    state = finite_state.audit(*inputs)
    transport = finite_transport.audit(*inputs)
    return {
        "checkpoint": "bcdd8296bf25623f1cbd67c31fd7d3adb3c1f0da",
        "baseline": prior["baseline"], "reference_action": prior["reference_action"],
        "inputs_sha256_lf": {BASE+k+".json": v for k, v in PINNED.items()},
        "scope": "Conditional moving surface comparisons, analytic bounds pending independent review",
        "results": {"screened": state, "transport": transport,
                    "return": finite_balance.audit(prior, electron, state, transport),
                    "pressure": finite_pressure.audit(*inputs), "link": finite_link.audit(*inputs)},
        "parent_solved": False, "localized_electron_derived": False,
        "formal_promotion": False, "physical_prediction": False,
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true", help="replace only the finite surface study")
    mode.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible finite surface study")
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
        print("Read docs/BHSM_FINITE_SURFACE.md or use --json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
