"""Proper volume and intrinsic geometry of the moving signed-charge zero torus."""
from itertools import product

import numpy as np

from . import deformation_fields as df
from .gap_metric import require


def _center(bg):
    """Interpolate smooth rows and their available radial derivatives at y=1/2."""
    x = 2*bg.y-1
    if min(abs(x)) < 1.e-15:
        return np.eye(len(x))[np.argmin(abs(x))]
    w = (-1.)**np.arange(len(x))*np.sqrt((1-x*x)*bg.w)/x
    return w/w.sum()


def _weights(c, y, key, axes=(), derivative=False):
    """Remove fixed endpoint powers and clear possible simple poles of the derivative."""
    a = (key[0]+sum(i != 2 for i in axes)) % 2
    b = (key[1]+sum(i != 1 for i in axes)) % 2
    factor = np.sqrt((2*y)**a*(2-2*y)**b)
    return c*(2*np.sqrt(y*(1-y)) if derivative else 1.)/factor


def _pair(left, right, c, derivative=False):
    """Signed spinor bilinear, including the vacancy and the conjugate sidebands."""
    c = _weights(c, left.bra[0].y, df.add(getattr(left, "key", df.O), getattr(right, "key", df.O)),
                 derivative=derivative)
    def inner(a, b):
        return np.einsum("y,yij,yij->", c, a.conj(), b)
    def part(a, b):
        if derivative:
            return inner(a.radial, b.rows)+inner(a.rows, b.radial)
        return inner(a.rows, b.rows)
    return sum((-1)**i*part(left.bra[i], right.ket[i]) for i in (0, 1))


def _conformal(k, a):
    """First-order change of angular coordinates to a conformal chart."""
    k = np.asarray(k)
    xi = -1j*((a-.5*np.trace(a)*np.eye(2))@k)/(k@k)
    jac = 1j*np.outer(xi, k)
    iso = a-jac-jac.T
    return xi, jac, np.trace(iso)/2


def _curvature(k, b, terms):
    """Second variation in the conformal chart. Products are ordered Fourier pairs."""
    k = np.asarray(k)
    corr = 0j
    b = np.array(b, dtype=complex, copy=True)
    for j, ai, aj, (xi, p, f), (_, q, g) in terms:
        b += -1j*(xi@j)*aj+p.T@q-p.T@aj-ai@q
        corr -= (.25*(k@k)+.5*np.dot(j, j))*f*g
    return .5*((k@k)*np.trace(b)-k@b@k)+corr, b


def audit(run, sol):
    """Geometric measurements at a fixed optical slice per squared dominant amplitude."""
    bg, first = run.bg, run.fields
    c = _center(bg)
    s = c@bg.S
    s2 = bg.gamma*(c@bg.state[1][2])
    slope = _pair(bg, bg, c, True)
    require(abs(slope) > 1. and abs(_pair(bg, bg, c)) < 1.e-12, "simple charge zero")
    eye, parity = np.eye(2), np.diag([1., -1.])
    def at(field, name):
        value = getattr(field, name)
        def entry(axes):
            return _weights(c, bg.y, field.key, axes, name.endswith("r"))@value[(slice(None),)+axes]
        if value.ndim == 1:
            return entry(())
        return np.array([[entry((i, j)) for j in range(3)] for i in range(3)])
    def linear(field, derivative=False):
        return _pair(bg, field, c, derivative)+_pair(field, bg, c, derivative)
    u, q, disp, grad, induced, chart, curv1 = {}, {}, {}, {}, {}, {}, {}
    for k, f in first.items():
        d = disp[k] = -linear(f)/slope
        grad[k] = 1j*np.asarray(k)*d
        u[k], q[k] = at(f, "u")/s, at(f, "q")
        induced[k] = 2*u[k]*eye+q[k][1:, 1:]+2*d*parity
        chart[k] = _conformal(k, induced[k])
        curv1[k] = .5*chart[k][2]  # first angular number has length one
    constant = sol[df.O].field
    square = sum(f.u*first[df.neg(k)].u for k, f in first.items())
    volume = 3*(bg.w@(bg.S**2*constant.u+bg.S*square))/(bg.w@bg.S**3)
    area = gauss = difference = 0.
    curvature, max_imag = [], abs(volume.imag)
    for k in df.EVEN:
        wave = sol[k].field
        pairs = [(i, j) for i, j in product(first, repeat=2) if df.add(i, j) == k]
        rho = linear(wave)+sum(_pair(first[i], first[j], c)+disp[i]*linear(first[j], True)
                               for i, j in pairs)
        d2 = -rho/slope
        b = 2*at(wave, "u")/s*eye+at(wave, "q")[1:, 1:]+2*d2*parity
        for i, j in pairs:
            b += eye*((2*at(first[j], "ur")*disp[i]+s2*disp[i]*disp[j])/s+u[i]*u[j])
            b += 2*u[i]*(q[j][1:, 1:]+2*disp[j]*parity)
            b += disp[i]*at(first[j], "qr")[1:, 1:]+.5*(q[i]@q[j])[1:, 1:]
            b += disp[i]*(parity@q[j][1:, 1:]+q[j][1:, 1:]@parity)
            slope_term = np.sqrt(2.)*np.outer(grad[i], q[j][0, 1:])
            b += slope_term+slope_term.T+2*np.outer(grad[i], grad[j])
        terms = [(j, induced[i], induced[j], chart[i], chart[j]) for i, j in pairs]
        curv, transformed = _curvature(k, b, terms)
        curvature.append(curv)
        if k == df.O:
            area = .5*np.trace(b)+sum(.125*np.trace(induced[i])*np.trace(induced[j])
                                      -.25*np.trace(induced[i]@induced[j]) for i, j in pairs)
            difference = abs(area-.5*np.trace(transformed))
            gauss = abs(curv+sum(chart[i][2]*curv1[j] for i, j in pairs))
            max_imag = max(max_imag, abs(area.imag), abs(curv.imag))
    checks = dict(reality=max_imag, area_chart=difference, gauss_bonnet=gauss)
    require(max(checks.values()) < 1.e-8, "real geometry and invariant integrated observables")
    return dict(volume=volume.real, area=area.real, relative_area=(area-2*volume/3).real,
                density_slope=slope.real, keys=list(df.EVEN),
                first_curvature=[abs(curv1[k]) for k in (df.A, df.B)],
                curvature=[[a.real, a.imag] for a in curvature],
                curvature_magnitudes=list(np.abs(curvature)), checks=checks)
