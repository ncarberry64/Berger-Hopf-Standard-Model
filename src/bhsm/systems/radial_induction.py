"""Reciprocal radial induction in the first even nonconstant optical metric profile."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from .gap_metric import require
from .loop_launch import Overlap, energy_phase
from .selection_rays import intensity
from .circulation_streams import response


def residues(flux, bath, order=40, want_bounds=False):
    """Complete-ray projection, using both real quadratures of each nonzero frequency."""
    x, w = np.polynomial.legendre.leggauss(order)
    p, q = np.meshgrid(x, x)
    a, b = (p+q)/2, (p-q)/2
    f, left, right = intensity(flux, bath, a, b)
    weight = 4*f+a*left+b*right
    v = (1-p*p)*(1-q*q)
    c = np.array([3*np.sqrt(5.)*p*q*np.sqrt(v)/2, 3*np.sqrt(5.)*v/8])
    mass = np.sum(c*c*weight*np.outer(w, w)/4, axis=(1, 2))
    if want_bounds:
        return f, weight, c
    return 2*np.array([4., 16.])*mass


class Energy:
    """One radial moment of the complete two-column and Maxwell energy."""
    def __init__(self, r, j):
        a, k = r.a, r.scalar
        self.r = r
        q, z = a.v[:, j], np.zeros_like(a.y)
        self.Q = a.matter(q, z)-a.free
        self.t = (self.Q@r.base+r.base@self.Q)/2
        self.mag = r.p if j == 0 else np.array([a.matter(z, q*g)-a.free for g in a.p.T])
        def gram(u, w):
            return u.T@((a.w*q*w)[:, None]*u)
        self.W = gram(a.p, a.y)
        self.B = gram(a.p+a.y[:, None]*a.dp, 4*(1-a.y))
        g = gram(a.dv[:, k], 4*a.y*(1-a.y))
        self.G = a.lam*g/np.outer(r.gauss, r.gauss)
        if j == 0:
            self.t, self.W = r.base, np.eye(a.field_order)
            self.B, self.G = np.diag(r.omega2), np.diag(a.lam/r.gauss)

    def jet(self, state, extra=0.):
        """Energy, Hamiltonian vector and symmetric second derivative at fixed scale."""
        x, y, p, w = self.r.unpack(state)
        lam = self.r.a.lam
        c = np.stack((x, y), axis=1)
        v, m = self.r.v@c, self.mag@c
        rho = 2*np.einsum("kij,ij->k", v, c)
        current = np.einsum("kij,ij->k", m, c)
        field = self.G@rho
        h0 = self.t+extra+np.einsum("k,kij->ij", p, self.mag)
        h = h0+np.einsum("k,kij->ij", field, self.r.v)
        hc, wp, bp = h@c, self.W@w, self.B@p
        value = 2*np.sum(c*(h0@c))+.5*(rho@field)+(w@wp+p@bp)/lam
        flow = np.concatenate((hc[:, 1], -hc[:, 0], wp, -bp-lam*current))

        def bilinear(l, r):
            lx, ly, lp, lw = self.r.unpack(l)
            rx, ry, rp, rw = self.r.unpack(r)
            lc = np.stack((lx, ly), axis=1)
            rc = np.stack((rx, ry), axis=1)
            def read(a, b):
                return np.einsum("kij,ij->k", a, b)
            return (4*(np.sum(lc*(h@rc))+lp@read(m, rc)+rp@read(m, lc))
                    +16*read(v, lc)@self.G@read(v, rc)
                    +2*(lp@self.B@rp+lw@self.W@rw)/lam)
        return value, flow, bilinear


class Induction:
    """Constrain scale and clock algebraically. Retain the ray displacement and its rate."""
    def __init__(self, electron, order=12, ray_order=40):
        r = self.r = Overlap(electron, order)
        a = r.a
        # Only reconstruct stationary arrays absent from the archived summaries.
        gamma = self.gamma = a.lam/3
        prior = response(a, gamma)
        self.flux = prior[3]
        self.f = residues(self.flux, 1.5/gamma, ray_order)
        self.k2 = np.array([4., 16.])
        self.b, self.D, self.K = 6/gamma, 48/gamma, 132/gamma
        self.bare, self.load = Energy(r, 0), Energy(r, 2)
        self.mu = a.mu*np.roll(self.load.Q, a.m, axis=0)
        # Unit-scale stationary target, distinct from the trace-corrected ray reconstruction.
        c = a.solve()[0]
        self.stationary = c
        vector = r.sources(c, 0*c)[1]*a.lam/r.omega2
        self.target = np.concatenate((c, 0*c, vector, 0*vector))
        self.e0 = self.load.jet(self.target)[0]
        self.m0 = self.mass(self.target)[0]
        self.energy = self.bare.jet(self.target)[0]
        self.alpha = self.K*sum(self.f/self.k2)/self.D**2
        self.beta = self.b*sum(self.f)/self.D**2
        require(min(self.f) > 0 and max(self.alpha, self.beta) < 1, "positive residual block")

    def bracket(self, l, r):
        """Gradient of the left Hamiltonian applied to the right flow."""
        x, y, p, w = self.r.unpack(l)
        u, v, a, b = self.r.unpack(r)
        return 4*(x@v-y@u)+2*(p@b-w@a)/self.r.a.lam

    def mass(self, state):
        x, y, p, w = self.r.unpack(state)
        a, b = self.mu@x, self.mu@y
        return 2*(x@a+y@b), np.concatenate((b, -a, 0*p, 0*w))

    def initial(self, energy, direction=0):
        """Unperturbed parent, least incident energy, or two opposite velocity phases."""
        require(direction in (-1, 0, 1, "least"), "ray phase")
        z = np.concatenate((self.r.initial(energy_phase(energy)), np.zeros(4)))
        if direction == "least":
            # Minimize incoming oscillator energy at fixed launch and total inventory.
            e = self.evaluate(z)["source"]
            shape = self.f/self.k2
            def gap(s):
                z[-4:-2] = s*shape/shape.sum()
                return self.evaluate(z)["total"]-self.energy
            root = brentq(gap, 0., -e)
            require(abs(gap(root)) < 1.e-10, "ray displacement budget")
        elif direction:
            gap = self.energy-self.evaluate(z)["total"]
            require(gap > 0, "positive incoming budget")
            z[-2:] = direction*np.sqrt(2*gap/sum(1/self.f))*np.array([1., -1.])
        return z

    def evaluate(self, z, full=True):
        x, pos, vel = z[:-4], z[-4:-2], z[-2:]
        e, ce, he = self.load.jet(x)
        e -= self.e0
        u = (e+sum(pos))/self.D
        m, cm = self.mass(x)
        m -= self.m0
        g, cg, hg = self.bare.jet(x, u*self.mu)
        g -= u*self.m0
        rate = (self.bracket(ce, cg)+sum(vel))/self.D
        lg = he(cg, cg)-hg(ce, cg)
        le = he(cg, ce)-hg(ce, ce)
        denominator = self.D**2/self.b-sum(self.f)+le
        require(denominator > 0, "singular lapse constraint")
        h = (self.k2@pos-self.D*(self.K*u-m)/self.b-lg-self.bracket(ce, cm)*rate)/denominator
        dz = np.concatenate((cg+h*ce, vel, -self.k2*pos-self.f*h))
        if not full:
            return dz
        rays = .5*sum((vel**2+self.k2*pos**2)/self.f)
        geometry = -.5*(self.K*u*u+self.b*rate*rate)
        c, s, _, _ = self.r.unpack(x)
        norm = c@c+s@s
        charge = norm-2*(c@self.r.mass@c+s@self.r.mass@s)
        chi = self.stationary
        re, im = chi@c, chi@s
        def transfer(flow):
            dx, dy, _, _ = self.r.unpack(flow)
            return 2*(re*(chi@dx)+im*(chi@dy))
        direct = h*transfer(ce)+u*transfer(cm)
        return dict(total=g+rays+geometry, sector=g-u*m, rays=rays, scale_energy=geometry,
                    interaction=u*m, u=u, du=rate, h=h, denominator=denominator,
                    amplitude=np.hypot(re, im), free=np.hypot(c[0], s[0]), charge=charge,
                    norm=norm, direct=direct, internal=transfer(dz[:-4])-direct,
                    ray_power=-h*sum(vel), ray_position=pos.copy(), ray_speed=vel.copy(),
                    source=e, dz=dz)

    def history(self, energy, direction=0, cycles=1, count=512, tol=2.e-10):
        times = np.linspace(0., cycles*2*np.pi, count*cycles+1)
        z = self.initial(energy, direction)
        sol = solve_ivp(lambda t, x: self.evaluate(x, False), (0., times[-1]), z,
                        method="DOP853", t_eval=times, rtol=tol, atol=tol*1.e-4)
        require(sol.success, "parent history")
        rows = [self.evaluate(x) for x in sol.y.T]
        return dict(time=times, **{k: np.array([row[k] for row in rows])
                                   for k in rows[0] if k != "dz"})
