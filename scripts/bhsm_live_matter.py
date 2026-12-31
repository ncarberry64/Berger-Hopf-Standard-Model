"""Measure kinetic charged and Maxwell angular momentum on every released slice."""
import argparse
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_live_exchange as live
from bhsm.systems import live_matter as lm
b=live.b


def calculate(folder):
    arch,doc,digest=b.read("finite_time",24)
    prof=live.get_profiles(folder,arch,doc,evaluator=lm.Matter)
    rows=[]
    results=dict(profiles=prof)
    for count,deg in ((68,7),(96,3),(96,5),(96,7),(96,9)):
        rec=lm.sample(prof,arch["cuts"],arch["series"],degree=deg,count=count)
        row=dict(count=count,degree=deg)
        for sector,(C,A,R,S) in zip(("matter","maxwell"),rec,strict=True):
            row[sector]=dict(change=C,impulses=A)
            if (count,deg)==(96,7):
                results[sector+"_rates"]=R
                results[sector+"_storage"]=S
                print(sector,C[0,:,0],C[1,:,1],C[4,:,0],flush=True)
        rows.append(row)
    info=dict(source="time24",parent="0717e8fd",raw_history=doc["diagnostics"]["raw_history_sha256"],
          components=["phi","psi"],terms=["amount","crossing","sweep","geometry","lorentz","residual"],
          cuts=["high","low","outer_high","outer_low","whole"],
          profiles=["matter","matter_flux","frame","lorentz","maxwell","maxwell_flux","metric"],
          physical_prediction=False,stability_proved=False)
    return digest,results,rows,info


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    a=p.add_mutually_exclusive_group(required=True)
    a.add_argument("--write",action="store_true")
    a.add_argument("--check",action="store_true")
    args=p.parse_args()
    b.save("live_matter",*calculate(args.folder),args.write,24)
