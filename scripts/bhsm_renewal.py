"""Formation and renewal of the differential around one fixed seed."""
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

from bhsm.systems import renewal_routes, renewal_stress, renewal_transfer
from bhsm.systems import renewal_profile, renewal_launch
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/angular_support.json": "aad1a43b76c913a2f27c127f17f85cddaf831c6a138888986f4b55615dd0f8a5",
    "artifacts/systems/parent_return.json": "46498f530c42ac165971218012577490b5d9bf0ec2c2f77a03070331fd02ecf8",
    "artifacts/systems/spikes.json": "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    "artifacts/systems/coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119"
}
OUTPUT = Path("artifacts/systems/renewal.json")
SECTIONS = ("routes", "stress", "transfer", "profile", "launch", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    support, parent, spikes, mixed, path, coupled = [load(root, key) for key in INPUTS]
    require(all(support["inputs_sha256_lf"][name] == val for name, val in list(INPUTS.items())[1:]),
            "saved seed and contact")
    require(mixed["results"]["induction"]["normalized_electric_twist"] == [2, -2]
            and not support["results"]["joint"]["extra_seed_spin"], "same orientation")
    args = support, parent, mixed, path, coupled
    profile, base, refined = renewal_profile.audit(*args)
    data = dict(routes=renewal_routes.audit(support, spikes),
                stress=renewal_stress.audit(*args), transfer=renewal_transfer.audit(*args),
                profile=profile, launch=renewal_launch.audit(base, refined, support))
    require(all(not item["physical_prediction"] for item in data.values()), "conditional tests")
    b = profile["refined"]
    trial = data["launch"]["trials"][-1]["profiles"][0]
    data["joint"] = dict(
        open_strip_local_return=data["routes"]["local_field_returns"],
        carrier_power=profile["exponents"]["carrier"], effective_radius_ratio=b["radius_ratio"],
        peak_axial_extension=b["axial_extension"], mean_axial_gap=b["integrated_pressure_gap"],
        residual=b["integrated_balance_error"], shape_and_contact_energy=b["sum_energy"],
        example_squeeze=trial["squeeze"], required_material_acceleration=trial["required_material_acceleration"],
        actual_incremental_force=trial["available_incremental_force"],
        intrinsic_twist_held=True, additional_seed_spin=False, original_input_trace_obstruction_removed=True,
        smooth_material=False, instantaneous_pressure_balanced=False,
        leading_incremental_pole_force_removed=True, passive_material_direction_compatible=False,
        electron_recovery_established=False, physical_prediction=False)
    return dict(checkpoint="cdb8f9e8c21fe78dc33c96ab1ea317744324064a",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False, formal_promotion=False,
                physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="conditional flow formation, mean pressure and initial recovery tests",
                empirical_reference=None, relative_error=None,
                open=["regular parent with independent radial transport and all constraint forces",
                      "response to the rotating planar pressure and the local material load",
                      "common energy and momentum budget including any outgoing and returning channels"])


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
        require(raw == encode(audit()), "repeat renewal study")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "renewal result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
