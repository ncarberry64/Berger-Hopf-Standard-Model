"""Reconstruct each incoming response using the charged component as the only source column."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__=="__main__":
    for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
        os.environ[name]="1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_induction_passage as prev
from bhsm.systems import induction_source
from bhsm.systems.gap_metric import require


def path(n):
    return prev.path(n).with_name(f"induction_source_{n}.json")


def encode(n):
    data = prev.path(n).read_bytes().replace(b"\r\n",b"\n")
    source = json.loads(data)
    require(source["checkpoint"]==prev.BASE and source["inputs_sha256_lf"]==prev.INPUTS,"passage history")
    report = dict(checkpoint=prev.BASE,source_sha256_lf=sha256(data).hexdigest(),
                  results=induction_source.audit(prev.inputs(),source["results"]),
                  physical_prediction=False,physical_seed_identified=False,
                  stability_proved=False,full_nonlinear_solution=False,formal_promotion=False)
    return (json.dumps(prev.prev.prev.driver.clean(prev.prev.triad_stability._plain(report)),
                       indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n",type=int,choices=prev.CUTOFFS)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = encode(args.n)
    out = path(args.n)
    if args.write:
        out.write_bytes(data)
    require(out.read_bytes().replace(b"\r\n",b"\n")==data,"saved source response")
    print("Wrote" if args.write else "Verified",out.name)
