"""Review intrinsic electric twist and test the retained response from 829b83c0."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import mixed_conventions, mixed_induction, mixed_paths, mixed_stress
from bhsm.systems.gap_metric import require

INPUTS = {
    "artifacts/systems/spikes.json": "d3888a564033650d82d671eca0beacc3e85fd1e28b3b60a6ebcfd5e4d8bbe252",
    "artifacts/systems/redistribution.json": "45d581d51754b93153deb6bf401b3317ecd4b60c45bd93bccf164d0233e12636",
    "artifacts/systems/electron.json": "20b50bc11ae3750cfb5b2ba1f1ed14790baf7e8cf293af5902b70ff74132a660",
    "artifacts/systems/knot_coupling.json": "8124e6b2642abb29d17aa9cbc034c7cac0443b5a6e8b5f745bc59a2db93125dd",
    "artifacts/action_extension/BHSM_AE3_C2_PHOTON_SYMBOL_AUDIT.json":
        "8fa26d82cf2a672bcb2e89e8dd9d6c4f81f5394a0a01831b47f473dcda743cc8",
}
OUTPUT = Path("artifacts/systems/mixed_flow.json")
GUIDE = Path("docs/intrinsic_review.md")
SYSTEM = Path("data/bhsm_system.json")
MATRIX = Path("artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json")
SECTIONS = ("review", "conventions", "paths", "stress", "induction", "joint")


def load(root, name):
    raw = (root/name).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[name], "changed comparison input "+name)
    return json.loads(raw)


def coverage(root):
    """Check the review against both inventories, including duplicates."""
    guide = (root/GUIDE).read_text(encoding="utf-8")
    system = json.loads((root/SYSTEM).read_text(encoding="utf-8"))
    matrix = json.loads((root/MATRIX).read_text(encoding="utf-8"))["records"]
    ids = [t["id"] for t in system["topics"]]
    obligations = [r["id"] for r in matrix]
    topics, requirements = {}, {}
    for row in guide.splitlines():
        if not row.startswith("| "):
            continue
        cols = [s.strip() for s in row.split("|")[1:-1]]
        topic = re.search(r"BHSM_RESEARCH\.md#([a-z]+)\)", cols[0])
        key = re.search(r"`([A-Z_0-9]+)`", cols[0])
        if topic or key:
            dest = topics if topic else requirements
            name = (topic or key).group(1)
            require(len(cols) == 3 and all(cols) and name not in dest, "unique review row")
            dest[name] = {"retained_or_changed": cols[1], "needed": cols[2]}
    require(list(topics) == ids and len(ids) == 30, "all topics")
    require(list(requirements) == obligations and set(obligations) == set(system["requirements"])
            and len(obligations) == 18, "all requirements")
    counts = Counter(r["implementation_status"] for r in matrix)
    require(all(r["prediction_classification"] == "OPEN_INTERNAL_BLOCKER" for r in matrix)
            and counts == dict(IMPLEMENTED_GATED=14, IMPLEMENTED_PROVISIONAL=3, NOT_IMPLEMENTED=1),
            "review release status")
    for name, item in requirements.items():
        item["topics"] = system["requirements"][name]
    return dict(topics=topics, requirements=requirements, implementation=counts,
                checked_against=[p.as_posix() for p in (GUIDE, SYSTEM, MATRIX)],
                physical_prediction=False)


def audit(root=ROOT):
    spikes, prior, electron, knot, symbol = [load(root, key) for key in INPUTS]
    for parent, name in ((spikes, "redistribution"), (knot, "electron")):
        key = "artifacts/systems/"+name+".json"
        require(parent["inputs_sha256_lf"][key] == INPUTS[key], "same earlier state")
    lift = knot["results"]["saved_lift"]["deformation"]
    null = next(row for row in lift if row["t"] == "3/8" and row["hand"] == 1)
    require(null["compact_hopf_over_4pi2"] == "1" and not null["nowhere_zero_on_round_slice"]
            and null["minimum_signed_field_over_Omega2"] == "0", "link with a field zero")
    data = dict(review=coverage(root), conventions=mixed_conventions.audit(symbol),
                paths=mixed_paths.audit(spikes, prior),
                stress=mixed_stress.audit(spikes, prior), induction=mixed_induction.audit(electron))
    require(all(not part["physical_prediction"] for part in data.values()), "scope")
    data["joint"] = dict(
        author_premise="electric twist belongs to the geometry of the excitation",
        topics=len(data["review"]["topics"]), open_requirements=len(data["review"]["requirements"]),
        current_negation_reverses_twist=data["paths"]["current_negation_reverses_twist"],
        linked_state_can_have_local_field_zero=True,
        spatial_scalar_and_sky_dipole_are_distinct=True,
        fine_structure_target_used_for_calibration=True,
        prescribed_return_other_work_or_initial_kinetic_above=data["stress"]["stock_limited"][
            "initial_kinetic_plus_other_work_above"],
        separate_prepared_rotation=data["induction"]["continuous_bounds"],
        closed_disturbed_rotation_recovers=data["induction"]["exact_full_return_possible"],
        same_history=False, physical_prediction=False)
    return dict(checkpoint="829b83c022b69735b7a53b24b653a50ff15f7366",
                inputs_sha256_lf=INPUTS, results=data, physical_prediction=False,
                formal_promotion=False, physical_electron_derived=False, FULL_BHSM_COMPLETE=False,
                scope="system review and separate conditional comparisons",
                empirical_reference=None, relative_error=None,
                open=["formation and physical identification of the oriented state",
                      "localized contact, gauge and scalar response, compensating stress",
                      "destination of disturbance energy and return of the local state"])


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
        require(raw == encode(audit()), "repeat mixed comparison")
        if args.write:
            (ROOT/OUTPUT).write_bytes(raw)
        require(raw == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "mixed result")
        print("Verified", OUTPUT.as_posix())
    if args.section or not (args.check or args.write):
        print(encode(data["results"][args.section or "joint"]).decode())


if __name__ == "__main__":
    main()
