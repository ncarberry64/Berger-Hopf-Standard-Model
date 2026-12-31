"""Proper lengths and charge on the displaced zero of the signed density."""
from types import SimpleNamespace
from math import factorial

import numpy as np
from numpy.polynomial import legendre as leg

from . import deformation_fields as df
from .gap_metric import require


def _weights(bg, limit):
    """Taylor coefficients at y=1/2 and integral over the positive half."""
    y = bg.y
    degrees = np.arange(min(limit, len(y)))
    projection = ((2*degrees+1)[:, None]*leg.legvander(2*y-1, len(degrees)-1).T)*bg.w
    unit = np.eye(len(degrees))
    table = [leg.legval(0., leg.legder(unit, order))*(2**order/factorial(order))
             for order in range(4)]
    integral = leg.legint(unit)
    half = .5*(leg.legval(1., integral)-leg.legval(0., integral))@projection
    # Strip and then restore each possible polar square root.
    jet = np.asarray(table)@projection
    weights = {}
    for i in range(2):
        for j in range(2):
            poly = np.eye(1, 4, 0).ravel()
            if i:
                poly = np.array([1., 1., -.5, .5])
            if j:
                poly = np.convolve(poly, np.array([1., -1., -.5, -.5]))[:4]
            powers = (2*y)**(.5*i)*(2-2*y)**(.5*j)
            weights[i, j] = np.array([poly[:k+1]@jet[k::-1]/powers for k in range(4)])
    return weights, half


def _charge(left, right):
    """Reference measure, including the signed subtraction of the vacancy."""
    return sum((-1)**i*(a.rows.conj()*b.rows).sum((-1, -2))
               for i, (a, b) in enumerate(zip(left.bra, right.ket, strict=True)))


def _data(run, sol, third):
    layers = [{df.O: run.bg}, run.fields, {}, {}]
    for key, solution in sol.items():
        layers[2][key] = solution.field
        if key != df.O:
            layers[2][df.neg(key)] = solution.mirror
    if third is not None:
        layers[3][df.A] = third
        layers[3][df.neg(df.A)] = SimpleNamespace(
            u=third.u.conj(), q=third.q.conj(), ket=third.bra, bra=third.ket)
    rho = [{} for _ in layers]
    for order in range(4):
        for j in range(order+1):
            for l, left in layers[j].items():
                for r, right in layers[order-j].items():
                    key = df.add(l, r)
                    if order == 3 and key not in (df.A, df.neg(df.A)):
                        continue
                    tab = rho[order]
                    tab[key] = tab.get(key, 0)+_charge(left, right)
    return layers, rho


def _compose(series, d):
    """Evaluate each Taylor series at the moving location through order three."""
    d1, d2, d3 = d
    a, b, c, e = series
    return (a[0], b[0]+a[1]*d1,
            c[0]+b[1]*d1+a[1]*d2+a[2]*d1**2,
            e[0]+c[1]*d1+b[1]*d2+b[2]*d1**2+a[1]*d3+2*a[2]*d1*d2+a[3]*d1**3)


def _zero(rho):
    a, b, c, e = rho
    g = a[1]
    require(np.min(abs(g)) > 1.e-8, "simple signed charge zero")
    d1 = -b[0]/g
    d2 = -(c[0]+b[1]*d1+a[2]*d1**2)/g
    d3 = -(e[0]+c[1]*d1+b[1]*d2+b[2]*d1**2+2*a[2]*d1*d2+a[3]*d1**3)/g
    return d1, d2, d3


def _length(d, scale, shear, axis):
    """Local proper length along a fixed-coordinate loop on the charge zero."""
    # axis 0 records a phi distortion by integrating the psi tangent, and vice versa.
    tangent = 1-axis
    j = tangent+1
    sign = -1 if tangent else 1
    def derivative(v):
        k = np.fft.fftfreq(len(v), 1/len(v))
        return np.fft.ifft(np.fft.fft(v, axis=tangent)*(1j*k if tangent else 1j*k[:, None]),
                           axis=tangent)
    d1, d2, d3 = d
    t1, t2 = derivative(d1), derivative(d2)
    s0, s1, s2, s3 = _compose(scale, d)
    _, a, b, c = _compose(shear, tuple(y[..., None, None] for y in d))
    g1 = a
    g2 = b+.5*(a@a)
    g3 = c+.5*(a@b+b@a)+(a@a@a)/6
    # The radial component is dy/dangle divided by 2 sqrt(y(1-y)).
    # Its cubic part multiplies a vanishing background cross term.
    l1 = g1[..., j, j]+2*sign*d1
    l2 = (g2[..., j, j]+2*sign*(d1*g1[..., j, j]+d2)
          +2*np.sqrt(2)*t1*g1[..., 0, j]+2*t1**2)
    l3 = (g3[..., j, j]+2*sign*(d1*g2[..., j, j]+d2*g1[..., j, j]+d3)
          +2*np.sqrt(2)*(t1*g2[..., 0, j]+(t2+sign*d1*t1)*g1[..., 0, j])
          +4*t1*t2+2*t1**2*g1[..., 0, 0])
    a1 = l1/2
    a2 = (l2-a1**2)/2
    a3 = (l3-2*a1*a2)/2
    return a1+s1/s0, a2+(s1*a1+s2)/s0, a3+(s1*a2+s2*a1+s3)/s0


def _evaluate(run, layers, profiles, limit):
    bg = run.bg
    weights, half = _weights(bg, limit)
    n = 9
    e = np.exp(2j*np.pi*np.arange(n)/n)
    def phase(key):
        return e[:, None]**key[0]*e**key[1]
    def scalar(key, values):
        return weights[key[0] % 2, key[1] % 2]@values
    def matrix(key, values):
        out = np.zeros((4, 3, 3), complex)
        for i, j in np.ndindex(3, 3):
            a, b = key
            out[:, i, j] = scalar((a+(i != 2)+(j != 2), b+(i != 1)+(j != 1)), values[:, i, j])
        return out
    def positive(array, axis=0):
        return np.mean(array/phase(df.A if axis == 0 else df.B))
    scalar_grid = (4, n, n)
    rho, scale = np.zeros((2, 4, *scalar_grid), complex)
    shear = np.zeros((4, *scalar_grid, 3, 3), complex)
    for order, table in enumerate(profiles):
        for key, values in table.items():
            rho[order] += scalar(key, values)[:, None, None]*phase(key)
    for order, table in enumerate(layers):
        for key, wave in table.items():
            scale[order] += scalar(key, wave.u if order else bg.S)[:, None, None]*phase(key)
            if order:
                shear[order] += matrix(key, wave.q)[:, None, None]*phase(key)[..., None, None]
    zero = _zero(rho)
    check = max(np.max(abs(v)) for v in _compose(rho, zero))
    lengths = [_length(zero, scale, shear, axis) for axis in (0, 1)]
    x, y = lengths
    first = positive(x[0])
    third = positive(x[2])
    shift = -np.mean(rho[1, 0]*zero[0]+.5*rho[0, 1]*zero[0]**2)
    bulk = half@profiles[2][df.O]
    return dict(circle=(first, np.mean(x[1]), third),
                rate=2j*run.z.imag*third/first,
                y_zero=(positive(zero[0]), np.mean(zero[1]), positive(zero[2])),
                reference_charge=half@profiles[0][df.O], bulk=bulk, moving_cut=shift,
                positive_charge=bulk+shift, gradient=rho[0, 1, 0, 0],
                zero_error=check, first_exchange=abs(positive(y[0], 1)-first.conj()),
                mean_exchange=abs(np.mean(x[1]-y[1])),
                double_exchange=abs(np.mean(x[1]/phase((2, 0)))
                                    -np.mean(y[1]/phase((0, 2))).conj()))


def marker(run, sol, third):
    """Read the displaced proper circumference on the parent time slice."""
    layers, rho = _data(run, sol, third)
    result = _evaluate(run, layers, rho, 84)
    compare = _evaluate(run, layers, rho, 68)
    def pair(x):
        return [float(np.real(x)), float(np.imag(x))]
    checks = {k: result[k] for k in ("zero_error", "first_exchange", "mean_exchange", "double_exchange")}
    checks["interpolation"] = max(np.max(abs(np.subtract(result[k], compare[k])))
                                  for k in ("circle", "y_zero", "positive_charge", "rate"))
    return dict(circle=list(map(pair, result["circle"])), rate=pair(result["rate"]),
                y_zero=list(map(pair, result["y_zero"])), gradient=pair(result["gradient"]),
                reference_charge=pair(result["reference_charge"]),
                bulk=pair(result["bulk"]), moving_cut=pair(result["moving_cut"]),
                positive_charge=pair(result["positive_charge"]), checks=checks,
                orders=["first phi", "mean second", "first phi at third order"],
                second_axis="direct through order two", physical_prediction=False)
