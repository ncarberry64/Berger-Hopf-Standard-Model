"""Stationary moving charge and vacancy on two linked sets of Hopf paths."""
from math import sqrt

import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_jacobi, roots_legendre

from .binding_contact import constants
from .gap_metric import require


def basis(y, left, right, count):
    """Polynomials orthonormal in y^left (1-y)^right dy, and derivatives."""
    k = np.arange(count)
    norm = (2*k+left+right+1).astype(float)
    if right == 1:
        norm *= (k+left+1)/(k+1)
    else:
        require(right == 0, "Jacobi exponents")
    a = eval_jacobi(k, right, left, 2*y[:, None]-1)*np.sqrt(norm)
    d = eval_jacobi(np.maximum(k-1, 0), right+1, left+1, 2*y[:, None]-1)
    d *= (k+left+right+1)*np.sqrt(norm)
    d[:, 0] = 0.
    return a, d


def dot(f, g):
    return (f*g).sum(axis=1)


def tdot(f, g):
    return f[:, 0]*g[:, 0]-f[:, 1]*g[:, 1]


class Linked:
    """Real Jacobi reduction. The two mass components are columns of u and d."""

    def __init__(self, electron, n, order=12, grid=112):
        self.electron = electron
        self.mu, self.lam = constants(electron)
        self.n, self.order = n, order
        self.m = 2*order+1
        self.field_order = 2*order+n+2
        require(grid >= 2*self.field_order+4, "polynomial quadrature")
        x, w = roots_legendre(grid)
        y = self.y = (x+1)/2
        self.w = w/2
        u, du = basis(y, n, 0, order+1)
        d, dd = basis(y, n+1, 1, order)
        self.u = y[:, None]**(n/2)*u
        self.du = y[:, None]**(n/2)*du+(n/(2*y))[:, None]*self.u
        self.d = (y**(n+1)*(1-y))[:, None]**.5*d
        self.dd = (y**(n+1)*(1-y))[:, None]**.5*dd+(
            (n+1)/(2*y)-.5/(1-y))[:, None]*self.d
        self.v, self.dv = basis(y, 0, 0, self.field_order)
        self.p, self.dp = basis(y, 1, 0, self.field_order)
        k = np.arange(1, order+1)
        off = np.zeros((order+1, order))
        off[1:] = np.diag(2*np.sqrt(k*(k+n+1)))
        h = np.block([[(n+1.5)*np.eye(order+1), off], [off.T, -(n+.5)*np.eye(order)]])
        mix = self.mu*np.eye(self.m)
        self.free = np.block([[h, mix], [mix, -h]])
        self.energy = np.hypot(n+1.5, self.mu)
        self.seed = np.zeros(2*self.m)
        self.seed[0], self.seed[self.m] = 1., self.mu/(self.energy+n+1.5)
        self.seed /= np.linalg.norm(self.seed)

    def spin(self, c):
        pair = c.reshape(2, self.m).T
        return pair[:self.order+1], pair[self.order+1:]

    def sources(self, c):
        y = self.y
        up, down = self.spin(c)
        u, d = self.u@up, self.d@down
        density = dot(u, u)+dot(d, d)
        j3 = tdot(u, u)-tdot(d, d)
        cross = 2*tdot(u, d)/np.sqrt(y*(1-y))
        j1, j2 = j3-(1-y)*cross, j3+y*cross
        return density, j1, j2, density-density[::-1], j1+j2[::-1]

    def fields(self, c):
        """Invert both Maxwell equations on the full polynomial sources."""
        _, _, _, rho, j = self.sources(c)
        k = np.arange(self.field_order)
        vc = self.lam*(self.v.T@(self.w*rho))
        vc[0] = 0.
        vc[1:] /= 4*k[1:]*(k[1:]+1)
        pc = self.lam*(self.p.T@(self.w*self.y*j))/(4*(k+1)**2)
        return self.v@vc, self.p@pc, self.dv@vc, self.dp@pc

    def matter(self, v, p, scale=1.):
        y = self.y
        diag = y*p+(1-y)*p[::-1]
        cross = np.sqrt(y*(1-y))*(p[::-1]-p)
        def term(u, d, f):
            return u.T@((self.w*f)[:, None]*d)
        h = self.free.copy()
        for k, sign in enumerate((1., -1.)):
            b = -sign*term(self.u, self.d, cross)
            s = slice(k*self.m, (k+1)*self.m)
            h[s, s] += np.block([[term(self.u, self.u, v-sign*diag), b],
                                 [b.T, term(self.d, self.d, v+sign*diag)]])
        if not np.isscalar(scale) or scale != 1.:
            mass = self.mu*(scale-1.)
            h[:self.order+1, self.m:self.m+self.order+1] += term(self.u, self.u, mass)
            h[self.order+1:self.m, self.m+self.order+1:] += term(self.d, self.d, mass)
            h[self.m:, :self.m] = h[:self.m, self.m:].T
        return h

    def solve(self, scale=1.):
        c = self.seed.copy()
        for count in range(1, 17):
            v, p, _, _ = self.fields(c)
            e, directions = eigh(self.matter(v, p, scale))
            idx = np.argmin(abs(e-self.energy))
            trial = directions[:, idx]
            if trial[0] < 0:
                trial *= -1
            if np.linalg.norm(trial-c) < 2.e-13:
                return trial, e[idx], count
            c = trial
        raise ValueError("linked Dirac-Maxwell iteration")

    def contrast(self, c):
        x, w = roots_legendre(self.field_order)
        y = (x+1)/4
        up, down = self.spin(c)
        u = basis(y, self.n, 0, self.order+1)[0]@up
        d = basis(y, self.n+1, 1, self.order)[0]@down
        return 1-.5*w@(y**self.n*(dot(u, u)+y*(1-y)*dot(d, d)))

    def residual(self, c, energy):
        """Project the full Dirac defect including modes outside the solve."""
        extended = Linked(self.electron, self.n, self.order+self.field_order,
                          grid=2*(2*(self.order+self.field_order)+self.n+2)+8)
        up, down = self.spin(c)
        padded = np.zeros((extended.m, 2))
        padded[:len(up)] = up
        padded[extended.order+1:extended.order+1+len(down)] = down
        z = padded.T.ravel()
        v, p, _, _ = extended.fields(z)
        return np.linalg.norm(extended.matter(v, p)@z-energy*z)


def fixed_point_bound():
    """Uniform upper inputs for n=5 in the unscaled Maxwell-Dirac problem."""
    r = .025
    inv = 1.00001
    slope = 1.134*8.001
    size = 1.346+slope*r
    potential = 2*.003167*1.47*size**2
    lip = 4*.003167*1.47*size*(slope+size*r)
    mapped = inv*potential*(1+r)**2
    factor = inv*(lip*(1+r)**2+2*potential*(1+r))
    require(mapped < r and factor < .4, "contraction")
    return dict(radius=r, image_upper=round(mapped, 10), lipschitz_upper=round(factor, 10),
                equator_contrast_floor=1-2*(.125+r)**2)


def reading(a):
    c, eigen, count = a.solve()
    f, j1, j2, rho, j = a.sources(c)
    v, p, dv, dp = a.fields(c)
    y, w = a.y, a.w
    electric = w@(rho*v)/2
    magnetic = w@(y*j*p)
    hopf = 2*w@(y*j)
    amp = 2*w@(y*p)
    residual = a.residual(c, eigen)
    require(abs(4*amp-a.lam*hopf) < 1.e-11 and residual < 1.e-9 and
            abs(w@f-1.) < 1.e-10 and abs(w@rho) < 1.e-10, "self-sourced pair")
    return dict(power=a.n, angular_numbers=[a.n, -a.n], iterations=count,
                free_contrast=1-2.**(-a.n), contrast=round(a.contrast(c), 11),
                level=round(eigen, 11), pair_energy=round(2*eigen-electric+magnetic, 11),
                electric=round(electric, 12), magnetic=round(magnetic, 12),
                hopf_current=round(hopf, 11), hopf_potential=round(amp, 12),
                potential_ratio_to_old=round(amp/1.5, 12), peak_voltage=round(max(v), 11),
                free_state_difference=round(np.linalg.norm(c-a.seed), 12),
                full_residual_below=1.e-9)


def audit(electron, binding):
    cases = [reading(Linked(electron, n)) for n in range(1, 7)]
    n = next(row["power"] for row in cases if row["contrast"] > .95)
    require(n == 5 and cases[3]["contrast"] < binding["results"]["contact"]["history"][0]["enclosed"],
            "concentration order")
    ref = cases[4]
    tight = reading(Linked(electron, 5, order=20, grid=176))
    require(all(abs(tight[k]-ref[k]) < 1.e-9 for k in
                ("contrast", "pair_energy", "hopf_current", "hopf_potential")), "resolution")
    return dict(status="stationary, spatially circulating optical pair",
                assumptions=["unit optical comparison with fixed scalar and common electromagnetic field",
                             "positive addition and reflected negative-energy subtraction",
                             "chosen phase sectors, no external electromagnetic source",
                             "separation across a torus, no localized particle radius inferred"],
                scan=cases, first_above_95=n, fixed_point=fixed_point_bound(),
                selected=ref, refined=tight, stability_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
