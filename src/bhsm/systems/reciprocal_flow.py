"""Constrained moving response of two fixed-stress, fixed-inventory populations."""
import numpy as np
from scipy import linalg as la

from . import contact_balance, contact_population, contact_release
from . import coupled_response as cp, electron_integration, electron_relative, timing_feedback, timing_series
from .gap_metric import require


ORDERS = (*electron_integration.ORDERS, (20, 28, 64, 20, 68, 20))
REFINED = (24, 32, 72, 24, 78, 24)


def residue(d, z, initial):
    """Follow a pole by two contour projections using the original constrained pencil."""
    source = d.g[:, :d.r]@initial
    for radius, count in ((.32*z.imag, 14), (.08*z.imag, 12)):
        circle = radius*np.exp(2j*np.pi*np.arange(count)/count)
        v = np.zeros(len(source), complex)
        for shift in circle:
            v += shift*timing_series.forced(d, z+shift, source[:, None])[:, 0]/count
        v /= la.norm(v[:d.r])
        step = v.T@((d.h@v)-z*(d.g@v))/(v.T@(d.g@v))
        require(abs(step) < radius, "separated pole in contour")
        z += step
    return z, v


def modes(response, initial, seeds):
    """Full scans by the two signs near the first orbital resonance, plus the third."""
    if seeds is not None:
        pairs = [residue(response.d, z, initial) for z in seeds]
        return np.array([r[0] for r in pairs]), np.column_stack([r[1] for r in pairs]), None, None
    z, v, coefficients = response.modes(initial)
    unstable = np.flatnonzero(z.imag > 1.e-8)
    chosen = []
    for k in (-1, 1, -3):
        band = unstable[abs(z[unstable].real-k) < .1]
        if len(band):
            chosen.append(band[np.argmax(z[band].imag)])
    require(len(chosen) >= 2 and z[chosen[0]].real < 0 < z[chosen[1]].real,
            "opposite propagation about the first resonance")
    return z[chosen], v[:, chosen], coefficients[chosen], z[unstable]


def scan(a, state, raw, orders, seeds=None):
    resp = cp.Response(a, state, orders)
    d = resp.d
    prior = raw["electron_integration"]["results"]
    profile, observer = prior["profile"], prior["observer"]
    x = resp.initial(raw["evolving_flow"]["results"]["phase"]["refined"])
    frequencies, v, coeff, visible = modes(resp, x, seeds)
    rows = []
    for n, z in enumerate(frequencies):
        col = v[:, n]
        # Use unit dynamical norm for the pencil, unit charged norm for physical readings.
        col = col/la.norm(col[:d.r])
        physical = d.scale*col/la.norm(col[:d.n])
        h, g = d.h@col, d.g@col
        checks = dict(projected=max(abs(resp.constraints@col[:d.r])), equation=max(abs(h-z*g)),
                      angular=abs(np.vdot(col, g)), energy=abs(np.vdot(col, h)))
        require(max(checks.values()) < 1.e-8, "constrained pole and null quadratic forms")
        reading = dict(frequency=z.real, growth=z.imag, checks=checks, charged_norm=la.norm(col[:d.n]),
                       relative=electron_relative.measure(resp, z, physical, profile, observer))
        balance = contact_balance.measure(resp, z, physical, profile, observer)
        u = col[:d.r]
        coefficient = (u.T@(resp.g@x))/(u.T@(resp.g@u))
        omitted = abs(timing_feedback.dipole(resp, col, z))
        gradient = raw["joint_equilibrium"]["results"]["marker"]["charge_y_derivative"]
        circumference = abs(resp.observable(gradient).sum(axis=0)@col*coefficient)
        checks["dipole"] = omitted
        if coeff is not None:
            checks["projection"] = abs(coefficient/coeff[n]-1)
        require(z.imag > 0 and max(checks.values()) < 2.e-6 and circumference > 1.e-15,
                "physical constrained pole and observable")
        rows.append(dict(reading, balance=balance, phase_circumference=circumference,
                         phase_charge_at_flow_level=abs(coefficient)*la.norm(col[:d.n])*reading["relative"]["energy"]))
    require(max(resp.checks.values()) < 1.e-8, "reconstruction and phase launch")
    result = dict(orders=orders, reconstruction=resp.checks, modes=rows, targeted=seeds is not None,
                  growing_scan=None if visible is None else [[z.real, z.imag] for z in visible],
                  release=contact_release.audit(resp, v))
    return result, frequencies


def audit(raw):
    a, state = cp.fp.ec.build(raw["electron"], raw["circulation"])
    p, match = contact_population.comparison(a, state, raw["electron_integration"]["results"]["sky"])
    cases = {}
    for name, pop in (("saved", state[3]), ("matched", p)):
        current = (*state[:3], pop, state[4])
        rows = []
        for order in ORDERS:
            row, z = scan(a, current, raw, order)
            rows.append(row)
        target, new = scan(a, current, raw, REFINED, z)
        rows.append(target)
        cases[name] = dict(resolutions=rows, frequency_change=abs(new-z))
    ref = raw["moving_support"]["results"]["formation"]
    require(abs(ref["retained_inventory"]-match["scans"][-1]["normalized_inventory"][0]) < 1.e-9,
            "same archived inventory")
    require(abs(cases["saved"]["resolutions"][-1]["modes"][0]["growth"]-
                raw["electron_integration"]["results"]["relative_response"]["archived"]["growth"]) < 1.e-8,
            "prior leading mode")
    return dict(populations=match, formation=ref, cases=cases,
                assumptions=["smooth optical reference, signed pair, winding five, inherited mass and constants",
                             "closed reversible complete paths, no extra incoming brightness disturbance",
                             "same charged phase release with freely phased shear and compatible Maxwell data",
                             "finite linear projections and necessary quadratic energy and angular balances",
                             "one angular sector and its symmetry partner, no arbitrary launch or nonlinear claim"])
