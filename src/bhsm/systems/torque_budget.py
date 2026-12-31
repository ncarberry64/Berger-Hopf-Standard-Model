"""Moving-volume cuts with an independent canonical momentum and work budget."""
from fractions import Fraction as F
import numpy as np
from numpy.polynomial import legendre as leg
from . import sky_exchange as se
from .gap_metric import require

tc,pr,sp,tr=se.tc,se.pr,se.sp,se.tr
NAMES=("amount","crossing","sweep","source","residual")
COMPONENTS=("phi","psi","optical_energy")
J=[0,1,8]
FLUX=[2,3,9]


def torque(x):
    return np.array([x[4],0.,x[10]])


def project(bg,cube,profiles,count):
    P=leg.legvander(2*bg.y-1,count-1).T*bg.w
    P*=(2*np.arange(count)+1)[:,None]
    return sp.complete({p:np.column_stack((profiles[:count,j],P@cube[p]))
                        for j,p in enumerate(se.KEYS)})


def boundary(coef,cut,high):
    eye=np.eye(len(coef[()]))
    face=leg.legval(2*cut-1,eye)
    slope=2*leg.legval(2*cut-1,leg.legder(eye))
    integral=.5*leg.legval(2*cut-1,leg.legint(eye,lbnd=-1))
    A=np.stack((eye[0]-integral if high else integral,face,slope))
    return {p:A@x for p,x in coef.items()}


def region(edge,coefs,zs,high):
    """Cap balance in raw phi,psi,energy. The rates get one optical-time primitive."""
    sig=-1 if high else 1
    integral,face,slope=edge[()]
    share=integral[-1]/coefs[()][0,-1]
    shift={}
    parts={}
    split={}
    z={p:-1j*tr.frequency(zs,p) for p in tc.MEANS[1:]}
    for p in sorted(z,key=len):
        pairs=[(a,b) for a,b in tc.fm.splits(p) if a in shift and b in shift]
        base=edge[p][0]+sig*sum((edge[a][1]+.5*slope*shift[a])*shift[b] for a,b in pairs)
        shift[p]=(share*coefs[p][0,-1]-base[-1])/(sig*face[-1])
        amount=base+sig*face*shift[p]
        # Stationary radial flux and torque are identically zero by symmetry.
        flow=edge[p][1,FLUX]+sum(edge[a][2,FLUX]*shift[b] for a,b in pairs)
        carried=face[J]*shift[p]*z[p]+sum((edge[a][1,J]+slope[J]*shift[a])*z[b]*shift[b]
                                        for a,b in pairs)
        src=torque(amount)
        cross=-sig*flow
        sweep=sig*carried
        defect=z[p]*amount[J]-cross-sweep-src
        parts[p]=np.stack((amount[J],cross/z[p],sweep/z[p],src/z[p],defect/z[p]))
        split[p]=amount[5:8]/z[p]
    return parts,split


def whole(coef,zs):
    out,split={},{}
    for p in tc.MEANS[1:]:
        x=coef[p][0]
        z=-1j*tr.frequency(zs,p)
        gain=torque(x)/z
        out[p]=np.stack((x[J],np.zeros(3),np.zeros(3),gain,x[J]-gain))
        split[p]=x[5:8]/z
    return out,split


def regions(s,profiles,count):
    _,cube=pr.cx.scalars(s.r.bg,s.fields)
    coef=project(s.r.bg,cube,profiles,count)
    rows={}
    for label in ("","outer_"):
        y=pr.CUT if not label else 2*pr.CUT-1
        for high in (True,False):
            edge=boundary(coef,y if high else 1-y,high)
            rows[label+("high" if high else "low")]=region(edge,coef,s.r.zs,high)
    rows["whole"]=whole(coef,s.r.zs)
    def merge(weights):
        return tuple({p:sum(f*rows[k][j][p] for k,f in weights.items()) for p in tc.MEANS[1:]}
                     for j in range(2))
    for side in ("high","low"):
        rows["band_"+side]=merge({"outer_"+side:1,side:-1})
    rows["outside"]=merge(dict(whole=1,outer_high=-1,outer_low=-1))
    # Matched local passing senses, not a global conserved generator.
    for key,prefix in (("narrow",""),("wide","outer_"),("bands","band_")):
        rows[key]=({p:-rows[prefix+"high"][0][p][:,0]+rows[prefix+"low"][0][p][:,1]
                    for p in tc.MEANS[1:]}, {p:-v for p,v in rows[prefix+"high"][1].items()})
    return rows


def impulses(parts,zs,rate,a):
    """True net transfers through each of two consecutive proper-time intervals."""
    def value(tau):
        t=tau/rate[()]
        z={p:-1j*tr.frequency(zs,p) for p in parts}
        B={p:rate[p]*np.expm1(z[p]*t)/z[p] for p in z if len(p)==2}
        def change(p):
            return parts[p]*np.expm1(z[p]*t)-sum(
                B[u]*parts[v]*z[v]*np.exp(z[v]*t)/rate[()] for u,v in tc.fm.splits(p)
                if u in B and v in B)
        return sum((tc._factor(p,a)*change(p)).real for p in parts)
    first=value(2*np.pi)
    return np.stack((first,value(4*np.pi)-first))


def change(parts,zs,rate,launch):
    first=sp.primitive({p:parts[p] for p in tc.KEYS},zs,rate,2*np.pi)
    both=sp.primitive({p:parts[p] for p in tc.KEYS},zs,rate,4*np.pi)
    a=launch*np.exp(1j*np.array([.4,-.7,1]))/16
    def degree(k):
        return sum((tc._factor(p,a)*(both[p]-2*first[p])).real*(1 if p==tr.reverse(p) else 2)
                   for p in tc.KEYS if len(p)==k)/(2*np.pi)
    return np.stack([degree(2),degree(4)]),impulses(parts,zs,rate,a)


def scalar_forms(parts,zs,rate):
    return [sp.matrices({p:parts[p][i] for p in tc.KEYS},zs,rate) for i in range(5)]


def prove(matrices,launch,terms,uncertainty=F(1,100)):
    """Positive linear combination of the changes of means, including quartic terms."""
    forms=[tc.sd.lower_form([(v,matrices[i][f"change_{2*k}"]) for i,v in terms.items()],
                            k,launch,uncertainty) for k in (1,2)]
    try:
        rows=[tc.sd.cover([*forms,{}],face,F(1,16),max_depth=10) for face in range(3)]
    except ArithmeticError:
        return None
    return dict(floor=min(x["floor"] for x in rows),leaves=sum(x["leaves"] for x in rows))


def certify(rows,zs,rate,launch):
    results={}
    for name in ("high","low","narrow","wide","bands","whole"):
        parts=rows[name][0]
        if name in ("high","low","whole"):
            axis=int(name=="low")
            sign=-1 if name=="high" else 1
            parts={p:sign*a[:,axis] for p,a in parts.items()}
        M=scalar_forms(parts,zs,rate)
        isolated=[]
        for j in range(3):
            u=launch[j]/16
            d=tc.fm.SUMS.index((j+1,j+1))
            isolated.append([(u**2*t["change_2"][j,j]+u**4*t["change_4"][d,d]).real for t in M])
        q=np.array(isolated)
        tests={}
        for label,terms in (("amount",{0:1}),("crossing",{1:1}),("sweep",{2:1}),
                            ("transfer",{1:1,2:1}),("torque",{3:1})):
            val=sum(q[:,k]*v for k,v in terms.items())
            if np.min(val)<0<np.max(val):
                tests[label]=dict(status="both signs")
            elif not np.any(val):
                tests[label]=dict(status="identically zero" if all(np.all(sum(v*M[k][a] for k,v in terms.items())==0)
                                   for a in ("change_2","change_4")) else "unresolved")
            else:
                sg=int(np.sign(val[0]))
                proof=prove(M,launch,{k:v*sg for k,v in terms.items()})
                tests[label]=dict(status=("positive" if sg>0 else "negative") if proof else "unresolved",
                                  proof=proof)
        # Test nominal bounds on mismatch relative to the actual amount, all phases.
        threshold=None
        if tests["amount"]["status"] in ("positive","negative"):
            for limit in (F(1,100000),F(1,10000),F(1,1000),F(1,100),F(1,20),F(1,10),F(1,2)):
                sg=int(np.sign(q[0,0]))
                proof=[prove(M,launch,{0:limit*sg,4:v},F(0)) for v in (-1,1)]
                if all(proof):
                    threshold=dict(relative=float(limit),proof=proof)
                    break
        results[name]=dict(tests=tests,isolated=isolated,relative_defect=threshold)
    return results


def weak(profiles,zs,launch):
    """Test the continuity law against low Legendre modes without differentiating the flux."""
    err=[]
    scale=[]
    for j,p in enumerate(tc.KEYS,1):
        v=profiles[:,j]
        z=-1j*tr.frequency(zs,p)
        wt=tc._factor(p,launch/16)*(1 if p==tr.reverse(p) else 2)
        T=np.column_stack((v[:,4],np.zeros(len(v)),v[:,10]))
        F=v[:,FLUX]
        boundary=np.array([2*F[(i+1)%2:i:2].sum(axis=0) for i in range(44)])
        A=z*v[:44,J]/(2*np.arange(44)+1)[:,None]
        B=T[:44]/(2*np.arange(44)+1)[:,None]
        err.append(abs(A-B-boundary)*wt)
        scale.append((abs(A)+abs(B)+abs(boundary))*wt)
    E=np.sum(err,axis=0)
    S=np.sum(scale,axis=0)
    return {str(k):dict(absolute=np.max(E[:k],axis=0),reference=np.max(S[:k],axis=0))
            for k in (1,8,16,32,44)}


def analyze(s,profiles,previous):
    rate=sp.lapse(s.r.bg,s.fields)
    zs=s.r.zs
    out={}
    for count in (32,40,48,56,64,72,80,88):
        rows=regions(s,profiles,count)
        case={}
        for key,(x,y) in rows.items():
            C,A=change(x,zs,rate,s.a)
            T,U=change(y,zs,rate,s.a)
            case[key]=dict(change=C.sum(axis=0),terms=C,impulses=A,split=T.sum(axis=0),split_impulses=U)
        out[str(count)]=dict(regions=case,certificates=certify(rows,zs,rate,s.a) if count in (56,72) else None)
    scale=np.max(abs(previous[:,:,[5,6]]))
    delta=np.max(abs(previous[:,:,[5,6]]-profiles[:len(previous),:,:2]))/scale
    require(delta<1.e-11,"same rotations")
    return dict(weak=weak(profiles,zs,s.a),resolutions=out,previous_relative=delta)
