"""Coupled scale, scalar and charged amplitudes on a common conformal clock."""
from dataclasses import replace
from math import exp, factorial, log, log1p, pi, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import make_interp_spline, PPoly

from .gap_metric import require
from .parent_pressure import derivatives

STATE = 10


def direct(path, z, delta):
    """Uninterpolated energy, trace, scalar force and geometric transport."""
    local = replace(path, initial=path.initial*(1+delta))
    a = local.initial*exp(z)
    block = local.state(a)
    p, f = derivatives(local, a, block)
    return block, p.sum(axis=0), f.sum(axis=0)


def potential(path, z):
    """Coordinates x=log r - log s/2 and b=log s hold the radial basis fixed in b."""
    block, p, f = direct(path, z, 0.)
    return np.stack((block.h, .5*block.h-exp(z)*(.5*p+f), block.frame))


def table(path, maximum, density):
    """A quintic table of the Hamiltonian and connection with common derivatives."""
    xs = np.linspace(-.12, log(maximum)+.12, int(density*(log(maximum)+.24))+2)
    spline = make_interp_spline(xs, [potential(path, x) for x in xs], k=5)
    knots = np.unique(spline.t)
    coeff = np.array([spline(knots[:-1], j)/factorial(j) for j in range(5, -1, -1)])
    diff = np.zeros_like(coeff[:, :, :2])
    for j in range(5):
        diff[j+1] = (5-j)*coeff[j, :, :2]
    return PPoly(np.concatenate((coeff, diff), axis=2), knots, extrapolate=False)


def operators(grid, z, delta):
    """Reconstruct h, frame, trace and force. Only the b dependence is linearized."""
    b = log1p(delta)
    h0, h1, g, d0, d1 = grid(z-.5*b)
    h = h0+b*h1
    cov = d0+b*d1+g@h-h@g
    r = exp(z)
    return h, g, (h-cov)/r, (.5*cov-h1)/r


class History:
    """A conditional rotational mean with equal charge-conjugate occupations."""
    def __init__(self, path, law, maximum, density=60, scalar=True):
        self.path, self.law = path, law
        self.grid = table(path, maximum, density)
        self.n = len(path.y)
        self.dim = self.n+path.keep
        self.mass = 2*pi*pi*path.initial**2
        self.k = path.initial**2/8
        self.scalar = scalar

    def launch(self, r=1., direction=1, state=None):
        require(direction in (-1, 1), "launch orientation")
        a = np.eye(self.dim, dtype=complex)[0] if state is None else np.asarray(state, complex)
        require(a.shape == (self.dim,) and abs(np.vdot(a, a)-1) < 1.e-9, "state normalization")
        y = np.r_[log(r), np.zeros(STATE-1), a.copy().view(float)]
        energy = self.evaluate(y)[0]
        speed2 = self.law.rates(r, energy, 0.)[0]
        require(speed2 >= 0, "no real scale velocity")
        y[1] = direction*sqrt(speed2)
        return y

    def evaluate(self, y):
        z, _, _, delta, speed = y[:5]
        r = exp(z)
        a = np.ascontiguousarray(y[STATE:]).view(complex)
        h, frame, p, f = operators(self.grid, z, delta)
        matter = 2*np.vdot(a, h@a).real/r
        trace = 2*np.vdot(a, p@a).real
        force = 2*np.vdot(a, f@a).real
        kinetic = .5*self.mass*r**3*speed**2
        potential_energy = .25*self.mass*r**3*self.k*(delta*(2+delta))**2
        energy = matter+kinetic+potential_energy
        return (energy, trace+3*(kinetic-potential_energy), force, h, frame,
                kinetic+potential_energy, p, f)

    def rhs(self, tau, y):
        z, u, _, delta, speed = y[:5]
        r, s = exp(z), 1+delta
        energy, trace, force, h, frame, _, p, f = self.evaluate(y)
        out = np.empty_like(y)
        out[0] = u
        out[1] = self.law.rates(r, energy, trace)[1]
        out[2] = r
        out[3] = r*speed
        out[4] = (force/(self.mass*r*r*s)-3*u*speed-r*self.k*delta*(2+delta)*s
                  if self.scalar else 0.)
        out[5] = -trace*u
        out[6] = force*r*speed/s
        a = y[STATE:].view(complex)
        n = self.n
        field = a[n:]
        # The last three integrals separate work and internal exchange of
        # the charged field alone, excluding the neutral spectator.
        out[7] = -2*u*np.vdot(field, p[n:, n:]@field-1.5*field/r).real
        out[8] = -2*r*speed/s*np.vdot(field, f[n:, n:]@field).real
        out[9] = 4/r*np.vdot((h.diagonal()[n:]-1.5)*field, h[n:, :n]@a[:n]).imag
        out[STATE:].view(complex)[:] = (-1j*(h@a-h[0, 0]*a)
                                       -(u-.5*r*speed/s)*(frame@a))
        return out

    def evolve(self, y, end, accuracy=1.):
        """Stop on first return at r=1 or a prescribed observation cutoff on expansion."""
        require(end >= .94 and accuracy > 0, "observation endpoint")
        def stop(_, state):
            return state[0]-log(end)
        stop.terminal = True
        stop.direction = -1 if end <= 1 else 1

        def turning(_, state):
            return state[1]
        turning.direction = -1
        # A real radial amplitude of order 1e-10 oscillates much faster than r.
        tol = np.full(len(y), 2.e-12)
        tol[3:5] = [1.e-16, 1.e-14]
        sol = solve_ivp(self.rhs, (0., 8.), y, method="DOP853", dense_output=True,
                        rtol=2.e-10*accuracy, atol=tol*accuracy, events=(stop, turning))
        require(sol.success and len(sol.t_events[0]) == 1, "unreached endpoint")
        return sol
