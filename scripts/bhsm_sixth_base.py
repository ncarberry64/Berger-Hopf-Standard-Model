"""Inputs and signed drives for the sixth-order spatial mean."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import os
import sys
for name in ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):
    os.environ[name]="1"
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from scripts import bhsm_fifth_action as act, bhsm_fifth_third as f, bhsm_fourth_mean as old
from bhsm.systems import triad as tr
from bhsm.systems.gap_metric import require

BASE="c02683b0ec37d4735bc11547282a711a8e388525"
KEYS=tuple(tr.reverse(p)+q for i,p in enumerate(f.THIRD) for q in f.THIRD[i:])


def path(tag,suffix=".json",n=16):
    return f.path("return_16.json").with_name("sixth_"+tag+f"_{n}"+suffix)


def read(tag,n=16):
    raw=path(tag,n=n).read_bytes().replace(b"\r\n",b"\n")
    doc=json.loads(raw)
    source=path(tag,".npz",n)
    require(doc["checkpoint"]==BASE and sha256(source.read_bytes()).hexdigest()==doc["sha256"],tag)
    with np.load(source,allow_pickle=False) as pack:
        return dict(pack),doc,sha256(raw).hexdigest()


def save(tag,digest,data,rows,diagnostics,write,n=16):
    f.BASE=BASE
    body=f.output(n,tag,digest,data,rows,diagnostics)
    for name,expected in body.items():
        target=path(tag,Path(name).suffix,n)
        if write:
            target.write_bytes(expected)
        seen=target.read_bytes()
        require((seen if target.suffix==".npz" else seen.replace(b"\r\n",b"\n"))==expected,name)
        print("Wrote" if write else "Verified",target.name,flush=True)


def inputs(n=16):
    s=act.assets(n,1)
    data,digest=f.load(n,"return")
    doc=json.loads(f.path(f"return_{n}.json").read_bytes())
    drives=[f.load(n,tag)[1] for tag in ("action1","optical1")]
    require(doc["inputs_sha256_lf"]==sha256((s.digest+"".join(drives)).encode()).hexdigest(),
            "fifth history chain")
    require(tuple(tuple(row["key"]) for row in doc["results"])==f.FIFTH,"primary order")
    s.t.key=s.r.first.key
    s.t.basis=None
    s.fifth=f.attach(s.r,s.fields,s.t,f.FIFTH,data)
    s.digest=digest
    s.zero=old.frame(s.r,s.sol)
    for key in KEYS:
        for a,b in f.fo._splits(key):
            require(a in s.fields and s.fields[a].key==(sum(np.sign(a)),0),"all signed subproducts")
    return s


def arguments(description,grids=None):
    parser=argparse.ArgumentParser(description=description)
    opt=parser.add_mutually_exclusive_group(required=True)
    opt.add_argument("--write",action="store_true")
    opt.add_argument("--check",action="store_true")
    parser.add_argument("--primary",type=int,choices=(16,24),default=16)
    if grids:
        parser.add_argument("order",type=int,choices=grids)
    return parser.parse_args()


if __name__=="__main__":
    from bhsm.systems import sixth_local as local
    args=arguments(__doc__)
    s=inputs(args.primary)
    out={}
    rows=[]
    for i,p in enumerate(KEYS):
        x,y=local.drives(s.r,s.zero,s.fields,p)
        out[f"loads_{i}"]=x
        out[f"charge_{i}"]=y
        rows.append(dict(key=p,field=np.linalg.norm(x),matter=np.linalg.norm(y)))
        print(i,p,rows[-1]["matter"],flush=True)
    save("action",s.digest,out,rows,dict(terms=len(KEYS)),args.write,s.r.n)
