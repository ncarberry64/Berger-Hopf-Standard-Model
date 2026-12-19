"""Test sustained support with continuing electric contact after 77bd7987."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import flow_normal, flow_pressure, flow_scale, flow_torque, flow_winding

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"flow_support.json")
CHECKPOINT_DIGEST = "5a92e3466d9800f3a4fa23acabe279911a8e1dc3bbe93bb08069f1bc46fee4f7"
PINNED = {
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "bubble": "88364bc78596e188cc50860987edd3888680a881ad9e6165d1362e6afa81a58c",
    "surface_flow": "d34e12e0e7667645f3507f30517bbf2e186814bb0a4edfa903c69020807e5c59",
    "knot_response": "84da4015913edc6806d16cb0d03538b51c55c2220c9730c5349aa5c62da185a6"
}


def inputs(root):
    records = {}
    for key, digest in PINNED.items():
        raw = (root/(BASE+key+".json")).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != digest:
            raise ValueError("changed checkpoint input "+key)
        obj = json.loads(raw)
        if (obj.get("reference_action", obj.get("action")) != "BHSM-AE-4.0.0"
                or obj["baseline"] != "bhsm-systems-2026-12-15"):
            raise ValueError("incompatible reference "+key)
        if key == "knot_response":
            # Only the two time directions of the same launch charge changed.
            cap = b'"northern_charge_over_q": "-0.1886280807"'
            previous = raw.replace(cap, cap.replace(b"1886280807", b"3772561614"))
            if raw.count(cap) != 2 or sha256(previous).hexdigest() != CHECKPOINT_DIGEST:
                raise ValueError("changes beyond the cap correction")
        records[key] = obj
    return records


def audit(root):
    data = inputs(root)
    prior, electron = data["knot_response"], data["electron"]
    return {
        "checkpoint": "77bd7987566f1efb69b3490dbbabf191cf16d140",
        "baseline": prior["baseline"], "reference_action": prior["reference_action"],
        "original_knot_response_sha256_lf": CHECKPOINT_DIGEST,
        "input_correction": "northern charge for the forward and reverse launch, factor 1/2",
        "inputs_sha256_lf": {BASE+k+".json": v for k, v in PINNED.items()},
        "scope": "Parent differential, contact and support in distinct conditional reductions",
        "results": {
            "local_scale": flow_scale.audit(prior),
            "held_magnetic_torque": flow_torque.audit(prior, data["surface_flow"]),
            "normal_spread": flow_normal.audit(prior),
            "pole_pressure": flow_pressure.audit(prior, electron),
            "winding": flow_winding.audit(prior, electron, data["bubble"]),
        },
        "electric_contact_retained": True, "same_state_across_reductions": False,
        "stable_electron_knot_derived": False, "pressure_closed": False,
        "physical_prediction": False, "reference_action_fitted": False, "formal_promotion": False,
        "open": ["local current conservation and retention of winding on a finite moving surface",
                 "shared normal carrier, return current, angular recoil and stress from one state",
                 "coupled shape stability with both enclosures and regular pole data"],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true", help="replace only the flow study")
    mode.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible flow study")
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
        print("Read docs/BHSM_FLOW_SUPPORT.md or use --json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
