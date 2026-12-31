"""Persistent spacetime differential and joint spin and charge tests."""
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

from bhsm.systems import axial_response, renewal_profile, differential_charge, differential_lag
from bhsm.systems import differential_link, differential_material, differential_spin, differential_wave
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/renewal.json": "8fa7310f00eff78d330cb45318ba1f0d7c3cbee363971720bcecf21498282994",
    "artifacts/systems/parent_return.json": "46498f530c42ac165971218012577490b5d9bf0ec2c2f77a03070331fd02ecf8",
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    "artifacts/systems/coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119"
}
OUTPUT = Path("artifacts/systems/differential.json")
SECTIONS = ("spin", "charge", "link", "material", "lag", "wave", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    renewal, parent, mixed, path, coupled = [load(root, key) for key in INPUTS]
    require(all(renewal["inputs_sha256_lf"][k] == v for k, v in list(INPUTS.items())[1:]),
            "same stationary inputs")
    require(mixed["results"]["induction"]["normalized_electric_twist"] == [2, -2] and
            not renewal["results"]["joint"]["additional_seed_spin"], "same intrinsic orientation")
    c, r, _, _ = axial_response.inputs(parent, mixed, path, coupled)
    base, fine = renewal_profile.form(c, r), renewal_profile.form(c, r, n=40, order=288, shapes=28)
    for sol, name in ((base, "base"), (fine, "refined")):
        old = renewal["results"]["profile"][name]
        fresh = renewal_profile.summary(sol)
        require(all(abs(fresh[k]-v) < 1.e-8 for k, v in old.items()), "stationary coefficients")
    data = dict(spin=differential_spin.audit(renewal, fine),
                charge=differential_charge.audit(renewal, fine),
                link=differential_link.audit(renewal, fine, base),
                material=differential_material.audit(renewal, fine),
                lag=differential_lag.audit(renewal, fine, base),
                wave=differential_wave.audit(renewal, fine, base))
    require(all(not item["physical_prediction"] for item in data.values()), "conditional tests")
    runs = data["wave"]["histories"]
    data["joint"] = dict(
        stationary_mismatch_compatible_with_unforced_wave_motion=True,
        material_held_during_wave_tests=True, smooth_static_support_derived=False,
        frame_lift_2pi_4pi=data["spin"]["frame"]["frame_lift_2pi_4pi"],
        whole_pair_charge=data["charge"]["original_total_charge"],
        global_pair_2pi_sign=data["link"]["branches"]["inside"]["rotation_2pi"],
        possible_local_characters=data["link"]["branches"],
        conditional_flux_cost=data["link"]["readout"]["conditional_minimum_radial_energy"],
        assigned_spin_and_charge_inputs=True,
        histories=len(runs), turns_each=4,
        minimum_sampled_singular=min(d["sampled_minimum_frame_singular"] for d in runs.values()),
        final_shape_error_fraction_range=[min(d["final_relative_shape_error"] for d in runs.values()),
                                          max(d["final_relative_shape_error"] for d in runs.values())],
        spin_half_selected_by_flow=False, localized_charge_derived=False, dynamic_recovery=False,
        physical_prediction=False)
    return dict(checkpoint="9039c4825c6e49e95e892b4eb18aa9c5f2694cb5",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False, formal_promotion=False,
                physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="conditional axial differential, spin and charge enclosure tests",
                empirical_reference=None, relative_error=None,
                open=["physical selection of a local odd state and sign of the charge",
                      "Gauss field and compensating current from one localized evolution",
                      "regular material, full parent momentum balance and recovery"])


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
        require(raw == encode(audit()), "repeat differential study")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "differential result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
