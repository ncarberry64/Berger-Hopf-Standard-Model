"""Independent time-domain angular momentum flux and torque from the released slices."""
from math import factorial
import numpy as np
from numpy.polynomial import legendre as leg
from scipy.interpolate import make_interp_spline
from scipy.optimize import brentq
from . import smooth_sky as ss, timing_kinetic as kin, deformation_basis as db
from .gap_metric import require


class Frame:
    def __init__(self,r,sky,count=44):
        self.sky=sky
        g=sky.grid
        z=np.stack([g.orbit(t)[0] for t in g.times])
        y=(abs(z)**2).ravel()
        self.B=[]
        for m in range(4):
            if m==1:
                b=kin.basis(r.response,z)[2][...,0]
            else:
                b=db.basis((m,0),r.orders[0]).evaluate(y)[1][...,0]*(z/abs(z)).ravel()[:,None]**m
            self.B.append(b.copy())
        self.d=2*np.sqrt(y*(1-y))
        self.X=np.column_stack([np.broadcast_to(x,z.shape).ravel() for x in (g.x,g.y)])
        self.P=leg.legvander(2*y-1,count-1).T*(2*np.arange(count)+1)[:,None]
        self.P*=np.broadcast_to(sky.weight,z.shape).ravel()

    def __call__(self,obj):
        sky=self.sky
        w={m:x[0] for m,x in obj.x.items()}
        h,q,b=sky.motion(w)
        radial=[]
        for m,B in enumerate(self.B):
            i=2*sky.tests[m][0].shape[1]
            radial.append((B@w[m][i:i+B.shape[1]]).reshape(sky.shape))
        br=sky.values(np.stack(radial))
        h,b=sky.values(h),sky.values(b)
        q=np.moveaxis(sky.values(np.moveaxis(q[...,ss._I,ss._J],-1,1)),1,0)
        _,d,_,powers=ss._length(sky.velocity[:,None],q)
        H=h-b+(1+h)*d
        u=sky.values(obj.log)
        I=np.exp(u)
        # Recover exp(-Q)v in the reference orthonormal radial direction.
        cov=sum(((-1)**j/factorial(j))*a[0] for j,a in enumerate(powers))
        speed=(1+h)*cov/(1+d)-br
        # Mean of -I H_phi using a Fourier derivative on the unaveraged Hamiltonian.
        wavenumber=np.fft.fftfreq(sky.samples,1./sky.samples)
        derivative=np.fft.ifft((1j*wavenumber[:,None])*np.fft.fft(
                        H.reshape(sky.samples,-1),axis=0),axis=0).real
        torque=-(np.expm1(u).reshape(derivative.shape)*derivative).mean(axis=0)
        U=(I*speed).mean(axis=0).ravel()*self.d
        X=self.X
        values=np.column_stack((I.mean(axis=0).ravel()[:,None]*X,U[:,None]*X,torque))
        return self.P@values


def sample(series,cuts,profiles,count,degree=7):
    """Track amounts and calculate crossing, sweep and torque independently."""
    t,N=series[:,:2].T
    clock=make_interp_spline(t,N,k=degree).antiderivative()
    T=2*np.pi
    edges=[brentq(lambda u:clock(u)-clock(0.)-age,0.,t[-1]) for age in (0,T,2*T)]
    delta=cuts[:,:,0]-cuts[0,:,0]
    speed=make_interp_spline(t,delta,k=degree).derivative()(t)
    b=2*cuts[:,:,0]-1.
    x=profiles[:,:count]
    integ=leg.legint(x,lbnd=-1,axis=1)/2
    sign=np.array([-1.,1.,-1.,1.])[None,:,None]
    inside=np.einsum("tcn,tnd->tcd",leg.legvander(b,count),integ)*sign
    inside[:,::2,:]+=x[:,None,0,:]
    face=np.einsum("tcn,tnd->tcd",leg.legvander(b,count-1),x)
    flux=-sign*face[:,:,2:4]
    sweep=sign*speed[:,:,None]*face[:,:,:2]
    torque=np.zeros_like(flux)
    torque[:,:,0]=inside[:,:,4]
    torque=np.concatenate([torque,np.column_stack((x[:,0,4],np.zeros(len(x))))[:,None]],axis=1)
    padded=lambda v: np.pad(v,((0,0),(0,1),(0,0)))
    storage=np.concatenate([inside[:,:,:2],x[:,None,0,:2]],axis=1)
    rates=np.stack((padded(flux),padded(sweep),torque),axis=2)
    primitive=make_interp_spline(t,rates,k=degree).antiderivative()
    path=np.concatenate(((storage-storage[0])[:,:,None],primitive(t)-primitive(0)),axis=2)
    weighted=make_interp_spline(t,path*N[:,None,None,None],k=degree).antiderivative()
    mean=np.diff(weighted(edges),n=2,axis=0)[0]/T
    impulses=np.diff(make_interp_spline(t,path,k=degree)(edges),axis=0)
    def extend(x):
        return np.concatenate((x,x[...,:1,:]-x[...,1:,:].sum(axis=-2,keepdims=True)),axis=-2)
    # Store the actual rate samples, which are independent of the proper-time quadrature.
    require(np.max(abs(storage[:,4]-series[:,8:10]))<2.e-10,"same rotations")
    return extend(mean),extend(impulses),rates,storage
