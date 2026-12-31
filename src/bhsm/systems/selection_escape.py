"""A finite, angular-momentum preserving change in the signed optical pair."""
import numpy as np
from scipy.linalg import eigh
from scipy.special import roots_legendre

from .circulation_moving import basis, dot
from .selection_modes import Sector, radial, rows
from .gap_metric import require


def green(a, f, azimuth):
    """Coulomb quadratic form of a radial coefficient multiplying exp(i m phi1)."""
    k = np.arange(46)
    modes = radial(a.y, azimuth, 0, len(k))[0]
    spec = (azimuth+2*k)*(azimuth+2*k+2)
    coeff = modes.T@(a.w*f)
    if not azimuth:
        require(abs(coeff[0]) < 1.e-10, "Gauss neutrality")
    return np.sum(coeff[spec > 0]**2/spec[spec > 0])


def column(a, n, v, p, s):
    h = Sector(a, n, 0, a.order+1, v, p, s)
    eig, vectors = eigh(h.operator)
    index = np.argmin(abs(eig-n-1.5))
    c = vectors[:, index]
    if c[0] < 0:
        c *= -1
    t, w = roots_legendre(49)
    y = (t+1)/4
    up = c.reshape(2, h.m).T
    u = radial(y, n, 0, h.size)[0]@up[:h.size]
    d = radial(y, n+1, 1, h.m-h.size)[0]@up[h.size:]
    tail = .25*w@(dot(u, u)+dot(d, d))
    core = basis(np.ones(1), n, 0, h.size)[0][0]@up[:h.size, 0]
    return np.column_stack(h.rows(c)), eig[index], tail, core


def forms(a, response):
    """Exact in the mixing weight on the fitted polynomial branch."""
    c = response[-1]
    v, p, _, _ = a.fields(c)
    s = 1+a.lam/3*response[1][0]
    f, e0, tail, center = column(a, 5, v, p, s)
    require(np.max(abs(f-np.column_stack(rows(a, c)))) < 1.e-9, "matching stationary column")
    left, el, tl, small = column(a, 1, v, p, s)
    right, er, tr, large = column(a, 9, v, p, s)
    mean = .5*(dot(left, left)+dot(right, right))-dot(f, f)
    high = dot(left, right)
    fixed = .5*(el+er)-e0
    other = .5*a.lam*(green(a, mean, 0)+.5*green(a, high, 8))
    result = {}
    for label, sign in [("in_phase", 1), ("opposed", -1)]:
        charge = dot(left, f)+sign*dot(f, right)
        bill = .5*a.lam*green(a, charge, 4)
        result[label] = (fixed+bill, other-bill)
    return result, fixed, bill, tail, .5*(tl+tr)-tail, center, abs(small)+abs(large)


def audit(a, response):
    result, fixed, bill, tail, loss, center, sides = forms(a, response)
    b, d = result["opposed"]
    require(b > -.000161 and b+max(0., 2*d) < -.00016 and
            result["in_phase"][0] > .00045 and loss > 0., "opposite energy directions")
    rows = []
    for t in [0., 1/64, 1/16, 1/8, 1/4]:
        bound = np.sqrt(1-t)*center-np.sqrt(t/2)*sides
        require(bound > 0., "unchanged winding of the dominant component on the first axis")
        rows.append(dict(weight=t, contrast=round(1-2*tail-t*loss, 10),
                         core_margin=round(bound, 8),
                         opposed_change=round(t*(b+d*t), 13),
                         in_phase_change=round(t*np.polyval(result["in_phase"][::-1], t), 13)))
    return dict(status="finite angular redistribution, fixed optical metric and initial magnetic field",
                assumptions=["one added column, fixed vacancy, coherent powers one and nine",
                             "zero initial transverse electric field and Gauss correction",
                             "fixed parent weights, no perturbed Einstein initial data claimed",
                             "component winding in the chosen smooth spin frame"],
                trial_angular_numbers=[5, -5], leading_side_cost=round(fixed, 13),
                opposed_electric_cost=round(bill, 13),
                coefficients={k: np.round(x, 13).tolist() for k, x in result.items()},
                contrast_loss_per_weight=round(loss, 10), trials=rows, physical_prediction=False,
                empirical_reference=None, relative_error=None)
