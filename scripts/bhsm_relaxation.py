"""Relative pressure and forward reaction around a child on the BHSM parent."""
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

from bhsm.systems import axial_response, renewal_profile, relaxation_motion
from bhsm.systems import relaxation_spin, relaxation_tip, relaxation_transverse
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/localization.json": "3d9044d69adf3e712801f749648209a23fc7da933ad02a80b37701c7ccbeb090",
    "artifacts/systems/differential.json": "0db1db323307e61506b0b8b4882bd6eabc9c539b7a22eee2754c2d4020cc36b8",
    "artifacts/systems/renewal.json": "8fa7310f00eff78d330cb45318ba1f0d7c3cbee363971720bcecf21498282994",
    "artifacts/systems/parent_return.json": "46498f530c42ac165971218012577490b5d9bf0ec2c2f77a03070331fd02ecf8",
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    "artifacts/systems/coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119"
}
OUTPUT = Path("artifacts/systems/relaxation.json")
SECTIONS = ("spin", "pressure", "transverse", "motion", "tip", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    localization, diff, renewal, parent, mixed, path, coupled = [load(root, key) for key in INPUTS]
    require(localization["inputs_sha256_lf"] == dict(list(INPUTS.items())[1:]) and
            diff["inputs_sha256_lf"] == dict(list(INPUTS.items())[2:]),
            "same stationary inputs")
    require(mixed["results"]["induction"]["normalized_electric_twist"] == [2, -2] and
            not renewal["results"]["joint"]["additional_seed_spin"], "same intrinsic orientation")
    c, r, _, _ = axial_response.inputs(parent, mixed, path, coupled)
    fine = renewal_profile.form(c, r, n=40, order=288, shapes=28)
    old = renewal["results"]["profile"]["refined"]
    fresh = renewal_profile.summary(fine)
    require(all(abs(fresh[k]-v) < 1.e-8 for k, v in old.items()), "stationary coefficients")
    pressure, motion = relaxation_motion.audit(localization, fine)
    data = dict(pressure=pressure, motion=motion, spin=relaxation_spin.audit(localization, fine),
                tip=relaxation_tip.audit(localization, fine),
                transverse=relaxation_transverse.audit(localization, fine))
    require(all(not item["physical_prediction"] for item in data.values()), "conditional tests")
    rows = motion["runs"]
    history = motion["separated"]
    data["joint"] = dict(
        pressure_balance_at_launch_only=True, pressure_jump_is_inferred=True,
        lower_separation_saving_if_child_held=data["spin"]["separation_saving_lower"],
        perturbed_width_energy_ratio=motion["return_range"],
        midpoint_contrast=rows["apart"]["dense_midpoint"],
        midpoint_added_spin=history["added_spin"][16],
        midpoint_added_orbit=history["added_orbit"][16],
        peak_from_overlap=rows["together"]["contrast_peak"],
        old_held_midpoint=localization["results"]["joint"]["midpoint_apart"],
        returned_contrast=rows["apart"]["last"],
        alternative_local_tip_power=data["tip"]["angle_power"],
        charge_and_spin_assigned=True, charge_retention_demonstrated=False,
        full_relaxation_derived=False, physical_prediction=False)
    return dict(checkpoint="99e49a6c2a83e324124ed8da65d7bc05f255e865",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False, formal_promotion=False,
                physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="conditional relative pressure and forward response on folded depth",
                empirical_reference=None, relative_error=None,
                open=["obtain ambient traction and binding from the same responding parent",
                      "match a globally regular geometry with the local pressure test",
                      "localized charge retention and transfer of excess energy beyond the child"])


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
        require(raw == encode(audit()), "repeat relaxation study")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "relaxation result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
