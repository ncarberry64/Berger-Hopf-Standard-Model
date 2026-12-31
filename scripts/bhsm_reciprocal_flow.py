"""Reproduce the reciprocal Aether flow test from the 8ff82f27 checkpoint."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

from scripts import bhsm_moving_support as prior
from bhsm.systems import reciprocal_flow
from bhsm.systems.gap_metric import require

BASE = "8ff82f27f04d6a3e449564723d560d3d9d58a470"
INPUTS = {**prior.INPUTS, "moving_support": "ea4549bd24f24d20d91741367835990c621a1052b5b37322607c1598dbbacec6"}
OUTPUT = Path("artifacts/systems/reciprocal_flow.json")


def inputs():
    raw = prior.inputs()
    data = (ROOT/prior.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(data).hexdigest() == INPUTS["moving_support"], "moving support checkpoint")
    old = json.loads(data)
    require(old["inputs_sha256_lf"] == prior.INPUTS and old["turns"] == 1432, "smooth restart chain")
    raw["moving_support"] = old
    return raw


def encode():
    report = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1432, additional_trips=0,
                  status="Conditional history restriction, linear modes and quadratic release constraints",
                  results=reciprocal_flow.audit(inputs()), empirical_reference=None, relative_error=None,
                  physical_prediction=False, formal_promotion=False, full_nonlinear_solution=False,
                  formation_selected=False, physical_seed_identified=False, stability_proved=False,
                  encapsulation_proved=False, FULL_BHSM_COMPLETE=False)
    return (json.dumps(prior.previous.clean(report), indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.write:
        require(data == encode(), "repeat computation")
        (ROOT/OUTPUT).write_bytes(data)
    require(data == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "compare result")
    print("Verified", OUTPUT.as_posix())


if __name__ == "__main__":
    main()
