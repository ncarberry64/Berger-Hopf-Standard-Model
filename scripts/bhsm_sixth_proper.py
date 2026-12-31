"""Matched normal ages and phase bounds on the same moving parent."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b, bhsm_sixth_bounds as box
from bhsm.systems import sixth_proper as proper, sixth_contrast as sc
import numpy as np


def main():
    args=b.arguments(__doc__)
    s=b.inputs()
    N=proper.lapse(s.r.bg,s.fields)
    parts=sc.coefficients(s.r.bg,s.fields)
    old,_,digest=b.read("contrast")
    arrays={"lapse":np.array(list(N.values()))}
    report={}
    for name,data in parts.items():
        M=proper.matrices(data,s.r.zs,N)
        arrays.update({name+"_"+k:v for k,v in M.items()})
        runs=[]
        for scale,phases in ((1/64,[0.,0.,0.]),(1/16,[.4,-.7,1.])):
            a=s.a*scale*np.exp(1j*np.array(phases))
            def total(tag,source,prefix=""):
                values=[]
                for k in (1,2,3):
                    u=sc.products(a,k)
                    values.append(np.vdot(u,source[f"{prefix}{tag}_{2*k}"]@u).real)
                return sum(values)
            pct=100*total("change",M)/total("average",M)
            before=[total(f,old,f"moving_{name}_") for f in ("average","change")]
            runs.append(dict(scale=scale,phases=phases,percent=pct,
                             optical_percent=100*before[1]/before[0]))
        polynomials=[box.lower_polynomial(M[f"change_{2*k}"],k,s.a) for k in (1,2,3)]
        limits=box.bound(polynomials,48)
        report[name]=dict(runs=runs,interval=limits)
        print(name,runs[0],limits,flush=True)
    b.save("proper",digest,arrays,report,dict(lapse_keys=list(N),baseline=N[()]),args.write)


if __name__=="__main__":
    main()
