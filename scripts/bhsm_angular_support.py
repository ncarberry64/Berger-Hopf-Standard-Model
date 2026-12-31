"""Angular motion of the spacetime differential around a fixed excitation."""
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

from bhsm.systems import axial_response, support_flux, support_formation
from bhsm.systems import support_join, support_routes, support_streams
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/axial_response.json": "40cca0f1f53fe36ac52406fa7fbf4bccbff9bdaee1c15d27d0981201875d194f",
    "artifacts/systems/parent_return.json": "46498f530c42ac165971218012577490b5d9bf0ec2c2f77a03070331fd02ecf8",
    "artifacts/systems/spikes.json": "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    "artifacts/systems/coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119"
}
OUTPUT = Path("artifacts/systems/angular_support.json")
SECTIONS = ("routes", "flux", "join", "streams", "formation", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    axial, parent, spikes, mixed, path, coupled = [load(root, key) for key in INPUTS]
    for name in list(INPUTS)[1:]:
        if not name.endswith("/spikes.json"):
            require(axial["inputs_sha256_lf"][name] == INPUTS[name], "same reference data")
    require(mixed["results"]["induction"]["normalized_electric_twist"] == [2, -2],
            "intrinsic electric orientation")
    c, r, pose, _ = axial_response.inputs(parent, mixed, path, coupled)
    data = dict(routes=support_routes.audit(axial, spikes),
                flux=support_flux.audit(axial, parent, coupled),
                join=support_join.audit(axial, parent, coupled),
                streams=support_streams.audit(c, pose, r, parent),
                formation=support_formation.audit(parent, mixed, path, coupled))
    require(all(not item["physical_prediction"] for item in data.values()), "conditional tests")
    old = axial["results"]["joint"]
    trial = data["formation"]
    required = trial["original"]["extra_required_at_same_readings"]
    require(required > max(old["disturbance_budgets"]), "fixed readings obstructed")
    data["joint"] = dict(
        interpretation="the seed constrains the pattern, the spacetime differential carries angular momentum",
        extra_seed_spin=False, original_fixed_position_lower_fraction=old["fraction_of_original_mismatch"],
        minimum_extra_at_same_readings=required, disturbance_budgets=old["disturbance_budgets"],
        changed_radius_ratio=trial["formed"]["radius_ratio"],
        inverse_local_balance_at_sampled_depths=True,
        minimum_shape_error_fraction=min(v["minimum_shape_error_fraction"]
                                         for v in trial["pulses"].values()),
        zero_trace_admissible=False, pressure_balanced=False, recovery_established=False,
        physical_prediction=False)
    return dict(checkpoint="2e49e00d450830ff491ef29c1d6d189748f5d7fd",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False,
                formal_promotion=False, physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="separate conditional tests of angular motion in the spacetime differential",
                empirical_reference=None, relative_error=None,
                open=["selection of a regular depth profile from geometry and incident flow",
                      "joint energy and pressure including changes of the parent",
                      "return of the pattern and transfer of excess energy after disturbance"])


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
        require(raw == encode(audit()), "repeat angular comparison")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "angular result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
