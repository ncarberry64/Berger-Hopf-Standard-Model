"""Independent angular and amplitude check of the retained weak past at t=0."""
from pathlib import Path
import argparse
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_parent_replay as rep
from bhsm.systems import parent_audit as pa, parent_frame as pf
from bhsm.systems.gap_metric import require
import numpy as np


def run(model,order):
    flight=2*order+2
    r=model.r
    sky,cols=rep.history(model,order,flight,True)
    view=pf.Profiles(r)
    audit=pa.Audit(r,model.ts)
    sources=[]
    for x in (0.5,1.,2.,3.):
        initial=rep.sf.Reference(cols,model.s.a*(x/64)).at(0.)
        frame,_,metrics=view.prepare_pair(initial.x)
        a=audit.measure(r,sky,metrics,initial.x,initial.log)
        row=dict(order=order,flight=flight,factor=x,delta_N=np.array(frame.numbers)-1,
                 constraints=a["relative_constraints"],inventory=a["inventory"],
                 raw_background=a["raw_background"],maximum=a["maximum"])
        sources.append(row)
        print(order,x,row["constraints"],row["delta_N"],flush=True)
    return sources


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    option=parser.add_mutually_exclusive_group(required=True)
    option.add_argument("--write",action="store_true")
    option.add_argument("--check",action="store_true")
    args=parser.parse_args()
    model=rep.old.inputs(16)
    out=[]
    for order in (21,25,29):
        out.extend(run(model,order))
    record=rep.f.fc.record(16,model.s.digest,out,"Retarded history only, before residual evolution")
    record["checkpoint"]=rep.BASE
    dest=rep.path("launch_16.json")
    body=rep.f.fc.ref.plain(record)
    if args.write:
        dest.write_bytes(body)
    require(dest.read_bytes().replace(b"\r\n",b"\n")==body,dest.name)


if __name__=="__main__":
    main()
