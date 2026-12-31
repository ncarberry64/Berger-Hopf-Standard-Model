"""Vectorized N12 gravity and material action in the saved v17.60 chart."""
from functools import lru_cache
from math import pi

import numpy as np

from .gap_metric import require

R0 = 2.0232708255441265
ORBIT = (2*pi*pi)**2
VACUUM_TRACE = 59/30


@lru_cache(maxsize=8)
def edge(order):
    e = (-1.)**np.arange(1, order+1)
    mat = np.zeros((3, 8*order+2))
    q = 3*order+1
    mat[0, 0], mat[0, 1:order+1] = 1., e
    mat[1, 2*order+1:q] = -e
    mat[2, 2*q:2*q+order] = e
    return mat


def maps(chi, order=12):
    """Linear predictors for log lengths, slopes, velocities, log lapse and shift."""
    k, j = np.arange(1, order+1), np.arange(order)
    u_end, w_end, q = order+1, 2*order+1, 3*order+1
    t = 4*chi[:, None]
    w = np.sin(t/2)**2
    u, du = np.cos(t*k), -4*k*np.sin(t*k)
    b, db = np.cos(t*j), -4*j*np.sin(t*j)
    y = np.zeros((13, len(chi), 8*order+2))
    y[:3, :, 0] = 1
    y[:3, :, 1:u_end] = u
    y[3:6, :, 1:u_end] = du
    y[0, :, u_end:w_end] = y[1, :, w_end:q] = w*b
    y[3, :, u_end:w_end] = y[4, :, w_end:q] = w*db+2*np.sin(t)*b
    y[2, :, w_end:q] = -y[1, :, w_end:q]
    y[5, :, w_end:q] = -y[4, :, w_end:q]
    y[6:9, :, q:2*q] = y[:3, :, :q]
    y[9, :, 2*q:2*q+order], y[10, :, 2*q:2*q+order] = u, du
    y[11, :, 2*q+order:] = np.sin(t)*b
    y[12, :, 2*q+order:] = 4*np.cos(t)*b+np.sin(t)*db
    return y


def geometry(y, chi):
    c, a, b, n, beta = maps(chi, (len(y)-2)//8)[[0, 1, 2, 9, 11]]@y
    return np.exp(n), R0*np.exp(c), R0*np.cos(chi)*np.exp(a), R0*np.sin(chi)*np.exp(b), beta


def boundary(y):
    l, b, n = edge((len(y)-2)//8)@y
    return R0*np.exp(l)/(2*np.sqrt(np.cosh(2*b))), np.exp(n)


class Jet:
    """Independent simultaneous second variations on a quadrature grid."""
    __array_priority__ = 1000

    def __init__(self, value, d, h):
        self.x, self.d, self.h = value, d, h

    @staticmethod
    def variables(x):
        n = len(x)
        return [Jet(row, e[:, None], 0.) for row, e in zip(x, np.eye(n))]

    def __add__(self, other):
        if isinstance(other, Jet):
            return Jet(self.x+other.x, self.d+other.d, self.h+other.h)
        return Jet(self.x+other, self.d, self.h)

    __radd__ = __add__

    def __neg__(self):
        return Jet(-self.x, -self.d, -self.h)

    def __sub__(self, other):
        return self+(-other)

    def __rsub__(self, other):
        return -self+other

    def __mul__(self, other):
        if isinstance(other, Jet):
            cross = self.d[:, None]*other.d
            return Jet(self.x*other.x, self.d*other.x+other.d*self.x,
                       self.h*other.x+other.h*self.x+cross+cross.swapaxes(0, 1))
        return Jet(self.x*other, self.d*other, self.h*other)

    __rmul__ = __mul__

    def chain(self, value, first, second):
        return Jet(value, first*self.d,
                   first*self.h+second*self.d[:, None]*self.d)

    def __pow__(self, p):
        return self.chain(self.x**p, p*self.x**(p-1), p*(p-1)*self.x**(p-2))

    def exp(self):
        e = np.exp(self.x)
        return self.chain(e, e, e)


@lru_cache(maxsize=4)
def grid(points, order=12):
    chi, w = np.polynomial.legendre.leggauss(points)
    chi, w = (1+chi)*(pi/8), w*(pi/8)
    sigma = -.5+(2*chi-.5*np.sin(4*chi))/pi
    return chi, w, maps(chi, order), 1-4*sigma**2


def pullback(jet, weights, mat):
    """Integrate a local jet in physical coordinates of the finite action."""
    dim = mat.shape[-1]
    flat = mat.reshape(-1, dim)
    h = (jet.h*weights).transpose(2, 0, 1)
    rows = (h@mat.transpose(1, 0, 2)).transpose(1, 0, 2)
    return jet.x@weights, (jet.d*weights).ravel()@flat, flat.T@rows.reshape(-1, dim)


@lru_cache(maxsize=4)
def prefixes(points, order):
    """Gauss quadrature on every prefix. Include the denominator as the last row."""
    chi = grid(points)[0]
    nodes, weights = np.polynomial.legendre.leggauss(64)
    half = np.r_[chi, pi/4][:, None]/2
    x = half*(nodes+1)
    a = np.cos(4*x[..., None]*np.arange(order+1))
    mat = np.concatenate((a, np.sin(2*x[..., None])**2*a[..., :order]), axis=2)
    return mat, half*weights*np.sin(2*x)**2


def response(y, points):
    """Proper-length carrier on a reflected pair and its variation at fixed f=chi."""
    b, w = prefixes(points, (len(y)-2)//8)
    raw = w*np.exp(b@y[:b.shape[2]])
    sums = raw.sum(axis=1)
    frac = sums[:-1]/sums[-1]
    d = (raw[:, None, :]@b)[:, 0, :]/sums[-1]
    df = d[:-1]-frac[:, None]*d[-1]
    coeff = np.zeros((points, len(y)), dtype=y.dtype)
    coeff[:, :b.shape[2]] = 2*(1-frac[:, None])*df
    return frac*(2-frac), coeff, (raw/sums[-1], frac, df, d[-1])


def curvature(points, saved, cotangent):
    """Contract the second derivative of the normalized carrier with a scalar load."""
    raw, frac, df, dz = saved
    mat = prefixes(points, (len(dz)-1)//2)[0].reshape(-1, len(dz))
    load = cotangent*2*(1-frac)
    weights = (np.r_[load, -load@frac][:, None]*raw).ravel()
    cross = np.outer(load@df, dz)
    return ((mat.T*weights)@mat-cross-cross.T-2*(df.T*cotangent)@df)


def gravity(y, points=96, proper=False):
    """Return L, its covector and Hessian including the one archived vacuum trace."""
    order = (len(y)-2)//8
    require(order >= 2 and y.shape == (8*order+2,), "finite cap state")
    trace = edge(order)
    chi, w, mat, carrier = grid(points, order)
    predictors = mat@y
    if proper:
        carrier, derivative, saved = response(y, points)
        variables = Jet.variables(np.vstack((predictors, carrier)))
        carrier = variables.pop()
        mat = np.concatenate((mat, derivative[None]))
    else:
        variables = Jet.variables(predictors)
    c, a, b, cp, ap, bp, vc, va, vb, n, dn, beta, dbeta = variables
    c, a, b = c.exp()*R0, a.exp()*(R0*np.cos(chi)), b.exp()*(R0*np.sin(chi))
    ap, bp = ap-np.tan(chi), bp+1/np.tan(chi)
    n = n.exp()
    hc = vc-beta*cp-dbeta
    ha, hb = va-beta*ap, vb-beta*bp
    kinetic = hc**2+3*ha**2+3*hb**2-(hc+3*ha+3*hb)**2
    x = c**-2+3*a**-2*np.cos(chi)**2+3*b**-2*np.sin(chi)**2-(beta*n**-1)**2
    volume = c*a**3*b**3
    local = 3*c**-2*(dn*(ap+bp)+ap**2+bp**2+3*ap*bp)
    local = local+3*a**-2+3*b**-2-15*5**(1/3)/8-carrier*(.5*x+.125*x**4)
    lag = volume*(n*local+.5*kinetic*n**-1)
    v, g, h = pullback(lag, w, mat)
    inertia = volume*carrier*(1+x**3)*n**-1
    i, ig, ih = pullback(inertia, w, mat)
    fr = -1/(8*ORBIT**2*i)
    radius, lapse = boundary(y)
    t = np.tanh(2*(trace[1]@y))
    de = trace[2]-trace[0]+t*trace[1]
    wall = -VACUUM_TRACE*lapse/radius
    grad = g-fr*ig/i+wall*de
    hess = (h+fr*(2*np.outer(ig, ig)/i**2-ih/i)
            +wall*(np.outer(de, de)+2*(1-t*t)*np.outer(trace[1], trace[1])))
    if proper:
        hess[:2*order+1, :2*order+1] += curvature(points, saved, w*(lag.d[-1]-fr*inertia.d[-1]/i))
    return v+fr+wall, grad, .5*(hess+hess.T)


def free_rhs(y, points=96):
    _, g, h = gravity(y, points)
    q = 3*((len(y)-2)//8)+1
    v = y[q:2*q]
    rhs = np.r_[g[:q], np.zeros(len(y)-2*q)]-h[q:, :q]@v
    return np.r_[v, np.linalg.solve(h[q:, q:], rhs)]
