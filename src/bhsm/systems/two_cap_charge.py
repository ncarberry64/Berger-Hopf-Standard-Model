"""Signed Dirac charge and tangential current in moving latitude regions."""
from fractions import Fraction
from itertools import product
from math import prod

import numpy as np
from numpy.polynomial import legendre as leg
from . import fourth_contrast as cx, fourth_mean as fm, sixth_direction as sd
from . import resolution_windows as rw, sixth_proper as sp, triad as tr
from .gap_metric import require

KEYS = tr.BEATS + fm.QUARTETS
MEANS = tuple(dict.fromkeys(((), *KEYS, *map(tr.reverse, KEYS))))


def _products(p):
    return (((), p), (p, ()), *fm.splits(p)) if p else (((), ()),)


def _spinors(bg, fields):
    """The canonical spinor densities already include the proper volume."""
    waves = {(): bg, **fields}
    density, current = {}, {}
    for p in waves:
        density[p] = current[p] = 0
        for a, b in _products(p):
            for i, (u, v) in enumerate(zip(waves[a].bra, waves[b].ket, strict=True)):
                val = tr.spin.bilinear(u, v)
                density[p] += (-1)**i * val["rho"]
                current[p] += (-1)**i * val["current"]
    return density, current


def _frame(y, fields, density, current):
    """Two normalized coordinate tangents and the increasing-y coordinate flux."""
    powers = {}
    lengths = {(): np.ones((len(y), 2))}
    tangent = {(): current[()][:, 1:]}
    radial = {(): current[()][:, 0]}
    flux = {(): 2*np.sqrt(y*(1-y))*radial[()]}
    for p in sorted(fields, key=len):
        splits = list(fm.splits(p))
        pairs = [(p, ()), *splits]
        # powers[p][k] gives the coefficient at p of (Q/2)^k / k!
        powers[p] = [None, fields[p].q/2]
        for k in range(2, len(p)+1):
            value = sum(fields[a].q @ powers[b][k-1] for a, b in splits if len(b) >= k-1)
            powers[p].append(value/(2*k))
        g = sum(2**k*t for k, t in enumerate(powers[p]) if k)
        lengths[p] = .5*(np.diagonal(g, axis1=1, axis2=2)[:, 1:]
                          - sum(lengths[a]*lengths[b] for a, b in splits))
        # exp(+Q/2) J in the numerator of the projections, exp(-Q/2) J in flux.
        plus = current[p].copy()
        minus = current[p].copy()
        for a, b in pairs:
            for k, term in enumerate(powers[a][1:], 1):
                v = (term @ current[b][..., None])[..., 0]
                plus += v
                minus += (-1)**k * v
        tangent[p] = plus[:, 1:] - sum(lengths[a]*tangent[b] for a, b in pairs)
        radial[p] = minus[:, 0]
        flow = radial[p] + sum(fields[a].h*radial[b] - fields[a].b[:, 0]*density[b]
                               for a, b in pairs)
        flux[p] = 2*np.sqrt(y*(1-y))*flow
    return tangent, flux


def profiles(bg, fields, means=MEANS):
    """Angular means with all products formed before projection."""
    _, cube = cx.scalars(bg, fields)
    density, current = _spinors(bg, fields)
    tangent, flux = _frame(bg.y, fields, density, current)
    return {p: np.column_stack((cube[p], density[p], tangent[p], flux[p])) for p in means}


def project(bg, rows, cut, upper, count, curvature=False):
    """Integrals and boundary derivatives for volume, charge, tangent and radial flux."""
    i = 2 if upper else 3
    y = bg.y
    width = 1-cut if upper else cut
    u, w = leg.leggauss(count)
    z = (1-width if upper else 0.) + .5*width*(u+1)
    axis = lambda x: np.sqrt(x if upper else 1-x)
    proj = leg.legvander(2*y-1, count-1).T * bg.w
    proj *= (2*np.arange(count)+1)[:, None]
    samples = leg.legvander(2*z-1, count-1) @ proj
    eye = np.eye(count)
    jet = np.array([leg.legval(2*cut-1, eye), 2*leg.legval(2*cut-1, leg.legder(eye))]) @ proj
    integ = .5*width*(w @ samples)
    weights = np.stack((integ, *jet))
    tangent = np.stack((.5*width*((w*axis(z)) @ samples),
                        axis(cut)*jet[0],
                        axis(cut)*jet[1]+(.5 if upper else -.5)*jet[0]/axis(cut)))
    if curvature:
        second = (4*leg.legval(2*cut-1, leg.legder(eye, 2))) @ proj
        weights = np.vstack((weights, second))
        tangent = np.vstack((tangent, axis(cut)*second + (1 if upper else -1)*jet[1]/axis(cut)
                              - .25*jet[0]/axis(cut)**3))
    def read(vals):
        data = weights @ vals[:, [0, 1, i, 4]]
        data[:, 2] = tangent @ (vals[:, i]/axis(y))
        return data
    return {p: read(vals) for p, vals in rows.items()}


def moving(edge, total, zs, upper, means=None):
    """Move the cut at fixed proper volume fraction and audit charge transfer."""
    sign = -1 if upper else 1
    ref, face, slope = edge[()]
    fraction = ref[0]/total[()]
    shift, values, flow, defect = {}, {}, {}, {}
    if means is None:
        means = MEANS
    for p in sorted(means[1:], key=len):
        pairs = [(a, b) for a, b in fm.splits(p) if a in shift and b in shift]
        interior = edge[p][0] + sign*sum((edge[a][1]+.5*slope*shift[a])*shift[b]
                                          for a, b in pairs)
        shift[p] = (fraction*total[p]-interior[0])/(sign*face[0])
        values[p] = interior + sign*face*shift[p]
        # The stationary radial current vanishes identically in this comparison.
        rate = -1j*tr.frequency(zs, p)
        radial = edge[p][1, 3] + sum(edge[a][2, 3]*shift[b] for a, b in pairs)
        advected = face[1]*rate*shift[p] + sum(
            (edge[a][1, 1]+slope[1]*shift[a])*(-1j*tr.frequency(zs, b))*shift[b]
            for a, b in pairs)
        flow[p] = sign*(advected-radial)
        defect[p] = rate*values[p][1]-flow[p]
    parts = {p: np.array((shift[p], *values[p][1:3])) for p in shift}
    return fraction, ref[1:3].real, parts, flow, defect


def _factor(p, a):
    return np.prod([a[i-1] if i > 0 else a[-i-1].conjugate() for i in p])


def envelope(parts, zs, a, time, degree):
    """Triangle bound over all smaller initial moduli and optical times in [0,time]."""
    require(np.min(zs.imag) > 0, "past-decaying branch")
    end = np.abs(a)*np.exp(zs.imag*time)
    return sum(np.abs(value)*_factor(p, end) for p, value in parts.items() if len(p) == degree)


def instantaneous(parts, zs, rate, cap, time):
    """Triangle majorants through fourth order including the moving clock endpoint."""
    slope = {p: -1j*tr.frequency(zs, p)*v for p, v in parts.items() if len(p) == 2}
    second = envelope(parts, zs, cap, time, 2)
    fourth = envelope(parts, zs, cap, time, 4)
    fourth += envelope(slope, zs, cap, time, 2)*time*envelope(rate, zs, cap, time, 2)/rate[()]
    return second, fourth


def assess(parts, zs, rate, launch, sextets=()):
    """Integrate the excess at equal proper ages and bound the instantaneous excess."""
    interval = 2*np.pi
    second, fourth = instantaneous(parts, zs, rate, launch/16, 2*interval/rate[()])
    table = {p: parts[p] for p in KEYS+sextets}
    first = sp.primitive(table, zs, rate, interval)
    both = sp.primitive(table, zs, rate, 2*interval)
    cases = {}
    for denominator, phase in ((64, [0., 0., 0.]), (16, [.4, -.7, 1.])):
        a = launch*np.exp(1j*np.array(phase))/denominator
        def evaluate(values, degree):
            return sum((_factor(p, a)*c).real*(1 if p == tr.reverse(p) else 2)
                       for p, c in values.items() if len(p) == degree)/interval
        row = dict(phase=phase)
        for k in ((2, 4, 6) if sextets else (2, 4)):
            base = evaluate(first, k)
            row[str(k)] = dict(first=base, change=evaluate(both, k)-2*base)
        cases[str(denominator)] = row
    return dict(absolute_envelope_2=second, absolute_envelope_4=fourth, cases=cases)


def _gain(tables, launch):
    """Bound the quartic gain minus the absolute sextic change on each face."""
    def form(k, sign):
        terms = [(sign, m[f"change_{2*k}"]) for m in tables]
        return sd.lower_form(terms, k, launch, Fraction(1, 100))
    gain = form(2, -1)
    sixth = [form(3, j) for j in (-1, 1)] if "change_6" in tables[0] else []
    stack = [([int(i == j) for i in range(3)], j, 1) for j in range(3)]
    leaves = 0
    floor = None
    while stack:
        corner, fixed, n = stack.pop()
        def bound(coeffs, degree):
            return sum(v*prod((x+int(v < 0 and i != fixed))**powers[i]
                              for i, x in enumerate(corner))
                       for powers, v in coeffs.items())/n**degree
        lower = bound(gain, 4) + min([Fraction(0), *(bound(f, 6)/16**2 for f in sixth)])
        if lower > 0:
            leaves += 1
            floor = lower if floor is None else min(lower, floor)
            continue
        if n == 1024:
            raise ArithmeticError(f"gain sign unresolved at {corner}/{n}")
        for a, b in product(range(2), repeat=2):
            child = [a, b]
            child.insert(fixed, 0)
            stack.append(([2*x+t for x, t in zip(corner, child, strict=True)], fixed, 2*n))
    return dict(floor=float(floor), leaves=leaves)


def _certify(tables, launch):
    """Exact face tests for positive losses using the computed binary matrices."""
    n = 3 if "change_6" in tables[0] else 2
    tests = {
        "first_loss": ((1,)*n, [(1, "average")]),
        "further_loss_above_one_per_mille_of_first": ((1,)*n, [
            (1, "change"), (-Fraction(1, 1000), "average")]),
    }
    for signs in product((-5, 5), repeat=n-1):
        key = "change_2"+"".join(f"{v:+}*change_{2*k}" for k, v in enumerate(signs, 2))
        tests[key] = ((1, *signs), [(1, "change")])
    out = dict(higher_order_gain=_gain(tables, launch))
    for test, (factors, terms) in tests.items():
        forms = []
        for k, factor in enumerate(factors, 1):
            entries = [(factor*c, m[f"{term}_{2*k}"]) for c, term in terms for m in tables]
            forms.append(sd.lower_form(entries, k, launch, Fraction(1, 100)))
        if n == 2:
            forms.append({})
        faces = [sd.cover(forms, j, Fraction(1, 16)) for j in range(3)]
        out[test] = dict(floor=min(x["floor"] for x in faces),
                         leaves=sum(x["leaves"] for x in faces))
    return out


def direction(high, low, zs, rate, launch, sextets=()):
    """Decreases in absolute readings. Low charge has negative stationary sign."""
    result = {}
    for i, name in ((1, "charge"), (2, "current")):
        upper = sp.matrices({p: -high[p][i] for p in KEYS+sextets}, zs, rate)
        sign = 1 if i == 1 else -1
        lower = sp.matrices({p: sign*low[p][i] for p in KEYS+sextets}, zs, rate)
        pure = []
        for j in range(3):
            q = fm.SUMS.index((j+1, j+1))
            amp = launch[j]/16
            pure.append([lower["change_2"][j, j].real*amp**2,
                         lower["change_4"][q, q].real*amp**4])
            if sextets:
                t = sp.sc.BASES[3].index((j+1,)*3)
                pure[-1].append(lower["change_6"][t, t].real*amp**6)
        key = "low_pure_loss_2_4_6" if sextets else "low_pure_loss_2_and_4"
        result[name] = dict(high=_certify([upper], launch),
                            combined=_certify([upper, lower], launch), **{key: pure})
    return result


def sequence(high, low, zs, rate, launch, count, sextets=()):
    """All first-to-last consecutive mean comparisons from the smaller launch box."""
    degree = 6 if sextets else 4
    result = {}
    for i, name in ((1, "charge"), (2, "current")):
        sign = 1 if i == 1 else -1
        rows = {}
        for weight, region in ((0, "high"), (sign, "combined")):
            parts = {p: -high[p][i]+weight*low[p][i] for p in KEYS+sextets}
            matrices = rw.means(parts, zs, rate, count, degree=degree)
            cert = rw.sequence(matrices, launch, Fraction(1, 1000), Fraction(1, 64),
                               degree=degree)
            nominal = rw.evaluate(matrices, launch/64)
            means = nominal.sum(axis=1)
            rows[region] = dict(first_floor=min(x["floor"] for x in cert["first"]),
                                excess_floor=min(x["floor"] for x in cert["smallest_excess"]),
                                pairs=cert["pairs"], leaves=sum(cert["excess_leaves"]),
                                nominal_first=nominal[0], nominal_last=nominal[-1],
                                nominal_last_change=nominal[-1]-nominal[-2],
                                nominal_minimum_increase=min(np.diff(means)/means[:-1]))
        result[name] = rows
    return result
