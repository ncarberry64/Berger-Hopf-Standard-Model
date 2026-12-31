"""Trace the work and pressure following two disturbances of the oriented state."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import return_contact, return_material, return_radial, return_shear
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    "artifacts/systems/coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119",
}
OUTPUT = Path("artifacts/systems/parent_return.json")
SECTIONS = ("contact", "radial", "shear", "material", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    mixed, path, coupled = [load(root, key) for key in INPUTS]
    key = "artifacts/systems/slice_path.json"
    require(coupled["inputs_sha256_lf"][key] == INPUTS[key], "same intrinsic scale")
    old = mixed["results"]["induction"]
    require(not old["localized"] and not old["exact_full_return_possible"]
            and old["normalized_electric_twist"] == [2, -2], "same intrinsic orientation")
    data = dict(shear=return_shear.audit(mixed), radial=return_radial.audit(mixed, path),
                material=return_material.audit(mixed), contact=return_contact.audit(mixed, path, coupled))
    require(all(not part["physical_prediction"] for part in data.values()), "study scope")
    require(not data["radial"]["prior_rotation_matches"] and
            not data["material"]["smooth"]["smooth_material_equation_satisfied"]
            and not data["shear"]["permanent_absorption_demonstrated"], "distinct histories")
    pulse = data["contact"]["pulses"]["out"]
    data["joint"] = dict(
        separate_comparisons=True, pulse_profile="opposite equal-energy cos(x)^32 impulses",
        net_outward_fraction_at_two_times=[
            [pulse["samples"][label]["time"], pulse["samples"][label]["signed_outward_transfer"]]
            for label in ("outward", "return")],
        minimum_sampled_rotation_error_fraction=pulse["least_sampled_error_fraction"],
        finite_mode_inner_twist_preserved=True,
        mean_pressure_gap_above=pulse["continuous"]["mean_axial_excess_above"],
        sustained_recovery_established=False, physical_prediction=False)
    return dict(checkpoint="ba7e437d892a5b53979f5b85b23295993ec15a4f",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False,
                formal_promotion=False, physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="pressure, work, return and handedness in distinct retained sectors",
                empirical_reference=None, relative_error=None,
                open=["localized occupied state with normal dynamics and regular material reaction",
                      "shared metric, gauge and material solution under the same constraints",
                      "physical recipient of disturbance energy and directional stress"])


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
        require(raw == encode(audit()), "repeat return comparison")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "parent return result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
