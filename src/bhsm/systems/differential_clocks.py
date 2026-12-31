"""Individual normal clocks on one evolving hypersphere.

In units of the fixed reference radius the ADM lapse is s(1+h). The
thread of the slice normals obeys dx^i/dt=-b^i. Spatial components are
in the unit sphere frame, so convert the two angular velocities by the
corresponding polar radii. Integrate the clocks along the threads, without
resetting their coordinates. Equal proper time events on different clocks
need not be simultaneous in the evolution coordinates. These diagnostics
do not replace a conserved integral over a single spacelike slice.
"""
import numpy as np

from . import triad as tr


def _powers(m, shape):
    """Endpoint parity for the unit-frame components, as in deformation_fields."""
    p = np.empty((*shape, 2), dtype=int)
    for index in np.ndindex(shape):
        p[index] = ((m+sum(i != 2 for i in index)) % 2, sum(i != 1 for i in index) % 2)
    return p


def _radial(y, powers):
    return np.sqrt(y[:,None]**powers[:,0]*(1-y[:,None])**powers[:,1])


def _position(p):
    rho, phi, _ = p.T
    if not np.all((rho > 0) & (rho < np.pi/2)):
        raise ValueError("normal clock has reached a polar coordinate boundary")
    return np.sin(rho)**2, phi


class Clocks:
    """Track individual normal observers from interior (y, phi, psi) points.

    Supply a shape_return.Compare instance. Call step(t, state, ratio) at
    zero and each subsequent accepted optical time with the coherent field
    dict {m: (wave, Dwave, matter)} and the comparison length ratio. The
    ratio only enters the comparison, never the observer trajectory. Drift
    is measured in (rho, phi, psi) radians, rho=arcsin(sqrt(y)).
    """
    def __init__(self, compare, points=None):
        self.compare = compare
        self.bg = bg = compare.bg
        if points is None:
            points = [(y,p,0.) for y in (.25,.5,.75) for p in (0.,np.pi/2,np.pi,3*np.pi/2)]
        self.points = np.asarray(points, dtype=float)
        if (self.points.ndim != 2 or self.points.shape[1] != 3 or not len(self.points)
            or not np.isfinite(self.points).all() or np.any(self.points[:,0] <= 0)
            or np.any(self.points[:,0] >= 1)):
            raise ValueError("expected finite interior (y, phi, psi) points")
        self.origin = self.points.copy()
        self.origin[:,0] = np.arcsin(np.sqrt(self.points[:,0]))
        self.path = np.zeros((len(self.points),4))
        delta = bg.y[:,None]-bg.y[None,:]+np.eye(len(bg.y))
        l = -np.log(abs(delta)).sum(axis=1)
        self.bary = np.sign(delta).prod(axis=1)*np.exp(l-l.max())
        self.history = []
        self.base = self._weights(self.points[:,0]) @ bg.S

    def _weights(self, y):
        delta = y[:,None]-self.bg.y[None,:]
        hit = delta == 0
        w = self.bary / np.where(hit,1.,delta)
        w = np.where(hit.any(axis=1)[:,None],hit,w)
        return w/w.sum(axis=1,keepdims=True)

    def _values(self, y, w, data, m, spin=None):
        """Interpolate the polynomial after removing polar square roots."""
        shape = data.shape[1:]
        if spin is None:
            powers = _powers(m,shape)
        else:
            powers = (np.array(spin.key)+np.arange(2)[:,None,None]) % 2
            powers = np.broadcast_to(powers, (2,2,2))
        powers = powers.reshape(-1,2)
        x = data.reshape(len(self.bg.y),-1)/_radial(self.bg.y,powers)
        return ((w@x)*_radial(y,powers)).reshape(len(y),*shape)

    def _fields(self, state):
        fields = {}
        for m,(x,_,a) in state.items():
            t,c = self.compare.sector(m)
            f = tr.df.synthesize(t,x)
            tr.dm.attach(f,c,a)
            fields[m] = f
        return fields

    def _geometry(self, pos, fields):
        y,phi = _position(pos)
        w = self._weights(y)
        s = w@self.bg.S
        F = np.ones_like(y)
        shift = np.zeros_like(pos)
        for m,g in fields.items():
            phase = (2 if m else 1)*np.exp(1j*m*phi)
            s += (phase*self._values(y,w,g.u,m)).real
            F += (phase*self._values(y,w,g.h,m)).real
            shift += (phase[:,None]*self._values(y,w,g.b,m)).real
        return s,F,shift

    def _velocity(self, path, first, last, fraction):
        pos = self.origin + path[:,:3]
        a = self._geometry(pos,first)
        b = self._geometry(pos,last) if fraction else a
        s,F,shift = (x+fraction*(y-x) for x,y in zip(a,b))
        if not np.all((s>0)&(F>0)):
            raise ValueError("nonpositive scale or lapse on a normal clock")
        rate = -shift
        rate[:,1] /= np.sin(pos[:,0])
        rate[:,2] /= np.cos(pos[:,0])
        return np.column_stack((rate, s*F-self.base))

    def _observe(self,time,path,fields,ratio):
        bg = self.bg
        pos = self.origin + path[:,:3]
        y,phi = _position(pos)
        w = self._weights(y)
        s,F,_ = self._geometry(pos,fields)
        if not np.all((s>0)&(F>0)):
            raise ValueError("nonpositive scale or lapse on a normal clock")
        scale = ratio*(w@bg.S)
        Q = np.zeros((len(y),3,3))
        old = np.stack([self._values(y,w,v,0) for v in (bg.D,bg.B)],axis=-1)
        em = old.copy()
        ket = np.stack([self._values(y,w,v.rows,0,v) for v in bg.ket],axis=1)
        psi = ket.astype(complex)
        for m,g in fields.items():
            phase = np.exp(1j*m*phi)[:,None,None]
            factor = (2 if m else 1)*phase
            Q += (factor*self._values(y,w,g.q,m)).real
            for j,v in enumerate((g.D,g.B)):
                em[:,:,j] += (factor[:,:,0]*self._values(y,w,v,m)).real
            for j,(u,v) in enumerate(zip(g.ket,g.bra)):
                right = phase*self._values(y,w,u.rows,m,u)
                left = phase.conj()*self._values(y,w,v.rows,m,v)
                psi[:,j] += (right+left)*(1 if m else .5)
        def density(k):
            return (abs(k)**2).sum(axis=(-1,-2))@np.array([1.,-1.])
        charge = density(psi)/s**3
        lam,U = np.linalg.eigh(Q)
        frame = (U*np.exp(.5*lam)[:,None,:])@U.swapaxes(-1,-2)
        physical = frame@em/s[:,None,None]**2
        def norm(x):
            return np.linalg.norm(x,axis=(-1,-2))
        return dict(time=float(time), tau=self.base*time+path[:,3], offset=path[:,3].copy(),
                    drift=path[:,:3].copy(), lapse=s*F, scale=s, charge=charge,
                    delta_charge=charge-density(ket)/scale**3, em=norm(physical),
                    delta_em=norm(physical-old/scale[:,None,None]**2), shear=norm(Q))

    def step(self,time,state,ratio=1.):
        """RK4 along a piecewise linear time interpolation of endpoint fields.

        offset integrates the rate difference relative to the undisturbed
        lapse at the initial point. charge is the signed proper density.
        em is the magnitude of the local electric and magnetic pair, shear
        the Frobenius norm of Q. delta_charge and delta_em compare with
        the dilated stationary profile at the observer's current position.
        """
        if not np.isfinite(time) or not np.isfinite(ratio) or ratio<=0:
            raise ValueError("expected finite time and positive scale ratio")
        fields = self._fields(state)
        p = self.path
        if self.history:
            dt = time-self.history[-1]["time"]
            if dt<=0:
                raise ValueError("normal clock steps must advance")
            def rate(path,a):
                return self._velocity(path,self.previous,fields,a)
            a = rate(p,0.)
            b = rate(p+.5*dt*a,.5)
            c = rate(p+.5*dt*b,.5)
            d = rate(p+dt*c,1.)
            p = p+(dt/6)*(a+2*b+2*c+d)
        elif time!=0.:
            raise ValueError("normal clocks must start at zero")
        row = self._observe(time,p,fields,ratio)
        self.path,self.previous = p,fields
        self.history.append(row)
        return row

    def match(self,tau):
        """Interpolate scalar diagnostics at individual equal-age events.

        tau may be a scalar shared by all probes or one target per probe.
        Values beyond the recorded history are rejected, never extrapolated.
        The returned time is an array of generally distinct coordinate times.
        """
        age = np.stack([a["tau"] for a in self.history])
        target = np.broadcast_to(tau,age.shape[1:])
        if not np.all((target>=0)&(target<=age[-1])):
            raise ValueError("requested proper time outside the recorded history")
        result = {}
        for k in self.history[0]:
            arr = np.stack([a[k] for a in self.history])
            if k=="time":
                arr = np.broadcast_to(arr[:,None],age.shape)
            values = arr.reshape(*age.shape,-1)
            out = [[np.interp(t,x,v) for v in cols.T]
                   for t,x,cols in zip(target,age.T,values.swapaxes(0,1))]
            result[k] = np.asarray(out).reshape(arr.shape[1:])
        return result
