"""Test orientation, spacing and magnetic response of two held Hopf profiles."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import knot_spacing

BASE = "artifacts/systems/"
OUTPUT = Path(BASE+"knot_spacing.json")
PINNED = {
    BASE+"electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    BASE+"surface_flow.json": "d34e12e0e7667645f3507f30517bbf2e186814bb0a4edfa903c69020807e5c59",
    BASE+"bubble.json": "88364bc78596e188cc50860987edd3888680a881ad9e6165d1362e6afa81a58c",
    BASE+"environment.json": "43f9b48de31dcc0d7f3808c628c131df624c2af85b58f27d969c5b0a258ed754",
}


def audit(root):
    def source(name):
        raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != PINNED[name]:
            raise ValueError("changed checkpoint input "+name)
        return json.loads(raw)

    electron, flow, bubble, environment = map(source, PINNED)
    hopf = electron["results"]["hopf"]["flat_pullback"]
    seed = flow["results"]["local"]["seed"]
    if not (bubble["checkpoint"].startswith("4f774d3b")
            and hopf["energy_times_length_over_Z_pi_squared"] == "9"
            and hopf["unit_norm"] == "1" and not hopf["finite_stationary_size_from_magnetic_energy_alone"]
            and seed["asymptotic_magnetic_dipole"] == "0"
            and not seed["regular_normal_zero_current_reproduces_seed"]
            and not bubble["physical_spin_derived"]
            and not environment["results"]["joint"]["same_physical_state_supplied"]):
        raise ValueError("incompatible comparison")
    return {
        "checkpoint": "0dcb706031012083af0dd700b400562e6826df0b",
        "baseline": bubble["baseline"], "reference_action": bubble["reference_action"],
        "inputs_sha256_lf": PINNED,
        "scope": "two held linked fields, separate local spin and material strain tests",
        "assumptions": [
            "equal fixed length on flat space with unit charge magnitude",
            "no spin-axis locking unless explicitly imposed",
            "same-hand rotations and opposite-hand reflections tested separately",
            "linear strain test requires a reversible stable material branch",
        ],
        "results": knot_spacing.audit(),
        "physical_prediction": False, "electron_knot_selected": False,
        "physical_spin_derived": False, "material_exchange_derived": False,
        "stable_spacing_derived": False, "fitted_material_data": False,
        "open": ["physical field carrying the knot and its stability",
                 "antisymmetric electronic state, support currents and host response",
                 "matched exchange, force, spacing and magnetic slope in one material"],
    }


def encode(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, ensure_ascii=False, indent=2)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true", help="replace only the knot spacing study record")
    group.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = audit(ROOT)
    if args.check or args.write:
        payload = encode(report)
        if payload != encode(audit(ROOT)):
            raise SystemExit("Non-reproducible knot spacing response")
        target = ROOT/OUTPUT
        if args.write:
            target.write_bytes(payload.encode())
            print("Wrote", OUTPUT.as_posix())
        elif not target.exists() or target.read_text(encoding="utf-8") != payload:
            raise SystemExit("Knot spacing record differs. Inspect assumptions and inputs.")
        else:
            print("Verified", OUTPUT.as_posix())
    elif args.json:
        print(encode(report), end="")
    else:
        print(report["scope"])
        print("Read docs/BHSM_KNOT_SPACING.md or use --json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
