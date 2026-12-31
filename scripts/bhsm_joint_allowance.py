"""Test averaged regional and rotational support on a single evolving slice family."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_electron_integration as old
from bhsm.systems import coupled_response as cp, joint_allowance as joint
from bhsm.systems.gap_metric import require

BASE = "97edf50f7aabfa1dac24ab6f60a6d8849a253c5c"
DIGEST = "72a4068b71d64afa00c0e82e572d64baf178d53c8fddc6a6d6998b13238087b9"
OUTPUT = old.ROOT/old.FOLDER/"joint_allowance.json"


def encode():
    raw = OUTPUT.with_name("overlap_budget.json").read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == DIGEST, "input overlap")
    prior = json.loads(raw)["results"]
    source = old.inputs()
    a, state = cp.fp.ec.build(source["electron"], source["circulation"])
    results = joint.compare(a, state, prior)
    out = dict(checkpoint=BASE, inputs_sha256_lf={"overlap_budget": DIGEST}, results=results,
               assumptions=["round overlap trials with inherited normalized cubic up to absolute 0.001",
                            "nondecreasing three-quarter inventory on complete normal slices",
                            "common time weights, proper volume scale times integrated optical moments",
                            "disjoint regions, free phase and boundary motion",
                            "rotation, volume share and resolved bin tests are separate alternatives",
                            "comparison sky tests moments and inventory only"],
               empirical_reference=None, relative_error=None, physical_prediction=False,
               stability_proved=False, full_nonlinear_solution=False, formation_selected=False,
               FULL_BHSM_COMPLETE=False, status="Conditional inequalities for moving regional means")
    return (json.dumps(old.clean(out), sort_keys=True, allow_nan=False, indent=2)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--write", action="store_true")
    options.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.write:
        require(data == encode(), "repeatability")
        OUTPUT.write_bytes(data)
    require(OUTPUT.read_bytes().replace(b"\r\n", b"\n") == data, "joint allowance")
    print("Verified", OUTPUT.name)
