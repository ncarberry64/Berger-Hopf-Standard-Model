"""Sharp ends in the local potential-current comparison of obstacle_flow.

All lengths are dimensionless coordinates on the accessible surface.
No fluid law, material stiffness or spacetime speed is assigned to BHSM.
"""
from functools import lru_cache
from math import isfinite, pi, sin

import numpy as np

from .gap_metric import require

K = pi/2


@lru_cache(maxsize=12)
def _gauss(points):
    """Gauss quadrature on [0,1], reused after removing endpoint roots."""
    require(type(points) is int and points >= 8, "quadrature order")
    x, w = np.polynomial.legendre.leggauss(points)
    return (x+1)/2, w/2


def velocity(z, a, b, C, U=1.):
    """Complex current j_x - i j_y away from the two cuts and their tips."""
    z = np.asarray(z, dtype=complex)
    if a == b:
        return np.full_like(z, U)
    s = np.sinh(K*z)**2
    A, B = sin(K*a)**2, sin(K*b)**2
    return U*(s+C)/(np.sqrt(s+A)*np.sqrt(s+B))


def solve(a, b, U=1., points=64):
    """Two screens x=0, a<=|y|<=b. Far current U in the strip |y|<1."""
    require(all(isfinite(q) for q in (a, b, U)) and 0 <= a <= b < 1, "strip cuts")
    t, w = _gauss(points)
    A, B = sin(K*a)**2, sin(K*b)**2
    if a == b:
        # Artificial partition of the unobstructed control along |y|=a.
        return dict(a=a, b=b, C=A, through=2*a*U, around=2*(1-a)*U,
                    through_share=a if U else None, excess_energy=0.,
                    inner_tip=None, outer_tip=None)
    require(A < B < 1 and (a == 0 or A > 0), "resolve screen endpoints")
    q = np.sin(K*t)**2
    if a:
        s = A+(B-A)*q
        h = w/np.sqrt(s*(1-s))
        C = float(h@s/h.sum())
    else:
        C = 0.  # Joined screens. Regularity removes the inner pole.
    si, so = A*q, 1-(1-B)*q
    through = float(2*U*(w@((C-si)/np.sqrt((1-si)*(B-si)))))
    around = float(2*U*(w@((so-C)/np.sqrt(so*(so-A)))))
    # On y=1, t=tanh(k x). Rationalize the small far-field difference.
    v = 1-t*t
    m = np.sqrt((1-A*v)*(1-B*v))
    delta = float(w@((A+B-2*C+(C*C-A*B)*v)/(m*(1-C*v+m))))/K
    inner = U**2*(C-A)**2/((B-A)*K*sin(2*K*a)) if a else None
    outer = U**2*(B-C)**2/((B-A)*K*sin(2*K*b))
    return dict(a=a, b=b, C=C, through=through, around=around,
                through_share=through/(2*U) if U else None,
                excess_energy=2*U**2*delta, inner_tip=inner, outer_tip=outer)


def tip_contour(row, scale, angles=128):
    """Trace a level of |j|² on the unit-drive inner-tip example."""
    a, b, C = row["a"], row["b"], row["C"]
    require(0 < a < b and scale > 0, "isolated inner tip")
    level = row["inner_tip"]/scale
    rays = np.exp(2j*pi*(np.arange(angles)+.5)/angles)

    def values(radius):
        return abs(velocity(1j*a+radius*rays, a, b, C))**2

    lo, hi = np.full(angles, .5*scale), np.full(angles, 1.5*scale)
    require(np.all(values(lo) > level) and np.all(values(hi) < level), "contour bracket")
    for _ in range(42):
        mid = .5*(lo+hi)
        inside = values(mid) > level
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    return dict(reference_radius=scale, intensity=level, angles=angles,
                min_radius_ratio=float(lo.min()/scale), max_radius_ratio=float(hi.max()/scale),
                max_relative_level_error=float(max(abs(values(mid)/level-1))))


def curvature(length, U=1., points=64):
    """Second variation of excess energy at centered placement, fixed length."""
    require(0 < length < 1, "interior screen length")
    t, w = _gauss(points)
    m = sin(K*length)**2
    s = np.sin(K*t)**2
    h = w/np.sqrt(1-m*s)
    return 2*pi*U**2*m*float(h@(2*s-1)/h.sum())/(1-m)


def audit():
    rows = {key: solve(a, .625) for key, a in (
        ("closed", 0.), ("narrow", .125), ("quarter", .25),
        ("centered", .375), ("wide", .5), ("clear", .625))}
    ref = rows["quarter"]
    trans = {name: solve(a, a+.25) for name, a in (
        ("left", .25), ("center", .375), ("right", .5))}
    trans["curvature"] = curvature(.25)
    h = 1.e-5
    da = (solve(.25+h, .625)["excess_energy"]-solve(.25-h, .625)["excess_energy"])/(2*h)
    db = (solve(.25, .625+h)["excess_energy"]-solve(.25, .625-h)["excess_energy"])/(2*h)
    work = dict(step=h, energy_da=da, energy_db=db,
                tip_da=-2*pi*ref["inner_tip"], tip_db=2*pi*ref["outer_tip"])
    require(max(abs(da-work["tip_da"]), abs(db-work["tip_db"])) < 1.e-8, "tip work")
    require(trans["left"]["excess_energy"] > trans["center"]["excess_energy"] and
            trans["right"]["excess_energy"] > trans["center"]["excess_energy"]
            and trans["curvature"] > 0, "fixed-length centering")
    flux_error = max(abs(v["through"]+v["around"]-2) for v in rows.values())
    refine = max(abs(row[k]-solve(row["a"], row["b"], points=32)[k])
                 for row in rows.values() for k in ("through", "around", "excess_energy"))
    require(max(flux_error, refine) < 1.e-10, "flow balance and quadrature")
    contours = [tip_contour(ref, d) for d in (.02, .005, .00125)]
    return dict(scope="conditional planar potential-current comparison",
                assumptions=["strip |y|<1, x unbounded, blocked x=0 at a<=|y|<=b",
                             "single-valued potential, j=grad potential, no accumulation",
                             "zero normal flux at walls and cuts, unit horizontal far drive"],
                by_gap=rows, translation=trans, work=work, quarter_contours=contours,
                quadrature_orders=[32, 64], max_quadrature_change=refine,
                max_flux_error=flux_error, physical_prediction=False,
                empirical_reference=None, relative_error=None, physical_pressure_derived=False)
