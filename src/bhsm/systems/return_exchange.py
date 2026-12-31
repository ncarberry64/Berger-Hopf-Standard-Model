"""Follow resolved returns and net transport on the two moving circulation regions."""
from fractions import Fraction as F
import numpy as np
from scipy.optimize import brentq
from . import torque_budget as tb
from .gap_metric import require

sp,tr,tc=tb.sp,tb.tr,tb.tc
TRACKS=("pass_high","pass_low","pass_pair","from_exterior","torque_pair",
        "matter_high","matter_low","matter_pair","lorentz_pair","frame_pair",
        "matter_rate","passing_rate")


def reconstruct(profiles,fields,charged,n,count):
    """Take volume coefficients from the independent shift constraint reconstruction."""
    z,launch=(charged[f"{key}_{n}"] for key in ("zs","launch"))
    N=dict(zip(tc.MEANS,charged[f"lapse_{n}"],strict=True))
    require(np.array_equal(z,fields[f"zs_{n}"]) and np.array_equal(launch,fields[f"launch_{n}"]),
            "same axes and amplitudes")
    vols=fields[f"profiles_{n}"][:,:count,0]
    coefs=sp.complete({p:np.column_stack((profiles[:count,j],vols[j])) for j,p in enumerate(tb.se.KEYS)})
    def cuts(y):
        return [tb.region(tb.boundary(coefs,y if upper else 1-y,upper),coefs,z,upper)[0]
                for upper in (True,False)]
    H,L=cuts(tb.pr.CUT)
    W,V=cuts(2*tb.pr.CUT-1)
    J,K=[dict(zip(tc.KEYS,charged[f"{name}_{n}"],strict=True)) for name in ("high","low")]
    parts={}
    for p in tc.KEYS:
        high,low=-H[p][:,0],L[p][:,1]
        extra=-W[p][:,0]+V[p][:,1]
        matter=J[p][:,0]-K[p][:,1]
        h,l=high[1]+high[2],low[1]+low[2]
        j,k=J[p][3,0]+J[p][5,0],-K[p][3,1]-K[p][5,1]
        parts[p]=np.array((h,l,h+l,extra[1]+extra[2],high[3]+low[3],
                           j,k,j+k,matter[8],matter[6],matter[1],high[0]+low[0]))
    return parts,z,N,launch


def proper_series(parts,zs,N,a):
    """Exponential coefficients at equal normal age, including endpoint shifts."""
    v=sp.complete(parts)
    z={p:-1j*tr.frequency(zs,p)/N[()] for p in v}
    weights={p:tc._factor(p,a) for p in v}
    co={p:np.asarray(weights[p]*x,dtype=complex) for p,x in v.items()}
    for p in v:
        for g,h in tc.fm.splits(p):
            if g in v and h in v:
                term=weights[p]*N[g]*z[h]*v[h]/(N[()]*z[g])
                co[p]-=term
                co[h]+=term
    return np.array([z[p] for p in co]),np.array(list(co.values()))


def turning_points(z,A,samples):
    """Find sign-changing zeros, integrate analytically between them, retain impulse signs."""
    t=np.linspace(0.,4*np.pi,samples+1)
    d=A*z[:,None]
    grid=(np.exp(t[:,None]*z)@d).real
    out={}
    switches=[]
    for j,name in enumerate(TRACKS):
        def f(x):
            return (np.exp(x*z)@d[:,j]).real
        ids=np.flatnonzero(np.signbit(grid[1:,j])!=np.signbit(grid[:-1,j]))
        zeros=[brentq(f,t[i],t[i+1],xtol=5.e-15) for i in ids]
        x=np.array([0.,*zeros,t[-1]])
        D=np.diff((np.exp(x[:,None]*z)@A[:,j]).real)
        inside=sum(np.diff(x)[D>0])
        good=D[D>0].sum()
        loss=-D[D<0].sum()
        out[name]=dict(reversals=len(zeros),positive_duration=inside,positive=good,
            negative_magnitude=loss,net=D.sum(),zeros=zeros)
        switches.extend(zeros)
    cuts=np.unique([0.,*switches,t[-1]])
    mid=.5*(cuts[1:]+cuts[:-1])
    g=(np.exp(mid[:,None]*z)@d).real
    durations={}
    for key,which in (("passing_both_in",(0,1)),("charged_both_in",(5,6)),
                      ("both_pairs_gaining",(10,11)),("all_four_in",(0,1,5,6))):
        durations[key]=np.diff(cuts)[(g[:,which]>0).all(axis=1)].sum()
    return out,durations


def phase_tests(parts,zs,N,launch,long):
    """Uniform split between transport and torque, on the actual binary matrices."""
    def terms(j):
        return {p:v[j] for p,v in parts.items()}
    M={j:sp.matrices(terms(j),zs,N) for j in (2,3,4,11)}
    # Both rims must deliver momentum to the band. The fraction carried out relative
    # to the loss observed in the same inner regions is a different quantity.
    result={}
    for name,c in (("inner_out",{2:-1}),("exterior_in",{3:1}),("narrow_torque_loss",{4:-1}),
                   ("narrow_loss",{11:-1}),("crossing_above_four_fifths",{2:-1,11:F(4,5)}),
                   ("crossing_above_half",{2:-1,11:F(1,2)})):
        row=tb.prove(M,launch,c)
        result[name]=row
    if long:
        total=int(tc.rw.timing(zs,launch,N,F(1,64),F(1,16))["estimated_intervals"])
        for j,name,sg in ((2,"inner_out",-1),(3,"exterior_in",1),(4,"narrow_torque_loss",-1),
                          (11,"narrow_loss",-1)):
            M=tc.rw.means(terms(j),zs,N,total,degree=4)
            def pair(i):
                forms=[tc.sd.lower_form([(sg,X[i+1]),(-sg,X[i])],k,launch)
                       for k,X in M.items()]
                return [tc.sd.cover([*forms,{}],r,F(1,64)) for r in range(3)]
            try:
                proof=tc.rw.summarize(total,pair)
                result[name+"_extended"]=dict(pairs=proof["pairs"],
                      floor=min(r["floor"] for r in proof["smallest_excess"]))
            except ArithmeticError as exc:
                result[name+"_extended"]=dict(unresolved=str(exc))
    return result
