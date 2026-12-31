"""Rigid Hopf observers of the stationary smooth charged and passing fields."""
from fractions import Fraction
from math import comb, sqrt

import numpy as np
from scipy.optimize import brentq

from . import electron_profile as ep
from .gap_metric import require

Y = ep.Z  # The polynomial argument here is y, not (2y-1)^2.
W = 4*Y*(1-Y)


def _add(*terms):
    out = [Fraction(0)]*max(len(a) for _, a in terms)
    for coefficient, a in terms:
        for i, v in enumerate(a):
            out[i] += coefficient*v
    return out


def _upper(poly, depth=4, order=18):
    """Exact Chebyshev tail bound and subdivided Bernstein hull of the low orders."""
    n = min(order, len(poly)-1)
    tail = sum(abs(v) for v in poly[n+1:])
    hull = []
    for i in range(n+1):
        value = Fraction(0)
        for k, v in enumerate(poly[:n+1]):
            # Coefficients of shifted T_k, elevated to degree n.
            value += v*sum((-1)**(k-r)*comb(2*k, 2*r)*comb(n-k, i-r)
                           for r in range(max(0, i+k-n), min(i, k)+1))
        hull.append(value/comb(n, i))

    def limit(coeffs, levels):
        if levels == 0:
            return max(coeffs)
        left, right = [coeffs[0]], [coeffs[-1]]
        while len(coeffs) > 1:
            coeffs = [(a+b)/2 for a, b in zip(coeffs, coeffs[1:])]
            left.append(coeffs[0])
            right.append(coeffs[-1])
        return max(limit(left, levels-1), limit(right[::-1], levels-1))

    return limit(hull, depth)+tail


def _certificate(offset, density, charge, current):
    """Eliminate velocity only after differentiating at fixed observer velocity."""
    def exact(p):
        return list(map(Fraction, p.coef.tolist()))

    d, mul = ep._derivative, ep._product
    s, q, j, w = map(exact, (offset, charge, current, W))
    s[0] += 1

    def equation(n):
        g = _add((1, mul(s, d(n))), (-4, mul(d(s), n)))
        core = _add((1, mul(d(w), g)), (2, mul(w, d(g))))
        return _add((1, mul(s, core)), (-12, mul(d(s), mul(w, g))))

    h0, h1, h2 = [equation(exact(n)) for n in density]
    eliminated = _add((1, mul(h0, mul(j, j))), (1, mul(h1, mul(q, j))),
                      (1, mul(h2, mul(q, q))))
    floor = -_upper([-v for v in j])
    ceiling = _upper(eliminated)
    require(floor > 0 and ceiling < 0, "fixed-sign eliminated proper slope equation")
    return dict(hopf_current_lower=float(floor), eliminated_upper=float(ceiling))


def _fits(stationary):
    a, (field, metric, target, _, _) = stationary
    y = a.y
    u, v = np.sqrt(y), np.sqrt(1-y)
    order = 2*a.field_order
    offset = ep._fit(y, a.lam/3*metric[0], 16)
    charge = ep._fit(y, field["charge"], a.field_order)
    current = ep._fit(y, y*field["current1"]+(1-y)*field["current2"], a.field_order)
    flow = -u*target["flow1"]-v*target["flow2"]
    pressure = -y*target["p11"]-(1-y)*target["p22"]-2*u*v*target["p12"]
    bath = 4.5/a.lam
    density = [bath-ep._fit(y, target["energy"], order), ep._fit(y, -2*flow, order),
               bath/3+ep._fit(y, pressure, order)]
    return offset, density, charge, current


def _at_marker(stationary, marker):
    a, (field, _, target, _, _) = stationary
    t, y = marker["y"], a.y
    axes = [sqrt(t), sqrt(1-t)]
    momentum, current = [], []
    for i, (sqrt_t, sqrt_y) in enumerate(zip(axes, (np.sqrt(y), np.sqrt(1-y))), 1):
        momentum.append(-sqrt_t*ep._fit(y, target[f"flow{i}"]/sqrt_y, 2*a.field_order)(t))
        current.append(sqrt_t*ep._fit(y, field[f"current{i}"], a.field_order)(t))
    return dict(y=t, ray_momentum=momentum, current=current, direction=axes,
                signed_norm_squared=np.dot(current, current)-marker["signed_charge"]**2)


def audit(stationary, profile):
    """Reweight the same tensor and signed current for unit timelike observers."""
    offset, density, q, j = _fits(stationary)
    certificate = _certificate(offset, density, q, j)
    marker = profile["markers"]["flow"]
    info = _at_marker(stationary, marker)
    y = info["y"]
    beta = q(y)/j(y)
    require(0 < beta < 1 and info["signed_norm_squared"] > 0, "timelike neutralizing observer")
    lorentz = 1/sqrt(1-beta**2)
    s = 1+offset
    n = density[0]+beta*density[1]+beta**2*density[2]
    g = s*n.deriv()-4*offset.deriv()*n
    h = (W.deriv()*g+2*W*g.deriv())*s-12*W*g*offset.deriv()

    def slope(t):
        return lorentz**2*sqrt(W(t))*abs(g(t))/s(t)**6

    direction = np.asarray(info["direction"])
    stress = np.asarray(marker["optical_pressure"])[1:, 1:]
    boosted = (marker["optical_density"]-2*beta*np.dot(direction, info["ray_momentum"])
               +beta**2*direction@stress@direction)
    require(abs(boosted-n(y)) < 1.e-9 and abs(j(y)-direction@info["current"]) < 1.e-11,
            "same observer for current and radiation")
    # An explicit larger slope suffices for the comparison at this beta.
    other = brentq(h, 0., .5)
    require(slope(other) > slope(y), "larger gradient at a distinct orbit")
    info.update(beta=beta, lorentz=lorentz, clock_per_R_dtau=s(y)/lorentz,
                boosted_energy=lorentz**2*boosted/s(y)**4, boosted_gradient=slope(y),
                boosted_charge=lorentz*(marker["signed_charge"]-beta*direction@info["current"])/s(y)**3)
    return dict(assumptions=["stationary opposed pair and same neutral stress",
                             "rigid common-phase Hopf observers with constant optical angular speed",
                             "normal radial derivative in each local rest frame"],
                at_marker=info, certificate=certificate,
                distinct_extremum=dict(y=other, boosted_gradient=slope(other),
                                       boosted_charge=lorentz*(q(other)-beta*j(other))/s(other)**3),
                simultaneous_marker=False, physical_prediction=False, empirical_reference=None,
                relative_error=None, status="conditional exclusion on finite interpolants")
