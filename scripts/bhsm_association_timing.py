"""Check moving charge and marked optical paths with all three responses present."""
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

from scripts import bhsm_reciprocal_flow as prior
from bhsm.systems import association_timing as timing
from bhsm.systems.gap_metric import require

BASE = "41cdb9956538c4d48d5c221428da4ad99509fa0c"
INPUTS = {**prior.INPUTS, "reciprocal_flow": "b50603abd0574be7cf9f829e7cb3f4ebaeb826f98cb00501f108f2a9927bfafd"}
OUTPUT = Path("artifacts/systems/association_timing.json")


def inputs():
    raw = prior.inputs()
    data = (ROOT/prior.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(data).hexdigest() == INPUTS["reciprocal_flow"], "reciprocal checkpoint")
    old = json.loads(data)
    require(old["inputs_sha256_lf"] == prior.INPUTS and old["turns"] == 1432, "smooth restart chain")
    raw["reciprocal_flow"] = old
    return raw


def audit(raw):
    rows = []
    for n, order in ((20, 73), (24, 85), (28, 105)):
        row = timing.audit(raw, n, order)
        print(n, row["marker_and_clock"]["relative"], row["grazing"]["relative"], flush=True)
        rows.append(row)
    return dict(resolutions=rows)


def encode():
    report = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1432, additional_trips=0,
                  status="First variation under local retiming of three growing disturbances.",
                  results=audit(inputs()), empirical_reference=None, relative_error=None,
                  physical_prediction=False, formal_promotion=False, full_nonlinear_solution=False,
                  formation_selected=False, physical_seed_identified=False, stability_proved=False,
                  encapsulation_proved=False, FULL_BHSM_COMPLETE=False)
    return (json.dumps(prior.prior.previous.clean(report), indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.write:
        require(data == encode(), "repeat computation")
        (ROOT/OUTPUT).write_bytes(data)
    require(data == (ROOT/OUTPUT).read_bytes().replace(b"\r\n", b"\n"), "compare result")
    print("Verified", OUTPUT.as_posix())


if __name__ == "__main__":
    main()
