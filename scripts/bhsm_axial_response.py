"""Odd axial induction and pressure on the retained parent branch."""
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

from bhsm.systems import axial_energy, axial_material, axial_response, axial_tensor
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/depth_response.json": "c94113cbbe5aeb21778c0f78120ddb598adc378e1b17b6fd7b7f92829fb4e546",
    "artifacts/systems/parent_return.json": "46498f530c42ac165971218012577490b5d9bf0ec2c2f77a03070331fd02ecf8",
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    "artifacts/systems/coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119",
}
OUTPUT = Path("artifacts/systems/axial_response.json")
SECTIONS = ("energy", "tensor", "material", "geometry", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    depth, parent, mixed, path, coupled = [load(root, key) for key in INPUTS]
    require(depth["inputs_sha256_lf"] == dict(list(INPUTS.items())[1:]), "same reference history")
    require(mixed["results"]["induction"]["normalized_electric_twist"] == [2, -2],
            "intrinsic orientation")
    data = dict(energy=axial_energy.audit(depth, parent, coupled),
                tensor=axial_tensor.audit(depth, parent, coupled),
                material=axial_material.audit(depth, parent, mixed, path, coupled),
                geometry=axial_response.audit(parent, mixed, path, coupled))
    require(all(not item["physical_prediction"] for item in data.values()), "conditional comparisons")
    t = data["geometry"]
    direct = t["projected"]
    launches = direct["launches"]
    m, a, variance, floor = t["shift"]["test_moment_gradient_variance_and_bound"]
    limit = ((4*a+2*variance)*max(t["budget_rH"]))**.5
    require(m-limit > .0098, "minimum opposing moment at fixed positions")
    data["joint"] = dict(
        projected_background=t["energy_rH"], disturbance_budgets=t["budget_rH"],
        minimum_extra_fixed_positions=floor,
        opposing_moment_at_fixed_positions=round(m-limit, 10),
        fraction_of_original_mismatch=round((m-limit)/m, 8),
        adjusted_background_increment=t["shift"]["price_after_adjustment"],
        tilt_to_axial_peak_ratio=launches["tilt"]["peak_absolute"]["common_axial"],
        axial_to_tensor_peak_ratio=launches["axial"]["peak_absolute"]["geometry"],
        axial_to_tensor_final_ratio=launches["axial"]["final"]["geometry"],
        required_drive=abs(direct["inverse"]["both_poles"]["necessary_drive"]),
        available_drive_below=direct["limits"]["first_neutral_drive_below"],
        hand_preserved_in_sector=True, reflection_even_source_can_drive_odd_field=False,
        recovery_established=False, physical_prediction=False)
    return dict(checkpoint="b6750f840c80a2485ba75f270c8dd3db23a68e53",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False,
                formal_promotion=False, physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="projected linear odd response and separate necessary pressure and occupation tests",
                empirical_reference=None, relative_error=None,
                open=["regular common preparation and local angular momentum support at the saved energy",
                      "source of reflection asymmetry in the same constrained moving parent",
                      "local charge, material and metric response with a sustained energy recipient"])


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
        require(raw == encode(audit()), "repeat axial comparison")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "axial response result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
