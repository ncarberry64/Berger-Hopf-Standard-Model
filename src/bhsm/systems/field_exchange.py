"""Rigid and latitude-weighted angular shifts of all sectors of the shared action."""
import numpy as np
from numpy.polynomial import legendre as leg

from . import sixth_local as sl, passing_regions as pr, two_cap_charge as tc
from . import triad as tr, sixth_proper as sp, fourth_contrast as cx
from .deformation_gravity import _Series, _mul
from .gap_metric import require


def _rotation(bg,v,top,factor):
    """Negative coefficient of f(y) K and its derivative in the Hamiltonian."""
    y=bg.y
    L=np.stack((np.sqrt(y),np.sqrt(1-y)),axis=-1)
    g=v["b"].grad[top]
    d=v["db"].grad[top]
    dr=np.column_stack((L[:,1],-L[:,0]))
    J=g[:,1:]*L+(d[:,0,1:]-d[:,1:,0])*dr
    edge=2*np.prod(L,axis=1)[:,None]*d[:,0,1:]*L
    return factor*J,factor*edge


def _metric(bg,fields,p):
    # Differentiate the velocity-dependent part of the action without first
    # projecting the variation onto the truncated shift basis.
    indices=sl._indices(p)
    top=indices[p]
    waves={i:fields[q] for q,i in indices.items()}
    v=sl._geometry(bg,waves)
    s,ds,st,f,df,b,db,q,dq,qt=v.values()
    eye=sl._constant(np.eye(3),len(bg.y))
    for name in ("b","db","st","qt"):
        v[name].c[0]=np.zeros_like(v[name].c[top])
    m,inv,dm,mt=tr.gravity._exp_metric(eye,q,dq,qt,len(p)+1)
    kinetic=tr.gravity._kinetic(s,ds,st,f,b,db,m,inv,dm,mt,eye,len(p)+1)
    kinetic.reverse()
    return _rotation(bg,v,top,1/(2*bg.gamma))


def _spin(bg,fields,p):
    indices=sl._indices(p)
    top=indices[p]
    waves={i:fields[q] for q,i in indices.items()}
    v=sl._geometry(bg,waves)
    for name in ("V","A"):
        v[name]=_Series({0:getattr(bg,name)} | {i:getattr(w,name) for i,w in waves.items()})
    eye=sl._constant(np.eye(3),len(bg.y))
    eps=sl._constant(np.cross(np.eye(3)[:,None],np.eye(3)),len(bg.y))
    op=sl._operator(v,bg.mu,len(p)+1,eye,eps)
    pairs=sl._pairs(bg,waves)
    coupling=_mul(op["rho"],pairs["rho"])
    for label in ("orbit","spin"):
        coupling=coupling+_mul(op[label],pairs[label],"i,i->")
    coupling.reverse()
    return _rotation(bg,v,top,-1)


def components(bg,fields,p):
    """All non-optical angular responses. Axes are raw phi, psi throughout."""
    L=np.stack((np.sqrt(bg.y),np.sqrt(1-bg.y)),axis=-1)
    allfields={():bg,**fields}
    maxwell=np.zeros_like(L,dtype=complex)
    canonical=np.zeros_like(L,dtype=complex)
    potential=np.zeros_like(L,dtype=complex)
    em_canon=np.zeros_like(L,dtype=complex)
    gauge_face=np.zeros_like(L,dtype=complex)
    for a,b in tc._products(p):
        x,y=allfields[a],allfields[b]
        maxwell+=np.cross(x.D,y.B)[:,1:]*L/bg.lam
        gauge_face+=2*np.prod(L,axis=1)[:,None]*x.D[:,0,None]*L*y.A[:,1:]/bg.lam
        if b:
            em_canon+=1j*np.array(y.key)*np.sum(x.D*y.A,axis=-1)[:,None]/bg.lam
        for j in range(2):
            rho=np.sum(x.bra[j].rows.conj()*y.ket[j].rows,axis=(1,2))
            canonical+=((-1)**j*rho[:,None])*(np.array(y.ket[j].key)+.5)
        for u,w in tc._products(a):
            left,right=allfields[u],allfields[w]
            density=sum((-1)**j*np.sum(left.bra[j].rows.conj()*right.ket[j].rows,axis=(1,2))
                        for j in range(2))
            potential+=density[:,None]*L*y.A[:,1:]
    if p:
        geom,gface=_metric(bg,fields,p)
        spin,sface=_spin(bg,fields,p)
    else:
        geom=gface=np.zeros_like(L)
        spin=canonical-potential
        Kspin=sum((-1)**j*tr.spin.bilinear(bg.bra[j],bg.ket[j])["spin"] for j in range(2))
        sface=.25*np.column_stack((Kspin[:,2],-Kspin[:,1]))*L*(2*np.prod(L,axis=1))[:,None]
    return np.stack((geom,maxwell,spin,gface,sface,canonical,potential,em_canon,gauge_face),axis=1)


NAMES=("geometry","maxwell","matter","metric_edge","spin_edge","matter_canonical",
       "rho_A","maxwell_canonical","gauge_edge","sky","shift_residual","gauss_residual",
       "moving_frame")
EDGES=(3,4,8)


def profiles(s,data,count=96):
    """Legendre coefficients with optical and local moments on the same slice."""
    bg=s.r.bg
    sky=data["profiles"][:,:,5:7]
    assert count>=len(sky)
    _,cube=cx.scalars(bg,s.fields)
    proj=leg.legvander(2*bg.y-1,count-1).T*bg.w
    proj*=(2*np.arange(count)+1)[:,None]
    truth={}
    for i,p in enumerate(pr.KEYS):
        a=components(bg,s.fields,p)
        values=np.column_stack((cube[p],a.reshape(len(bg.w),-1)))
        vec=np.column_stack((proj@values,np.zeros((count,2),complex)))
        vec[:len(sky),-2:]=sky[:,i]
        truth[p]=vec
    return sp.complete(truth)


def read(vector,sign):
    """Edge terms have outward signs, plus for the low cap and minus for the high."""
    out=vector[1:].reshape(-1,2).copy()
    out[list(EDGES)]*=sign
    G,M,S,H,T,C,V,A,Q,O=out
    return np.vstack((out,G+M+S+O-H-T,M-V-A+Q,S-C+V))


def region(vectors,cut,upper,count=96,light=72):
    """Fourth-degree rotation and surface terms at fixed fraction of proper volume."""
    sign=-1 if upper else 1
    eye=np.eye(count)
    x=2*cut-1
    jets=np.stack([leg.legval(x,eye),2*leg.legval(x,leg.legder(eye)),
                   4*leg.legval(x,leg.legder(eye,2))])
    wt=.5*leg.legval(x,leg.legint(eye,lbnd=-1))
    if upper:
        wt=eye[0]-wt
    ij=[1+2*i+k for i in EDGES for k in range(2)]
    edge={}
    for p,vec in vectors.items():
        mat=vec[:count].copy()
        mat[light:,-2:]=0.
        row=np.vstack((wt@mat,jets@mat))
        row[:3,ij]=row[1:,ij]
        edge[p]=row[:3]
    base,face,slope=edge[()]
    frac=base[0]/vectors[()][0,0]
    shifts={}
    values={():read(base,sign)}
    scale=np.full(len(base),sign)
    scale[ij]=1
    for p in sorted(tc.MEANS[1:],key=len):
        direct=edge[p][0]+scale*sum((edge[a][1]+.5*slope*shifts[a])*shifts[b]
                                    for a,b in tc.fm.splits(p) if a in shifts and b in shifts)
        shifts[p]=(frac*vectors[p][0,0]-direct[0])/(sign*face[0])
        values[p]=read(direct+scale*face*shifts[p],sign)
    return values


def regions(vectors,count=96,light=72):
    whole={p:read(vec[0],0) for p,vec in vectors.items()}
    out={"whole":whole}
    for side,upper in (("high",True),("low",False)):
        for key,b in (("core",pr.CUT),("wide",2*pr.CUT-1)):
            out[key+"_"+side]=region(vectors,b if upper else 1-b,upper,count,light)
        out["band_"+side]={p:out["wide_"+side][p]-out["core_"+side][p] for p in whole}
    out["exterior"]={p:v-out["wide_high"][p]-out["wide_low"][p] for p,v in whole.items()}
    return out


def summarize(regions,s):
    rate=sp.lapse(s.r.bg,s.fields)
    result={}
    for tag,values in regions.items():
        excess={p:v for p,v in values.items() if p}
        parts=tc.assess(excess,s.r.zs,rate,s.a)["cases"]["16"]
        result[tag]=dict(stationary=values[()].real,by_degree=parts,
                         first=sum(parts[k]["first"] for k in ("2","4")),
                         change=sum(parts[k]["change"] for k in ("2","4")))
    return result


def weight(x,wide,style):
    """Base and adjustable part, together with their radial-coordinate derivatives."""
    if style=="power":
        k=4 if wide else 9
        p=x**k
        d=k*x**(k-1)
        return np.stack((p,d,p*(1-x),d*(1-x)-p))
    require(style=="bernstein","window")
    from math import comb
    def pair(k):
        p=comb(19,k)*x**k*(1-x)**(19-k)
        d=p*(k/x-(19-k)/(1-x))
        return np.stack((p,d))
    first=15 if wide else 17
    shift=pair(first)+pair(first+1)
    return np.vstack((sum(pair(k) for k in range(first+2,20))+.5*shift,shift))


def smooth(vectors,target,upper,wide,style):
    """Positive polynomial windows matching each original fraction in proper volume."""
    z,w=leg.leggauss(64)
    x=(1+z)/2
    value,deriv,motion,gradient=weight(x if upper else 1-x,wide,style)
    orientation=1 if upper else -1
    proj=leg.legvander(z,19)
    ij=[1+2*i+k for i in EDGES for k in range(2)]
    def project(u,du):
        # Edge rows represent minus the integral of the weight derivative.
        r=(.5*w*u)@proj
        s=(-orientation*.5*w*du)@proj
        out={}
        for p,vec in vectors.items():
            v=r@vec[:20]
            v[ij]=s@vec[:20,ij]
            out[p]=v
        return out
    base=project(value,deriv)
    delta=project(motion,gradient)
    shifts={}
    total={}
    for p in sorted(tc.MEANS,key=len):
        fixed=base[p]+sum(delta[a]*shifts[b] for a,b in tc._products(p)
                          if b!=p and b in shifts and a in delta)
        eta=shifts[p]=(target*vectors[p][0,0]-fixed[0])/delta[()][0]
        total[p]=read(fixed+eta*delta[()],1)
    return total,shifts


def smooth_regions(vectors,s,style):
    bg=s.r.bg
    vol=vectors[()][0,0].real
    whole={p:read(vec[0],0) for p,vec in vectors.items()}
    out={"whole":whole}
    checks={}
    clock=sp.lapse(bg,s.fields)
    for side,upper in (("high",True),("low",False)):
        for key,b in (("core",pr.CUT),("wide",2*pr.CUT-1)):
            tag=key+"_"+side
            primitive=leg.legint(vectors[()][:,0],lbnd=-1)
            lower=.5*leg.legval((1 if upper else -1)*(2*b-1),primitive).real/vol
            share=1-lower if upper else lower
            out[tag],eta=smooth(vectors,share,upper,key=="wide",style)
            bound=abs(eta[()])+sum(tc.instantaneous(eta,s.r.zs,clock,s.a/16,4*np.pi/clock[()]))
            require(bound<.5,"positive nested angular windows")
            checks[tag]=dict(share=share,base=eta[()].real,absolute_bound=bound)
        out["band_"+side]={p:out["wide_"+side][p]-out["core_"+side][p] for p in whole}
    out["exterior"]={p:v-out["wide_high"][p]-out["wide_low"][p] for p,v in whole.items()}
    return out,checks


def proof(reg,s):
    """Independent one-percent coefficient sensitivity with free phases and magnitudes."""
    from fractions import Fraction as F
    rate=sp.lapse(s.r.bg,s.fields)
    def matrix(tag,field,axis):
        return sp.matrices({p:reg[tag][p][field,axis] for p in tc.KEYS},s.r.zs,rate)

    def test(terms):
        parts=[tc.sd.lower_form([(F(weight),m["change_"+str(2*k)]) for weight,m in terms],
                                k,s.a,F(1,100)) for k in (1,2)]
        pure=[sum(float(w)*(m["change_2"][i,i].real*(s.a[i]/16)**2+
                             m["change_4"][j,j].real*(s.a[i]/16)**4) for w,m in terms)
              for i in range(3) for j in (tc.fm.SUMS.index((i+1,i+1)),)]
        try:
            result=[tc.sd.cover(parts+[{}],j,F(1,16)) for j in range(3)]
            return dict(positive=True,pure=pure,leaves=sum(x["leaves"] for x in result),
                        floor=min(x["floor"] for x in result))
        except ArithmeticError as e:
            return dict(positive=False,pure=pure,unresolved=str(e))

    sky=matrix("whole",9,0)
    matter=matrix("whole",2,0)
    geo=matrix("whole",0,0)
    em=matrix("whole",1,0)
    out=dict(sky_increase=test([(1,sky)]),matter_decrease=test([(-1,matter)]))
    for a in (-1,1):
        for b in (-1,1):
            out[f"one_percent_sky{a:+d}geometry{b:+d}maxwell"]=test([(F(1,100),sky),(a,geo),(b,em)])
    for axis,side in enumerate(("high","low")):
        orient=1-2*axis
        for tag,k,sign in (("core",2,-orient),("core",9,orient),("band",9,-orient),
                           ("core",3,orient),("band",3,-orient)):
            out[tag+"_"+side+"_"+NAMES[k]]=test([(sign,matrix(tag+"_"+side,k,axis))])
    return out


EM_NAMES=("angular","inflow","sweep","from_geometry","from_matter","residual")


def maxwell_transport(bg,fields):
    """Poynting transport, geometry torque and signed reaction on the charged pair."""
    f={():bg,**fields}
    rho,current=tc._spinors(bg,fields)
    y=bg.y
    L=np.stack((np.sqrt(y),np.sqrt(1-y)),axis=-1)
    two=2*np.prod(L,axis=1)[:,None]
    eye=np.broadcast_to(np.eye(3),(len(y),3,3))
    powers={}
    E,H,U={},{},{}
    for p in sorted(f,key=len):
        if p:
            powers[p]=[None,f[p].q]
            for k in range(2,len(p)+1):
                powers[p].append(sum(f[a].q@powers[b][k-1]
                                     for a,b in tc.fm.splits(p) if len(b)>=k-1)/k)

    def matrix(p,weight):
        if not p:
            return eye
        return sum(weight**j*P for j,P in enumerate(powers[p]) if j)

    def metric(p,weight):
        return matrix(p,weight)+sum(f[a].h[:,None,None]*matrix(b,weight)
                                    for a,b in tc._products(p) if a)

    for p in f:
        G,R=metric(p,1.),metric(p,-.5)
        # Fields at p can enter an arbitrary higher-order output.
        for b in f:
            q=tuple(sorted(p+b))
            if q not in f:
                continue
            velocity=f[p].b if p else np.zeros_like(f[b].B)
            E[q]=E.get(q,0.)+np.einsum("nij,nj->ni",G,f[b].D)+np.cross(velocity,f[b].B)
            H[q]=H.get(q,0.)+np.einsum("nij,nj->ni",G,f[b].B)-np.cross(velocity,f[b].D)
            U[q]=U.get(q,0.)+np.einsum("nij,nj->ni",R,current[b])-velocity*rho[b][:,None]
    out={}
    for p in tc.MEANS:
        J,F,T,W=np.zeros((4,len(y),2),complex)
        for a,b in tc._products(p):
            D,B=f[a].D,f[a].B
            J+=L*np.cross(D,f[b].B)[:,1:]/bg.lam
            F-=two*L*(D[:,:1]*E[b][:,1:]+B[:,:1]*H[b][:,1:])/bg.lam
            if b:
                T-=1j*np.array(f[b].key)*np.sum(D*E[b]+B*H[b],axis=1)[:,None]/bg.lam
            W-=L*(rho[a][:,None]*E[b][:,1:]+np.cross(U[a],f[b].B)[:,1:])
        out[p]=np.stack((J,F,T,W),axis=1)
    require(np.max(abs(out[()][:,1:]))<1.e-13,"stationary electromagnetic flux")
    return out


def electromagnetic(s,count=96):
    """Cumulative optical-time impulses on moving caps and complementary regions."""
    bg=s.r.bg
    _,cube=cx.scalars(bg,s.fields)
    rows=maxwell_transport(bg,s.fields)
    y=bg.y
    proj=leg.legvander(2*y-1,count-1).T*bg.w
    proj*=(2*np.arange(count)+1)[:,None]
    rates={p:-1j*tr.frequency(s.r.zs,p) for p in tc.MEANS if p}

    def budget(k,x,inward,swept):
        result=np.stack((x[0],inward/k,swept/k,x[2]/k,x[3]/k))
        return np.vstack((result,result[0]-result[1:].sum(axis=0)))

    def cap(cut,upper):
        sign=-1 if upper else 1
        z=2*cut-1
        eye=np.eye(count)
        wt=.5*leg.legval(z,leg.legint(eye,lbnd=-1))
        if upper:
            wt=eye[0]-wt
        P=np.stack((wt,leg.legval(z,eye),2*leg.legval(z,leg.legder(eye))))@proj
        v={p:P@cube[p] for p in tc.MEANS}
        m={p:(P@r.reshape(len(y),-1)).reshape(3,4,2) for p,r in rows.items()}
        fraction=v[()][0]/(bg.w@cube[()])
        shifts={}
        d={}
        for p in sorted(rates,key=len):
            pairs=[(a,b) for a,b in tc.fm.splits(p) if a in shifts and b in shifts]
            swept=sum((v[a][1]+.5*v[()][2]*shifts[a])*shifts[b] for a,b in pairs)
            u=shifts[p]=(fraction*(bg.w@cube[p])-v[p][0]-sign*swept)/(sign*v[()][1])
            coef=m[p][0]+sign*(m[()][1]*u+
                    sum((m[a][1]+.5*m[()][2]*shifts[a])*shifts[b] for a,b in pairs))
            flux=m[p][1,1]+sum(m[a][2,1]*shifts[b] for a,b in pairs)
            sweep=m[()][1,0]*rates[p]*u+sum((m[a][1,0]+m[()][2,0]*shifts[a])
                                         *rates[b]*shifts[b] for a,b in pairs)
            d[p]=budget(rates[p],coef,-sign*flux,sign*sweep)
        return d

    zero=np.zeros(2)
    whole={p:budget(r,np.einsum("n,njk->jk",bg.w,rows[p]),zero,zero) for p,r in rates.items()}
    out={"whole":whole}
    for side,upper in (("high",True),("low",False)):
        for key,b in (("core",pr.CUT),("wide",2*pr.CUT-1)):
            out[key+"_"+side]=cap(b if upper else 1-b,upper)
        out["band_"+side]={p:out["wide_"+side][p]-out["core_"+side][p] for p in whole}
    out["exterior"]={p:v-out["wide_high"][p]-out["wide_low"][p] for p,v in whole.items()}
    return out
