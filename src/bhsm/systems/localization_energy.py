"""Depth separation in the common-field comparison, without fixing the spin density."""
import numpy as np
from numpy.polynomial.chebyshev import chebfit, chebval
from scipy.special import eval_jacobi, roots_legendre

from . import renewal_profile as pr, renewal_stress as rs, return_contact as rc
from .gap_metric import require


def envelope(x, data, power, degree):
    """Bound cos(x)**power times a vector polynomial in cos(2x) on the cap."""
    t = np.cos(2*x)
    coeff = chebfit(t, data, degree)
    require(np.max(abs(chebval(t, coeff).T-data)) < 1.e-8, "resolved polynomial")
    grid = np.arange(4096)*np.pi/4096
    lipschitz = np.arange(len(coeff))@np.linalg.norm(coeff, axis=1)
    bound = np.linalg.norm(chebval(np.cos(grid), coeff), axis=0)+lipschitz*np.pi/4096
    return max(bound*np.cos(grid/2)**power)


def background(sol):
    """Uniform operator allowances on the saved 40-wave, 28-shear geometry."""
    pat = sol.contact
    cap = pat.caps
    zeta, s = pat.ratio, np.cos(cap.x)
    _, y, v, *_ = rc.unpack(pat.pose)
    h = pat.samples()[0]
    u, speed, slope = cap.basis.T@y, cap.basis.T@v, cap.slope.T@y
    field = h*h*(speed**2+(2*u/(zeta*s[:, None]))**2)+(slope/(zeta*h))**2
    stored = cap.weight@field.sum(axis=1)/2
    strain = envelope(cap.x, (pat.strain/s**(2*pr.K-2))[:, None], 2*pr.K-2, 27)
    connection = u/(zeta*np.sqrt(pat.r*rs.CAPS[0]))
    common = envelope(cap.x, connection/s[:, None]**pr.K, pr.K-1, 39)
    common *= np.exp(2*strain)
    spin = (2*np.expm1(-2*strain)+np.expm1(4*strain))/2
    shear = spin+2*np.expm1(strain)+np.expm1(2*strain)
    require(len(y) == 40 and strain < .0065 and shear < .027 and common < .063,
            "uniform frozen bounds")
    return stored, strain, shear, common


def matrices(ell, count, mu, polarized):
    """Radial |H0| and two disjoint depth projectors compressed to the low levels."""
    h = np.arange(count)
    energy = np.hypot(h+ell+.5, mu)
    t, w = roots_legendre(count+int(ell)+2)

    def gram(limit):
        x = t*limit
        f = eval_jacobi(h[:, None], ell-.5, ell+.5, x)
        return (f*(w*limit*(1-x*x)**(ell-.5)*(1+x)))@f.T

    norms = np.sqrt(np.diag(gram(1.)))
    scale = 1/np.outer(norms, norms)
    if polarized:
        c = np.sqrt((1+mu/energy)/2)
        d = (-1.)**h*np.sqrt((1-mu/energy)/2)
        scale *= np.outer(c, c)+np.outer(d, d)
    inside = gram(np.sin(np.pi/8))*scale
    outside = np.eye(count)-gram(np.sin(np.pi/4))*scale
    return energy, inside, outside


def lower(data, tail, a, b):
    """Schur bound for |H0| - a P_inner + b P_outer including all omitted levels."""
    energy, inner, outer = data
    m = a*inner-b*outer
    low = np.diag(energy)-m
    gap = tail-max(a, -b, 0.)-np.linalg.eigvalsh(low)[0]
    require(gap > 0., "high radial block above variational upper bound")
    variance = a*a*inner+b*b*outer-m@m
    return np.linalg.eigvalsh(low-variance/gap)[0]


def lines(mu, polarized, count=96):
    """Fixed trial dual multipliers. Each line holds for every signed contrast."""
    trials = [(2.25, 3.5), (7.5, 6.5)] if polarized else [(3.25, 4.25)]
    best = np.full((len(trials), 2), np.inf)
    for j in range(6):
        ell = 1.5+j
        modes = count if j == 0 else 32
        data = matrices(ell, modes, mu, polarized)
        tail = np.hypot(ell+.5+modes, mu)
        for row, (a, b) in zip(best, trials):
            row[0] = min(row[0], lower(data, tail, a, b))
            row[1] = min(row[1], lower(data, tail, -a, -b))
    # For ell >= 7.5 the free gap alone is at least 8.
    require(np.all(best+np.array(trials) < 8.), "remaining angular blocks")
    return np.array([(a+b, row.sum()) for row, (a, b) in zip(best, trials)])


def transport_contrast(q, leakage):
    """Least free-sign contrast after changing each state by angle <= asin(leakage)."""
    require(0 <= q <= 1 and 0 <= leakage < 1/np.sqrt(2), "projection angle")
    return np.cos(np.arccos(q)+2*np.arcsin(leakage))


def signed_transport(alpha, b, zeta, total, free_lines):
    """Keep the spectral overlap of free and frozen signs in the energy screen."""
    eta = 1-alpha+b/2
    leakage = eta/(2*np.sqrt(1-eta))
    weight = 1-leakage**2
    c = np.sqrt(alpha*(alpha-b/2))
    d = 2*c-2*alpha+b
    slopes, intercepts = free_lines.T
    projected = transport_contrast(.9, leakage)
    kinetic = weight*max(slopes*projected+intercepts)+4*leakage**2
    floor = (c*kinetic-2*d)/zeta
    allowance = ((zeta*total+2*d)/c-4*leakage**2)/weight
    limit = min((allowance-intercepts)/slopes)
    require(0 < limit < transport_contrast(1., leakage), "active contrast constraint")
    ceiling = np.cos(np.arccos(limit)-2*np.arcsin(leakage))
    require(ceiling < .784 and floor > 5.90, "frozen signs retain free contrast")
    return {key: round(float(value), 9) for key, value in dict(
        opposite_sign_amplitude_upper=leakage, projected_contrast_at_90_percent=projected,
        projected_contrast_upper=limit, collar_contrast_upper=ceiling,
        cost_at_90_percent=floor, extra_binding_at_90_percent=floor-total).items()}


def audit(differential, sol):
    """Compare two spectral reference choices at the saved energy, in rH."""
    pat = sol.contact
    mu, zeta = pat.caps.mu*pat.ratio, pat.ratio
    prior = differential["results"]["charge"]
    gauss = prior["negative_charge_bounds"]
    require(abs(gauss["normalization"]-zeta**2*pat.r*rs.CAPS[0]) < 1.e-8
            and abs(gauss["outer_cut"]-np.pi/4) < 1.e-8
            and abs(gauss["inner_cut"]-np.pi/8) < 1.e-8, "same shell and normalization")
    total = rs.pressure(pat)[0]+sol.shear_energy+prior["budget"]
    stored, strain, shear, common = background(sol)
    alpha, b = 1-.027, .063

    free_lines = lines(mu, True)

    def screen(free):
        # Free sign assignment permits projecting both cuts onto one energy sign.
        # For signs of the frozen spatial Hamiltonian, relax both projections.
        c = alpha if free else np.sqrt(alpha*(alpha-b/2))
        d = b if free else 2*c-2*alpha+b
        slopes, intercepts = (free_lines if free else lines(mu, False)).T
        ceiling = min(((zeta*total+2*d)/c-intercepts)/slopes)
        floor = (c*max(.9*slopes+intercepts)-2*d)/zeta
        gap = (2*c*np.hypot(4., mu)-2*d)/zeta
        kept = (2*c*np.hypot(2., mu)-2*d)/zeta+stored
        require(gap > 6.9 and kept > total and ceiling < .90 and floor > total,
                "pair energy and contrast exclusions")
        return dict(complete_n3_floor=f(gap), retained_common_field_floor=f(kept),
                    collar_contrast_upper=f(ceiling), cost_at_90_percent=f(floor),
                    extra_binding_at_90_percent=f(floor-total),
                    dual_lines_RH=[[f(a), f(g)] for a, g in zip(slopes, intercepts)])

    def f(x):
        return round(float(x), 9)

    require(2.5 < pr.A+.5 < 3.5, "first complete regular block at n=3")
    return dict(status="conditional depth localization energy bounds",
                assumptions=["unit addition and subtraction in opposite spectral sectors",
                             "vectorlike common field and fixed mass on saved strained differential",
                             "all previous retained energy and larger impulse available for replacement",
                             "no further binding or parent work, nonnegative field costs may be dropped"],
                energy_unit="rH", budget=f(total), saved_common_field=f(stored),
                strain_bound=f(strain), relative_shear_bound=f(shear), connection_bound_RH=f(common),
                free_reference=screen(True), frozen_spatial_reference=screen(False),
                frozen_with_overlap=signed_transport(alpha, b, zeta, total, free_lines),
                physical_prediction=False, empirical_reference=None, relative_error=None)
