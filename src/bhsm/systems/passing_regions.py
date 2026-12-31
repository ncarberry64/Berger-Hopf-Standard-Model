"""Energy, angular flow, pressure and rotation of the same transported sky."""
import numpy as np
from numpy.polynomial import legendre as leg
from . import primary_transport as pt, sixth_proper as sp, two_cap_charge as tc
from . import fourth_contrast as cx, overlap_budget as ob, triad as tr
from .gap_metric import require

KEYS=((),*tc.KEYS)
CUT=.900052642116


def conversion(bg,fields,index,count):
    """Coefficients a/s, a/(s sqrt(Gii)) and a/(s Gii), G=exp Q, i=1,2."""
    _,cube=cx.scalars(bg,fields)
    vol={p:bg.w@cube[p] for p in tc.MEANS}
    scale={p:(vol[p]/vol[()])/3-sum(vol[a]*vol[b] for a,b in tc.fm.splits(p)
                                  if a in vol and b in vol)/(9*vol[()]**2) for p in tc.MEANS if p}
    powers={}
    lengths={():np.ones((len(bg.y),2))}
    data={():np.ones((len(bg.y),5))/bg.S[:,None]}
    for p in index.nodes:
        pairs=index.pairs[p]
        powers[p]=[None,fields[p].q]
        for k in range(2,len(p)+1):
            powers[p].append(sum(fields[a].q@powers[b][k-1] for a,b in pairs if len(b)>=k-1)/k)
        diag=np.diagonal(sum(powers[p][1:]),axis1=1,axis2=2)[:,1:]
        lengths[p]=.5*(diag-sum(lengths[a]*lengths[b] for a,b in pairs))
        x=data[p]=np.empty_like(data[()],dtype=complex)
        terms=((p,()),*pairs)
        x[:,0]=(scale.get(p,0.)-sum(fields[a].u*data[b][:,0] for a,b in terms))/bg.S
        x[:,1:3]=x[:,:1]-sum(lengths[a]*data[b][:,1:3] for a,b in terms)
        x[:,3:]=x[:,1:3]-sum(lengths[a]*data[b][:,3:] for a,b in terms)
    # Remove the regular polar factors before interpolation to each ray.
    keys=[(),*index.nodes]
    modes=np.array([int(sum(np.sign(p))) for p in keys])
    proj=leg.legvander(2*bg.y-1,count-1).T*bg.w
    proj*=(2*np.arange(count)+1)[:,None]
    radial=np.stack([data[p] for p in keys],axis=1)/bg.y[:,None,None]**(.5*abs(modes)[None,:,None])
    coeff=proj@radial.reshape(len(bg.y),-1)
    def evaluate(z,poly):
        carrier=np.where(modes>=0,z[:,None],z.conj()[:,None])**abs(modes)
        x=(poly[:,:count]@coeff).reshape(len(z),len(keys),5)*carrier[:,:,None]
        return dict(zip(keys,x.transpose(1,0,2)))
    return evaluate


def integrate(s,g,allocate,degree=72):
    """Legendre coefficients of seven latitude profiles, plus the transported inventory."""
    index=pt.so.algebra(tc.fm.QUARTETS)
    # Need the solved linear response to the fourth-order fields as well as their drive.
    I,tile=pt.propagate(s,g,index,allocate,include_top=True)
    convert=conversion(s.r.bg,s.fields,index,degree)
    cols=np.zeros((degree,len(KEYS),7),complex)
    inv=np.zeros(len(KEYS),complex)
    wt=g.weights.ravel()/g.steps
    moments=np.column_stack((g.x.ravel(),g.y.ravel()))
    factors=np.column_stack((np.ones(len(wt)),moments,moments**2,moments))
    for j in range(g.steps):
        z,_,_,(L,_,_,_)=tile(j)
        poly=leg.legvander(2*abs(z.ravel())**2-1,degree-1)
        co=convert(z.ravel(),poly)
        bright={p:x[0,j].reshape(-1) for p,x in I.items()}
        bright[()]=i0=g.i0.ravel()
        lum={():i0}
        div={():i0}
        number={():i0**.75}
        for p in index.nodes:
            pairs=index.pairs[p]
            lum[p]=bright[p]+i0*L[p]+sum(bright[a]*L[b] for a,b in pairs)
            div[p]=bright[p]-i0*L[p]-sum(div[a]*L[b] for a,b in pairs)
            n=len(p)
            number[p]=(.75*n*bright[p]*number[()]+sum((.75*len(a)-len(b))*bright[a]*number[b]
                                             for a,b in pairs))/(n*i0)
        def read(p):
            terms=((p,()),((),p),*index.pairs[p]) if p else (((),()),)
            out=np.empty((len(wt),7),complex)
            out[:,0]=sum(lum[a]*co[b][:,0] for a,b in terms)
            out[:,1:3]=sum(bright[a][:,None]*co[b][:,1:3] for a,b in terms)
            out[:,3:5]=sum(div[a][:,None]*co[b][:,3:] for a,b in terms)
            out[:,5:]=bright[p][:,None]
            return factors*out
        rays=np.stack([read(p) for p in KEYS],axis=1)
        cols+=((poly.T*wt)@rays.reshape(len(wt),-1)).reshape(cols.shape)
        inv+=wt@np.column_stack([number[p] for p in KEYS])
        if j%20==0:
            print("Cap profiles",j,g.steps,flush=True)
    cols*=(2*np.arange(degree)+1)[:,None,None]
    return dict(profiles=cols,inventory=inv,keys=np.array([list(p)+[0]*(4-len(p)) for p in KEYS]))


def moments(bg,cube,profiles,cut,upper,count):
    """Project latitude *before* taking the cap. The sample orbits never define a cut."""
    sign=-1 if upper else 1
    width=1-cut if upper else cut
    u,w=leg.leggauss(96)
    y=(cut if upper else 0.)+width*(u+1)/2
    d=1 if upper else 2
    c=profiles[:count,:,[0,d,d+2,d+4]].copy()
    c[:,:,[1,3]]*=sign
    coeff={p:row for p,row in zip(KEYS,c.transpose(1,0,2))}
    proj=leg.legvander(2*bg.y-1,count-1).T*bg.w
    proj*=(2*np.arange(count)+1)[:,None]
    powers=np.array([0.,0.,-.5,-1.,0.])
    radius=lambda y:y if upper else 1-y
    face=radius(cut)**powers
    diff=-sign*powers*face/radius(cut)
    basis=leg.legvander(2*y-1,count-1)
    weights=(width/2)*(basis.T@(w[:,None]*radius(y)[:,None]**powers))
    edge={}
    for p in tc.MEANS:
        row=coeff[p] if p in coeff else coeff[tr.reverse(p)].conj()
        vec=np.column_stack((proj@cube[p],row))
        x=leg.legval(2*cut-1,vec)
        slope=2*leg.legval(2*cut-1,leg.legder(vec))
        edge[p]=np.stack((np.sum(weights*vec,axis=0),x*face,slope*face+x*diff))
    ref,face,slope=edge[()]
    share=ref[0]/(bg.w@cube[()])
    shift={}
    parts={}
    for p in sorted(tc.MEANS[1:],key=len):
        swept=sum((edge[a][1]+.5*slope*shift[a])*shift[b] for a,b in tc.fm.splits(p)
                  if a in shift and b in shift)
        base=edge[p][0]+sign*swept
        shift[p]=(share*(bg.w@cube[p])-base[0])/(sign*face[0])
        parts[p]=(base+sign*face*shift[p])[1:]
    return share.real,ref[1:].real,parts


def limits(ref,bounds,total,excess,F,N):
    """Necessary inventory test for the two actual moving cap means and their exterior."""
    e,m,p=ref[:3]
    de,dm,dp=bounds[:3]
    c=ob.witness()**(1/3)
    D=(1-c)*e+c*(.016*m-.033*p)
    cost_low=D-abs(1-c)*de-c*(.016*dm+.033*dp)
    high=total+excess
    upper=e+de
    require((upper-cost_low)/(high-cost_low)<F and 0<upper-cost_low<high-cost_low,
            "increasing in cap energy on comparison range")
    ceiling=F**.25*(upper-cost_low)**.75+(1-F)**.25*(high-upper)**.75
    energy_loss=(N-F**.25*(upper-cost_low)**.75)/(1-F)**.25
    require(energy_loss>0,"both regions needed")
    return dict(stationary_cost=D,minimum_cost=cost_low,maximum_total_energy=high,
                inventory_ceiling=ceiling,shortfall=N-ceiling,extra_energy=energy_loss**(4/3)+upper-high)


def analyze(s,data,inventory_limit):
    r=s.r
    g=r.bg
    _,cube=cx.scalars(g,s.fields)
    rate=sp.lapse(g,s.fields)
    def report(parts):
        row=tc.assess(parts,r.zs,rate,s.a)
        return row,row["absolute_envelope_2"]+row["absolute_envelope_4"]
    top=np.column_stack((data["profiles"][0][:,[0,5,6]],data["inventory"]))
    parts=sp.complete(dict(zip(tc.KEYS,top[1:])))
    whole,bound=report(parts)
    out=dict(stationary=top[0].real,whole=whole,whole_bound=bound,
             stationary_allowance=top[0,0].real-top[0,-1].real**(4/3))
    regions={}
    for label,y in (("narrow",CUT),("wide",2*CUT-1)):
        readings={}
        for count in (40,56,72):
            pair={}
            regions[label,count]=[]
            F=0.
            total=np.zeros(4)
            combined={p:0. for p in parts}
            for side,upper in (("high",True),("low",False)):
                frac,ref,raw=moments(g,cube,data["profiles"],y if upper else 1-y,upper,count)
                regions[label,count].append(raw)
                row,width=report(raw)
                F+=frac
                total+=ref
                pair[side]=dict(stationary=ref,share=frac,bound=width,details=row)
                for p in combined:
                    combined[p]+=raw[p]
            row,width=report(combined)
            pair["sum"]=dict(stationary=total,share=F,bound=width,details=row,
                       required=limits(total,width,top[0,0].real,bound[0],F,inventory_limit))
            readings[str(count)]=pair
        out[label]=readings
    out["directions"]={str(k):sign_tests(regions["narrow",k],regions["wide",k],
                                         r.zs,rate,s.a) for k in (56,72)}
    return out


def sign_tests(narrow,wide,zs,rate,launch):
    """Sufficient phase-uniform signs of proper-time changes at the two moving cuts."""
    from fractions import Fraction as F
    def add(a,b,s=1):
        return {p:a[p]+s*b[p] for p in tc.KEYS}
    high,low=narrow
    inside=add(high,low)
    whole=add(*wide)
    band=add(whole,inside,-1)
    rows={}
    for tag,x,pattern in (("high",high,"+-+-"),("low",low,"+++?"),
                          ("narrow",inside,"+-+-"),("wide",whole,"?+?+"),
                          ("band",band,"-+-+")):
        cases=[]
        for i,sg in enumerate(pattern):
            M=sp.matrices({p:x[p][i] for p in tc.KEYS},zs,rate)
            if sg=="?":
                terms=[]
                for j in range(3):
                    q=tc.fm.SUMS.index((j+1,j+1))
                    a=launch[j]/16
                    terms.append((a**2*M["change_2"][j,j]+a**4*M["change_4"][q,q]).real)
                require(min(terms)<0<max(terms),"opposite isolated-mode controls")
                cases.append(dict(sign="mixed",pure=terms))
                continue
            sign=1 if sg=="+" else -1
            forms=[tc.sd.lower_form([(sign,M[f"change_{2*k}"])],k,launch,F(1,100)) for k in (1,2)]
            proof=[tc.sd.cover(forms+[{}],j,F(1,16)) for j in range(3)]
            cases.append(dict(sign=sg,floor=min(row["floor"] for row in proof),
                              leaves=sum(row["leaves"] for row in proof)))
        rows[tag]=cases
    return rows
