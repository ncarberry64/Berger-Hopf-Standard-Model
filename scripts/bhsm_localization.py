"""Independent angular and depth localization on the saved BHSM parent."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import os

# Stable small-matrix reductions across runs.
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import axial_response, renewal_profile, localization_field, localization_energy
from bhsm.systems import localization_motion, localization_spin, localization_tip
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/differential.json": "0db1db323307e61506b0b8b4882bd6eabc9c539b7a22eee2754c2d4020cc36b8",
    "artifacts/systems/renewal.json": "8fa7310f00eff78d330cb45318ba1f0d7c3cbee363971720bcecf21498282994",
    "artifacts/systems/parent_return.json": "46498f530c42ac165971218012577490b5d9bf0ec2c2f77a03070331fd02ecf8",
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    "artifacts/systems/coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119"
}
OUTPUT = Path("artifacts/systems/localization.json")
SECTIONS = ("spin", "energy", "field", "motion", "tip", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    diff, renewal, parent, mixed, path, coupled = [load(root, key) for key in INPUTS]
    require(diff["inputs_sha256_lf"] == dict(list(INPUTS.items())[1:]),
            "same stationary inputs")
    require(mixed["results"]["induction"]["normalized_electric_twist"] == [2, -2] and
            not renewal["results"]["joint"]["additional_seed_spin"], "same intrinsic orientation")
    c, r, _, _ = axial_response.inputs(parent, mixed, path, coupled)
    fine = renewal_profile.form(c, r, n=40, order=288, shapes=28)
    old = renewal["results"]["profile"]["refined"]
    fresh = renewal_profile.summary(fine)
    require(all(abs(fresh[k]-v) < 1.e-8 for k, v in old.items()), "stationary coefficients")
    data = dict(field=localization_field.audit(diff, fine),
                spin=localization_spin.audit(diff, fine),
                tip=localization_tip.audit(diff, fine),
                energy=localization_energy.audit(diff, fine),
                motion=localization_motion.audit(diff, fine))
    require(all(not item["physical_prediction"] for item in data.values()), "conditional tests")
    runs = data["motion"]["runs"]
    a, b = (runs[key]["resolved"] for key in ("together", "apart"))
    case = b["series"]
    data["joint"] = dict(
        angular_launch_charge=data["field"]["inner_charge"],
        overall_charge=data["field"]["total_charge"],
        input_single_turn_sign=data["spin"]["single_full_turn"],
        spin_and_charge_assigned=True, angular_collar_to_budget=data["field"]["collar_to_budget"],
        separated_launch_to_budget=data["field"]["packet_to_budget"],
        depth_ceiling_frozen_signs=data["energy"]["frozen_with_overlap"]["collar_contrast_upper"],
        peak_sampled_together=a["tv_peak"], together_ceiling=a["whole_interval_ceiling"],
        midpoint_apart=b["midpoint_fine_tv"], midpoint_ceiling=b["midpoint_ceiling"],
        midpoint_added_spin=case["added_spin"][16], midpoint_added_orbit=case["added_orbit"][16],
        returned_contrast=b["tv_end"], returned_charge_cosine=case["charge_cosine"][-1],
        projected_angular_exchange_only=True, tip_balance_restored=False,
        persistent_isolation_derived=False, physical_prediction=False)
    return dict(checkpoint="cd54cfdfd4f613dd857123a2953e88d703ffbd01",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False, formal_promotion=False,
                physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="conditional independent localization on a shared parent",
                empirical_reference=None, relative_error=None,
                open=["physical choice of reference, signed sector and binding work",
                      "independent depth transport with induced transverse fields and moving material",
                      "local charge retention, tip pressure and nonlinear recovery"])


def encode(data):
    return (json.dumps(data, allow_nan=False, indent=2, sort_keys=True)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    parser.add_argument("--section", choices=SECTIONS)
    args = parser.parse_args()
    data = audit()
    if args.check or args.write:
        raw = encode(data)
        require(raw == encode(audit()), "repeat localization study")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "localization result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
