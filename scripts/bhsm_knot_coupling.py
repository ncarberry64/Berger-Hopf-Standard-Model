"""Test a detached charged texture and its coupling to a responding surface."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (detached_surface, knot_current, knot_environment, knot_families, knot_inverse,
                          knot_lift, knot_return, novickis_comparison)

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"knot_coupling.json")
DRESSING = "artifacts/action_extension/BHSM_AE31_CHARGED_LEPTON_POLE_DRESSING_INVARIANT.json"
MUON = BASE+"operation_muon_family_pauli_20261215.json"
PINNED = {
    BASE+"shared_response.json": "3fc16fa9ce4ce7828f38d5bf73ca4c2806dfa602ab9d6e1304936e343677640f",
    MUON: "27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d",
    DRESSING: "fe7bbdd5b75faf78ad0c3291056b0474610d08de252c6ea9bbcf8c22e2ab5264",
    BASE+"gap_flow.json": "02fc213574750a97a4ef4660a8ed456c69350f2e2fea96e838c1304c140793f2",
    BASE+"materials.json": "33db93e739eff1099776dc79ff09edfaa685f76f6075fdcc1d7c8850fdc4683b",
    BASE+"electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
}


def audit(root):
    def source(name):
        raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != PINNED[name]:
            raise ValueError("changed checkpoint input "+name)
        return json.loads(raw)

    shared, muon, invariant = source(BASE+"shared_response.json"), source(MUON), source(DRESSING)
    gap = source(BASE+"gap_flow.json")
    materials, electron = source(BASE+"materials.json"), source(BASE+"electron.json")
    hopf = electron["results"]["hopf"]["flat_pullback"]
    if not (gap["checkpoint"].startswith("e65d04a1")
            and materials["reference_action"] == gap["reference_action"] == electron["reference_action"]
            and not gap["carbon_state_derived"] and not gap["electron_knot_selected"]
            and not materials["material_exchange_derived"] and hopf["unit_norm"] == "1"
            and not hopf["finite_stationary_size_from_magnetic_energy_alone"]):
        raise ValueError("incompatible comparison")
    current = knot_current.audit()
    return {
        "checkpoint": "ecc4b27f26f573d267bf2b6891cd77cfffb233b0",
        "baseline": gap["baseline"], "reference_action": gap["reference_action"],
        "inputs_sha256_lf": PINNED,
        "scope": "detached texture, Dirac charge current and surface response",
        "results": {
            "saved_lift": knot_lift.audit(),
            "inverse": knot_inverse.audit(materials),
            "source": current,
            "families": knot_families.audit(electron["results"]["families"], shared["results"],
                                             muon, invariant, current),
            "return": knot_return.audit(),
            "interface": detached_surface.audit(gap),
            "environment": knot_environment.audit(materials, gap),
            "external_comparison": novickis_comparison.audit(),
        },
        "physical_prediction": False, "reference_action_fitted": False,
        "charge_from_linking_derived": False, "detachment_dynamics_derived": False,
        "stable_detached_state_derived": False, "material_exchange_derived": False,
        "full_parent_solution": False,
        "open": ["formation and release of the excitation with total topology and charge accounted for",
                 "responsive host, nonconstant spin exterior, normalized upper and lower equations",
                 "position and stability including a physical support condition",
                 "direct comparison with resolved two-direction surface and local moment data"],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="replace only the knot coupling record")
    group.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible coupling comparison")
        target = ROOT/OUTPUT
        if args.write:
            target.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("Coupling record differs. Inspect assumptions and inputs.")
        else:
            print("Verified", OUTPUT.as_posix())
    elif args.json:
        print(encode(report), end="")
    else:
        print(report["scope"])
        print("Read docs/BHSM_KNOT_COUPLING.md or use --json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
