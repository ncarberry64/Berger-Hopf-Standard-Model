"""Covariant residual checks against the single-axis Hessian and finite ADM action."""
from types import SimpleNamespace as SN

import numpy as np
from scipy.linalg import expm_frechet
from scipy.special import roots_legendre

from bhsm.systems import coupled_frame, coupled_geometry as geo
from bhsm.systems import deformation_gravity as dg, selection_modes as sm


def blank(nodes, count, key, z):
    modes=SN(key=key,z=z)
    for name, shape in (("u",()),("h",()),("b",(3,)),("q",(3,3))):
        for suffix in ("","r"):
            setattr(modes,name+suffix,np.zeros((nodes,count)+shape,complex))
    return modes

def trial(n=96, j=6, gamma=.025, z=1.22+.002j):
    y,w=roots_legendre(n)
    y,w=(1+y)/2,w/2
    speed=2*np.sqrt(y*(1-y))
    u=(2*y-1)**2-1/3
    du=4*(2*y-1)
    lap=32*y*(1-y)+4*(1-2*y)*du
    state=(None,(u,du,lap,None))
    a=SN(y=y,w=w,lam=3*gamma)
    parent=SN(gamma=gamma,mode=SN(a=a),number=j-1)
    bg=SN(y=y,w=w,S=1+gamma*u,Sr=gamma*speed*du,ell=1.5,gamma=gamma)
    t=blank(n,6*j,(1,0),z)
    f,g=sm.radial(y,1,0,j)
    t.u[:,:j],t.ur[:,:j]=f,g*speed[:,None]
    t.h[:,j:2*j],t.hr[:,j:2*j]=f,g*speed[:,None]
    q=geo.basis(y,j)
    t.q[:,2*j:4*j]=q
    # Centered derivative in the angular coordinate toward increasing y.
    r=np.arcsin(np.sqrt(y))
    h=1.e-5
    for step,weight in ((-2,1),(-1,-8),(1,8),(2,-1)):
        lat=np.sin(r+step*h)**2
        t.qr[:,2*j:4*j]+=weight*geo.basis(lat,j)/(12*h)
        t.br[:,4*j:]+=weight*coupled_frame.vector_data(lat,j)[0]/(12*h)
    t.b[:,4*j:]=coupled_frame.vector_data(y,j)[0]
    return bg,t,parent,state,q


def test_matches_angular_hessian_on_variable_scale():
    bg,t,p,s,q=trial()
    out=dg.linear(bg,t)
    b=geo.bending(p,s,q)
    f=geo.geometry(p,s,6)
    def check(a, expected):
        np.testing.assert_allclose(a, expected, atol=4.e-8, rtol=0.)
    check(out[12:24,12:24], b.stiffness-t.z**2*b.mass)
    check(out[:6,12:24], b.us)
    check(out[6:12,12:24], b.hs)
    check(out[24:,24:], f.shift+f.cross.T@f.motion[1:])
    check(out[1:6,24:], t.z*f.cross[:-1])
    check(out[12,24:], t.z*f.cross[-1])
    check(out, out.T)


def _synthetic(bg, seed):
    rng=np.random.default_rng(seed)
    out=blank(len(bg.y),1,(0,0),.36j)
    for k,v in vars(out).items():
        if isinstance(v,np.ndarray):
            v[:]=rng.normal(scale=.16,size=v.shape)
            if k in ("q","qr"):
                v[:]=.5*(v+v.swapaxes(-2,-1))-np.eye(3)*v.trace(axis1=-1,axis2=-2)[...,None,None]/3
    return out


def _column(t):
    return SN(**{k:v[:,0] if isinstance(v,np.ndarray) else v for k,v in vars(t).items()})


def _action(bg, j, wave):
    # Exact metric and Frechet derivatives. Integrate the connection divergence
    # without using metric compatibility to simplify the resulting expression.
    u,du,ut,h,dh,b,db,q,dq,qt=wave
    s=bg.S[j]+u
    ds=du+[bg.Sr[j],0.,0.]
    f=1+h
    m,mt=expm_frechet(q,qt)
    inv=np.linalg.inv(m)
    dm=np.array([expm_frechet(q,x,compute_expm=False) for x in dq])
    conn=.5*np.einsum("kl,ijl->kij",inv,dm+dm.transpose(1,0,2)-dm.transpose(1,2,0))
    winv=f*s*s*inv
    derivative=np.einsum("i,jk->ijk",s*s*dh+2*s*f*ds,inv)-f*s*s*(inv@dm@inv)
    spatial=2*np.trace(winv)-np.sum(derivative*conn)-np.einsum("ij,kil,ljk",winv,conn,conn)
    spatial+=6*f*(ds@inv@ds)+4*s*(ds@inv@dh)-2*bg.ell*f*s**4
    lie=db@m+m@db.T+np.einsum("i,ijk->jk",b,dm)
    k=(inv@(mt-lie)+2*(ut-b@ds)/s*np.eye(3))/(2*s*f)
    kinetic=f*s**4*(np.trace(k@k)-np.trace(k)**2)
    return -(spatial+kinetic)/(2*bg.gamma)


def test_action_through_three_forced_orders():
    bg=SN(y=np.array([.23,.61]), w=np.array([.37,.63]), S=np.array([1.1,.92]),
          Sr=np.array([.05,-.14]), ell=1.48, gamma=.031)
    w=_column(_synthetic(bg,73))
    t=_synthetic(bg,14)
    # Extract monomials by a tensor product of interpolation rules. The test
    # derivative carries opposite total frequency by time integration by parts.
    size=9
    points=.045*np.cos((np.arange(size)+.5)*np.pi/size)
    interp=np.linalg.inv(np.vander(points, increasing=True))
    a=dg._jets(bg.y,w,w.key,w.z)
    for order in (1,2,3):
        b=dg._jets(bg.y,_column(t),t.key,-order*w.z)
        value=np.zeros((size,size),complex)
        for i,x in enumerate(points):
            for l,y in enumerate(points):
                for j,weight in enumerate(bg.w):
                    data=[x*a[k][j]+y*b[k][j] for k in a]
                    value[i,l]+=weight*_action(bg,j,data)
        expected=interp[order]@value@interp[1]
        measured=dg.residual(bg,[w]*order,t)[0]
        assert abs(measured-expected)<2.e-7


def test_duplicate_factorials_and_batch():
    bg,t,*_=trial(n=50,j=3)
    a=_column(t)
    actual=dg.residual(bg,[a],t)
    np.testing.assert_allclose(actual,dg.linear(bg,t)[:,0],atol=1.e-9,rtol=0.)
    b=_column(t)
    c=_column(t)
    np.testing.assert_allclose(6*dg.residual(bg,[a]*3,t),dg.residual(bg,[a,b,c],t),atol=1.e-8)
