"""Independent differentiation of the retained three-harmonic action with a free M4 Maxwell sector.
No prescribed force, trajectory or event flux. See Cap.md for domain and limitations.
"""
from pathlib import Path
import os,json,csv
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
import numpy as np
import jax
jax.config.update('jax_enable_x64',True)
import jax.numpy as j
from scipy.linalg import null_space
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre
folder=Path(__file__).resolve().parent
data=folder/'data'
start={k:np.array(v) for k,v in json.loads((data/'start.json').read_text()).items()}
R0=(343/5)**(1/6);kap=15*5**(1/3)/4;vol=4*np.pi**4;vac=59/30
s=np.array([-1.,1.,-1.])
def write(name,rows):
    with (data/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def trace(x):
    q=x[:10];b=-s@q[7:]
    c=q[0];w=c+s@q[1:4]-np.log(np.cosh(2*b))/2
    dw=np.r_[1.,s,0.,0.,0.,np.tanh(2*b)*s]
    return c,w,np.exp(s@x[20:23]),R0*np.exp(w)/2,dw
def chart(p=s/3):
    # columns for dc at fixed w and dw at fixed c, hidden shape frozen in this chart
    return np.column_stack([np.r_[1.,-p,np.zeros(6)],np.r_[0.,p,np.zeros(6)]])
def basis(n):
    xx,jw=roots_legendre(n);chi=(xx+1)*np.pi/8
    def jets(k):
        w=4*np.arange(k,k+3)
        return np.cos(np.outer(chi,w)),-w*np.sin(np.outer(chi,w))
    J,dJ=jets(0);L,dL=jets(1)
    win=np.sin(2*chi)**2;der=2*np.sin(4*chi)
    def f(a):return a[:,None]
    M=f(win)*J;Md=f(der)*J+f(win)*dJ
    sh=f(np.sin(4*chi))*J
    sd=f(4*np.cos(4*chi))*J+f(np.sin(4*chi))*dJ
    loc=1-4*(-.5+2*chi/np.pi-np.sin(4*chi)/(2*np.pi))**2
    return tuple(map(j.asarray,(chi,jw*np.pi/8,L,dL,M,Md,sh,sd,loc)))
def components(x,E,arr):
    chi,weights,L,dL,M,dM,sh,ds,loc=arr
    q,v,m=x[:10],x[10:20],x[20:]
    u=q[0]+L@q[1:4];b=M@q[7:];z=M@q[4:7]
    su=dL@q[1:4];sb=dM@q[7:];sz=dM@q[4:7]
    ru=v[0]+L@v[1:4];rb=M@v[7:];rz=M@v[4:7]
    ca,si=j.cos(chi),j.sin(chi)
    a=R0*j.exp(u+b)*ca; b0=R0*j.exp(u-b)*si;C=R0*j.exp(u+z)
    ar=su+sb-si/ca;br=su-sb+ca/si
    N=j.exp(L@m[:3]);shift=sh@m[3:]
    rates=j.stack((ru+rz-shift*(su+sz)-ds@m[3:],ru+rb-shift*ar,ru-rb-shift*br))/N
    count=j.array([1.,3.,3.])
    adm=count@(rates*rates)-(count@rates)**2
    S=(a*b0)**3
    X=C**(-2)+3*(ca/a)**2+3*(si/b0)**2-(shift/N)**2
    dV=weights*C*S*N
    grav=dV@(3/a**2+3/b0**2-kap/2+.5*adm)+weights@(3*S*N/C*((dL@m[:3])*(ar+br)+ar**2+br**2+3*ar*br))
    matter=-dV@(loc*(.5*X+.125*X**4))
    rot=-.125/vol**2/(dV@(loc*(1+X**3)/N**2))
    wall=q[0]+s@q[1:4]-.5*j.log(j.cosh(2*(s@q[7:])))
    factor=2*j.exp(s@m[:3]-wall)/R0
    return j.stack((grav,matter,rot,-vac*factor,-E*factor))
def lag(x,E,arr):return components(x,E,arr).sum()
@jax.jit
def jet(x,E,arr):
    return lag(x,E,arr),jax.grad(lag)(x,E,arr),jax.hessian(lag)(x,E,arr)
@jax.jit
def sector(x,E,arr):return jax.jacrev(components)(x,E,arr)
def evaluate(x,E,arr):
    L,g,D=map(np.asarray,jet(x,float(E),arr));v=x[10:20]
    C=np.r_[g[20:],v@g[10:20]-L]
    rhs=np.r_[g[:10],np.zeros(6)]-D[10:,:10]@v
    y=np.linalg.solve(D[10:,10:],rhs)
    return np.r_[v,y],C,g,D
def velJac(x,E,arr):
    _,_,g,H=evaluate(x,E,arr)
    return np.vstack([H[20:,10:20],x[10:20]@H[10:20,10:20]])
def prepare(base,E,arr,z=0.):
    # Keep all q,m and both observed rates, solve seven constraints by varying hidden rates.
    J=np.vstack((np.eye(10)[0],trace(base)[4]))
    U=null_space(J)
    F=velJac(base,0.,arr)@U
    a=null_space(F)[:,0]
    if a[np.argmax(abs(a))]<0:a=-a
    v=np.zeros(8)
    for i in range(14):
        x=base.copy();x[10:20]+=U@v
        _,C,_,_=evaluate(x,E,arr)
        if max(abs(C))<3e-12 and abs(a@v-z)<2e-14:return x
        v+=np.linalg.solve(np.vstack((velJac(x,E,arr)@U,a)),np.r_[-C,z-a@v])
    raise ValueError(('constraint preparation failed',E,z,max(abs(C))))
def obs(x,E,arr):
    dx,C,g,H=evaluate(x,E,arr)
    c,w,N,R,J=trace(x);v=x[10:20];a=dx[10:20]
    dc=v[0];dw=J@v
    ddw=J@a-2*(s@v[7:])**2/np.cosh(2*(s@x[7:10]))**2
    accel_w=(ddw-dw*(s@dx[20:23]))/N**2
    accel_c=(a[0]-dc*(s@dx[20:23]))/N**2
    # Evaluate action sector loads with no acceleration or exterior input used.
    W=np.asarray(sector(x,float(E),arr))[:,:10]
    pairs=W@chart();alt=W@chart(-np.eye(3)[0])
    net=pairs.sum(0);mom=g[10:20]@chart()
    assert max(abs(W.sum(0)-g[:10]))<2e-10
    assert max(abs(pairs[-1]-np.array([0.,E*N/R])))<1.e-11
    return dict(c=c,w=w,d=c-w,N=N,R=R,cr=dc/N,wr=dw/N,dr=(dc-dw)/N,
          aw=accel_w,ad=accel_c-accel_w,ac=accel_c,tidal=accel_w+(dw/N)**2,
          A=net[0],B=net[1],A_alt=alt.sum(0)[0],B_alt=alt.sum(0)[1],
          pc=mom[0],pw=mom[1],con=max(abs(C)),condition=np.linalg.cond(H[10:,10:]),
          **{stem+'_'+name:pairs[i,k] for k,stem in enumerate(['A','B']) for i,name in enumerate(['grav','eta','rot','vac','em'])})
def rate_tau(x,E,arr):
    return evaluate(x,E,arr)[0]/trace(x)[2]
def trajectory(x,E,arr,end=1.5e-5,div=8):
    def rhs(t,Y):
        X=Y[:26]
        _,_,N,R,_=trace(X)
        dx,_,g,_=evaluate(X,E,arr)
        return np.r_[dx/N,g[:10]@chart()/N,1/R,1/N]
    t=np.linspace(0,end,25)
    res=solve_ivp(rhs,[0,end],np.r_[x,0.,0.,0.,0.],method='DOP853',rtol=1e-11,atol=1e-15,t_eval=t,max_step=end/div)
    assert res.success
    rows=[]
    for t0,Y in zip(t,res.y.T):
        row=obs(Y[:26],E,arr)
        if not rows:pc,pw=row['pc'],row['pw']
        row.update(tau=t0,clock=Y[-1],phase2=2*Y[-2],phase5=5*Y[-2],
          balance_c=row['pc']-pc-Y[26],balance_w=row['pw']-pw-Y[27])
        rows.append(row)
    return rows
