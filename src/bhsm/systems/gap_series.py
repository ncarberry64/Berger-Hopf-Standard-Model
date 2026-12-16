"""Higher shape derivatives by boundary Taylor recursion in the flat slab.

No fit and no mode derivatives from the quadratic formula enter the recursion.
"""
from math import factorial, pi, sqrt

import numpy as np

from .gap_metric import EPSILON_0, fmt, require
from .gap_stack import NM, Pattern, ZERO, response
from .graphene_registry import AB, SP, period_nm


def _height(u, v, pattern):
    def group(x, y):
        return sum(np.cos(2*pi*t) for t in (x, y, x+y))
    second = group(u-v, u+2*v) if pattern.order == 3 else group(2*u, 2*v)
    return pattern.first*group(u, v)+pattern.second*second


def series(pattern, angle, offset, g=0., n=5, size=24):
    """Coefficients of C per area, degree zero through n, in F/m²."""
    require(0 < angle <= 5 and n >= 1 and size > 4*n and g >= 0, "Fourier grid or screen")
    H = pattern.H
    coord = np.arange(size)/size
    u, v = np.meshgrid(coord, coord)
    step = np.stack([-_height(u, v, pattern),
                     _height(u-offset[0], v-offset[1], pattern)])
    a, b = np.meshgrid(np.fft.fftfreq(size)*size, np.fft.fftfreq(size)*size)
    k = (4*pi/(sqrt(3)*period_nm(angle)))*np.sqrt(a*a+b*b-a*b)
    # Match the lower and upper fields with a floating middle sheet.
    nz = k > 0
    d = np.zeros_like(k)
    e = np.zeros_like(k)
    d[nz] = k[nz]/np.tanh(k[nz]*H/2)
    e[nz] = k[nz]/np.sinh(k[nz]*H/2)
    def deriv(values):
        transforms = np.fft.fft2(values)
        mid = np.zeros_like(k, dtype=complex)
        mid[nz] = e[nz]*transforms.sum(axis=0)[nz]/(2*d[nz]+g)
        flux = transforms*d-mid*e
        flux[0] *= -1
        flux[:, 0, 0] = (transforms[1, 0, 0]-transforms[0, 0, 0])/H
        return np.fft.ifft2(flux).real

    endpoints = [np.stack([np.zeros_like(k), np.full_like(k, H)])]
    slopes = [np.ones_like(step)]
    result = [EPSILON_0/(NM*H)]
    for degree in range(1, n+1):
        value = np.zeros_like(step)
        for m in range(1, degree+1):
            terms = slopes if m % 2 else endpoints
            derivative = terms[degree-m]
            if m >= 2:
                # Harmonic extension gives the even z derivatives at each boundary.
                derivative = np.fft.ifft2(np.fft.fft2(derivative)*k**(m-m%2)).real
            value -= derivative*step**m/factorial(m)
        endpoints.append(value)
        slopes.append(deriv(value))
        result.append(result[0]*float((value[1]-value[0]).mean())/H)
    return np.array(result)


def audit(registry):
    data = {}
    for order in (3, 4):
        model = registry["offset_test"]["two_shell_models"][str(order)]
        p = Pattern.saved(model, order)
        def delta(shift):
            return series(p, 1., shift)-series(p, 1., ZERO)
        bond, saddle = delta(AB), delta(SP)
        analytic = response(p, 1., AB)["C_F_per_m2"]-response(p, 1.)["C_F_per_m2"]
        require(abs(bond[2]/analytic-1) < 1e-9, "boundary series differs at second order")
        data[str(order)] = {
            "bond_change_orders_2_to_5_F_per_m2": [fmt(x) for x in bond[2:]],
            "bond_fractional_correction_vs_second": fmt(bond[3:].sum()/bond[2]),
            "saddle_over_bond_through_fifth": fmt(saddle[2:].sum()/bond[2:].sum()),
        }
    return {"status": "finite expansion check, no remainder or convergence claim",
            "conditions": "transparent middle, angle 1 degree, supplied heights, 24 by 24 Fourier grid",
            "models": data}
