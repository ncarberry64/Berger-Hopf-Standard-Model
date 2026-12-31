"""A coupled initial-value calculation in the unscaled physical basis.

The known particular solution is a time-dependent change of variables.
For t>=0 we evolve its residual with the complete finite loads. No rate,
shape or phase is supplied to the physical solution at the end of a step.
"""
from types import SimpleNamespace as NS
import numpy as np
from scipy import linalg as la
from . import triad as tr, smooth_local, smooth_sky, fourth_optical as fo
from . import fourth_launch as fl, even_feedback as ef
from .gap_metric import require


def models(r):
    result=[]
    for m in range(4):
        if m==1:
            t=tr.copy(r.first)
            t.keep=np.arange(t.ix.size)!=0
            trans=tr.dm.transitions(r.bg,t.key,0.,0,r.response.p.mode)
            def evaluate(y):
                h,q,b=tr.kin.basis(r.response,np.sqrt(y)+0j)
                return h,b,q
            ix=t.ix
            basis=NS(key=t.key,count=r.response.d.m,omega=range(ix.b.stop-ix.b.start),
                     kappa=range(ix.q.stop-ix.q.start),evaluate=evaluate)
        else:
            basis=tr.db.basis((m,0),r.orders[0])
            t=tr.df.even_fields(r.bg,basis,0.)
            trans=tr.dm.transitions(r.bg,t.key,0.,r.orders[1])
        slope=np.empty(len(trans.diag))
        for slot,sign in zip(trans.slices,(-1.,1.,1.,-1.)):
            slope[slot]=sign
        result.append(NS(test=t,trans=trans,slope=slope,basis=basis,
                         sky=slice(t.ix.h.start,t.ix.m)))
    return result


def operators(r,ts):
    grid=r.grid
    e=np.broadcast_to(0j,(grid.steps,*grid.x.shape))
    for t in ts:
        t.c=tr.dm.vertex(r.bg,t.test,t.trans)
        t.mat=tr.matrix(t.test,r.bg)
        _,direct,blocks,t.k=tr.kernel(grid,t.basis,[(e,e,np.broadcast_to(0j,e.shape+(6,)))])
        t.direct=.5*(direct+direct.T)
        t.blocks=.5*(blocks+blocks.swapaxes(1,2))


class Stage:
    """One cached diagonal solve, including Gauss, lapse, shift and optical poles."""
    def __init__(self,t,h):
        z=self.z=1j/h
        self.t=t
        self.diag=t.trans.diag+t.slope*z
        self.factor=z*t.slope/self.diag
        self.w=1/(z-t.k)
        self.k=t.test.keep
        self.elim=t.c[:,self.k].conj().T.copy()
        self.inv=-t.c[:,self.k]/self.diag[:,None]
        base,p,m=t.mat(0.),t.mat(1.),t.mat(-1.)
        c=(p-m)/2
        b=(p+m)/2-base
        self.history=z*np.hstack((c+z*b,b))
        self.other=self.history[~self.k]
        self.history=self.history[self.k]
        self.back=t.c[:,~self.k].conj().T
        op=t.mat(z)
        op[t.sky,t.sky]+=t.direct+np.einsum("i,ijk->jk",self.w,t.blocks)
        self.op=op[~self.k]
        a=op[np.ix_(self.k,self.k)]+self.elim@self.inv
        self.scale=np.maximum(abs(a).max(axis=1),1.)**-.5
        self.lu=la.lu_factor(a*np.outer(self.scale,self.scale))

    def step(self,initial,F,P,Y,weight):
        x,v,y,r,p=initial
        z,t=self.z,self.t
        b=self.factor*y-weight*Y/self.diag
        rhs=-weight*(F+z*(P-p))
        rhs[t.sky]-=z*(self.w@r)
        vec=rhs[self.k]+self.history@np.concatenate((x,v))-self.elim@b
        w=np.zeros_like(x)
        w[self.k]=self.scale*la.lu_solve(self.lu,self.scale*vec)
        matter=b+self.inv@w[self.k]
        poles=self.w[:,None]*(t.blocks@w[t.sky]+z*r)
        self.omitted=(self.op@w+self.back@matter-rhs[~self.k]
                      -self.other@np.concatenate((x,v)))
        return w,z*(w-x),matter,poles,P


def mirror(t,w,y):
    """Conjugate of the zero harmonic. Its transverse momentum basis includes i."""
    x=w.conj()
    x[t.test.ix.P]*=-1
    u=np.concatenate([y[t.trans.slices[j]].conj() for j in (1,0,3,2)])
    return x,u


def linear(t,w,y,z):
    v=t.c@w+(t.trans.diag+t.slope*z)*y
    F=t.mat(z)@w+t.c.conj().T@y
    k=t.sky
    F[k]+=t.direct@w[k]+(1/(z-t.k))@(t.blocks@w[k])
    return F,v


def history(r,ts,sky,even,cubic,third,degree=3,fourth=None):
    """Construct full retarded columns for a smooth weak initial history."""
    d=r.response.d
    G=fl.gaussian(r)[0]
    data={(i,):(G@x,x[:d.n]*d.scale[:d.n]) for i,x in enumerate(r.columns,1)}
    for keys,source in ((ef.PAIRS,even),(tr.TRIPLES,cubic),(tuple(third),None)):
        for j,p in enumerate(keys):
            if len(p)>degree:
                continue
            data[p]=(source[f"wave_{j}"],source[f"matter_{j}"]) if source is not None else (
                third[p].wave,third[p].matter)
            if p in tr.BEATS and p!=tr.reverse(p):
                data[tr.reverse(p)]=mirror(ts[0],*data[p])
    if fourth is not None:
        for p,case in fourth.items():
            require(len(p)==4 and sum(np.sign(p)) in (0,2),"retained fourth harmonic")
            data[p]=(case.wave,case.matter)
            if sum(np.sign(p))==0 and p!=tr.reverse(p):
                data[tr.reverse(p)]=mirror(ts[0],*data[p])
    columns=[[] for _ in ts]
    g=sky.grid
    motions={}
    empty={m:np.zeros(t.test.ix.size,complex) for m,t in enumerate(ts)}
    for p,(w,y) in data.items():
        m=sum(np.sign(p))
        key=(m,0)
        h,q,b=mot=tuple(a[m] for a in sky.motion({**empty,m:w}))
        motions[p]=mot
        if m:
            motions[tr.reverse(p)]=tuple(a.conj() for a in mot)
        z=tr.frequency(r.zs,p)
        H=h-.5*tr.kin.dot(sky.v,tr.kin.mv(q,sky.v))-b
        u=g.invert(g.direct(g.jet(H,key),key),key,z)/g.i0
        v=np.zeros_like(u)
        if len(p)>1:
            lower={}
            v=fo.source(g,p,motions,r.zs,lower=lower)[1]/g.i0
            for a,b in fo._splits(p):
                v-=.5*(lower[a]/g.i0)*(lower[b]/g.i0)
                for i,j in fo._splits(b):
                    v+=(lower[a]/g.i0)*(lower[i]/g.i0)*(lower[j]/g.i0)/3
                    for k,l in fo._splits(j):
                        v-=(lower[a]/g.i0)*(lower[i]/g.i0)*(lower[k]/g.i0)*(lower[l]/g.i0)/4
        F,Y=linear(ts[m],w,y,z)
        rhs=z*v-g.jet(v,key)[1]
        columns[m].append((p,z,w,z*w,y,F,Y,u+v,v,rhs))
    return columns


class Reference:
    def __init__(self,columns,a):
        self.data=[]
        for cases in columns:
            p,z,*arrays=zip(*cases)
            coeff=np.array([ef.product(a,q) for q in p])
            self.data.append((np.array(z),coeff,list(map(np.array,arrays))))

    def at(self,time):
        x={}
        forces=[]
        log=[]
        nl=[]
        source=[]
        for m,(z,coeff,arrays) in enumerate(self.data):
            c=coeff*np.exp(-1j*z*time)
            w,v,y,F,Y,u,b,du=[(c@a.reshape(len(c),-1)).reshape(a.shape[1:]) for a in arrays]
            x[m]=w,v,y
            forces.append((F,Y))
            log.append(u)
            nl.append(b)
            source.append(du)
        return NS(x=x,force=forces,log=np.stack(log),nl=np.stack(nl),source=np.stack(source))


def full(ref,a):
    return {m:tuple(u+v for u,v in zip(ref.x[m],a[5*m:5*m+3])) for m in range(4)}


def sky_state(ref,a):
    return ref.log+a[-2]+a[-1]


class Evolution:
    """Residual equations about a freely slipping particular solution."""
    def __init__(self,ts,sky,local,dt):
        self.ts,self.sky,self.local,self.dt=ts,sky,local,dt
        self.h=dt*(1-1/np.sqrt(2))
        self.steps=[Stage(t,self.h) for t in ts]

    def start(self,ref):
        x=[]
        for m,(t,(_,P,_)) in enumerate(zip(self.ts,self.local(ref.x))):
            x.extend(np.zeros_like(u) for u in ref.x[m])
            x.extend((np.zeros((len(t.k),P[t.sky].size),complex),P))
        return (*x,np.zeros_like(ref.log),np.zeros_like(ref.log))

    def stage(self,initial,ref,weight,tol):
        z=1j/self.h
        sky,g=self.sky,self.sky.grid
        def inverse(F):
            out=np.stack([g.invert(a,(m,0),z) for m,a in enumerate(F)])
            out[0]=out[0].real
            return out
        a=initial
        base=sky.drive(sky.motion([ref.x[m][0] for m in range(4)]))
        for it in range(12):
            x=full(ref,a)
            motion=sky.motion([x[m][0] for m in range(4)])
            du,extra=sky.evaluate(sky_state(ref,a),motion)
            drive=sky.drive(motion)
            linear=inverse(z*initial[-2]+1j*(drive-base))
            nl=inverse(z*initial[-1]+weight*(1j*(du-drive)-ref.source))
            force=sky.linear(ref.nl+nl)
            data=self.local(x)
            new=[]
            for m,(step,t,(f,p,y)) in enumerate(zip(self.steps,self.ts,data)):
                F,Y=ref.force[m]
                f+=F
                f[t.sky]+=extra[m]+force[m]
                new.extend(step.step(initial[5*m:5*m+5],f,p,y+Y,weight))
            b=(*new,linear,nl)
            err=max(np.max(abs(x-y)) for x,y in zip(a,b))
            if err<tol:
                return b,it+1,err
            a=b
        raise ValueError(f"stage defect {err:.6g}")

    def advance(self,state,ref,time,width,tol=2.e-11,regular=False):
        # Smooth constraint preparation occupies only negative time.
        def weight(t):
            u=np.clip(1+t/width,0.,1.)
            if regular:
                from scipy.special import betainc
                return betainc(8,8,u)
            return u**4*(35+u*(-84+u*(70-20*u)))
        a,i,e=self.stage(state,ref.at(time+self.h),weight(time+self.h),tol)
        p=tuple(u+(1+np.sqrt(2))*(v-u) for u,v in zip(state,a))
        end=ref.at(time+self.dt)
        b,j,f=self.stage(p,end,weight(time+self.dt),tol)
        return b,end,max(i,j),max(e,f)
