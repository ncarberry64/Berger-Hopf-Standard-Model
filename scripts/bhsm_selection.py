"""Selection, electric orientation and recovery of the circulating optical branch."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import circulation_moving, circulation_streams
from bhsm.systems import selection_escape, selection_modes, selection_joint, selection_rays
from bhsm.systems import selection_radial, selection_scale, selection_twist
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/circulation.json": "b0378f00388a68f9e3bbe7cd531031912a6d35eab0195f4527cb5794225196dd",
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660"
}
OUTPUT = Path("artifacts/systems/selection.json")
SECTIONS = ("escape", "radial", "twist", "modes", "rays", "coupled", "scale", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    circulation, electron = [load(root, key) for key in INPUTS]
    prior = circulation["results"]
    require(circulation["inputs_sha256_lf"]["artifacts/systems/electron.json"] ==
            INPUTS["artifacts/systems/electron.json"], "saved local coefficients")
    a = circulation_moving.Linked(electron, prior["moving"]["selected"]["power"])
    response = circulation_streams.response(a, a.lam/3)
    require(abs(a.contrast(response[-1])-prior["joint"]["charge_contrast"]) < 1.e-9 and
            abs(response[-2].bath-prior["streams"]["signed_distribution_ceiling"]) < 1.e-4 and
            abs(1.5+a.lam/3*response[1][-1]-prior["streams"]["lambda_radius_squared"]) < 1.e-12,
            "stationary profile and ray weights")
    modes = selection_modes.audit(a, response)
    pole = complex(*modes["fourfold_frequency"])
    data = dict(escape=selection_escape.audit(a, response),
                radial=selection_radial.audit(circulation, a, response),
                twist=selection_twist.audit(electron, circulation, (a, response)),
                modes=modes, coupled=selection_joint.audit(a, response, modes),
                rays=selection_rays.audit(circulation, electron, (a, response), pole),
                scale=selection_scale.audit(circulation, a, response))
    require(all(not item["physical_prediction"] and item["empirical_reference"] is None and
                item["relative_error"] is None for item in data.values()), "conditional tests")
    live = data["radial"]["strong"]
    branch = data["coupled"]["selected"]
    data["joint"] = dict(
        prior_fixed_angular_numbers=prior["moving"]["selected"]["angular_numbers"],
        stationary_contrast=prior["joint"]["charge_contrast"],
        radial_sample_minimum=live["charge_min"], distance_to_disturbed_launch=live["return_error"],
        distance_to_stationary_at_start=live["initial_distance"],
        distance_to_stationary_at_end=live["final_distance"],
        angular_growth_without_metric=modes["fourfold_frequency"][1],
        angular_growth_with_scalar_metric=branch["growth_rate"],
        fractional_growth_reduction=data["coupled"]["fraction_growth_removed"],
        ray_angular_change_coefficient=branch["first_angular"][2],
        intrinsic_electric_twist_derived=False, autonomous_selection_established=False,
        full_instability_proved=False, physical_prediction=False, empirical_reference=None,
        relative_error=None)
    return dict(checkpoint="32c92fbb43591b72aecabe2def3226dd00ebe862",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False,
                formal_promotion=False, physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="controlled perturbations of the previously inferred stationary optical source",
                empirical_reference=None, relative_error=None,
                open=["solve the vector and tensor response with the local momentum constraints",
                      "derive the contact rule from intrinsic twist instead of fixing a phase power",
                      "test nonlinear saturation and actual relaxation without resetting the rays"])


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
        require(raw == encode(audit()), "repeat selection study")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "selection result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
