"""Finite positive optical transport coupled to the three carrier equations."""
from types import SimpleNamespace as NS

import numpy as np
from scipy import linalg as la
from scipy.special import roots_legendre

from . import coupled_sky, timing_kinetic as kin, triad
from .gap_metric import require


def fields(raw, n):
    """Original modes. The eigenvectors are used for launch and linear checks only."""
    run = triad.start(raw, n, (0, 0, 10, 24))
    d = run.response.d
    run.jx = np.r_[d.r:d.r+d.m, d.q.start:d.q.stop, d.r+d.m:len(d.g)]
    run.columns = np.array(run.ws)
    run.k = triad.CENTERS
    return run


def kernels(r, order):
    """Project the original Hamiltonian onto the three matching orbital harmonics."""
    d, ix = r.response.d, r.jx
    x, y, a, b, weight, f, drive, slope = coupled_sky.rays._grid(
        r.response.state, r.response.p.gamma, order)
    count = r.response.orders[3]
    size = max(d.m, count, d.pairs+1)+1
    V = np.zeros((3, len(x), len(ix)))
    for t in (np.arange(size)+.5)*np.pi/(2*size):
        u = coupled_sky._sample(t, x, y, a, b, d.j, count, d.pairs)[0]
        V += np.cos(r.k*t)[:,None,None]*u.real+np.sin(r.k*t)[:,None,None]*u.imag
    V *= d.scale[ix]/size
    return V, x+y, x-y, weight, f, r.k[:,None]*drive-slope


class Sky:
    """Eulerian log brightness. Fourier angles are alpha plus and minus flight angle."""
    def __init__(self, r, order, band, samples=None):
        self.r, self.n, self.band = r, order, band
        self.V, self.p, self.q, self.w, self.f, self.D = kernels(r, order)
        self.VT = self.V.transpose(0,2,1).copy()
        self.ratio = self.D/self.f
        self.weight = self.w*self.f
        self.diff = kin.legendre_derivatives(*roots_legendre(order))
        self.keys = [(i,j) for i in range(-band,band+1) for j in range(-band,band+1)]
        self.pairs = [((1+int(k))//2,(1-int(k))//2) for k in r.k]
        self.pick = [self.keys.index(pair) for pair in self.pairs]
        self.neg = [self.keys.index((-i,-j)) for i,j in self.pairs]
        self.zero = self.keys.index((0,0))
        s = samples or 2*band+4
        t = np.arange(s)*2*np.pi/s
        phases = np.exp(1j*(np.array(self.keys)@np.array(np.meshgrid(t,t)).reshape(2,-1)))
        self.invert = np.hstack([phases.real.T,-phases.imag.T]).copy()
        self.project = phases[self.pick].conj()/s**2
        self.frequency = np.array([i-j for i,j in self.keys])[:,None]
        self.deriv = np.array([i+j for i,j in self.keys])[:,None]
        self.strides = {}
        for i,j in self.keys:
            self.strides.setdefault((i%2,j%2),[]).append(self.keys.index((i,j)))
        self.splits = []
        for x,y in self.pairs:
            src = np.array([n for n,(i,j) in enumerate(self.keys) if (i+x,j+y) in self.keys])
            dst = src+x*(2*band+1)+y
            self.splits.append((src,dst))
        self.gram_error = []
        d = r.response.d
        for k,v,drive in zip(r.k,self.V,self.D):
            ids = d.c+np.flatnonzero(d.rates==k)
            block = d.h[np.ix_(ids,r.jx)]
            ref = block.T@(d.g[ids,ids,None]*block)
            self.gram_error.append(la.norm(v.T@((self.w*drive)[:,None]*v)-ref)/la.norm(ref))

    def vertex(self, fields):
        return (self.V@fields[:,:,None])[:,:,0]

    def sky(self, log):
        return self.invert@np.vstack([log.real,log.imag])

    def extra(self, log, linear):
        """Nonlinear force with the part already in the pencil removed."""
        values = self.sky(log)
        require(np.max(abs(values))<40, "unresolved logarithmic excursion")
        projected = self.project@(np.expm1(values)-values)
        defect = projected+log[self.pick]-linear
        return (self.VT@(defect*self.weight)[:,:,None])[:,:,0]

    def gradient(self, a, groups):
        u = a.reshape(-1,self.n,self.n)
        dp, dq = np.empty_like(u),np.empty_like(u)
        for key, ids in groups.items():
            d = self.diff[key]
            dp[ids] = d@u[ids]
            dq[ids] = u[ids]@d.T
        return dp.reshape(a.shape), dq.reshape(a.shape)

    def advect(self, log, v):
        """Nonlinear part of the Hamiltonian material derivative, with real partners."""
        dp,dq = self.gradient(log, self.strides)
        vp,vq = self.gradient(v, {(1,0):[0,1],(0,1):[2]})
        out = np.zeros_like(log)
        for j,(src,dst) in enumerate(self.splits):
            k = self.r.k[j]
            tau = v[j]-self.p*vp[j]-self.q*vq[j]
            alpha = vp[j]+vq[j]
            p = (k*self.p-1)*v[j]
            q = (k*self.q-1)*v[j]
            out[dst] += ((self.frequency[src]*log[src])*tau+
                         (self.deriv[src]*log[src])*alpha+dp[src]*p+dq[src]*q)
        return -1j*(out-out[::-1].conj())

    def lift(self, v):
        a = np.zeros((len(self.keys),self.n**2),complex)
        a[self.pick],a[self.neg] = v,v.conj()
        return a

    def launch(self, a, steps=12):
        """Unit canonical displacement of the original positive population."""
        state = self.r.columns*a[:,None]
        source = self.vertex(state[:,self.r.jx])/(self.r.zs-self.r.k)[:,None]
        linear = self.ratio*source
        fixed = self.lift(linear)
        log = np.zeros_like(fixed)
        def rhs(u):
            return (fixed+self.advect(u,1j*source))/steps
        for _ in range(steps):
            x = rhs(log)
            y = rhs(log+x/2)
            z = rhs(log+y/2)
            log += (x+2*y+2*z+rhs(log+z))/6
        return state,log,linear

class Step:
    """Factor the coupled carrier equations once for each diagonal implicit stage."""
    def __init__(self, sky, dt):
        r = sky.r
        d = r.response.d
        self.sky, self.dt = sky, dt
        self.ix = r.jx
        self.u = u = np.r_[:d.c,d.s:len(d.h)]
        self.rays = rays = slice(d.c,d.s)
        self.sign = d.g.diagonal()[rays]
        self.scale = 1j/dt
        self.base = d.g[np.ix_(u,u)]
        self.coupling = d.h[rays][:,r.jx].copy()
        self.rp = rp = self.ix-d.s+d.c
        self.data = []
        for k in r.k:
            z = k+self.scale
            ray = self.sign/(z-d.rates)
            left = z*self.base-d.h[np.ix_(u,u)]
            left[np.ix_(rp,rp)] -= self.coupling.T@(ray[:,None]*self.coupling)
            inverse = la.inv(left)
            self.data.append((ray,inverse))
        self.ray,self.inverse = [np.stack(z) for z in zip(*self.data)]
        self.send = self.inverse[:,:,rp].copy()
        self.jinv = self.send[:,rp].copy()

    def base_fields(self, state):
        source = self.scale*(state[:,self.u]@self.base.T)
        old = self.scale*self.ray*self.sign*state[:,self.rays]
        source[:,self.rp] += old@self.coupling
        return (self.inverse@source[:,:,None])[:,:,0], old

    def stage(self, initial, tol=1.e-9, limit=30, measure=None):
        state,log,linear = initial
        base,old = self.base_fields(state)
        s = self.sky
        g0 = base[:,self.rp]
        extra = s.extra(log,linear)
        b = log
        for n in range(limit):
            g = g0+(self.jinv@extra[:,:,None])[:,:,0]
            v = s.vertex(g)
            delta = -1j*self.dt*s.ratio*v
            lin = linear+delta
            ell = log+s.lift(delta)+self.dt*s.advect(b,v)
            force = s.extra(ell,lin)
            err = max(np.max(abs(ell-b)),np.max(abs(force-extra)))
            b = ell
            if err<tol:
                break
            extra = force
        require(err<tol, f"iteration {err}")
        result = np.empty_like(state)
        result[:,self.u] = base+(self.send@extra[:,:,None])[:,:,0]
        result[:,self.rays] = old+self.ray*(g@self.coupling.T)
        if measure is not None:
            measure(result,self.sky.r.k[:,None]*result+self.scale*(result-state),extra,b)
        return (result,b,lin), n+1, err

    def advance(self, initial, tol=1.e-9, measure=None):
        """Second-order, stiffly accurate SDIRK. dt is the diagonal step."""
        a, n1, e1 = self.stage(initial,tol,measure=measure)
        p = tuple(x+(1+np.sqrt(2))*(y-x) for x,y in zip(initial,a))
        b, n2, e2 = self.stage(p,tol,measure=measure)
        return b, max(n1,n2), max(e1,e2)

class Brightness(Sky):
    """Independent transport in intensity rather than log intensity. No clipping."""
    def sky(self, delta):
        return super().sky(delta)/self.f

    def extra(self, delta, linear):
        return (self.VT@((delta[self.pick]-linear)*self.w)[:,:,None])[:,:,0]

    def advect(self, delta, v):
        out = super().advect(delta,v)
        part = np.zeros_like(out)
        for k,u,(src,dst) in zip(self.r.k,v,self.splits):
            part[dst] += (4j*k)*delta[src]*u
        return out-part-part[::-1].conj()

    def __init__(self, *args, **kw):
        super().__init__(*args, **kw)
        self.ratio = self.D

class MeanLog(Sky):
    """Transport the angular mean of I weakly and the nonconstant part of log I."""
    def profile(self,b):
        # b[zero] is the fractional change of arithmetic mean intensity.
        mean = 1+b[self.zero].real
        shape = super().sky(b)-b[self.zero].real
        require(np.min(mean)>0 and np.max(abs(shape))<40, "unresolved mean or log contrast")
        change = np.expm1(shape)
        m = change.mean(axis=0)
        offset = np.log1p(b[self.zero].real)-np.log1p(m)
        return shape+offset, (change-m)*(mean/(1+m)), offset

    def sky(self,b):
        return self.profile(b)[0]

    def extra(self,b,linear):
        diff = self.profile(b)[1]
        return (self.VT@((self.project@diff-linear)*self.weight)[:,:,None])[:,:,0]

    def advect(self,b,v):
        _, f, offset = self.profile(b)
        log = b.copy()
        log[self.zero] = offset
        out = super().advect(log,v)
        # The exact angular mean of the brightness equation needs only the
        # three Fourier coefficients opposite to the vertices and their partners.
        opposite = (self.project@f).conj()*self.f
        groups = {(1,0):[0,1],(0,1):[2]}
        dp,dq = self.gradient(opposite,groups)
        vp,vq = self.gradient(v,groups)
        k = self.r.k[:,None]
        p,q = k*self.p-1,k*self.q-1
        product = (3*k*v+p*vp+q*vq)*opposite+v*(p*dp+q*dq)
        out[self.zero] = 2*product.imag.sum(axis=0)/self.f
        return out

def metric_coordinates(r, w):
    d = r.response.d
    x = w*d.scale
    return np.hstack((np.zeros((3,1)),x[:,d.s:d.q.start],x[:,d.r:d.r+d.m],
                      x[:,d.r+d.m:],x[:,d.q]))


def gravity(r):
    """Quadratic action for the whole metric in unscaled coordinates."""
    df = triad.df
    t = df.fundamental(r.bg,r.response,0.)
    ix = t.ix
    first = df.select(t,slice(ix.m))
    def residual(z):
        first.z = z
        return triad.gravity.linear(r.bg,first)
    K, P, N = [residual(z) for z in (0.,1.,-1.)]
    return NS(ix=ix,K=K,C=(P-N)/2,B=K-(P+N)/2)


def work(r, op, w, iw, i2w):
    """Power supplied to Q, evaluated by independent gravitational rows."""
    m,v,u = [metric_coordinates(r,x) for x in (w,iw,i2w)]
    q = op.ix.q
    g = m@op.K.T+v@op.C.T-u@op.B.T
    power = 2*(1j*v[:,q].conj()*g[:,q]).real.sum(axis=1)
    kinetic = (v[:,q].conj()*(v@op.B.T)[:,q]).real.sum(axis=1)
    return power, kinetic, g[:,0]


def track(s, x):
    w, l, _ = x
    d = s.r.response.d
    val = s.sky(l)
    df = val if isinstance(s,Brightness) else np.expm1(val)
    relative = df+1
    j = s.r.jx
    torque, energy, rotating = 0., 0., 0.
    extra = s.extra(l,x[2])
    for k, col, e in zip(s.r.k,w,extra):
        u = col.copy()
        u[d.c+np.flatnonzero(d.rates==k)] = 0.
        a = np.vdot(u,d.g@u).real
        h = np.vdot(col,d.h@col).real
        he = h+2*np.vdot(col[j],e).real
        torque += a
        energy += he-k*np.vdot(col-u,d.g@(col-u)).real
        rotating += he-k*np.vdot(col,d.g@col).real
    mean = df.mean(axis=0)
    energy += mean@s.weight
    torque += mean@(s.weight*(s.p+s.q)*.5)
    def magnitude(w):
        return la.norm(w,axis=1)
    phys = w*d.scale
    m = s.r.response.p.mode
    trans = phys[:,d.n:d.c]
    longitudinal = (phys[:,:d.n]@m.R.T)*m.a.lam/np.sqrt(m.L)
    cas = (relative**.75-1).mean(axis=0)@(s.w*s.f**.75) if relative.min()>0 else None
    return dict(floor=relative.min(), minimum=(relative*s.f).min(), peak=relative.max(),
                charged=magnitude(phys[:,:d.n]), shear=magnitude(phys[:,d.q]),
                transverse=magnitude(trans), electric=magnitude(longitudinal),
                charge=magnitude(phys[:,:d.n]@m.R.T),
                optical=mean@s.weight, cyclic=mean@(s.weight*(s.p-s.q)*.5),
                energy=energy, angular=torque, slow=rotating,
                inventory=cas/(s.w@s.f**.75) if cas is not None else None)

class Work:
    """Compute shear power from the matter, optical and independent metric rows."""
    def __init__(self, r):
        bg, resp = r.bg,r.response
        d = resp.d
        self.r = r
        self.op = gravity(r)
        df = triad.df
        t = df.fundamental(bg,resp,0.)
        ix = t.ix
        tr = triad.dm.transitions(bg,df.A,0.,0,resp.p.mode)
        self.c = triad.dm.vertex(bg,t,tr)[:,ix.q].conj()
        self.S = triad.spin.static(bg,t)[ix.q]
        self.M = triad.maxwell.linear(bg,t)[ix.q]
        t.z = 1.
        self.gyro = triad.spin.static(bg,t)[ix.q]-self.S
        self.direct = coupled_sky.static(resp.state,resp.p.gamma,d.j,resp.orders[3],
                                         resp.orders[4],d.pairs)[d.m:d.m+2*d.pairs]
        self.q = slice(d.m,d.m+2*d.pairs)
        self.cols = d.columns[:,self.q]
        speed = slice(d.s+d.d,d.r)
        self.velocity = la.solve(d.g[speed,d.s:d.s+d.d],d.h[speed])
        self.j = np.flatnonzero(np.any(self.velocity,axis=0))

    def power(self,w,iw,extra):
        resp = self.r.response
        d,m = resp.d,resp.p.mode
        ix = self.op.ix
        u = w*d.scale
        v = iw*d.scale
        y = u[:,:d.n]
        f = np.zeros((3,ix.size),complex)
        f[:,:ix.m] = metric_coordinates(self.r,w)
        f[:,ix.A], f[:,ix.P] = u[:,d.n:d.n+d.k],u[:,d.n+d.k:d.c]
        f[:,ix.L] = m.a.lam*(y@m.R.T)/np.sqrt(m.L)
        # The electric potential multiplies Gauss' law and has no direct shear row.
        velocity = metric_coordinates(self.r,iw)
        rate = velocity[:,ix.q]
        spin = f@self.S.T+velocity@self.gyro[:,:ix.m].T+y@self.c
        em = f@self.M.T
        defect = extra[:,self.q]/d.scale[d.q]
        optical = u[:,d.c:d.s]@self.cols+u[:,self.r.jx]@self.direct.T+defect
        j = self.j
        accel = np.zeros_like(w)
        accel[:,d.s:d.s+d.d] = iw[:,j]@self.velocity[:,j].T
        grav, kinetic, _ = work(self.r,self.op,w,iw,accel)
        dip = np.array([triad.timing_feedback.dipole(resp,x,0.)+
                   6*d.geom.motion[0]@z[d.r+d.m:] for x,z in zip(w,v)])
        def power(force):
            return -2*(1j*rate.conj()*force).sum(axis=1).real
        sectors = np.array([power(col) for col in (spin,em,optical)])
        return dict(power=sectors.sum(axis=0),charged=sectors[0],maxwell=sectors[1],
                    optical=sectors[2],finite_correction=power(defect),kinetic=kinetic,
                    disagreement=max(abs(sectors.sum(axis=0)-grav)),dipole=max(abs(dip)))

GAMMA = 1-1/np.sqrt(2)


def trial(s, st, op, amplitudes, duration=240, launch_steps=60, tol=2.e-10, midpoint=False):
    """Uniform windows including the initial adjustment. No refills or kicks."""
    dt = st.dt/GAMMA
    block = int(round(80/dt))
    require(abs(block*dt-80)<1.e-9 and duration%80==0,"whole windows")
    mid = Step(s,dt/2) if midpoint else None
    x = s.launch(amplitudes,launch_steps)
    intervals = []
    start = track(s,x)
    def brightness(b):
        value = s.sky(b)
        intensity = 1+value if isinstance(s,Brightness) else np.exp(value)
        n = int(np.sqrt(len(value)))
        count = (n+1)*n//2
        index = (np.arange(n*n)+count)% (n*n)
        paired = (intensity+intensity[index])/2
        lower = 2*b[s.zero].real-abs(b).sum(axis=0)
        lower = 1+lower/s.f if isinstance(s,Brightness) else np.exp(lower)
        checks = dict(floor=intensity.min(),paired=paired.min(),lower=lower.min())
        if isinstance(s,MeanLog):
            offset = s.profile(b)[2]
            checks["lower"] = np.exp(offset+b[s.zero].real-abs(b).sum(axis=0)).min()
            checks["angle_bound"] = checks["lower"]
        elif midpoint:
            # Bilinear interpolation error from separate Fourier curvature bounds.
            harmonic = np.square(s.keys).sum(axis=1)
            error = (2*np.pi/n)**2/8*(harmonic@abs(b))
            checks["angle_bound"] = (intensity.min(axis=0)-error/s.f).min()
        return checks
    def read(w,iw,extra,b):
        rows.append(dict(**op.power(w,iw,extra),**brightness(b)))
    rec = dict(launch=start, windows=intervals, initial_sky=brightness(x[1]))
    for i in range(duration//80):
        rows = []
        its,err = 0,0.
        for _ in range(block):
            if mid is not None and i>0:
                center,it,defect = mid.stage(x,tol,measure=read)
                x = tuple(2*y-z for y,z in zip(center,x))
                rows.append(dict(rows[-1],**brightness(x[1])))
            else:
                x,it,defect = st.advance(x,tol,read)
            its,err = max(it,its),max(err,defect)
        end = track(s,x)
        def avg(key):
            y = np.array([b[key] for b in rows])
            return ((1-GAMMA)*y[::2]+GAMMA*y[1::2]).mean(axis=0)
        def gain(key):
            return la.norm(end[key])/la.norm(start[key])-1
        means = {key:avg(key) for key in ("charged","maxwell","optical","finite_correction","power","kinetic")}
        total = means["power"].sum()
        e = means["kinetic"].sum()
        gains = {key:gain(key) for key in ("charged","shear","transverse","electric","charge")}
        row = dict(sky={k:min(b[k] for b in rows) for k in (("floor","paired","lower","angle_bound") if midpoint else ("floor","paired","lower"))},end=end, time=(i+1)*80, mean=means, rate=total/e,
                   signed_work=total*80, gain=gains, iterations=its, defect=err,
                   max_dipole=max(b["dipole"] for b in rows),
                   max_difference=max(b["disagreement"] for b in rows))
        intervals.append(row)
        start = end
    return rec
