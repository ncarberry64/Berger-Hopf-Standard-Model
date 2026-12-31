"""Linearized feedback about a saved continuously rotating charged column."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import block_diag, eig

from .directional_vertices import Strain, frames
from .exchange_levels import Levels
from .gap_metric import require
from .motion_resonance import Fit
from .organize_flow import array, environment, number
from .preparation_waves import Waves
from .recirc_loop import T


def invrot(plane, z):
    r = plane.rot
    f = abs(r).sum(axis=0)
    return (z*np.eye(len(r))-r)/(z*z+f*f)


def response(layer, w, z, drive=None, eps=.25, shear_eps=.25):
    """Laplace response from variation of angular moments and pressure to shift and strain."""
    m, skin = layer.loop, layer.skin
    rate = 2*eps/T
    flight = -np.expm1(-T*z)
    factor = flight/(2*eps+(1-2*eps)*flight)
    inv = invrot(m, z)
    free = -inv@m.rot@m.k
    # Gap as a linear function of the first field and relative velocity.
    gw, gv = factor*free, -factor*skin.u
    jw, jv = rate*m.q@gw, rate*m.q@gv
    v = np.linalg.solve(np.diag(z*z+skin.k2)-z*skin.u.T@jv/layer.mass,
                        z*skin.u.T@jw/layer.mass-skin.k2[:, None]*skin.c)
    direct = np.diag(1/m.a)-m.k.T@m.bulk@free
    first = direct+m.k.T@inv@(jw+jv@v)-layer.mass*skin.c.T@v
    left, right = np.linalg.inv(first), np.linalg.inv(direct)
    angular = (left+right)/layer.unit**2
    # Both tensor sectors respond. Only shear sees a reflection.
    inv = invrot(w, z)
    sf = flight/(2*shear_eps+(1-2*shear_eps)*flight)
    jump = (2*shear_eps/T)*w.q@(w.split[:, None]*sf*(w.k-inv@w.rk))
    moment = -inv@(w.rot@w.gk+jump)
    shape = np.diag(w.freq2+z*z)+w.k.T@moment
    if drive is None:
        return block_diag(angular, -w.scale**2*np.linalg.inv(shape))
    j, p = np.split(drive, [layer.degree])
    a, b = left@j/layer.unit, -right@j/layer.unit
    velocity = v@a
    gap = gw@a+gv@velocity
    l = m.bulk@free@a-rate*invrot(m, z)@m.q@gap
    r = m.bulk@free@b
    f = -flight*free@a
    pos = (velocity+skin.c@a)/z
    d = np.linalg.solve(shape, -w.scale*p)
    delay = flight*inv@w.rk@d
    shear = w.split*sf*((w.k-inv@w.rk)@d)
    parent = np.r_[l, r, f, pos, velocity, d, z*d, moment@d, delay]
    trace = np.r_[skin.u@velocity+(1-2*eps)*gap, (1-2*shear_eps)*shear-w.split*(w.k@d), a, d]
    return parent, trace


class Variations:
    def __init__(self, electron, coeff, n=16, count=57):
        self.n = n
        self.l = l = Levels(environment(electron, 5, 7 if n == 16 else 9, 10))
        self.w = Waves(l.layer)
        self.nu = coeff['nu']
        self.fit = fit = Fit(l, n=n, K=coeff['k'], N=count)
        c, p, v = (np.array(coeff[k]) for k in ('column', 'potential', 'speed'))
        self.states = fit.states(c, p, v)
        src, _, _, self.sigma, self.d = fit.response(self.states)
        r = l.layer.r
        self.stress = [Strain(r, field) for field in frames(r.a, 2)[2]]
        self.B = np.stack([s.B for s in self.stress])
        self.W = np.stack([s.W for s in self.stress])
        self.scale = np.r_[np.ones(2*r.size), np.sqrt(r.omega2/(2*r.a.lam)),
                           np.ones(r.a.field_order)/np.sqrt(2*r.a.lam)]
        matrices = [self.matrices(x, s, u, d) for x, s, u, d in
                    zip(self.states, src, self.sigma, self.d)]
        self.a, self.b, self.c = [np.fft.fft(v, axis=0)/count for v in zip(*matrices)]

    def matrices(self, state, src, shift, d):
        layer, r = self.l.layer, self.l.layer.r
        x, y, p, v = r.unpack(state)
        rho = src[0]
        h = layer.operators(p, *src[:2], shift)[0]-self.nu*np.eye(r.size)
        gauss = np.diag(r.a.lam/r.gauss)
        shift_p = np.einsum('i,ijk->jk', shift, layer.cross)
        coupling = r.p+np.einsum('kj,kxy->jxy', shift_p, r.v)
        stress, magnetic = [], []
        for s, u in zip(self.stress, d):
            t = s.t+np.einsum('k,kxy->xy', s.G@rho, r.v)+np.einsum('j,jxy->xy', p, s.mag)
            h += u*t
            stress.append(t)
            gauss += u*s.G
            coupling += u*s.mag
            magnetic.append(2*(x@(s.mag@x).T+y@(s.mag@y).T))
        X, Y = r.v@x, r.v@y
        P, Q = coupling@x, coupling@y
        zz = np.zeros_like(P.T)
        zero = np.zeros_like(self.B[0])
        W = np.eye(len(v))+np.einsum('i,ijk->jk', d, self.W)
        B = np.diag(r.omega2)+np.einsum('i,ijk->jk', d, self.B)
        a = np.block([[4*Y.T@gauss@X, h+4*Y.T@gauss@Y, Q.T, zz],
                      [-h-4*X.T@gauss@X, -4*X.T@gauss@Y, -P.T, zz],
                      [zz.T, zz.T, zero, W],
                      [-2*r.a.lam*P, -2*r.a.lam*Q, -B, zero]])
        spin = layer.spin+np.einsum('jk,kxy->jxy', layer.cross@p, r.v)
        ops = np.concatenate((spin, stress))
        cp = np.vstack((np.einsum('jkl,k->jl', layer.cross, rho),
                        magnetic+2*(self.B@p)/r.a.lam))
        cv = np.vstack((np.zeros((layer.degree, len(v))), 2*(self.W@v)/r.a.lam))
        c = np.column_stack((4*(ops@x), 4*(ops@y), cp, cv))
        b = np.vstack(((ops@y).T, -(ops@x).T, r.a.lam*cv.T/2, -r.a.lam*cp.T/2))
        return (a*self.scale[:, None]/self.scale, b*self.scale[:, None], c/self.scale)


def fourier(a, rows, cols):
    return a[rows[:, None]-cols[None, :]].transpose(0, 2, 1, 3).reshape(
        len(rows)*a.shape[1], len(cols)*a.shape[2])


class Spectrum:
    def __init__(self, q, order, margin=12, eps=.25, shear_eps=.25):
        self.eps, self.shear_eps = eps, shear_eps
        self.q = q
        m = np.arange(-order, order+1)
        self.k = k = np.arange(-order-margin, order+margin+1)
        self.a = fourier(q.a, m, m)-np.diag(1j*q.n*np.repeat(m, q.a.shape[1]))
        self.b = fourier(q.b, m, k)
        self.c = fourier(q.c, k, m)

    def h(self, s):
        t = np.array([response(self.q.l.layer, self.q.w, s+1j*self.q.n*k,
                               eps=self.eps, shear_eps=self.shear_eps) for k in self.k])
        return self.b@(t@self.c.reshape(len(t), len(t[0]), -1)).reshape(self.c.shape)+self.a

    def refine(self, z, v):
        """Bordered Newton correction with a fixed pivot component."""
        add = (len(self.a)-len(v))//2
        v = np.pad(v, add)
        index = np.argmax(abs(v))
        v /= v[index]
        for _ in range(10):
            mat = self.h(z)
            mat.flat[::len(v)+1] -= z
            res = mat@v
            if np.linalg.norm(res) < 1.e-12:
                break
            inc = 1.e-6
            diff = (self.h(z+inc)@v-self.h(z-inc)@v)/(2*inc)
            mat[:, index] = diff-v
            step = np.linalg.solve(mat, -res)
            z += step[index]
            step[index] = 0
            v += step
        require(np.linalg.norm(res) < 1.e-12, "nonlinear eigenpair residual")
        return z, v/np.linalg.norm(v), np.linalg.norm(res)


def flight(sp, z, v):
    """Independent time-domain variational test over a complete base period."""
    q = sp.q
    layer = q.l.layer
    w, m, skin = q.w, layer.loop, layer.skin
    n, f, s, l = layer.n, w.n, len(skin.k2), layer.size
    active = (sp.c@v).reshape(len(sp.k), -1)
    rates = z+1j*q.n*sp.k
    aux, cycle = map(np.array, zip(*(response(layer, w, a, b) for a, b in zip(rates, active))))
    inventory = max(np.max(abs(aux[:, 0]+layer.mass*aux[:, 3*n+s])),
                    np.max(abs(aux[:, n])))
    vin = v.reshape(-1, l)
    initial = np.r_[vin.sum(axis=0), aux.sum(axis=0)]
    cuts = np.cumsum([l, n, n, n, s, s, 4, 4, f])
    # Evaluate the full Jacobian series at each new time node.
    t_nodes = np.linspace(0., T/q.n, 13)
    phase = np.fft.fftfreq(len(q.a), 1/len(q.a))*q.n

    def rhs(t, u, trace=False):
        x, left, right, memory, pos, vel, strain, speed, moment, delay = np.split(u, cuts)
        weights = np.exp(1j*phase*t)

        def apply(mat, y):
            return weights@(mat@y)
        load = apply(q.c, x)
        a, b = layer.shifted(load[:layer.degree], left, right, vel)
        pressure = load[layer.degree:]
        lag = np.exp(-z*T)*(np.exp(rates*t)@cycle)
        inc, wave, old, before = np.split(lag, [n, n+f, n+f+layer.degree])
        gap = inc-memory-skin.u@vel
        shear = w.split*(wave-delay+w.k@strain)
        if trace:
            return np.r_[skin.u@vel+.5*gap, .5*shear-w.split*(w.k@strain), a, strain]
        dx = apply(q.a, x)+apply(q.b, np.r_[(a-b)/layer.unit, w.scale*strain])
        jump = (.5/T)*(m.q@gap)
        return np.r_[dx,
                     -m.rot@(left+m.bulk@m.k@a)-jump,
                     -m.rot@(right+m.bulk@m.k@b),
                     m.rot@(m.k@(a-old)-memory), vel+skin.c@a,
                     -skin.k2*pos+skin.u.T@jump/layer.mass,
                     speed, -w.freq2*strain-w.scale*pressure-w.k.T@moment,
                     -w.rot@(moment+w.gk@strain)-(.5/T)*(w.q@shear),
                     w.rk@(strain-before)-w.rot@delay]

    sol = solve_ivp(rhs, (0., T/q.n), initial, t_eval=t_nodes, method="DOP853",
                    rtol=1.e-10, atol=1.e-13)
    require(sol.success, "linearized forward period")
    emitted = np.array([rhs(t, y, True) for t, y in zip(t_nodes, sol.y.T)])
    trace = np.exp(np.outer(t_nodes, rates))@cycle
    up = sol.y[:, -1]-np.exp(z*T/q.n)*initial
    delta = np.max(abs(emitted-trace))
    return dict(state_error=number(np.linalg.norm(up)), trace_error=number(delta),
                inventory_error=number(inventory))


def diagnostics(sp, z, v):
    """Test temporal coefficients beyond the solved bands and the observable content."""
    q = sp.q
    r, layer = q.l.layer.r, q.l.layer
    modes = v.reshape(-1, layer.size)
    k = len(modes)//2
    n = np.arange(-k, k+1)
    phase = T*np.arange(len(q.a))/len(q.a)
    active = sp.c@v
    force = np.array([response(layer, q.w, z+1j*q.n*i, eps=sp.eps, shear_eps=sp.shear_eps)@y
                      for i, y in
                     zip(sp.k, active.reshape(len(sp.k), -1))])
    dx = np.exp(1j*np.outer(phase, n))@modes
    d1 = np.exp(1j*np.outer(phase, n))@((z+1j*q.n*n)[:, None]*modes)
    inputs = np.exp(1j*np.outer(phase, sp.k))@force

    def apply(op, x):
        return (len(op)*np.fft.ifft(op, axis=0).real@x[..., None])[:, :, 0]
    diff = d1-apply(q.a, dx)-apply(q.b, inputs)
    # The Jacobian has degree at most 6*K. The test vector adds k.
    coeff = np.fft.fft(diff, axis=0)/len(phase)
    residual = np.max(np.sum(abs(coeff), axis=0))
    real, imag = np.split(dx[:, :2*r.size], 2, axis=1)
    x, y = np.split(q.states[:, :2*r.size], 2, axis=1)

    def variation(a, b):
        return 2*np.einsum("ti,ti->t", a, real)+2*np.einsum("ti,ti->t", b, imag)
    normalization = max(abs(variation(x, y)))
    contrast = variation(x-2*x@r.mass, y-2*y@r.mass)
    positive = q.l.p[:, q.l.first]
    ground = variation(np.outer(x@positive, positive), np.outer(y@positive, positive))
    power = (abs(real@q.l.p)**2+abs(imag@q.l.p)**2).mean(axis=0)

    def rms(values):
        return number(np.sqrt(np.mean(abs(values)**2)))

    return dict(residual=number(residual), norm_error=number(normalization),
                charge_contrast=rms(contrast), ground=rms(ground), power=array(power),
                dominant_level=number(q.l.e[np.argmax(power)]), share=number(max(power)))


def branch(electron, results, n):
    candidate = results["results"]["resonance"]["candidates"][str(n)]
    coeff = candidate["coefficients"]
    q = Variations(electron, coeff, n, count=65)
    sp = Spectrum(q, 1)
    # One near-resonance search suffices to exhibit a growing direction.
    seed = .00001+2j
    ev, vec = eig(sp.h(seed))
    indices = np.where(abs(ev-seed) < .05)[0]
    idx = indices[np.argmax(ev[indices].real)]
    z, v = ev[idx], vec[:, idx]
    trace = []
    control = None
    for order in (1, 2, 4):
        if order > 1:
            sp = Spectrum(q, order)
        z, v, res = sp.refine(z, v)
        trace.append(dict(order=order, sigma=number(z.real), frequency=number(z.imag),
                          error=number(res)))
        if order == 2 and n == 16:
            # Feedback control. The base has zero mismatch and satisfies either cut rule.
            control = no_mixing(q, sp, z, v)
    a = diagnostics(sp, z, v)
    f = flight(sp, z, v)
    require(z.real > 3.e-4 and abs(trace[1]["sigma"]-z.real) < 1.e-9 and
            a["norm_error"] < 1.e-10 and a["residual"] < 1.e-9 and a["charge_contrast"] > .1 and
            max(f.values()) < 1.e-8, "growing mode, tangent constraints and forward return")
    return dict(harmonic=n, control=control, degree=q.l.layer.degree, convergence=trace,
                mode=a, forward=f, growth=number(z.real), frequency=number(z.imag),
                per_trip=number(np.exp(T*z.real)), e_fold_trips=number(1/(T*z.real)))


def no_mixing(q, sp, z, v):
    """Keep the same base and distinguish coherent feedback from dissipative scattering."""
    exponents = np.linalg.eigvals(sp.a)
    near = exponents[abs(exponents-2j) < .015]
    require(len(near) > 0 and max(abs(near.real)) < 1.e-9, "held parent comparison")
    z, v, _ = Spectrum(q, 2, eps=0., shear_eps=0.).refine(z, v)
    coupled = Spectrum(q, 4, eps=0., shear_eps=0.)
    a, u, _ = coupled.refine(z, v)
    check = diagnostics(coupled, a, u)
    require(a.real > 4.e-4 and abs(a-z) < 1.e-9 and check["residual"] < 1.e-9,
            "unmixed feedback comparison")
    return dict(transmitting_growth=number(a.real), transmitting_frequency=number(a.imag),
                transmitting_residual=check["residual"], held_parent_count=len(near),
                held_parent_local_max_real=number(max(abs(near.real))))


def audit(electron, results):
    branches = [branch(electron, results, n) for n in (16, 20, 22)]
    return dict(branches=branches, physical_prediction=False, all_modes_scanned=False,
                nonlinear_instability_proved=False, exact_orbit_proved=False,
                temporal_harmonics=4, samples=65, search_center=[.00001, 2.])
