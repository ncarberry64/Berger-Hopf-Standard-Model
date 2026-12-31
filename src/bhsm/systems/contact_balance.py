"""Local energy balance on a proper charge level of the smooth moving branch."""
import numpy as np

from . import coupled_geometry, electron_profile as ep, electron_relative as er
from . import selection_joint, selection_modes as sm
from .gap_metric import require


def _curvature(y, s, sy, syy, gamma, u, uy, lap_u, shear):
    """Delta of the normal density from spatial curvature at zero background K."""
    g = 4*y*(1-y)
    lap_s = g*syy+4*(1-2*y)*sy
    hess_s = [lap_s-2*(1-2*y)*sy, 2*(1-y)*sy, -2*y*sy]
    scalar = -6*s*u+6*lap_s*u-2*s*lap_u+2*g*sy*uy-4*u*g*sy**2/s
    tensor = 2*s*(shear.diagonal()@hess_s)-g*sy**2*shear[0, 0]
    return (scalar+tensor)/(gamma*s**4)


def _charged(resp, y, s, u, shear, w):
    """Reproject the signed pair and Maxwell energy together, fixing the lapse test."""
    mode, state, d = resp.p.mode, resp.state, resp.d
    a = mode.a

    def vertex(count):
        f = sm.radial(np.array([y]), 1, 0, count)[0][0]
        test = sm.radial(a.y, 1, 0, count)[0]@f
        matter, _, wave, electric = selection_joint.vertices(mode, state, test)
        return np.r_[matter, wave, electric]@w[:d.c]

    def field(name):
        return ep._fit(a.y, state[0][name], 2*a.field_order)(y)

    pressure = np.diag([field(k) for k in ("pressure", "p11", "p22")])
    off = state[0]["p12"]/np.sqrt(a.y*(1-a.y))
    pressure[1, 2] = pressure[2, 1] = np.sqrt(y*(1-y))*ep._fit(a.y, off, 2*a.field_order)(y)
    response = vertex(d.m)
    direct = a.mu*field("scalar")*u-.5*np.sum(shear*pressure)
    proper = (response+direct-4*field("energy")*u/s)/s**4
    return proper, abs(response-vertex(d.m+12))/s**4


def _follow(dq, changes, qy, slopes):
    """Use one charge level for all three energy measurements."""
    require(qy != 0, "regular proper charge level")
    return changes-slopes*dq/qy


def _summary(values):
    flow, pair, total = values
    require(abs(flow) > 0, "nonzero change of passing energy at charge level")
    ratio = pair/flow
    return dict(passing=abs(flow), pair_field=abs(pair), curvature_total=abs(total),
                pair_over_passing=[ratio.real, ratio.imag],
                total_over_passing=abs(total/flow), closure_error=abs(flow+pair-total))


def measure(resp, z, w, profile, observer):
    """First angular mode, physical unscaled column with unit charged norm."""
    d, mode = resp.d, resp.p.mode
    gamma = resp.p.gamma
    m, ref = profile["markers"]["flow"], observer["at_marker"]
    y, s, sy = m["y"], m["scale"], m["scale_y"]
    require(y == ref["y"] and 0 < y < 1 and s > 0, "common reference orbit")
    require(abs(np.linalg.norm(w[:d.n])-1) < 1.e-8, "unit charged norm")
    point = np.array([y])
    f, fy = (a[0] for a in sm.radial(point, 1, 0, d.m))
    u_modes = np.r_[0., w[d.s:d.q.start]]
    k = 1+2*np.arange(d.m)
    u, uy, lap_u = f@u_modes, fy@u_modes, -f@(k*(k+2)*u_modes)
    shear = np.einsum("i,ijk->jk", w[d.q], coupled_geometry.basis(point, d.pairs)[0])
    offset, _, _, densities, _, _ = ep._profiles(mode.a, resp.state)
    xi = (2*y-1)**2
    syy = 8*offset.deriv()(xi)+16*xi*offset.deriv(2)(xi)
    total = _curvature(y, s, sy, syy, gamma, u, uy, lap_u, shear)
    pair, projection = _charged(resp, y, s, u, shear, w)
    beam = f@(d.columns[:, :d.m].T@w[d.c:d.s])-.5*np.sum(shear*m["optical_pressure"])
    de = (beam-4*m["optical_density"]*u/s)/s**4
    charge = sm.radial(point, 1, 0, len(mode.R))[0][0]@(mode.R@w[:d.n])
    dq = (charge-3*m["signed_charge"]*u/s)/s**3
    qy = (m["signed_charge_y"]-3*m["signed_charge"]*sy/s)/s**3

    def derivative(name):
        p = densities[name]
        return (4*(2*y-1)*p.deriv()(xi)-4*p(xi)*sy/s)/s**4

    slopes = np.array([derivative(k) for k in ("flow", "pair_field", "total")])
    normal = np.array([de, pair, total])
    momentum = er._momentum(y, s, sy, gamma, z, u, shear, w[d.r+d.m:])
    enthalpy = er._enthalpy(resp, y, profile["bath"])
    require(np.all(enthalpy > 0), "positive angular enthalpy")
    current = np.asarray(ref["current"])/s**3
    flux = np.asarray(ref["ray_momentum"])/s**4
    # The stationary total momentum vanishes. A tilt transfers equal and
    # opposite density contributions between the two measured sectors.
    fluxes = np.array([flux, -flux, np.zeros(2)])
    tilt = momentum/enthalpy
    q, energies = dq-current@tilt, normal-2*fluxes@tilt
    moving = _follow(q, energies, qy, slopes)
    # Start in an independently tilted frame and relabel the orbit.
    b, dy = np.array([.125j, -.25]), .125+.25j
    left = (momentum-enthalpy*b)/enthalpy
    other = _follow(dq-current@b+qy*dy-current@left,
                    normal-2*fluxes@b+slopes*dy-2*fluxes@left, qy, slopes)
    check = max(abs(other-moving))
    require(check < 1.e-9, "charge level and energy observer invariant under starting frame and labels")
    return dict(y=y, proper_charge=m["signed_charge"]/s**3, proper_charge_y=qy,
                normal=_summary(_follow(dq, normal, qy, slopes)), energy=_summary(moving),
                frame_relabel_error=check, extra_charged_rows_change=projection)
