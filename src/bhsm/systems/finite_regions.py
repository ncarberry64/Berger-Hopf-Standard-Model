"""Direct finite observables on the released charged and collisionless fields."""
import numpy as np
from numpy.polynomial import legendre as leg
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from . import parent_frame as pf, parent_audit as pa, smooth_sky as ss, triad as tr
from .gap_metric import require
from .passing_regions import CUT


def local(bg,g,psi):
    """Return s^3, signed occupation, and the two coordinate-tangent currents."""
    y=bg.y
    J=sum((-1)**i*tr.spin._pauli(np.sqrt(y),np.sqrt(1-y),p.conj(),p*np.array([1.,-1.]))
          for i,p in enumerate(psi)).real
    density=sum((-1)**i*(abs(p)**2).sum(axis=(-1,-2)) for i,p in enumerate(psi))
    e,R=np.linalg.eigh(g["q"])
    frame=(R*np.exp(.5*e)[...,None,:])@R.swapaxes(-1,-2)
    tangent=np.einsum("...ij,...i->...j",frame,J)/np.linalg.norm(frame,axis=-2)
    return np.stack(((bg.S+g["s"])**3,density,tangent[...,1],tangent[...,2]),axis=-1).mean(axis=0)


class Rays:
    """Finite lapse-weight-free normal measurements on the canonical grid."""
    def __init__(self,r,sky,degree=34):
        self.sky=sky
        g=sky.grid
        pos=np.stack([abs(g.orbit(t)[0])**2 for t in g.times])
        self.S=pa.ambient(r,pos)
        P=leg.legvander(2*pos.ravel()-1,degree-1)
        self.project=(2*np.arange(degree)+1)[:,None]*P.T
        self.project*=np.broadcast_to(g.weights/g.steps,pos.shape).ravel()
        self.factors=np.stack((np.ones_like(g.x),g.x,g.y,g.x**2,g.y**2,g.x,g.y),axis=-1)

    def __call__(self,obj,scale):
        sky=self.sky
        W={m:x[0] for m,x in obj.x.items()}
        _,q,_=sky.motion(W)
        radial=[(A@W[m][:A.shape[1]]).reshape(sky.shape) for m,(A,_,_) in sky.tests.items()]
        rho=(self.S+sky.values(np.stack(radial)))/scale
        packed=np.moveaxis(sky.values(np.moveaxis(q[...,ss._I,ss._J],-1,1)),1,0)
        L=1+ss._length(sky.velocity[:,None],packed)[1]
        I=sky.grid.i0*np.exp(sky.values(obj.log))
        M=I/rho
        cols=[(M*L).mean(axis=0)]
        pressure=[]
        for i in (1,2):
            # sqrt(exp(Q)_ii) equals |exp(Q/2) e_i|.
            v=np.eye(3)[i].reshape((3,)+(1,)*I.ndim)
            d=1+ss._length(v,-packed)[1]
            cols.append((M/d).mean(axis=0))
            pressure.append((M/(L*d*d)).mean(axis=0))
        mean=I.mean(axis=0)
        X=self.factors*np.stack((*cols,*pressure,mean,mean),axis=-1)
        return self.project@X.reshape(-1,7),sky.grid.average((I**.75).mean(axis=0))


class Regions:
    def __init__(self,bg):
        self.bg=bg
        self.leg=leg.legvander(2*bg.y-1,95).T*bg.w
        self.leg*=2*np.arange(96)[:,None]+1
        self.nodes,self.w=leg.leggauss(96)
        self.ref=self.leg@(bg.S**3)

    @staticmethod
    def primitive(C):
        return .5*leg.legint(C,lbnd=-1)

    def sample(self,row,optical,count=32):
        cube=self.leg@row[:,0]
        ref=self.primitive(self.ref)
        vol=self.primitive(cube)
        out=[]
        for b in (CUT,2*CUT-1):
            for upper in (True,False):
                y0=b if upper else 1-b
                frac=leg.legval(2*y0-1,ref)/leg.legval(1,ref)
                y=brentq(lambda u:leg.legval(2*u-1,vol)-frac*leg.legval(1,vol),0.,1.,
                         xtol=1.e-15)
                radius=lambda u:u if upper else 1-u
                i=1 if upper else 2
                length=1-y if upper else y
                a=(y if upper else 0)+.5*length*(1+self.nodes)
                P=leg.legvander(2*a-1,95)
                t=self.leg@(row[:,i+1]/np.sqrt(radius(self.bg.y)))
                d=P@(self.leg@row[:,1])
                j=np.sqrt(radius(a))*(P@t)
                readings=P[:,:count]@optical[:count,[0,i,2+i,4+i]]
                readings[:,1]/=np.sqrt(radius(a))
                readings[:,2]/=radius(a)
                if upper:
                    readings[:,[1,3]]*=-1
                out.append(np.r_[y,.5*length*(self.w@np.column_stack((d,j,readings)))])
        return np.stack(out)


def means(times,lapses,samples,stride=1):
    """Whole slices selected with the volume-mean normal clock."""
    x=times[::stride]
    N=lapses[::stride]
    rows=samples[::stride]
    T=2*np.pi
    end=pf.section_times(x,N,T*np.arange(3))
    Y=(rows-rows[0])*N.reshape((-1,)+(1,)*(rows.ndim-1))
    integral=CubicSpline(x,Y,axis=0).antiderivative()
    delta=np.diff(integral(end),axis=0)/T
    return end,rows[0]+delta[0],delta[1]-delta[0]
