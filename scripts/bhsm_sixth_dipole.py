"""Independent one-axis scale dipole on the same unconstrained history."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b, bhsm_sixth_mean as mean
import numpy as np
from types import SimpleNamespace as NS

tr=b.tr


def primary(s):
    """Recover complex rather than absolute residuals of the missing scale row."""
    r=s.r
    action,_=b.f.load(r.n,"action1")
    fifth,_=b.f.load(r.n,"return")
    fifth_record=b.json.loads(b.f.path(f"return_{r.n}.json").read_bytes())["results"]
    cubic_record=b.json.loads(b.f.fc.path(f"columns_{r.n}.json").read_bytes())["results"]
    matrix=tr.matrix(r.first,r.bg)
    vertex=tr.dm.vertex(r.bg,r.first,s.t.trans)
    ref=tr.timing_feedback.dipole
    out={1:np.array([ref(r.response,x,z) for x,z in zip(r.ws,r.zs)])}
    check=[]
    for degree,keys,data in ((3,tr.TRIPLES,s.c),(5,b.f.FIFTH,fifth)):
        direct=[]
        for j,p in enumerate(keys):
            z=tr.frequency(r.zs,p)
            test=tr.copy(r.first)
            test.z=z
            if degree==3:
                loads,_=b.f.processes(r,p,s.fields,s.t)
                saved=cubic_record[j]["dipole"]
            else:
                loads=action[f"loads_{j}"]
                saved=fifth_record[j]["checks"]["dipole"]
            source=loads.sum(axis=0)
            wave=data[f"wave_{j}"]
            y=data[f"matter_{j}"]
            residual=r.bg.gamma*(matrix(z)[0]@wave+vertex[:,0].conj()@y+source[0])
            if degree==5:
                base=NS(tests=test,matrix=matrix(z),interaction=vertex)
                dip=tr.ret.condense(r,base,source,action[f"charge_{j}"])[1]
                reduced=ref(r.response,data[f"x_{j}"],z)+dip
            else:
                reduced=residual
            check.append(dict(key=p,raw=mean.pair(residual),reported=saved,
                              reduced=mean.pair(reduced),delta=abs(abs(residual)-saved)))
            direct.append(residual)
        out[degree]=np.array(direct)
    return out,check


def main():
    args=b.arguments(__doc__)
    s=b.inputs(args.primary)
    terms,rows=primary(s)
    keys={1:tuple((i,) for i in tr.LABELS),3:tr.TRIPLES,5:b.f.FIFTH}
    runs=[]
    for fraction,phase in ((1/64,[0.,0.,0.]),(1/16,[.4,-.7,1.])):
        a=s.a*fraction*np.exp(1j*np.array(phase))
        cases=[]
        for k in range(4):
            t=2*np.pi*k
            pieces={str(d):[mean.weight(p,s.r.zs,a,t)*u for p,u in zip(keys[d],x)]
                    for d,x in terms.items()}
            values={d:sum(v) for d,v in pieces.items()}
            bounds={d:sum(map(abs,v)) for d,v in pieces.items()}
            cases.append(dict(time=t,orders={d:mean.pair(v) for d,v in values.items()},
                       magnitude=abs(sum(values.values())),triangle=bounds))
        runs.append(dict(fraction=fraction,phase=phase,cases=cases))
    print("Direct dipole",runs[0]["cases"][0],flush=True)
    for d in (3,5):
        test=[x for x in rows if len(x["key"])==d]
        print(d,max(x["delta"] for x in test),max(x["reported"] for x in test))
    b.save("dipole",s.digest,{f"degree{d}":x for d,x in terms.items()},rows,
           dict(runs=runs,quantity="complex coefficient, before adding conjugate"),args.write,s.r.n)


if __name__=="__main__":
    main()
