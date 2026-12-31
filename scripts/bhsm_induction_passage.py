"""Reproduce induction during a single passage and over the retarded history."""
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
from scripts import bhsm_harmonic as prev
from bhsm.systems import induction_passage as calc
from bhsm.systems.gap_metric import require

BASE = "68467ee26cd1817ecf615a57b38ef96e9e47ac0d"
INPUTS = dict(prev.INPUTS,
              harmonic_contact="69c210dd418edaeeffb1a038107fe14d09da794364837dc336b40a1607c58c71",
              harmonic_relations="49c8a0a6ab6d037449980e0b544845d847468d5927619952ea08e9658ce85aaa")
CUTOFFS = (24,28,36)


def inputs():
    raw = prev.inputs()
    for part in ("contact","relations"):
        key = "harmonic_"+part
        data = prev.path(part).read_bytes().replace(b"\r\n",b"\n")
        require(sha256(data).hexdigest()==INPUTS[key],key)
        raw[key] = json.loads(data)
        require(raw[key]["checkpoint"]==prev.BASE and raw[key]["inputs_sha256_lf"]==prev.INPUTS,key)
    return raw


def path(n):
    return prev.FOLDER/f"induction_passage_{n}.json"


def encode(n):
    record = dict(checkpoint=BASE,inputs_sha256_lf=INPUTS,turns=1432,additional_trips=0,
                  results=calc.compute(inputs(),n),empirical_reference=None,relative_error=None,
                  physical_prediction=False,formal_promotion=False,full_nonlinear_solution=False,
                  formation_selected=False,physical_seed_identified=False,stability_proved=False,
                  encapsulation_proved=False,FULL_BHSM_COMPLETE=False)
    return (json.dumps(prev.prev.driver.clean(prev.triad_stability._plain(record)),indent=2,
                       sort_keys=True,allow_nan=False)+"\n").encode()


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n",type=int,choices=CUTOFFS)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = encode(args.n)
    out = path(args.n)
    if args.write:
        out.write_bytes(data)
    require(out.read_bytes().replace(b"\r\n",b"\n")==data,"saved induction report")
    print("Wrote" if args.write else "Verified",out.name)
