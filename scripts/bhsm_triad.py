"""Resolve all first-spatial-harmonic cubic combinations of the three temporal disturbances."""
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

from scripts import bhsm_replacement_work as prev
from bhsm.systems import triad
from bhsm.systems.gap_metric import require

BASE = "1381c7a2f27afe905b393e91336bc642fc33a8c9"
INPUTS = dict(prev.INPUTS, replacement_mean="385fb725ae4bc5d23538ecedd0e0ca6e9edb899bf75e9dc9e6fc50a489390112",
              replacement_work="11d19e8bd2a07cc394a61e11568172beb5319d1b36571e20646756bfb4beae41")
SETTINGS = {16:(24,30,50,72), 20:(28,34,58,88), 24:(30,38,62,104)}
clean = prev.prior.prior.prior.previous.clean


def path(n):
    return ROOT/"artifacts"/"systems"/f"triad_{n}.json"


def inputs():
    raw = prev.inputs()
    for key in ("replacement_mean", "replacement_work"):
        data = (ROOT/prev.OUTPUT.parent/(key+".json")).read_bytes().replace(b"\r\n", b"\n")
        require(sha256(data).hexdigest() == INPUTS[key], key)
        report = json.loads(data)
        require(report["inputs_sha256_lf"] == prev.INPUTS and report["turns"] == 1432, "history chain")
        raw[key] = report
    return raw


def encode(n):
    record = dict(checkpoint=BASE, inputs_sha256_lf=INPUTS, turns=1432, additional_trips=0,
                  status="Mixed retarded quadratic fields and cubic first-harmonic response. Residuals retained.",
                  results=triad.compute(inputs(),n,SETTINGS[n]), empirical_reference=None, relative_error=None,
                  physical_prediction=False, formal_promotion=False, full_nonlinear_solution=False,
                  formation_selected=False, physical_seed_identified=False, stability_proved=False,
                  encapsulation_proved=False, FULL_BHSM_COMPLETE=False)
    return (json.dumps(clean(record), indent=2, sort_keys=True, allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order", type=int, choices=SETTINGS)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check", action="store_true")
    action.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = encode(args.order)
    out = path(args.order)
    if args.write:
        out.write_bytes(data)
    require(out.read_bytes().replace(b"\r\n", b"\n") == data, "saved coefficients")
    print("Wrote" if args.write else "Verified", out.name)
