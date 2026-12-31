"""Current and pressure in a moving child and its compensating environment."""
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

from bhsm.systems import axial_response, renewal_profile, circulation_material
from bhsm.systems import circulation_moving, circulation_shift, circulation_wave
from bhsm.systems import circulation_streams, circulation_stress
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/binding.json": "2b09cd4bd640b104280208de1e8384333248f70a465b20085b17c8b323a63130",
    "artifacts/systems/angular_support.json": "aad1a43b76c913a2f27c127f17f85cddaf831c6a138888986f4b55615dd0f8a5",
    "artifacts/systems/relaxation.json": "b034c2f88d95ea85a6f66c7e6e3e7708b3712865b583df795f633473964518c7",
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "artifacts/systems/spikes.json": "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
    "artifacts/systems/localization.json": "3d9044d69adf3e712801f749648209a23fc7da933ad02a80b37701c7ccbeb090",
    "artifacts/systems/differential.json": "0db1db323307e61506b0b8b4882bd6eabc9c539b7a22eee2754c2d4020cc36b8",
    "artifacts/systems/renewal.json": "8fa7310f00eff78d330cb45318ba1f0d7c3cbee363971720bcecf21498282994",
    "artifacts/systems/parent_return.json": "46498f530c42ac165971218012577490b5d9bf0ec2c2f77a03070331fd02ecf8",
    "artifacts/systems/mixed_flow.json": "d8a0648ae0d15aa8f071d6908ba6971c7d7c3001475eb68a309cf0248c29f25e",
    "artifacts/systems/slice_path.json": "c0032f52677271fba63bc9b7a210883657849815773babe391c57f365144a3a0",
    "artifacts/systems/coupled.json": "19a4be8ef2fd3072176ad180d400503dcb8fdf15ae67e6dab4b606e9727eb119"
}
OUTPUT = Path("artifacts/systems/circulation.json")
SECTIONS = ("moving", "stress", "streams", "material", "shift", "wave", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    datasets = [load(root, key) for key in INPUTS]
    binding, angular, relaxation, electron, spikes, localization, diff, renewal, parent, mixed, path, coupled = datasets
    require(binding["inputs_sha256_lf"] == dict(list(INPUTS.items())[2:]) and
            relaxation["inputs_sha256_lf"] == dict(list(INPUTS.items())[5:]),
            "same stationary inputs")
    require(mixed["results"]["induction"]["normalized_electric_twist"] == [2, -2] and
            not renewal["results"]["joint"]["additional_seed_spin"], "same intrinsic orientation")
    c, r, _, _ = axial_response.inputs(parent, mixed, path, coupled)
    fine = renewal_profile.form(c, r, n=40, order=288, shapes=28)
    old = renewal["results"]["profile"]["refined"]
    fresh = renewal_profile.summary(fine)
    require(all(abs(fresh[k]-v) < 1.e-8 for k, v in old.items()), "stationary coefficients")
    moving = circulation_moving.audit(electron, binding)
    a = circulation_moving.Linked(electron, moving["first_above_95"])
    c, eigen, _ = a.solve()
    data = dict(moving=moving, stress=circulation_stress.audit(a, c, eigen, moving),
                streams=circulation_streams.audit(a, angular),
                shift=circulation_shift.audit(binding, electron),
                material=circulation_material.audit(binding, relaxation, fine),
                wave=circulation_wave.audit(electron, binding, mixed))
    require(all(not item["physical_prediction"] and item["empirical_reference"] is None and
                item["relative_error"] is None for item in data.values()), "conditional tests")
    pair, streams = moving["selected"], data["streams"]
    require(abs(pair["contrast"]-streams["contrast"]) < 1.e-8 and
            abs(pair["hopf_current"]/binding["results"]["contact"]["required_circulating_current"]
                -pair["potential_ratio_to_old"]) < 1.e-10, "common current scale")
    data["joint"] = dict(
        charge_contrast=pair["contrast"], free_contrast=pair["free_contrast"],
        hopf_current=pair["hopf_current"], old_threshold_fraction=pair["potential_ratio_to_old"],
        matter_and_field_energy=pair["pair_energy"], inferred_mean_parent_energy=streams["mean_parent_energy"],
        inferred_lambda_radius_squared=streams["lambda_radius_squared"],
        inferred_parent_population_floor=streams["minimum_population_bound"],
        self_sourced_common_field=True, inferred_stationary_pressure_and_momentum=True,
        spatial_rest_retained=False, selection_and_recovery_derived=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
    return dict(checkpoint="c04a39e6f17e27cdf021e032191480174357c0cc",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False, formal_promotion=False,
                physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="circulating optical charge pair with inferred parent stress and separate controls",
                empirical_reference=None, relative_error=None,
                open=["select the circulating sector and stream populations from the same parent",
                      "supply the absolute energy and gravitational coefficients and neutral dynamics",
                      "release the symmetry and check electric contact, angular transfer and stability"])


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
        require(raw == encode(audit()), "repeat circulation study")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "circulation result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
