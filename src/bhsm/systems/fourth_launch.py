"""Cubic shape transients and quartic mean transfer for the canonical launch."""
from types import SimpleNamespace as NS
import numpy as np
from scipy import linalg as la
from . import finite_induction as fi, finite_comparison as comp, triad as tr
from . import even_feedback as ef, fourth_mean as fm
from .gap_metric import require


def gaussian(r):
    """Map pencil columns to physical fields including linear Gauss response."""
    d=r.response.d
    t=tr.copy(r.first)
    t.z=0.
    ix=t.ix
    trans=tr.dm.transitions(r.bg,tr.df.A,0.,0,r.response.p.mode)
    c=tr.dm.vertex(r.bg,t,trans)
    op=tr.matrix(t,r.bg)(0.)
    g=np.zeros((ix.size,len(d.g)),complex)
    for part,other in [(ix.A,slice(d.n,d.n+d.k)),(ix.P,slice(d.n+d.k,d.c)),
            (slice(1,ix.u.stop),slice(d.s,d.q.start)),(ix.h,slice(d.r,d.r+d.m)),
            (ix.b,slice(d.r+d.m,None)),(ix.q,d.q)]:
        g[part,other]=np.diag(d.scale[other])
    el=np.r_[ix.V.start:ix.V.stop,ix.L.start:ix.L.stop]
    b=op[el]@g
    b[:,:d.n]+=c[:,el].conj().T*d.scale[:d.n]
    g[el]=-la.solve(op[np.ix_(el,el)],b)
    sign=np.empty(d.n)
    for q,k in zip(trans.slices,(1.,-1.,-1.,1.),strict=True):
        sign[q]=k
    return g,c,sign,[slice(trans.slices[i].start,trans.slices[i+1].stop) for i in (0,2)]


def column(r,z,f,y):
    """Reinsert velocity and free optical poles for an unmatched cubic."""
    d,ix=r.response.d,r.first.ix
    x=np.zeros(len(d.g),complex)
    x[:d.n]=y
    x[d.n:d.n+d.k],x[d.n+d.k:d.c]=f[ix.A],f[ix.P]
    x[d.s:d.q.start],x[d.q]=f[ix.u][1:],f[ix.q]
    x[d.r:d.r+d.m],x[d.r+d.m:]=f[ix.h],f[ix.b]
    x=x/d.scale
    rays=slice(d.c,d.s)
    x[rays]=d.h[rays][:,r.jx]@x[r.jx]/((z-d.rates)*d.g.diagonal()[rays])
    sp=slice(d.s+d.d,d.r)
    left=z*d.g[sp]-d.h[sp]
    x[sp]=la.solve(left[:,sp],-left@x)
    return x


def prepare(r,fields,columns,data,a,order):
    d=r.response.d
    s=fi.Brightness(r,order,4)
    rr={}
    comp.coefficients(r,s,rr)
    g,c,sign,cuts=gaussian(r)
    lmb=-1j*(r.zs-r.k)
    v=s.vertex(r.columns[:,r.jx])
    generator=v*(a/(r.zs-r.k))[:,None]
    i1=s.lift(generator*s.D)
    i2=s.advect(i1,1j*generator)/2
    i3=s.advect(i2,1j*generator)/3
    modes=[]
    error=0.
    for j,p in enumerate(tr.TRIPLES):
        z=tr.frequency(r.zs,p)
        i=np.argmin(abs(r.k-z.real))
        wave=columns[f"wave_{j}"]
        x=column(r,z,wave,columns[f"matter_{j}"])
        matched=p in ef.TRIPLES
        if matched:
            require(r.k[i]==tr.frequency(r.k,p),"matched output")
            drive=data[f"return_{ef.TRIPLES.index(p)}"].sum(axis=0)
            original=tr.timing_series.forced(d,z,drive[:,None])[:,0]
            error=max(error,la.norm(original-x)/la.norm(original))
        modes.append(NS(p=p,i=i,x=x,nonlinear=wave-g@x,matched=matched,z=z,
                        a=ef.product(a,p),rr=rr[p][r.jx] if matched else None))
    y1=r.columns[:,:d.n].T
    projected=c@g@r.columns.T
    for j in range(3):
        trans=tr.dm.transitions(r.bg,tr.df.A,r.zs[j],0,r.response.p.mode)
        error=max(error,la.norm(projected[:,j]+trans.diag*y1[:,j]))
    ops={}
    rows=[fm.numbers(r.bg,key,fields,ops,r.zs) for key in fm.QUARTETS]
    beats=[fm.numbers(r.bg,key,fields,ops,r.zs) for key in tr.BEATS]
    return NS(r=r,d=d,s=s,a=a,i2=i2,i3=i3,modes=modes,rows=rows,beats=beats,sign=sign,
              left=la.pinv(y1),cuts=cuts,c=c,g=g,h1=projected,vertex=v,lam=lmb,error=error)

def forced(m,time):
    """Particular third-order solutions and already counted resonant optical force."""
    p=np.zeros((2,*m.r.columns.shape),complex)
    nl=np.zeros(m.g.shape[0],complex)
    direct=np.zeros((3,len(m.r.jx)),complex)
    for v in m.modes:
        phase=v.a*np.exp(-1j*(v.z-m.r.k[v.i])*time)
        p[int(not v.matched),v.i]+=phase*v.x
        if v.matched:
            direct[v.i]+=phase*v.rr
        else:
            nl+=v.a*np.exp(-1j*v.z*time)*v.nonlinear
    return p,nl,direct


def transfer(m,w,t):
    """Directly integrate the Hamiltonian source, without a target number."""
    r,d=m.r,m.d
    carriers=np.exp(-1j*r.k*t)
    phase=m.a*np.exp(-1j*r.zs*t)
    y1=phase@r.columns[:,:d.n]
    h1=m.h1@phase
    def current(x,gauss=0.):
        y=x[:d.n]
        h=m.c@(m.g@x+gauss)
        term=m.sign*(h1.conj()*y+h.conj()*y1)
        return 2*np.array([term[cut].sum().imag for cut in m.cuts])
    old_proxy=np.zeros(2)
    ret,nl,_=forced(m,t)
    da=(m.left*(ret[0]+w[0])[:,:d.n]).sum(axis=1)*carriers
    for u in m.beats:
        i,j=-u.key[0]-1,u.key[1]-1
        delta=phase[i].conj()*da[j]+da[i].conj()*phase[j]
        old_proxy+=(1 if i==j else 2)*(-1j*u.z*u.mean*delta).real
    # The retarded mean is differenced analytically. Integrate only the change
    # of forcing for a different cubic preparation. Row 0 retains the original
    # projected pair drive. Row 1 adds the full physical mean on those shapes.
    # Row 2 also restores the six rapidly varying cubic shapes.
    matched=current(carriers@w[0])
    same=matched+current(-carriers@ret[1],-nl)
    full=matched+current(carriers@w[1])
    return np.array([old_proxy,same,full])


def outside(m,w,t):
    """Evaluate the squared terms only after evaluating the response."""
    p,_,_=forced(m,t)
    r,d=m.r,m.d
    phase=m.a*np.exp(-1j*r.zs*t)
    y1=phase@r.columns[:,:d.n]
    other=fm.total(m.rows,r.zs,m.a,t,"other")[1]
    def interference(x):
        v=np.exp(-1j*r.k*t)@x[:,:d.n]
        return 2*np.array([np.vdot(y1[q],v[q]).real for q in m.cuts])
    old=other+interference(p[0]+w[0])
    return np.stack([old,old,old+interference(p[1]+w[1])])


def stage(m,st,start,t):
    s=m.s
    h=st.dt
    w,b2,b3,y=start
    phase=m.a*np.exp(m.lam*t)
    field=m.vertex*phase[:,None]
    linear=s.lift(field*s.D/(m.r.zs-m.r.k)[:,None])
    b2=b2+h*s.advect(linear,field)
    b3=b3+h*s.advect(b2,field)
    extra=(s.VT@(b3[s.pick]*s.w)[:,:,None])[:,:,0]-forced(m,t)[2]
    result=np.empty_like(w)
    for i in (0,1):
        base,old=st.base_fields(w[i])
        if i==0:
            base+=(st.send@extra[:,:,None])[:,:,0]
        result[i][:,st.u]=base
        result[i][:,st.rays]=old+st.ray*(base[:,st.rp]@st.coupling.T)
    return result,b2,b3,y+h*transfer(m,result,t)


def shifted(m,w):
    """Source in the three product frames, including both signs independently."""
    term=0.
    for i,x in enumerate(w):
        y=x[:m.d.n]
        h=m.c@(m.g@x)
        term+=m.sign*((m.h1[:,i]*m.a[i]).conj()*y+h.conj()*m.a[i]*m.r.columns[i,:m.d.n])
    return 2*np.array([term[q].sum().imag for q in m.cuts])


def impulse(m,st,w,t,i3):
    # The optical load changes to exp(i conjugate(z_i) t) times the physical
    # frame source. No number or endpoint measurement enters this solve.
    r=m.r
    direct=forced(m,t)[2]
    f=(m.s.VT@(i3[m.s.pick]*m.s.w)[:,:,None])[:,:,0]-direct
    load=np.exp(1j*r.zs.conj()*t)[:,None]*(np.exp(-1j*r.k*t)@f)
    out=np.empty_like(w)
    for i in (0,1):
        base,old=st.base_fields(w[i])
        if i==0:
            base+=(st.send@load[:,:,None])[:,:,0]
        out[i][:,st.u]=base
        out[i][:,st.rays]=old+st.ray*(base[:,st.rp]@st.coupling.T)
    return out,shifted(m,out.sum(axis=0))

def trial(m,dt,end=2.):
    st=fi.Step(m.s,dt*fi.GAMMA)
    sr=tr.copy(m.r)
    sr.k=m.r.zs.conj()
    product=fi.Step(NS(r=sr),st.dt)
    initial=-forced(m,0.)[0]
    state=(initial,m.i2,m.i3,np.zeros((3,2)))
    psi=np.repeat(initial.sum(axis=1)[:,None,:],3,axis=1)
    total=np.zeros(2)
    start=outside(m,initial,0.)
    mean0=fm.total(m.rows,m.r.zs,m.a,0.,"mean")
    peak=0.
    history=[]
    for j in range(round(end/dt)):
        v=stage(m,st,state,j*dt+st.dt)
        mt,s1=impulse(m,product,psi,j*dt+st.dt,v[2])
        old=tuple(x+(1+np.sqrt(2))*(y-x) for x,y in zip(state,v))
        state=stage(m,st,old,(j+1)*dt)
        psi,s2=impulse(m,product,psi+(1+np.sqrt(2))*(mt-psi),(j+1)*dt,state[2])
        total+=dt*((1-fi.GAMMA)*s1+fi.GAMMA*s2)
        peak=max(peak,la.norm(v[0]),la.norm(state[0]))
        time=(j+1)*dt
        if abs(time-.5)<1.e-12 or abs(time-end)<1.e-12:
            term=outside(m,state[0],time)[2]
            part=fm.total(m.rows,m.r.zs,m.a,time,"mean")
            history.append(np.stack([term,state[-1][2]+part,total+part]))
    delta=outside(m,state[0],end)-start
    response=state[-1].copy()
    change=fm.total(m.rows,m.r.zs,m.a,end,"mean")-mean0
    response[1:]+=change
    actual=change+total
    w=np.exp(-1j*m.r.k*end)@state[0].sum(axis=0)[:,:m.d.n]
    control=np.exp(1j*m.r.zs.conj()*end)[:,None]*w
    change=history[1]-history[0]
    return dict(dt=dt,t=end,late=change,late_defects=change[1:]+change[0],outside=delta,response=response,defect=delta+response,
                product_response=actual,product_defect=actual+delta[2],peak=peak,
                frame_error=la.norm(psi.sum(axis=0)[:,:m.d.n]-control)/la.norm(control))
