"""Locate a proper radial density gradient on the smooth occupied hypersphere.

All stresses are for the local normal observer, in units 1/(2 pi^2 R^4).
The y derivatives in the returned records use y = cos(x)^2, increasing
toward the added particle. Angular momenta and charges retain the saved signs.
"""
from fractions import Fraction
from math import acos, sqrt

import numpy as np
from numpy.polynomial import Chebyshev
from scipy.optimize import brentq

from .circulation_streams import corrections
from .gap_metric import require

DOMAIN = (0., 1.)
Z = Chebyshev([.5, .5], domain=DOMAIN)
W = 16*Z*(1-Z)


def _fit(x, f, degree):
    return Chebyshev.fit(x, f, degree, domain=DOMAIN)


def _derivative(a):
    """Exact d/dz of a Chebyshev series in 2z - 1."""
    out = [Fraction(0)]*(len(a)+1)
    for k in range(len(a)-1, 0, -1):
        out[k-1] = 4*k*a[k]+out[k+1]
    out[0] /= 2
    return out[:max(len(a)-1, 1)]


def _product(a, b):
    """T_i T_j = (T_(i+j) + T_|i-j|)/2 in exact coefficient arithmetic."""
    out = [Fraction(0)]*(len(a)+len(b)-1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            if u and v:
                h = u*v/2
                out[i+j] += h
                out[abs(i-j)] += h
    return out


def _bounds(offset, numerator, peak, power=4):
    """Rational sign margins for the stored binary interpolants only."""
    def lower(f):
        return f[0]-sum(abs(v) for v in f[1:])

    def coeff(p):
        return list(map(Fraction, p.coef.tolist()))

    def combine(a, b, k):
        result = [Fraction(0)]*max(len(a), len(b))
        for i, v in enumerate(a):
            result[i] += v
        for i, v in enumerate(b):
            result[i] += k*v
        return result

    n, s, w = map(coeff, (numerator, offset, W))
    s[0] += 1
    require(lower(s) > 0, "positive scale")
    d, mul = _derivative, _product
    g = combine(mul(s, d(n)), mul(d(s), n), -power)
    sign = 1 if g[0] > 0 else -1
    g = [sign*v for v in g]
    require(lower(g) > 0, "strictly monotone proper profile")
    result = dict(direction_in_z=sign, signed_gradient_lower=float(lower(g)))
    if peak:
        h = combine(mul(s, combine(mul(d(w), g), mul(w, d(g)), 2)), mul(d(s), mul(w, g)), -2*(power+2))
        margin = lower([-v for v in d(d(h))])
        require(margin > 0, "strict concavity of signed gradient equation")
        result["concavity_lower"] = float(margin)
    return result


def _total(offset, gamma, delta):
    """Proper subtractions times S^4, avoiding subtraction of two bath densities."""
    d = offset
    s = 1+d
    lap = (8-24*Z)*d.deriv()+W*d.deriv(2)
    b = W*d.deriv()**2
    m = s**2*(2+d)*d
    energy = (-3*m-2*s*lap+b)/gamma-2*delta*s**4
    pressure = (m-16*s*Z*d.deriv()+3*b)/gamma+(2*delta/3)*s**4
    return energy, pressure


def _marker(d, n, base, power=4):
    """Maximal proper slope from the particle axis out to the charge zero."""
    s = 1+d
    g = s*n.deriv()-power*d.deriv()*n
    h = s*(W.deriv()*g+2*W*g.deriv())-2*(power+2)*W*g*d.deriv()
    z = brentq(h, 0., 1., xtol=1.e-15)
    y = (1+sqrt(z))/2
    rho = base+n(z)/s(z)**power
    radial = -sqrt(W(z))*g(z)/s(z)**(power+2)
    log_slope = radial/rho
    area_slope = (2*sqrt(z/(1-z))-2*sqrt(W(z))*d.deriv()(z)/s(z))/s(z)
    curvature = log_slope*(log_slope-area_slope)
    # Independent spatial Laplacian, without setting the second derivative to zero.
    first = g(z)/s(z)**(power+1)/rho
    second = (g.deriv()(z)-(power+1)*g(z)*d.deriv()(z)/s(z))/s(z)**(power+1)/rho-first**2
    check = -((8-24*z)*first+W(z)*(second+first*d.deriv()(z)/s(z)))/s(z)**2
    require(rho > 0 and abs(check-curvature) < 1.e-11*abs(curvature), "proper curvature")
    x = acos(sqrt(y))
    t, w = np.polynomial.legendre.leggauss(24)
    radius = x*(1+w@d(np.cos(x*(t+1))**2)/2)
    return dict(y=y, distance_over_R=radius, density=rho, gradient=radial,
                log_gradient=log_slope, area_log_gradient=area_slope, curvature=curvature)


def _profiles(a, state):
    """Use the stored symmetry and degree limits of the smooth stationary branch."""
    gamma = a.lam/3
    fields, metric, target, _, _ = state
    u, du, _, delta = metric
    y = a.y
    z = (2*y-1)**2

    def even(values, degree):
        return _fit(z, .5*(values+values[::-1]), degree)

    d = even(gamma*u, 8)
    energy, pressure = _total(d, gamma, delta)
    pair = even(fields["energy"], a.field_order)
    normal = even(fields["pressure"], a.field_order)
    q = _fit(y, fields["charge"], a.field_order)
    correction = corrections(a, metric, gamma)
    rho0 = 1.5/gamma+delta
    # Keep the fourth power minus one factored before removing the large bath.
    shift = delta+rho0*d*(2+d)*((1+d)**2+1)
    check = dict(scale=max(abs(d(z)-gamma*u)), slope=max(abs(4*(2*y-1)*d.deriv()(z)-gamma*du)),
                 energy=max(abs((energy+shift)(z)-correction["energy"])),
                 pressure=max(abs((pressure+shift/3)(z)-correction["pressure"])),
                 optical_flow=max(abs((pair-energy-shift)(z)-target["energy"])),
                 optical_pressure=max(abs((normal-pressure-shift/3)(z)-target["pressure"])),
                 charge=max(abs(q(y)-fields["charge"])))
    require(max(check.values()) < 1.e-10 and max(check["energy"], check["pressure"]) < 1.e-17,
            "stationary stress interpolation")
    cols = dict(flow=energy-pair, pair_field=pair, total=energy)
    pressures = dict(flow=pressure-normal, pair_field=normal, total=pressure)
    return d, q, rho0, cols, pressures, check


def _optical(a, state, y, s, sy, profile, charge):
    """Report unrounded y derivatives in the same canonical frame as the harmonic response."""
    z = (2*y-1)**2
    bath = 4.5/a.lam
    delta = state[1][-1]
    base = bath+delta
    density = profile(z)+base*s**4
    dy = 4*(2*y-1)*profile.deriv()(z)+4*base*s**3*sy
    target = state[2]

    def interpolate(k, factor=1.):
        return _fit(a.y, target[k]/factor, 2*a.field_order)(y)

    shear = -sqrt(y*(1-y))*interpolate("p12", np.sqrt(a.y*(1-a.y)))
    p = [bath/3-interpolate(k) for k in ("pressure", "p11", "p22")]
    return dict(optical_density=density, optical_density_y=dy, scale=s, scale_y=sy,
                signed_charge=charge(y), signed_charge_y=charge.deriv()(y),
                optical_pressure=[[p[0], 0., 0.], [0., p[1], shear], [0., shear, p[2]]])


def audit(previous, stationary):
    """Read a stationary (a,state) pair from deformation.resume, without evolving any history."""
    a, state = stationary
    old = previous["circulation"]["results"]
    d, q, rho0, energy, pressure, checks = _profiles(a, state)
    gamma, delta = a.lam/3, state[1][-1]
    bath = 1.5/gamma
    s0sq = 1/(1+delta/bath)
    half = q.integ()(1.)-q.integ()(.5)
    checks["half_charge"] = abs(half-old["joint"]["charge_contrast"])
    require(a.n == old["moving"]["first_above_95"] == 5 and checks["half_charge"] < 1.e-10
            and abs(q(.5)) < 1.e-12, "saved smooth occupation")
    bounds = {}
    markers = {}
    volume = Chebyshev([s0sq**1.5], domain=DOMAIN)
    for name, profile in dict(energy, inverse_volume=volume).items():
        power = 3 if name == "inverse_volume" else 4
        bounds[name] = dict(density=_bounds(d, profile, True, power))
        if name in pressure:
            bounds[name]["pressure"] = _bounds(d, pressure[name], False)
        base = rho0 if name in ("flow", "total") else 0.
        marker = markers[name] = _marker(d, profile, base, power)
        y = marker["y"]
        z = (2*y-1)**2
        marker["charge"] = q.integ()(1.)-q.integ()(y)
        marker["charge_share"] = marker["charge"]/half
        if name == "flow":
            marker.update(_optical(a, state, y, 1+d(z), 4*(2*y-1)*d.deriv()(z), profile, q))
            require(abs(marker["optical_density"]/marker["scale"]**4-marker["density"]) < 1.e-10,
                    "optical to proper path density")
    samples = {}
    sites = {k: markers[k]["y"] for k in ("flow", "total", "inverse_volume")}
    for name, y in dict(axis=1., midpoint=.5, **sites).items():
        z = (2*y-1)**2
        factor = (1+d(z))**-4
        volume_change = np.expm1(3*np.log1p(d(z))+1.5*np.log1p(delta/bath))
        samples[name] = dict(y=y, fractional_volume_change=volume_change,
                             energy_change={k: p(z)*factor for k, p in energy.items()},
                             radial_pressure_change={k: p(z)*factor for k, p in pressure.items()})
    for point in ("axis", "midpoint"):
        e, p = samples[point]["energy_change"], samples[point]["radial_pressure_change"]
        require(-rho0 < e["flow"] < 0 < e["total"] < e["pair_field"]
                and -rho0/3 < p["flow"] < p["total"] < 0 < p["pair_field"], "endpoint signs")
    require(samples["midpoint"]["fractional_volume_change"] < samples["axis"]["fractional_volume_change"] < 0,
            "relative contraction largest at the midpoint")
    return dict(assumptions=["stationary smooth opposed pair with saved passing paths",
                             "normal observers, proper distance divided by R, energy and pressure times 2 pi^2 R^4",
                             "homogeneous unoccupied static comparison at fixed gamma and Lambda R^2",
                             "gradient of positive energy density or inverse relative volume as a conditional marker"],
                gamma=gamma, ell=1.5+gamma*delta, bath=bath, ambient_scale=sqrt(s0sq),
                ambient_optical_density=bath*s0sq, ambient_density=rho0,
                ambient_radial_pressure=rho0/3, half_charge=half, charge_zero_y=.5,
                markers=markers, samples=samples, checks=checks, interpolant_bounds=bounds,
                empirical_reference=None, relative_error=None, physical_prediction=False,
                compression_identified=False, status="conditional profile comparison in a finite stationary projection")
