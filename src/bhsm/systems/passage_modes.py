"""Spectral projection of the moving charged cap, conformal units.

The pole kept in the state is removed from the regular contraction. See
docs/passage_modes.md for normalization, current signs and truncations.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import lru_cache
from math import pi, sqrt

import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_jacobi, roots_jacobi

from .gap_metric import require


@lru_cache(maxsize=12)
def radial(order):
    """Neumann radial modes of cap flux with no boundary inertia, trace positive."""
    require(type(order) is int and 6 <= order <= 48, "radial resolution")
    # P ~ rho^p. Factor the leading weight out of both mass and stiffness.
    p = (5+sqrt(37))/2
    gamma = 2*p-6
    nodes, weights = roots_jacobi(max(64, 3*order), 0, gamma)
    x = (nodes+1)/2
    r = (pi/2)*x
    s = np.sin(r)
    t = r-s*np.cos(r)
    w = (4/pi)*t*(1-t/pi)*s
    weights *= (pi/2)*x**4/(2**(gamma+1)*w)
    k = np.arange(order)
    b = eval_jacobi(k[:, None], 0, gamma, nodes)
    deriv = p*b
    deriv[1:] += (k[1:]+gamma+1)[:, None]*x*eval_jacobi(
        (k[1:]-1)[:, None], 1, gamma+1, nodes)
    mass = (b*(weights*x*x))@b.T
    stiff = (deriv*(weights*(2/pi)**2))@deriv.T+(b*(3*weights*(x/s)**2))@b.T
    eigen, col = eigh(stiff, mass, driver="gv")
    # Every polynomial is one at the trace.
    require(8.6 < eigen[0] < 8.8 and eigen[1] > 10, "radial branches")
    return eigen, abs(col.sum(axis=0))


def modes(beta, order, keep):
    """Positive frequencies, boundary fractions and moving frame per log radius."""
    require(np.isfinite(beta) and beta > 0 and type(keep) is int and 1 <= keep <= order,
            "cap load and mode count")
    eigen, v = radial(order)
    norm = v@v
    scale = sqrt(1+beta*norm)
    change = np.eye(order)-(1-1/scale)*np.outer(v, v)/norm
    # The loaded stiffness minus three times inertia has no boundary term.
    y, vec = np.linalg.eigh(change@((eigen-3)[:, None]*change))
    q = np.sqrt(3+y[:keep])
    weight = beta*((v@vec[:, :keep])/scale)**2
    require(np.all(q > sqrt(3)) and np.all(weight > 0) and weight.sum() <= 1+1.e-10,
            "positive radial decomposition")
    # Geometric transport of one-quantum states, sign fixed by positive trace.
    product = np.outer(q, q)
    diff = q[None, :]-q[:, None]
    np.fill_diagonal(diff, np.inf)
    frame = 2*np.sqrt(np.outer(weight, weight)/product)*(3-product)/diff
    return q, weight, frame


def cap_ratio(omega, order):
    """3 f(omega²), evaluated from the free Galerkin boundary Green function."""
    d, v = radial(order)
    y = np.asarray(omega)**2
    require(np.all(y < d[1]), "outside first cap band")
    # Factor out d[0]-y to continue through the Neumann frequency.
    offset = d[0]-y
    regular = np.sum(v[1:]**2/(d[1:]-y[..., None]), axis=-1)
    return offset/(v[0]**2+offset*regular)


@dataclass(frozen=True)
class Path:
    """Real fixed scalar, R/R_initial=A/A_initial, alpha proportional to R^6."""
    heavy: str
    y: tuple
    initial: float
    alpha_initial: float
    order: int = 16
    keep: int = 3
    anchor: float | None = None

    @classmethod
    def saved(cls, weak, heavy, radius_unit, **kw):
        require(heavy in ("tau", "mu") and np.isfinite(radius_unit) and radius_unit > 0,
                "particle or radius control")
        rates = weak["results"]["rates"]
        y = {k: float(Q(v)) for k, v in rates["inputs_Y"].items()}
        require(0 < y["e"] < y["mu"] < y["tau"]
                and weak["results"]["matching"]["single"]["PL_pair_times_v2"] == "2",
                "saved current and mass weights")
        legs = (y[heavy], y["e"])+((y["mu"],) if heavy == "tau" else ())
        return cls(heavy, legs, 1.5*sqrt(2)/y["tau"], 128*pi**2*radius_unit**6, **kw)

    def beta(self, a):
        return 4*self.alpha_initial*(a/self.initial)**6/a**2

    def state(self, a):
        """Energy and frame connection of normalized matter and charged states."""
        require(np.isfinite(a) and a > 0, "positive scalar times radius")
        beta = self.beta(a)
        q, weight, frame = modes(beta, self.order, self.keep)
        energy = np.sqrt(2.25+.5*(np.asarray(self.y)*a)**2)
        c = 1/(pi*a)**2
        n = len(energy)
        signs = np.full(n, -1.)
        signs[0] = 1.
        amps = np.sqrt(c*(1-signs*1.5/energy)/2)
        amps[1:] /= sqrt(2)
        u = 1+np.outer(signs, q)
        coupling = amps[:, None]*u*np.sqrt(1.5*weight/q)
        omega = np.full((n, n), 3. if self.anchor is None else self.anchor)
        if self.anchor is None:
            # Match h-j and j-j at the free energy of that daughter pair.
            pair = energy[1:]+1.5
            omega[1:, 0] = omega[0, 1:] = pair
            omega[1:, 1:] = (pair[:, None]+pair[None, :])/2
        denom = cap_ratio(omega, self.order)+beta*(3-omega**2)
        require(np.min(abs(denom)) > 1.e-7 and np.min(abs(omega[..., None]-q)) > 1.e-5,
                "matching anchor too close to a pole")
        vectors = 1+signs[:, None]*omega
        b = 1-3*np.outer(signs, signs)-3*beta*vectors*vectors.T/denom
        full = np.outer(amps, amps)*b
        # Remove normal-ordered local one-body contraction, consistently in
        # the target and its regular part. No physical mass subtraction inferred.
        full[0, 0] += 2*amps[0]**2
        poles = np.sum(coupling[:, None, :]*coupling[None, :, :]
                       /(omega[..., None]-q), axis=2)
        regular = full-poles
        diag = np.r_[energy[0], 3+energy[1:], 1.5+q]
        h = np.diag(diag)
        h[:n, :n] += regular
        h[:n, n:] = coupling
        h[n:, :n] = coupling.T
        transport = np.zeros_like(h)
        transport[n:, n:] = frame
        return Block(h, transport, diag, n, q, weight, full, poles, omega, a/self.initial)


@dataclass(frozen=True)
class Block:
    h: np.ndarray
    frame: np.ndarray
    diag: np.ndarray
    n: int
    q: np.ndarray
    weight: np.ndarray
    target: np.ndarray
    poles: np.ndarray
    anchors: np.ndarray
    radius: float

    def generator(self, log_rate):
        """In conformal time. Energy omits the basis connection."""
        return self.h-1j*log_rate*self.frame

    def parts(self):
        """Mutually exclusive energies in units of inverse launch radius."""
        n = self.n
        d = np.eye(len(self.diag))
        return np.stack((
            np.diag(self.diag[0]*d[0]),
            np.diag(self.diag*np.r_[np.zeros(1), np.ones(n-1), np.zeros(len(d)-n)]),
            np.diag(np.r_[np.zeros(n), self.q]),
            np.diag(np.r_[np.zeros(n), 1.5*np.ones(len(d)-n)]),
            self.h-np.diag(self.diag),
        ))/self.radius
