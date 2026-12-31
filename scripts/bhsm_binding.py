"""Does the intrinsic contact restrict spreading during pressure redistribution?"""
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

from bhsm.systems import axial_response, renewal_profile, binding_paths, binding_twist
from bhsm.systems import binding_spectrum, binding_contact, binding_feedback, binding_cuts, binding_clock
from bhsm.systems.gap_metric import require

INPUTS = {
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
OUTPUT = Path("artifacts/systems/binding.json")
SECTIONS = ("paths", "twist", "spectrum", "contact", "cuts", "feedback", "clock", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def audit(root=ROOT):
    relaxation, electron, spikes, localization, diff, renewal, parent, mixed, path, coupled = [
        load(root, key) for key in INPUTS]
    require(relaxation["inputs_sha256_lf"] == dict(list(INPUTS.items())[3:]) and
            localization["inputs_sha256_lf"] == dict(list(INPUTS.items())[4:]) and
            diff["inputs_sha256_lf"] == dict(list(INPUTS.items())[5:]),
            "same stationary inputs")
    require(mixed["results"]["induction"]["normalized_electric_twist"] == [2, -2] and
            not renewal["results"]["joint"]["additional_seed_spin"], "same intrinsic orientation")
    c, r, _, _ = axial_response.inputs(parent, mixed, path, coupled)
    fine = renewal_profile.form(c, r, n=40, order=288, shapes=28)
    old = renewal["results"]["profile"]["refined"]
    fresh = renewal_profile.summary(fine)
    require(all(abs(fresh[k]-v) < 1.e-8 for k, v in old.items()), "stationary coefficients")
    data = dict(paths=binding_paths.audit(relaxation, fine, spikes),
                twist=binding_twist.audit(relaxation, fine),
                spectrum=binding_spectrum.audit(relaxation, fine),
                contact=binding_contact.geometry(electron, relaxation),
                feedback=binding_feedback.audit(electron))
    mu, coupling = binding_contact.constants(electron)
    data["cuts"] = binding_cuts.audit(mu/coupling)
    data["clock"] = binding_clock.audit(electron)
    require(all(not item["physical_prediction"] and item["empirical_reference"] is None and
                item["relative_error"] is None for item in data.values()), "conditional tests")
    contact, feedback = data["contact"], data["feedback"]
    start, middle, end = [contact["history"][i] for i in (0, 16, 32)]
    require(start["enclosed"] == feedback["saved_optical_charge"] and
            start["normal_stress_outer"] == end["normal_stress_outer"] and
            start["normal_stress_outer"] < middle["normal_stress_outer"], "same supported history")
    data["joint"] = dict(
        previous_pressure_balance_is_inferred=True,
        previous_minimum_relocated_return=data["twist"]["minimum_compensator_mass_moved"],
        angular_signs_alone_bind=False,
        imposed_contact_charge=start["enclosed"],
        initial_proper_volume_fraction=start["inside_proper_volume"],
        outer_normal_stress=[s["normal_stress_outer"] for s in (start, middle, end)],
        charge_lower_over_one_driven_cycle=feedback["bounds"]["region_charge_lower"],
        holding_current_required=contact["required_circulating_current"],
        central_einstein_density=contact["central_einstein_density"],
        independent_clock_charge=data["clock"]["clean_charge"],
        independent_clock_min_density_bound=data["clock"]["scaled_einstein_density_lower"],
        independent_clock_mean_null_test=data["clock"]["scaled_mean_null_contraction_mid_collar"],
        intrinsic_contact_law_derived=False, self_consistent_parent=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
    return dict(checkpoint="68f0a7dd40e67abee92d0e6348921265480a4a89",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False, formal_promotion=False,
                physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="constraints on spreading and a conditional optical contact test",
                empirical_reference=None, relative_error=None,
                open=["derive a local contact condition from the child and parent interaction",
                      "supply its current, energy and stresses through the same moving parent",
                      "test autonomous localization and recovery on regular geometry"])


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
        require(raw == encode(audit()), "repeat binding study")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "binding result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
