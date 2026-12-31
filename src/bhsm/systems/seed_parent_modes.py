"""Round optical comparison. Real transverse Maxwell coordinates and parent shift."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
from scipy.special import eval_jacobi

from .gap_metric import require


def grid(order):
    y, weight = np.polynomial.legendre.leggauss(order+5)
    count = 4*order+5
    psi = np.arange(count)*(2*np.pi/count)
    return np.repeat((1+y)/2, count), np.tile(psi, len(y)), np.repeat(weight/(2*count), count)


def fields(order, y, psi, weight):
    """Components in (phi, X, Y) with unit volume density. Signed m denotes cosine/sine."""
    z = np.sqrt(1-y)*np.exp(1j*psi)
    labels, modes = [], []
    for level in range(order+1):
        for m in range(level % 2, level+1, 2):
            j = (level-m)//2
            radial = eval_jacobi(j, 1, m, 1-2*y)
            dr = (j+m+2)*eval_jacobi(j-1, 2, m+1, 1-2*y) if j else 0.
            a = z**m*radial
            h = y*radial*m*z**max(0, m-1)
            b = 2*z**m*(y*dr-radial)
            for sign, part in ([(1, np.real), (-1, np.imag)] if m else [(1, np.real)]):
                norm = np.sqrt(2*weight@(y*part(a)**2))
                for c in (-level-2, level+2):
                    labels.append((c, sign*m))
                    modes.append(np.column_stack((part(a), part(1j*h+z.imag*b)/c,
                                                   -part(h+z.real*b)/c))/norm)
    return labels, np.stack(modes, axis=1)


class Parent:
    """Field degrees through L and all differential shifts sourced by their products."""

    def __init__(self, level, extra=0):
        self.y, psi, self.weight = grid(level+extra)
        self.labels, f = fields(2*level, self.y, psi, self.weight)
        self.width = 4*(level+extra)+5
        self.n = (level+1)*(level+2)
        curl = np.array([c for c, m in self.labels])
        self.c = curl[:self.n]
        self.inv = np.zeros(len(curl))
        self.inv[2:] = 2/(3*(curl[2:]**2-4))
        z = np.sqrt(1-self.y)*np.exp(1j*psi)
        self.hopf = (self.y[:, None]*f[:, :, 0]+z.imag[:, None]*f[:, :, 1]
                     -z.real[:, None]*f[:, :, 2])
        # Sparse antisymmetric determinant. The third index is the shift.
        left = (f*self.weight[:, None, None]).transpose(1, 0, 2).reshape(len(curl), -1)
        i, j = np.triu_indices(self.n, 1)
        parts = []
        for start in range(0, len(i), 256):
            p = slice(start, start+256)
            cross = np.cross(f[:, i[p]], f[:, j[p]])
            t = left @ cross.transpose(1, 0, 2).reshape(len(i[p]), -1).T
            k, slot = np.nonzero(abs(t) > 1.e-11)
            parts.append((k, i[p][slot], j[p][slot], t[k, slot]))
        self.k, self.i, self.j, self.t = [np.concatenate(v) for v in zip(*parts)]

    def source(self, z):
        flux = (z[self.i].conj()*z[self.j]).imag
        return np.bincount(self.k, self.t*flux, minlength=len(self.inv))

    def torque(self, shift, z):
        coeff = self.t*shift[self.k]

        def apply(v):
            return (np.bincount(self.i, coeff*v[self.j], minlength=self.n)
                    - np.bincount(self.j, coeff*v[self.i], minlength=self.n))
        return apply(z.real)+1j*apply(z.imag)

    def rhs(self, time, z):
        return -self.c*(1j*z+self.torque(self.inv*self.source(z), z))

    def energy(self, z):
        u = self.source(z)
        return (np.vdot(z, z).real+u@(self.inv*u))/2

    def orbit(self, a):
        """Relative equilibrium near the -4 degeneracy, in symmetry coordinates."""
        cols = np.array([i for i, (c, m) in enumerate(self.labels[:self.n])
                         if m >= 0 and m % 2 == 0])
        c = self.c[cols]
        phases = np.array([1j if self.labels[i][1] % 4 else 1 for i in cols])
        fixed, partner = np.flatnonzero(c == -4)
        s = a*a

        def unpack(x):
            h = x.copy()
            h[[fixed, partner]] = 0
            v = np.zeros(self.n, complex)
            v[cols] = phases*s*h
            v[cols[fixed]] = 1
            v[cols[partner]] = 1j*x[partner]
            return h, v, x[fixed]

        def residual(x):
            h, v, rho = unpack(x)
            tv = self.torque(self.inv*self.source(v), v)
            return (4+c)*h+((rho*v[cols]-1j*c*tv[cols])/phases).real

        x = np.zeros(len(cols))
        x[partner] = 1
        x[fixed] = -residual(x)[fixed]
        off = c != -4
        x[off] = -residual(x)[off]/(4+c[off])
        result = root(residual, x, tol=1e-11)
        require(max(abs(residual(result.x))) < 1e-12, "stationary projected branch")
        _, v, rho = unpack(result.x)
        return a*v, 4+s*rho

    def evolve(self, a, times):
        initial = np.zeros(self.n, complex)
        initial[[0, self.labels.index((-3, 1))]] = a
        sol = solve_ivp(self.rhs, (0., times[-1]), initial, t_eval=times, method="DOP853",
                        rtol=2e-11, atol=1e-14)
        require(sol.success, "forward integration")
        return sol.y.T

    def linearization(self, z, nu):
        """Exact directional derivative of the cubic RHS in the rotating frame."""
        basis = np.eye(self.n)
        shift = self.inv*self.source(z)
        columns = []
        for e in np.vstack((basis, 1j*basis)):
            du = (self.source(z+e)-self.source(z-e))/2
            linear = self.torque(shift, e)+self.torque(self.inv*du, z)
            v = -1j*(nu+self.c)*e-self.c*linear
            columns.append(np.r_[v.real, v.imag])
        return np.array(columns).T
