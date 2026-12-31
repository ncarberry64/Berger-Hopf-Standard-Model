"""Simultaneous response of the constrained fields and finite resonant transport."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
        os.environ[name]="1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scripts import bhsm_induction_passage as prev
from bhsm.systems import finite_induction as fi, triad_stability
from bhsm.systems.gap_metric import require

BASE = "60f37f702b0261fd108a889f1b35846930801e86"
SOURCE = "5e2bb7774d32b368ee0acab57852124a9024f378d24f1d93591fda07dd5a0295"
# field order, action grid, angular band, step, scales, combination phases, duration
SETTINGS = {
    "bracket": (16,40,4,8,(.5,.75),(0.,),1120),
    "between": (16,32,3,8,(.625,.6875,.71875),(0.,),1120),
    "positive": (16,32,3,8,(1.,),(0.,),6560),
    "contrast": (16,40,4,8,(1.,),(0.,),1120),
    "late": (24,44,4,8,(1.,),(0.,),1120),
    "sizes": (16,32,3,8,(.5,.75),(0.,),1120),
    "opposite": (16,32,3,8,(1.,),(1.,),1120),
    "extended": (16,32,3,8,(1.,),(0.,),6560),
    "conservative": (16,32,3,8,(1.,),(0.,),1920),
    "shorter": (16,32,3,4,(1.,),(0.,),1120),
    "resolved": (16,40,4,8,(1.,),(0.,),1120),
    "survey": (16,32,3,8,(.125,.5,.75,1.,1.25,1.5),(0.,),240),
    "phase": (16,32,3,8,(1.,),(-.5,.5,1.),240),
    "angle": (16,40,4,8,(.5,1.),(0.,),240),
    "time": (16,32,3,4,(1.,),(0.,),240),
    "half": (16,32,3,2,(1.,),(0.,),240),
    "log": (16,32,3,8,(.5,1.),(0.,),240),
    "middle": (20,40,4,8,(1.,),(0.,),240),
    "fine": (24,44,4,8,(1.,),(0.,),240),
    "long": (16,32,3,8,(1.,),(0.,),960),
}


def inputs():
    b = prev.path(36).read_bytes().replace(b"\r\n",b"\n")
    require(sha256(b).hexdigest()==SOURCE,"prior optical response")
    require(json.loads(b)["inputs_sha256_lf"]==prev.INPUTS,"input chain")
    return prev.inputs()


def path(key):
    return prev.path(36).with_name("finite_induction_"+key+".json")


def encode(key):
    raw = inputs()
    n,order,band,dt,scales,phases,duration = SETTINGS[key]
    a = np.array(raw["triad_analysis"]["results"][-1]["modes"]["charged"]["refined"]["initial"])
    r = fi.fields(raw,n)
    s = (fi.Sky if key=="log" else fi.Brightness)(r,order,band)
    midpoint = key in ("conservative","shorter","resolved","late","sizes","opposite","extended","bracket","between","positive","contrast")
    if key in ("positive","contrast"):
        s = fi.MeanLog(r,order,band)
    elif midpoint:
        s = fi.Brightness(r,order,band,4*band+8)
    op = fi.Work(r)
    st = fi.Step(s,dt*fi.GAMMA)
    baseline = op.power(r.columns,r.zs[:,None]*r.columns,np.zeros((3,len(r.jx))))
    cases = []
    for scale in scales:
        for phase in phases:
            amplitudes = a*scale*np.exp(-1j*np.pi*np.array([phase,0.,0.]))
            rec = fi.trial(s,st,op,amplitudes,duration,launch_steps=80,midpoint=midpoint)
            rows = rec["windows"]
            floor = min([rec["initial_sky"]["floor"]]+[v["sky"]["floor"] for v in rows])
            print(key,scale,phase,"floor",floor,"net work",[x["signed_work"] for x in rows],flush=True)
            cases.append(dict(scale=scale,phase_pi=phase,sampled_positive=bool(floor>0),**rec))
    results = dict(cases=cases,reference=a,gram_error=s.gram_error,linear=baseline,
                   frequencies=r.zs.real,growth=r.zs.imag)
    record = dict(checkpoint=BASE,source_sha256_lf=SOURCE,inputs_sha256_lf=prev.INPUTS,
                  inherited_trips=1432,settings=SETTINGS[key],name=key,results=results,
                  status="Conditional carrier average with finite resonant advection and projected field feedback.",
                  empirical_reference=None,relative_error=None,physical_prediction=False,
                  formal_promotion=False,formation_selected=False,physical_seed_identified=False,
                  full_nonlinear_solution=False,stability_proved=False,encapsulation_proved=False,
                  FULL_BHSM_COMPLETE=False)
    plain = prev.prev.prev.driver.clean(triad_stability._plain(record))
    return (json.dumps(plain,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key",choices=SETTINGS)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--check",action="store_true")
    action.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = encode(args.key)
    target = path(args.key)
    if args.write:
        target.write_bytes(data)
    require(target.read_bytes().replace(b"\r\n",b"\n")==data,"saved finite response")
    print("Wrote" if args.write else "Verified",target.name)
