"""Replay the checks on the uniform mode and the projected coupled flow."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import os
import sys

if __name__=="__main__":
    for name in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS"):
        os.environ[name]="1"

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

import numpy as np
from scipy import linalg as la

from scripts import bhsm_even_loads as ref
from bhsm.systems import triad, finite_induction as fi, even_response as er, even_feedback as ef
from bhsm.systems.gap_metric import require


def inputs(n):
    raw = ref.old.inputs()
    r = triad.start(raw,n,ref.original.SETTINGS[n])
    d = r.response.d
    r.jx = np.r_[d.r:d.r+d.m,d.q.start:d.q.stop,d.r+d.m:len(d.g)]
    r.columns = np.array(r.ws)
    r.k = triad.CENTERS
    msg = ref.path(f"loads_{n}.json").read_bytes().replace(b"\r\n",b"\n")
    info = json.loads(msg)
    src = ref.path(f"loads_{n}.npz")
    require(info["npz_sha256"]==sha256(src.read_bytes()).hexdigest(),"archived drives")
    with np.load(src,allow_pickle=False) as data:
        data = dict(data)
    require(max(abs(r.zs-data["zs"]))<1.e-13,"archived eigenfrequencies")
    launch = raw["triad_analysis"]["results"][-1]["modes"]["charged"]["refined"]["initial"]
    return raw,r,info,data,np.array(launch),sha256(msg).hexdigest()


def splitrows(rows,rate,amp,field="charged"):
    x=np.zeros((3,4),complex)
    x[:,0]=rate
    for row in rows:
        i=row['target']
        prod=np.prod([amp[j-1] if j>0 else amp[-j-1].conj() for j in row['key']])/amp[i]
        for j,w in zip(row['labels'],np.asarray(row[field])@[1,1j],strict=True):
            x[i,1 if j==0 else 2 if j>0 else 3]+=prod*w
    return x

def phase_test(rows,rate,amp):
    def coeff(psi):
        z = amp*np.exp(1j*np.array([0.,0.,psi/2]))
        return splitrows(rows,rate,z).real[:,1:].sum(axis=1)
    mean = (coeff(0)+coeff(np.pi))/2
    cos,sin = coeff(0)-mean,coeff(.5*np.pi)-mean
    mat = np.column_stack([mean,cos,sin])
    test = la.solve(mat,-rate)
    width = np.hypot(cos,sin)
    require(np.all(mean+width<0),"negative cubic across the phase circle")
    return dict(necessary_mean_square=np.column_stack([rate/(width-mean),rate/(-width-mean)]),
                rate=rate,mean=mean,cos=cos,sin=sin,
                minimum=rate+mean-np.hypot(cos,sin),maximum=rate+mean+np.hypot(cos,sin),
                required_moments=test,coherence=la.norm(test[1:])/abs(test[0]),
                condition=la.svdvals(mat)[0]/la.svdvals(mat)[-1],
                error=abs(coeff(.73)-mean-cos*np.cos(.73)-sin*np.sin(.73)).max())


def local(r,rows,a,data,raw,n,sky):
    split = splitrows(rows,r.zs.imag,a).real
    phase = phase_test(rows,r.zs.imag,a)
    parts,rr,err = ef.mixed(r,sky,data)
    rrrows = []
    archive = raw[f"triad_{n}"]["results"]["cubic"]
    checks = []
    for row,v in zip(rows,rr,strict=True):
        i = row["target"]
        key = tuple(row["key"])
        require(key==tuple(v["triple"]),"same triad")
        rrrows.append(dict(key=key,target=i,labels=[0],charged=[v["rates"]["charged"][i]]))
        old = archive[triad.TRIPLES.index(key)]
        checks.append(dict(key=key,reference_dipole=old["checks"]["dipole"],
                           weighted=old["checks"]["dipole"]*abs(ef.product(a,key))))
    resonant = splitrows(rrrows,r.zs.imag,a).real[:,1]
    table = dict(linear=split[:,0],resonant=resonant,remaining_direct=split[:,1]-resonant,
                 mean=split[:,2],double=split[:,3],full=split.sum(axis=1),phase=phase,
                 reconstruction_error=err,angular_gram=sky.gram_error,checks=checks)
    return table,parts


def run(n):
    raw,r,info,data,a,digest = inputs(n)
    order = 32 if n==16 else 44
    s = fi.MeanLog(r,order,4)
    table,parts = local(r,info["results"]["returns"],a,data,raw,n,s)
    t = er.sector(r,0)
    pole = er.scale_mode(r,t)
    print(n,"uniform scale",pole["rate"],"local growth",table["full"],flush=True)
    tests = []
    summary = dict(scale=pole,matched=table,finite=tests)
    ts = [t,er.sector(r,2)]
    L,rows = ef.matter_rows(r,t)
    for owner in (0,1):
        i = 2*owner
        require(np.array_equal(t.zero.rows[i].rows,t.zero.rows[i+1].rows),
                "shared mean basis for both signs")
    dips = ef.scale_dipoles(r,ts,data)
    for i,key in enumerate(ef.TRIPLES):
        z = triad.frequency(r.zs,key)
        f = data[f"return_{i}"].sum(axis=0)
        x = ref.series.forced(r.response.d,z,f[:,None])[:,0]
        residual = abs(triad.timing_feedback.dipole(r.response,x,z)+sum(dips[key]))
        check = table["checks"][i]
        check["new_dipole"] = residual
        require(abs(residual-check["reference_dipole"])<1.e-8,"scale dipole reconstruction")
    settings = {
        16:[(.125,[(2,1.,8),(2,.75,4),(2,.5,4),(2,.25,2),(2,.125,2),(0,.25,2),(0,1.,2)]),
            (.0625,[(2,1.,4),(0,1.,2)])],
        24:[(.125,[(2,1.,4),(2,.5,2)])]
    }
    for dt,cases in settings[n]:
        pairs = ef.blocks(r,ts,data,dt*fi.GAMMA)
        model = ef.Restored(r,s,dt,parts,pairs)
        model.dips,model.number = dips,(L,rows)
        model.transitions = [t.zero for t in ts]
        require(max(model.audit)<2.e-5,"harmonic stage check")
        for slot,scale,duration in cases:
            y = ef.trial(model,scale,a,slot,duration)
            y["even_stage_checks"] = model.audit
            tests.append(y)
            p = y["points"][-1]
            print(n,dt,y["projection"],scale,p["t"],p["counts"],y["failed"],flush=True)
    return ref.plain(dict(checkpoint=ref.BASE,n=n,inputs_sha256_lf=digest,
             status="Stationary comparison. Cubic check and short projected finite tests only.",
             empirical_reference=None,relative_error=None,physical_prediction=False,
             stability_proved=False,formation_selected=False,formal_promotion=False,
             full_nonlinear_solution=False,encapsulation_proved=False,physical_seed_identified=False,
             FULL_BHSM_COMPLETE=False,launch=a,actions=order,band=4,results=summary))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n",type=int,choices=[16,24])
    opts=parser.add_mutually_exclusive_group(required=True)
    opts.add_argument("--check",action="store_true")
    opts.add_argument("--write",action="store_true")
    args=parser.parse_args()
    result = run(args.n)
    path = ref.path(f"response_{args.n}.json")
    if args.write:
        path.write_bytes(result)
    require(path.read_bytes().replace(b"\r\n",b"\n")==result,"even response replay")
    print("Wrote" if args.write else "Verified",path.name)
