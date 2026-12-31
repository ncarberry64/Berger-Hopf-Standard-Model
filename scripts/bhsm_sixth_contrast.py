"""Sixth-order contrast and the effect of fifth-order shape corrections."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b
from bhsm.systems import sixth_contrast as sc
import numpy as np


def main():
    args=b.arguments(__doc__)
    s=b.inputs()
    t=s.zero
    zero=b.tr.df.synthesize(t.test,np.zeros(t.test.ix.size,complex))
    b.tr.dm.attach(zero,t.zero,np.zeros_like(t.zero.diag,complex))
    out={}
    reports={}
    for tag in ("moving","fixed","without_fifth"):
        fields={p:zero if tag=="without_fifth" and len(p)==5 else f for p,f in s.fields.items()}
        parts=sc.coefficients(s.r.bg,fields,moving=tag!="fixed")
        data,summary=sc.assess(parts,s.r.zs,s.a)
        reports[tag]=summary
        out.update({tag+"_"+k:v for k,v in data.items()})
        for name,x in summary.items():
            d=x["change"]
            print(tag,name,d["all_directions"],d["fixed_ratios"],d["runs"][0]["snapshots"][0])
    b.save("contrast",s.digest,out,reports,dict(launch=s.a,zs=b.tr.timing_series.pair(s.r.zs)),
           args.write)


if __name__=="__main__":
    main()
