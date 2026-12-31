"""Harmonic invariance, two matched populations, and constrained linear response."""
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
from scripts import bhsm_triad_analysis as prev
from bhsm.systems import harmonic_contact, triad_stability
from bhsm.systems.gap_metric import require

BASE = "eaa7879cb829161eb3fe327c070f50b96d0e11ef"
INPUTS = dict(prev.driver.INPUTS,
              triad_16="b151e6a376bee1640f9506b0027ab78b3fe5d15ff7c199bdaeaf762072ac9d37",
              triad_20="0ed79c47213accf2a2a74ee92c2a4b0e8a7f86ee1df5b9632adf6239e8fa49cf",
              triad_24="69ac81044aac0e33760664de4be81efbcd8b0aa128530946ccf3c80e89128316",
              triad_analysis="4beef68a4fa46056a4dfa3b49c225ec7c58b1cf3efafbe64f6a5de66c920ba84")
ROOT = prev.driver.ROOT
FOLDER = prev.OUTPUT.parent


def inputs():
    raw = prev.driver.inputs()
    for key in INPUTS.keys()-prev.driver.INPUTS.keys():
        b = (FOLDER/(key+".json")).read_bytes().replace(b"\r\n",b"\n")
        require(sha256(b).hexdigest()==INPUTS[key],key)
        raw[key] = json.loads(b)
        require(raw[key]["checkpoint"]==prev.driver.BASE and raw[key]["additional_trips"]==0,key)
    return raw


def encode(part):
    raw = inputs()
    if part=="contact":
        results = harmonic_contact.audit(raw)
    else:
        from bhsm.systems import harmonic_relations
        results = harmonic_relations.audit(raw)
    record = dict(checkpoint=BASE,inputs_sha256_lf=INPUTS,turns=1432,additional_trips=0,
                  part=part,results=results,empirical_reference=None,relative_error=None,
                  physical_prediction=False,formal_promotion=False,full_nonlinear_solution=False,
                  formation_selected=False,physical_seed_identified=False,stability_proved=False,
                  encapsulation_proved=False,FULL_BHSM_COMPLETE=False)
    return (json.dumps(prev.driver.clean(triad_stability._plain(record)),indent=2,
                       sort_keys=True,allow_nan=False)+"\n").encode()


def path(part):
    return FOLDER/("harmonic_"+part+".json")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part",choices=("contact","relations"))
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = encode(args.part)
    out = path(args.part)
    if args.write:
        out.write_bytes(data)
    require(out.read_bytes().replace(b"\r\n",b"\n")==data,"saved harmonic report")
    print("Wrote" if args.write else "Verified",out.name)
