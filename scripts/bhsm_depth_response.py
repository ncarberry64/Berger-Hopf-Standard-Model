"""Charge motion, pressure work and recovery on the parent depth interval."""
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

from bhsm.systems import depth_domain, depth_evolution, depth_force
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/parent_return.json": "46498f530c42ac165971218012577490b5d9bf0ec2c2f77a03070331fd02ecf8",
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    "artifacts/systems/coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119",
}
OUTPUT = Path("artifacts/systems/depth_response.json")
SECTIONS = ("domain", "transport", "force", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    parent, mixed, path, coupled = [load(root, key) for key in INPUTS]
    require(parent["inputs_sha256_lf"] == dict(list(INPUTS.items())[1:]), "same reference history")
    require(mixed["results"]["induction"]["normalized_electric_twist"] == [2, -2],
            "intrinsic orientation")
    data = dict(domain=depth_domain.audit(parent, coupled),
                force=depth_force.audit(parent, mixed, path, coupled),
                transport=depth_evolution.audit(parent))
    require(all(not item["physical_prediction"] for item in data.values()), "conditional comparison")
    t = data["transport"]
    z = t["histories"]["shift_plus"]["samples_from_reference"]
    data["joint"] = dict(
        average_gap_terms=t["mean_gap_terms"], middle_weighted_gap=t["background"]["shear"],
        charge_and_flux_changes_at_half_trip=[z["north"][32], z["crossing"][32]],
        radial_level_separation_above=t["continuous"]["out"]["separation_above"],
        conditional_inner_electric_twist_retained=True, energy_rH=t["energy_rH"],
        old_energy_rH=t["prior_rH"], polar_correction_fraction_at_most=t["maximum_coulomb_fraction"],
        original_state_continued=False, local_balance_established=False, physical_prediction=False)
    return dict(checkpoint="c4f94f880246ad4ee07ba655363922286f700b7f",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False,
                formal_promotion=False, physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="conditional charged transport and independent pressure tests through depth",
                empirical_reference=None, relative_error=None,
                open=["derive the physical occupied state and its depth coupling at the available energy",
                      "satisfy distributed angular, normal, material and gauge equations together",
                      "identify the response that accepts the excess while restoring local contact"])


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
        require(raw == encode(audit()), "repeat depth comparison")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "depth response result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
