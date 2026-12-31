"""Reproduce the disturbance and restoration comparisons after 603272ef."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))

from bhsm.systems import (induction_node, induction_normal, induction_phase,
                          induction_shear, induction_winding)
from bhsm.systems.gap_metric import require

BASE = Path("artifacts/systems")
OUTPUT = BASE/"restoration.json"
INDUCTION = "f939c41376d28abc86c29e3b5433edb30fc1886125ee0a72bc2f830285a2a141"


def inputs(root):
    """Follow the pinned record chain without recomputing its studies."""
    digests = {}

    def read(name, digest):
        path = BASE/(name+".json")
        raw = (root/path).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == digest, "changed input "+name)
        digests[path.as_posix()] = digest
        return json.loads(raw)

    launch = read("induction", INDUCTION)
    prior = launch["inputs_sha256_lf"]
    parent = read("parent_response", prior["artifacts/systems/parent_response.json"])
    sources = parent["inputs_sha256_lf"]
    finite = "artifacts/systems/finite_surface.json"
    require(sources[finite] == prior[finite], "different surface records")
    data = (launch, parent, read("finite_surface", prior[finite]),
            read("knot_response", sources["artifacts/systems/knot_response.json"]))
    return data, digests


def audit(root):
    data, digests = inputs(root)
    normal = induction_normal.audit(*data)
    phase = induction_phase.audit(*data[:3])
    weights = induction_winding.audit(*data[:3])
    shear = induction_shear.audit(*data[:3])
    node = induction_node.audit(*data[:3])
    require([node[k]["s_at_launch"] for k in ("lower_edge_A", "upper_edge_B")]
            == weights["degree_minus_one_open_interval"], "mismatched nodes")
    require(not normal["antipodal_launch_field_memory_identified"]
            and shear["initial_relative_weight_feedback_is_restoring"]
            and float(node["shear_contribution_to_axial_window_width_per_gamma"]) < 0,
            "different recovery tests")
    return {
        "checkpoint": "603272efc42547545a1f12388c10de98a41ee798",
        "inputs_sha256_lf": digests, "reference_action": data[1]["reference_action"],
        "scope": "Conditional response to depth, phase and occupation disturbances",
        "results": {"odd_contact": normal, "phase": phase, "weights": weights,
                    "shape_response": shear, "moving_nodes": node},
        "open": ["same-state evolution of the parent, normal stress and charged fields",
                 "restoring response for both rest-block margins and localization of the link",
                 "stability through repeated disturbances on the self-consistent geometry"],
        "normal_result_transferred_to_opposite_side_launch": False,
        "full_knot_stability_proved": False, "physical_electron_derived": False,
        "parent_solved": False, "physical_prediction": False, "formal_promotion": False,
    }


def encode(root):
    return (json.dumps(audit(root), sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()
    payload = encode(ROOT)
    if args.check or args.write:
        require(payload == encode(ROOT), "nonrepeatable restoration record")
        if args.write:
            (ROOT/OUTPUT).write_bytes(payload)
        require((ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n") == payload, "changed results")
        print("Verified", OUTPUT.as_posix())
    else:
        print(payload.decode(), end="")
