"""Response at the second spatial harmonic, including all induced optical poles."""
from pathlib import Path
import sys
import os
for var in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
    os.environ[var]="1"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_fifth_third as f, bhsm_fifth_action as act
from bhsm.systems import triad as tr
import json


def compute(n):
    s=act.assets(n,2)
    for tag in ("action2","optical2"):
        rec=json.loads(f.path(f"{tag}_{n}.json").read_bytes())
        f.require(rec["inputs_sha256_lf"]==s.digest,"stale third harmonic")
    ac,_=f.load(n,"action2")
    op,_=f.load(n,"optical2")
    mat=tr.matrix(s.t.test,s.r.bg)
    vertex=tr.dm.vertex(s.r.bg,s.t.test,s.t.trans)
    rows=[]
    data={}
    for j,p in enumerate(f.DOUBLE):
        x,y,check=f.solve(s.r,s.t,p,mat,vertex,ac[f"loads_{j}"],ac[f"charge_{j}"],
                    op["load"][j],op["direct"],op["blocks"],op["k"])
        data[f"wave_{j}"],data[f"matter_{j}"]=x,y
        print(j+1,check["residual"],flush=True)
        rows.append(check)
    return f.output(n,"double",s.digest,data,rows)


if __name__=="__main__":
    f.cli(compute,__doc__)
