"""Positive collisionless sky in the time domain on a common moving surface.

The azimuthal coefficients m=0,1,2,3 have their full flight-angle dependence.
Negative coefficients are the real partners. The field equations already
include the background, optical Hessian and linear sky, so only their finite
remainder is sent back by evaluate. The sky itself feels the full Hamiltonian.
"""
from math import factorial

import numpy as np

from . import deformation_basis, timing_kinetic as kin
from .gap_metric import require


_I = [0,1,2,0,0,1]
_J = [0,1,2,1,2,2]
_FULL = [[0,3,4],[3,1,5],[4,5,2]]


def _mv(q,v):
    a,b,c,d,e,f = q
    x,y,z = v
    return np.stack((a*x+d*y+e*z,d*x+b*y+f*z,e*x+f*y+c*z))


def _dot(u,v):
    return u[0]*v[0]+u[1]*v[1]+u[2]*v[2]


def _outer(u,v):
    """Contraction with symmetric tests, in xx,yy,zz,xy,xz,yz order."""
    a,b,c = u
    x,y,z = v
    return np.stack((a*x,b*y,c*z,a*y+b*x,a*z+c*x,b*z+c*y))


def _length(v,q):
    """L=sqrt(v exp(-Q) v), its linear part and cancellation-free remainder.

    Use the symmetric-matrix infinity norm to bound both exponential and
    Frechet derivative tails. Keep products Q^j v for the pressure below.
    The orthonormal velocity has exact unit length in the constant term.
    """
    a,b,c,d,e,f = np.max(abs(q).reshape(6,-1),axis=1)
    radius = max(a+d+e,b+d+f,c+e+f)
    require(np.isfinite(radius) and radius < 10., "finite strain for optical length")
    n = 2
    term = np.exp(radius)*radius**3/6
    while term > 1.e-16:
        n += 1
        term *= radius/(n+1)
    powers = [v,_mv(q,v)]
    for _ in range(2,n+1):
        powers.append(_mv(q,powers[-1]))
    ell = -.5*_dot(v,powers[1])
    high = _dot(v,sum(((-1.)**j/factorial(j))*powers[j] for j in range(2,n+1)))
    delta = 2*ell+high
    d = delta/(1+np.sqrt(1+delta))
    return ell,d,.5*(high-d*d),powers


def _stress(powers,r,s):
    """Nonlinear part of (1+h) exp(u) d_Q(v exp(-Q) v)/(2 L).

    r is the prefactor (1+h) exp(u)/L minus one. s also removes its
    linear term. Insert the symmetric test into every remaining slot of
    the exponential. Positions related by transposition are paired.
    """
    v,y = powers[:2]
    n = len(powers)-1
    out = _outer(v,r*y-s*v)
    for k in range(n//2+1):
        right = sum((((-1.)**(j+k+1))*(1 if j==k else 2)/factorial(j+k+1))*powers[j]
                    for j in range(max(k,2-k),n-k+1))
        out += (1+r)*_outer(powers[k],right)
    return .5*out


class Transport:
    """Physical unscaled wave arrays in, unscaled [h,b,q] forces out."""

    def __init__(self,r,grid,samples=16):
        require(samples>=13, "resolve products of m<=3 jets with m<=6 Hamiltonian")
        self.grid,self.samples = grid,samples
        self.shape = (grid.steps,*grid.x.shape)
        z,_,v = map(np.stack,zip(*(grid.orbit(t) for t in grid.times)))
        self.v = v
        self.velocity = np.moveaxis(v,-1,0)
        self.vv = _outer(self.velocity,self.velocity)
        self.weight = grid.i0*grid.weights/grid.steps
        self.c = 4+(grid.x*grid.dx+grid.y*grid.dy)/grid.i0
        self.slope = grid.dx/grid.i0
        require(np.min(grid.i0)>0,"positive initial sky")
        self.tests = {}
        phase = (z/abs(z)).ravel()[:,None]
        for m in range(4):
            if m==1:
                h,t,b = kin.basis(r.response,z)
            else:
                basis = deformation_basis.basis((m,0),r.orders[0])
                h,b,t = basis.evaluate((abs(z)**2).ravel())
                carrier = phase**m
                h = h*carrier
                b = b*carrier[...,None]
                t = t*carrier[...,None,None]
            shift = np.einsum("nki,ni->nk",b,v.reshape(-1,3))
            tensor = np.moveaxis(t[:,:,_I,_J],-1,0).reshape(6*len(h),-1)
            self.tests[m] = (np.ascontiguousarray(h),np.ascontiguousarray(shift),
                             np.ascontiguousarray(tensor))
        ang = 2*np.pi*np.arange(samples)/samples
        modes = np.exp(1j*ang[:,None]*np.arange(7))
        self.outgoing = {}
        self.incoming = {}
        for size in (4,7):
            a = modes[:,:size]
            f = a*np.r_[1.,2.*np.ones(size-1)]
            self.outgoing[size] = np.hstack([f.real,-f.imag])
            self.incoming[size] = np.vstack([a.T.real,-a.T.imag])/samples

    def motion(self,w):
        """Each w[m] is a full raw wave, starting with u,h,b,q."""
        hs,qs,betas = [],[],[]
        for m,(h,b,q) in self.tests.items():
            a = h.shape[1]
            j = 2*a+b.shape[1]
            x = w[m]
            hs.append((h@x[a:2*a]).reshape(self.shape))
            betas.append((b@x[2*a:j]).reshape(self.shape))
            pack = (q@x[j:j+q.shape[1]]).reshape(6,*self.shape)
            qs.append(np.moveaxis(pack[_FULL],(0,1),(-2,-1)))
        return tuple(map(np.stack,(hs,qs,betas)))

    def values(self,coeff):
        """Real samples at uniform azimuth, with the mean counted once."""
        flat = coeff.reshape(len(coeff),-1)
        return (self.outgoing[len(coeff)]@np.vstack([flat.real,flat.imag])).reshape(
            self.samples,*coeff.shape[1:])

    def _modes(self,f,size=4):
        rows = self.incoming[size]@f.reshape(self.samples,-1)
        return (rows[:size]+1j*rows[size:]).reshape(size,*f.shape[1:])

    def _project(self,lapse,bright,stress):
        # All three inputs are normalized by the initial brightness.
        out = {}
        for m,(h,b,q) in self.tests.items():
            out[m] = np.concatenate(((self.weight*lapse[m].conj()).ravel()@h,
                                     -(self.weight*bright[m].conj()).ravel()@b,
                                     (self.weight*stress[m].conj()).ravel()@q)).conj()
        return out

    def linear(self,log):
        """Projection of the linearized intensity I0*u on the same tests."""
        stress = -.5*log[:,None]*self.vv
        return self._project(log,log,stress)

    def drive(self,motions):
        """Linear source in du/dt. The free flight term is handled separately."""
        h,q,beta = motions
        H = h-beta-.5*kin.dot(self.v,kin.mv(q,self.v))
        out = []
        for m,f in enumerate(H):
            key = (m,0)
            out.append(-1j*self.grid.direct(self.grid.jet(f,key),key)/self.grid.i0)
        out[0] = out[0].real
        return np.stack(out)

    def _derivatives(self,u):
        jets = np.stack([self.grid.jet(a,(m,0))[1:] for m,a in enumerate(u)])
        tau = self.values(1j*jets[:,0])
        alpha = self.values(1j*np.arange(len(u))[:,None,None,None]*u)
        return tau,alpha,self.values(jets[:,1]),self.values(jets[:,2])

    def _transport(self,log,H):
        """Hamiltonian advection in (flight,azimuth,p,q), excluding free flight."""
        # Spatial harmonics |m|>6 cannot contribute to products retained here.
        p,q = self.grid.p,self.grid.q
        g = self._modes(H,7)
        kt,ka,hp,hq = self._derivatives(g)
        ut,ua,up,uq = self._derivatives(log)
        source = -self.c*kt+self.slope*ka
        source -= ut*(self.values(g)-p*hp-q*hq)+ua*(hp+hq)
        source -= up*(p*kt-ka)+uq*(q*kt-ka)
        return self._modes(source)

    def evaluate(self,log,motions):
        """Return nonlinear du/dt excluding free flight, and excess field loads.

        u = log(I/I0), H = (1+h) sqrt(v exp(-Q) v) - beta - 1.
        The velocity contraction beta is positive in the input motions.
        No pressure, flux or intensity values are clipped or renormalized.
        """
        h,q,beta = motions
        h,beta = self.values(h),self.values(beta)
        packed = np.moveaxis(q[...,_I,_J],-1,1)
        q = np.moveaxis(self.values(packed),1,0)
        ell,d,d2,powers = _length(self.velocity[:,None],q)
        H = h-beta+(1+h)*d
        rate = self._transport(log,H)
        u = self.values(log)
        require(np.max(abs(u))<40.,"resolved finite log brightness")
        e = np.expm1(u)
        r = (e+h+e*h-d)/(1+d)
        s = (e-u+e*h-d2-d*(u+h-ell))/(1+d)
        stress = _stress(powers,r,s)
        lapse = self._modes(e-u+d2+e*d)
        bright = self._modes(e-u)
        pressure = self._modes(np.moveaxis(stress,0,1))
        return rate,self._project(lapse,bright,pressure)
