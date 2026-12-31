"""Charge separation from angular moments, using only saved data and static columns."""
from fractions import Fraction
from math import comb, pi, sin, sqrt

import numpy as np
from scipy.special import eval_jacobi

from .gap_metric import require
from .organize_flow import environment, number


def bounds(n, norm, current, field_bound):
    """Outer intervals for the centroid and the signed half-region contrast."""
    a = n + 1
    radius = sqrt(a*a + .25)
    m = (current / sqrt(2) + n*norm) / 3
    d = field_bound / (3*sqrt(2))
    centroid = [(m - d - norm/2)/a, (m + d + norm/2)/a]
    half = [(2*m + sign*(2*d + (radius + .5)*norm))/(radius - .5) for sign in (-1, 1)]
    return {k: [number(max(-norm, v[0])), number(min(norm, v[1]))]
            for k, v in (("centroid", centroid), ("contrast", half))}


def _read(layer, state):
    """Evaluate the dipole, derivative term and field correction independently."""
    r = layer.r
    a = r.a
    re, im, p, _ = r.unpack(state)
    rho, _, angular = layer.sources(state)
    c = re + 1j*im
    up, down = a.spin(c)
    u, d = a.u@up, a.d@down
    f = (abs(u)**2 + abs(d)**2).sum(axis=1)
    s2 = 2*(u.conj()*d).real.sum(axis=1)
    y, z = a.y, 1 - a.y
    norm = a.w@f
    mu = (a.w*(2*y - 1))@f
    spin = (a.w*np.sqrt(y*z))@s2
    contrast = norm - 2*np.vdot(c, r.mass@c).real
    dv = a.dv[:, r.scalar]@(a.lam*rho/r.gauss)
    mag = a.p@p
    field = -3*sqrt(2)/a.lam*(4*a.w*y*z*dv)@(y*mag + z*mag[::-1])
    ue, ub = .5*a.lam*rho@(rho/r.gauss), p@(r.omega2*p)/a.lam
    cap = 3*sqrt(2*ue*ub)
    check = sqrt(2)*(-a.n*norm + 3*(a.n+1)*mu + 3*spin) + field
    require(abs(check - angular[0]) < 1.e-10 and abs(mu-rho[0]/sqrt(12)) < 1.e-11,
            "angular and electric dipole identities")
    require(mu**2 + 4*spin**2 <= norm**2 + 1.e-11 and abs(field) <= cap + 1.e-11,
            "spin and field limits")
    return dict(norm=number(norm), centroid=number(mu), spin_term=number(spin),
                current=number(angular[0]), contrast=number(contrast), field=number(field),
                field_bound=number(cap), ranges=bounds(a.n, norm, angular[0], cap))


def _harmonics(run, n):
    """Real harmonic gain for the saved Simpson samples, with rounding allowances."""
    cells = run["cells"]
    require(cells >= 16 and cells % 8 == 0, "Simpson phase count")
    count = cells // 8
    gain = 1/(count*sin(pi/(2*count)))
    err = run["checks"]["norm"] + 1.e-12
    spin = .5*gain*(1 + err)
    records = []
    for row in run["periods"]:
        j, field = row["source"], row["field_correction"]
        require(0 <= j < 10 and 0 <= field < 1 and err < 1.e-8, "saved rounding range")
        allowance = (spin + (n*err + (field + 1.e-8)/sqrt(2))/3)/(n+1)
        minimum = max(0., (j - 1.e-8)/(3*sqrt(2)*(n+1)) - allowance)
        records.append(dict(turn=row["turn"], centroid_lower=number(minimum),
                            range_lower=number(2*minimum/gain),
                            zero_source_upper=number(allowance)))
    return dict(cells=cells, real_gain_bound=number(gain), periods=records)


def _moment(a, b, power=0, signed=False):
    """Exact integral of y^5 times two polynomials in y and 1-y."""
    value = Fraction()
    for i, j, c in a:
        for k, l, d in b:
            p = 5+i+k+power
            t = p+j+l+1
            term = Fraction(c*d, t*comb(t-1, p))
            if signed:
                term *= 1-Fraction(sum(comb(t, h) for h in range(p+1, t+1)), 2**(t-1))
            value += term
    return value


def _reversal(layer):
    """Exact polynomial example with constant seven source moments and varying charge."""
    a = [(0, 1, 1)]
    b = [(i, 10-i, (-1)**i*comb(11, i)*comb(13, 8-i)) for i in range(9)]
    require(all(_moment(a, b, j) == 0 for j in range(8)), "seven invisible cross moments")
    na, nb = _moment(a, a), _moment(b, b)
    qa, qb = _moment(a, a, signed=True)/na, _moment(b, b, signed=True)/nb
    weight = -qb/(qa-qb)
    amp2 = 4*weight*(1-weight)*_moment(a, b, signed=True)**2/(na*nb)
    require(0 < weight < 1 and amp2 > 0, "opposite contrasts")
    # Independently check both signs with the original Jacobi matrices.
    r = layer.r
    y = r.a.y
    left = sqrt(weight/na)*(1-y)
    right = sqrt((1-weight)/nb)*(1-y)**2*eval_jacobi(8, 3, 5, 2*y-1)
    moments, charges = [], []
    for sign in (-1, 1):
        state = np.zeros(layer.size)
        state[:r.a.order+1] = r.a.u.T@(r.a.w*y**2.5*(left+sign*right))
        moments.append(layer.sources(state)[2])
        charges.append(_read(layer, state)["contrast"])
    require(max(abs(moments[0]-moments[1])) < 1.e-9 and
            max(abs(np.sort(charges)-np.array([-1, 1])*sqrt(amp2))) < 1.e-9,
            "independent Jacobi verification")
    return dict(weight=str(weight), contrast_amplitude_squared=str(amp2),
                amplitude=number(sqrt(amp2)), current=[number(v) for v in moments[0]],
                dynamical_solution_claimed=False)


def audit(electron, record):
    """Use the restart column once, then read the available harmonic summaries."""
    beat = record["results"]["beat"]
    saved = beat["restart"]
    m = saved["model"]
    require((m["winding"], m["degree"], m["radial_order"]) == (5, 7, 10),
            "saved angular and radial basis")
    layer = environment(electron, 5, 7, 10)
    state = np.asarray(saved["state"][:layer.size])
    data = _read(layer, state)
    require(abs(data["norm"] - 1) < 1.e-8, "saved norm")
    return dict(status="conditional optical charge bounds and static counterexample",
                assumptions=["Reflected pair with fixed winding and conserved norm",
                             "Saved one-flight Simpson moments with rounding allowance"],
                turn=saved["turns"], saved=data, reversal=_reversal(layer),
                matched=_harmonics(beat["matched"], 5), refined=_harmonics(beat["refined"], 5),
                empirical_reference=None, relative_error=None, physical_prediction=False)
