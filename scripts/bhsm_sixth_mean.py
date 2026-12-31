"""Solve and independently check the sextic mean at fixed inherited amplitudes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b, bhsm_sixth_optical as op
from bhsm.systems import sixth_numbers as sn, sixth_identity as si
import numpy as np

tr=b.tr
pair=tr.timing_series.pair


def weight(p,zs,a,t):
    product=np.prod([a[j-1] if j>0 else a[-j-1].conjugate() for j in p])
    return product*np.exp(-1j*t*tr.frequency(zs,p))


def get(tag,s):
    data,doc,digest=b.read(tag,s.r.n)
    b.require(doc["inputs_sha256_lf"]==s.digest,"history digest")
    b.require(tuple(tuple(x["key"]) for x in doc["results"])==b.KEYS,"order of products")
    return data,digest


def solve(s,order):
    r,t=s.r,s.zero
    action,ha=get("action",s)
    sky,ho=get("optical"+str(order),s)
    # Hold the original optical pencil constant while refining the loads.
    columns=b.f.fc.path(f"columns_{r.n}.json").read_bytes().replace(b"\r\n",b"\n")
    ref,_,hp=b.old.load(r.n,"optical",b.sha256(columns).hexdigest())
    sky.update({k:ref[k] for k in ("k","direct","blocks")})
    audit=si.Identity(t,sky)
    tables=[]
    pack=dict(D=audit.D,Q=audit.Q)
    vectors=[]
    norm=[]
    for j,p in enumerate(b.KEYS):
        row=b.old.solve(r,t,action,sky,j,p)
        cross=sn.interference(r.bg,s.fields,p)
        outside=cross.sum(axis=0)
        v=sn.volume(r.bg,s.fields,p,row.u)
        check=audit.verify(row,action,sky,j,outside)
        pack[f"wave_{j}"]=row.x
        pack[f"matter_{j}"]=row.y
        size=abs(row.mean)+abs(cross).sum(axis=0)
        defect=row.mean+outside
        metrics=dict(key=p,frequency=pair(row.z),checks=row.checks,identity=check,
                     number_relative=abs(defect)/size,transfer_relative=abs(row.projected+outside)/size)
        tables.append(metrics)
        pieces={k:np.array(check[k])@np.array([1.,1j]) for k in
                ("local","gauss","optical","number_source","number_conserved",
                 "predicted_source","predicted_number","field_error","matter_error",
                 "stationarity_error","vertex_error","equation_error","reconstruction_error")}
        gravity,maxwell,spin=action[f"loads_{j}"][:,audit.indices]
        vectors.append(dict(mean=row.mean,transfer=row.projected,cross=cross,defect=defect,
                   volume=v,scale=row.x[0],inventory=sky["inventory"][j],omitted=row.omitted,
                   gravity=gravity,maxwell=maxwell,spin=spin,**pieces))
        norm.append(check["scale"])
    series={key:np.stack([v[key] for v in vectors]) for key in vectors[0]}
    pack.update(series)
    pack["row_scale"]=np.array(norm)
    pack["launch"]=s.a/64
    pack["zs"]=r.zs
    multi=np.array([1 if p==tr.reverse(p) else 2 for p in b.KEYS])
    def at(time,a):
        weights=np.array([weight(p,r.zs,a,time) for p in b.KEYS])*multi
        moments={k:np.tensordot(weights,x,axes=1).real.tolist() for k,x in series.items()}
        # Conjugation exchanges bra degree j with ket degree 6-j. Their
        # real contributions agree only after including the reversed key.
        cross=np.asarray(moments["cross"])
        moments["cross"]=((cross+cross[::-1])/2).tolist()
        bound={k:np.tensordot(abs(weights),abs(series[k]),axes=1).tolist()
               for k in ("omitted","inventory","predicted_number","mean","defect")}
        scales=abs(weights)@pack["row_scale"]
        return dict(time=time,moments=moments,triangle=bound,scale=scales,
                    relative=bound["omitted"]/scales)
    times=[at(k*2*np.pi,s.a/64) for k in range(4)]
    phases=[at(k*2*np.pi,s.a*np.exp(1j*np.array([.4,-.7,1.]))/16) for k in range(3)]
    maxsolve={key:max(x["checks"][key] for x in tables)
              for key in ("scaled","retained","matter","maxwell")}
    maximum={k:np.max([x["identity"][k] for x in tables],axis=0) for k in
             ("relative_number","relative_source","relative_reconstruction","field_operator_norm",
              "matter_operator_norm")}
    maximum.update({k:np.max([x[k] for x in tables],axis=0) for k in
                   ("number_relative","transfer_relative")})
    diagnostics=dict(order=order,flight=op.RESOLUTIONS[order],linear_grid=list(r.orders[2:]),launch=s.a/64,
                     times=times,mixed=phases,solve=maxsolve,maxima=maximum,D=pair(audit.D),
                     raw_action=ha,raw_optical=ho,raw_pencil=hp,raw_fifth=s.digest)
    digest=b.sha256((s.digest+ha+ho+hp).encode()).hexdigest()
    return digest,pack,tables,diagnostics


def main():
    args=b.arguments(__doc__,op.RESOLUTIONS)
    s=b.inputs(args.primary)
    result=solve(s,args.order)
    print(args.order,result[-1]["times"][0]["moments"]["omitted"],flush=True)
    b.save("mean"+str(args.order),*result,args.write,s.r.n)


if __name__=="__main__":
    main()
