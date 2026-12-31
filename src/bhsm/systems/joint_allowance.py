"""Inventory inequalities for freely moving regions on complete normal slices."""
from math import comb, sqrt

import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.optimize import brentq
from scipy.special import roots_legendre

from . import overlap_budget as ob
from .gap_metric import require


def incoming(total, gamma, energy, eps):
    """Two-sided launch bound at |epsilon|=eps. The lower end holds down to zero."""
    # j/f is a concave quadratic. Up to y=.75 its absolute value is <7,
    # then <=15. The maximum of f/sqrt(y) is at 9/19 on the first piece.
    def radial(y):
        return 2772*y**4.5*(1-y)**5
    span = 3*sqrt(2)*max(7*radial(9/19), 15*radial(.75))
    require(total-13*2772/1024-span > 1260 and total+span < 1540, "overlap intensity")
    q = eps/gamma
    require(0 <= 80*q < 1260, "positive perturbed sky")
    raw = ob.inventory(total, energy, 96)
    low = raw["lower"]-3/32*62.5*q*q*(1260-80*q)**(-1.25)
    high = raw["lower"]+2*raw["tail"]-3/32*62.5*q*q*(1540+80*q)**(-1.25)
    return low, high


def rotation_witness(E, e, J):
    """Add a global rotation to the old cap witness. E and e include the volume scale."""
    c = ob.witness()**(1/3)
    h = Polynomial([0., .016, -.033])
    # Bounds on <g^-4> and |<u g^-4>|. The degree-13 term is 560 h^13.
    poly = sum(comb(k+3, 3)*(h**k) for k in range(13))
    tail = 560*.049**13/(1-17*.049/14)
    def mean(p):
        a = p.integ()
        return (a(1)-a(-1))/2
    lower = (mean(poly)-tail)/c**4
    upper = (abs(mean(poly*Polynomial([0, 1])))+tail)/c**4
    b = c*(1-.016**2/(4*.033))
    # Use the leading quadratic price of a dipole, then bound the exact remainder.
    t = 3*(J-e*upper/lower)/(4*E)
    require(0 < t < b, "positive test direction")
    eta = (t*upper+2*(b-t)**(-5)*t*t*(1/3+.04**2))/lower
    require(0 < eta < .04*t, "cap Taylor majorant")
    return dict(c=c, t=t, eta=eta, exterior=2*t*t/3,
                inverse_fourth_lower=lower, first_inverse_fourth_upper=upper)


def rotation_limit(w, E, e, m, p, N):
    """A necessary upper bound on the time mean of J/L from aggregate readings."""
    cost = e-w["c"]*(e-.016*m+.033*p)
    return (E-N**(4/3)-cost+w["eta"]*e+w["exterior"]*(E-e))/w["t"]


def volume_window(E, e, cost, F, N):
    """Bounds on mean proper volume share of both caps together at fixed readings."""
    B = e-cost
    peak = B/(E-cost)
    def slack(f):
        return B**.75*f**.25+(E-e)**.75*(1-f)**.25-N
    require(slack(peak) > 0 > max(slack(0), slack(1)), "two roots in this comparison")
    minimum = e+((N-B**.75*F**.25)**(4/3))/(1-F)**(1/3)
    return dict(min_share=brentq(slack, 0., peak), max_share=brentq(slack, peak, 1.),
                extra_energy_at_reference_share=minimum-E)


def control(E, e, m, p, cost, n):
    """Positive comparison skies meeting the older moment test on a unit round slice."""
    u, w = roots_legendre(n)
    F = (e-cost)/(E-cost)
    linear = 3*m/e
    quadratic = 7.5*(p/e-1/3)
    require(abs(linear)+abs(quadratic) < 1 and 0 < F < 1, "positive control")
    sky = 1+linear*u+quadratic*(3*u*u-1)/2
    cubic = (5*u**3-3*u)/2
    def inventory(d):
        return ((e**.75*F**.25)*(w@sky**.75)/2
                + (E-e)**.75*(1-F)**.25*(w@(1+d*cubic)**.75)/2)
    return dict(share=F, linear=linear, quadratic=quadratic,
                rotation=m*2*(1-(1-F/2)**1.5)/(3*(F/2)),
                exterior_cubic=[0., .125], inventories=[inventory(0.), inventory(.125)])


def reference(a, state, cut, n, count=64):
    """Upper and lower bins in reflected physical frames, with volume share in column 7."""
    S = 1+(a.lam/3)*state[1][0]
    V = a.w@S**3
    scale = V**(1/3)
    f = state[2]
    bath = 4.5/a.lam
    def fit(values):
        return Chebyshev.fit(a.y, values, 2*a.field_order, domain=[0., 1.])
    x, z = np.sqrt(a.y), np.sqrt(1-a.y)
    ps, pe, pm, pn, pk, pl, ph = map(fit, (S-1, f["energy"], f["flow1"]/x, f["flow2"]/z,
                                           f["p11"], f["p22"], f["p12"]/(x*z)))
    E = scale*(a.w@((bath-f["energy"])/S))
    J = a.w@(x*f["flow1"]-z*f["flow2"])
    length_upper = (1+sum(abs(ps.coef)))/scale
    # Removing the endpoint square root permits independent checks at 32 and 64 nodes.
    u, w = roots_legendre(n)
    edges = np.arcsin(np.sqrt(np.linspace(cut, 1, count+1)))
    widths = np.diff(edges)[:, None]
    theta = edges[:-1, None]+widths*(1+u)/2
    weights = widths*w*np.sin(2*theta)/2
    def region(reflect):
        x, z = np.sin(theta), np.cos(theta)
        if reflect:
            x, z = z, x
        y = x*x
        s = 1+ps(y)
        rows = [bath-pe(y), x*pm(y), -z*pn(y), bath/3-pk(y), bath/3-pl(y), x*z*ph(y)]
        values = np.sum(np.array(rows)*(scale*weights/s), axis=-1).T
        if reflect:
            values = values[:, [0, 2, 1, 4, 3, 5]]
        return np.column_stack((values, (weights*s**3).sum(axis=1)/V))
    both = np.stack([region(False), region(True)])
    require(np.max(abs(both[0]-both[1])) < 1.e-9, "reflection of reference moments")
    return E, J, length_upper, both


def stress_witness(bins, current_only=False):
    """Linear dipole and trace-free quadratic angular test, fixed by reference moments."""
    e, m1, m2, p11, p22, p12, _ = bins.reshape(-1, 7).T
    l = .75*np.stack([m1, m2], axis=1)/e[:, None]
    S = np.stack([p11-e/3, p22-e/3, 2*e/3-p11-p22, sqrt(2)*p12], axis=1)
    q = 15/8*S/e[:, None] if not current_only else np.zeros_like(S)
    # The Frobenius bound uses sqrt(2) on the off-diagonal in both factors.
    r = np.linalg.norm(l, axis=1)+np.linalg.norm(q, axis=1)
    require(max(r) < .1, "positive quadratic test and convergent tail")
    # Integrate degree 24 in the sky exactly in real arithmetic.
    u, w = roots_legendre(13)
    phi = 2*np.pi*np.arange(25)/25
    x, y = (np.sqrt(1-u*u)[:, None]*g(phi) for g in (np.cos, np.sin))
    sky = np.stack([x, y, x*x, y*y, np.broadcast_to(u[:, None]**2, x.shape), sqrt(2)*x*y])
    h = np.column_stack((l, q))@sky.reshape(6, -1)
    poly = np.polynomial.polynomial.polyval(h, [comb(k+2, 2) for k in range(13)])
    tail = 105*r**13/(1-16*r/14)
    c = (poly.reshape(-1, 13, 25).mean(axis=2)@(w/2)+tail)**(1/3)
    H = c*(l[:, 0]*m1+l[:, 1]*m2+np.sum(q*S, axis=1))
    R = (c-1)*e
    return dict(cost=sum(H-R), projected=sum(H), energy_penalty=sum(R),
                max_argument=max(r), max_tail=max(tail))


def resolved(bins):
    """Each partition replaces the preceding pair. No overlapping costs are added."""
    rows = []
    for n in (1, 2, 4, 8, 16, 32, 64):
        parts = bins.reshape(2, n, -1, 7).sum(axis=2)
        row = stress_witness(parts)
        rows.append(dict(bins_per_cap=n, **row, currents_cost=stress_witness(parts, True)["cost"]))
    return rows


def compare(a, state, prior):
    """Compare histories with the saved means, leaving instantaneous shapes and phases free."""
    cut = prior["target"]["cut"]
    E, J, L, bins = reference(a, state, cut, 64)
    wide = 2*cut-1
    wider = reference(a, state, wide, 64)[-1]
    err = max(np.max(abs(data-reference(a, state, y, 32)[-1]))
              for y, data in ((cut, bins), (wide, wider)))
    require(err < 1.e-9 and abs(J-10) < 1.e-8, "target quadrature and rotations")
    e, m, _, p, _, _, F = bins.sum(axis=(0, 1))
    require(max(abs(np.array([e, m, p])/2-prior["target"]["moments"])) < 1.e-8,
            "old gradient moments")
    D = e-ob.witness()**(1/3)*(e-.016*m+.033*p)
    w = rotation_witness(E, e, J)
    joint = D+w["t"]*J/L-w["eta"]*e-w["exterior"]*(E-e)
    ctrl = control(E, e, m, p, D, 96)
    check = control(E, e, m, p, D, 64)
    require(max(abs(np.subtract(ctrl["inventories"], check["inventories"]))) < 1.e-10,
            "control quadrature")
    rows, wide_rows = resolved(bins), resolved(wider)
    total = 1.5/(a.lam/3)-state[1][-1]
    eps = prior["doubled_cubic"]
    runs = {}
    for key, launch in prior["runs"].items():
        N, high = incoming(total, a.lam/3, launch["energy"], eps)
        A = E-N**(4/3)
        require(ctrl["inventories"][0] > high >= N > ctrl["inventories"][1],
                "control brackets endpoint inventory")
        limit = rotation_limit(w, E, e, m, p, N)
        def bounds(data):
            last = data[-1]
            return dict(mean_cost_fraction_upper=A/last["cost"],
                        projection_fraction_at_reference_bin_energies=(A+last["energy_penalty"])/last["projected"],
                        extra_energy_at_reference_bin_moments=last["cost"]-A)
        runs[key] = dict(endpoint_inventory=[N, high], endpoint_allowance=[E-high**(4/3), A],
                         mean_rotation_over_length_upper=limit,
                         extra_energy_at_reference_rotation=(joint-A)/(1+w["exterior"]),
                         volume=volume_window(E, e, D, F, N), narrow=bounds(rows), wider=bounds(wide_rows))
    return dict(energy=E, rotation=J, length_upper=L, pair_moments=[e, m, p], pair_share=F,
                old_cost=D, rotation_test=w, joint_cost=joint, endpoint=eps, runs=runs,
                control=ctrl, bin_change=err, narrow=rows, wider=wide_rows)
