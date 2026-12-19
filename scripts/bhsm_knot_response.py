"""One responding environment across three existing charged-lepton slots."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (electric_contact, family_caps, family_concavity, family_magnetic, joint_caps,
                          knot_binding, knot_formation, knot_stability, parent_support)

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"knot_response.json")
OP = "operation_muon_family_pauli_20261215"
PINNED = {
    "surface_flow": "d34e12e0e7667645f3507f30517bbf2e186814bb0a4edfa903c69020807e5c59",
    "knot_coupling": "8124e6b2642abb29d17aa9cbc034c7cac0443b5a6e8b5f745bc59a2db93125dd",
    "electron": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "bubble": "88364bc78596e188cc50860987edd3888680a881ad9e6165d1362e6afa81a58c",
    "coupled": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119",
    "state_response": "39ef60cd030a01fd0b13f1763b8a6b3ba16f39a1343e15354125da03a56b4759",
    "shared_response": "3fc16fa9ce4ce7828f38d5bf73ca4c2806dfa602ab9d6e1304936e343677640f",
    OP: "27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d",
}


def inputs(root):
    records = {}
    for key, digest in PINNED.items():
        raw = (root/(BASE+key+".json")).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != digest:
            raise ValueError("changed checkpoint input "+key)
        obj = json.loads(raw)
        if key != OP and (obj.get("reference_action", obj.get("action")) != "BHSM-AE-4.0.0"
                          or obj["baseline"] != "bhsm-systems-2026-12-15"):
            raise ValueError("incompatible reference "+key)
        records[key] = obj
    return records


def audit(root):
    data = inputs(root)
    electron, op, prior = data["electron"], data[OP], data["knot_coupling"]
    caps = family_caps.audit(electron, data["bubble"], data["coupled"])
    joint = joint_caps.audit(electron, data["coupled"], caps)
    orientation = knot_stability.audit(prior)
    contact = electric_contact.audit(op, prior, orientation)
    magnetic = family_magnetic.audit(electron, op)
    saved = data["shared_response"]["results"]["mass_magnetic"]
    for slope, bounds in zip(magnetic["d_C2_d_X_Y"][1], saved["muon_C2_row_bounds"], strict=True):
        if not Q(bounds[0]) < Q(slope) < Q(bounds[1]):
            raise ValueError("outside saved magnetic interval")
    if (abs(Q(magnetic["d_C2_d_X_Y"][1][1])
            -Q(prior["results"]["families"]["C2_mu_slope_fixed_mass_invariant"])) > Q("1e-9")
            or prior["stable_detached_state_derived"] or prior["full_parent_solution"]):
        raise ValueError("unexpected knot input")
    return {
        "checkpoint": "1bc00188e7ca9a1ea0add6b3e0fcf7ece54480ca",
        "baseline": prior["baseline"], "reference_action": prior["reference_action"],
        "inputs_sha256_lf": {BASE+k+".json": v for k, v in PINNED.items()},
        "scope": "common charged state and responding environment, distinct controlled reductions",
        "results": {
            "separate_caps": caps, "joint_caps": joint,
            "parent_support": parent_support.audit(data["surface_flow"], caps, joint),
            "formation": knot_formation.audit(data["surface_flow"], data["bubble"],
                                               electron["results"]["families"]),
            "localized_binding": knot_binding.audit(electron, op, prior, data["state_response"]),
            "orientation": orientation, "electric_contact": contact,
            "magnetic": magnetic,
            "mass": family_concavity.audit(electron, op),
        },
        "persistent_electric_contact": True, "fixed_cap_linear_response": True, "stable_detached_knot_derived": False,
        "pressure_closed": False, "charged_poles_derived": False,
        "intrinsic_transverse_vertex_derived": False, "physical_prediction": False,
        "reference_action_fitted": False, "formal_promotion": False,
        "open": ["responsive material distribution, smooth tips and pressure balance",
                 "local spatial binding and orientation stiffness in the same normalized state",
                 "dressed family poles and soft current from that state with the same photon"],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true", help="replace only the response study")
    mode.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible family response")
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
        print("Read docs/BHSM_KNOT_RESPONSE.md or use --json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
