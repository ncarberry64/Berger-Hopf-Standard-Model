"""Compare the small-amplitude limit to the prior full cubic calculation."""
import argparse
import json
import os
from pathlib import Path
import sys

if __name__=="__main__":
    for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
        os.environ[name]="1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_finite_induction as base
from bhsm.systems import finite_comparison

OUTPUT = base.path("comparison")


def encode():
    raw = base.inputs()
    doc = dict(checkpoint=base.BASE,inputs_sha256_lf=base.prev.INPUTS,
               results=[finite_comparison.compare(raw,n) for n in (16,20,24)],
               status="Local expansion of the resonant calculation versus the full cubic return.",
               physical_prediction=False,stability_proved=False,formal_promotion=False,
               full_nonlinear_solution=False,encapsulation_proved=False)
    clean = base.prev.prev.prev.driver.clean(base.triad_stability._plain(doc))
    return (json.dumps(clean,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--check",action="store_true")
    choice.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.write:
        OUTPUT.write_bytes(data)
    base.require(OUTPUT.read_bytes().replace(b"\r\n",b"\n")==data,"comparison")
    print("Wrote" if args.write else "Verified",OUTPUT.name)
