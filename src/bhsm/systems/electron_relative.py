"""Linear signed charge on a proper passing-energy level in the total energy frame."""
import numpy as np

from . import coupled_geometry, electron_profile, selection_modes
from .circulation_streams import corrections
from .gap_metric import require


def _momentum(y, s, sy, gamma, z, u, shear, shifts):
    """Tangential ADM momentum in optical units for exp(i phi - i z tau)."""
    tor, pol = np.split(shifts, 2)
    basis = coupled_geometry.shifts(np.array([y]), len(tor))
    beta_r = 1j*basis.pr[0]@pol
    lie = np.array([basis.rp[0]@pol, basis.rs[0]@tor])
    weights = (3+2*np.arange(len(tor)))**2-4
    minus_div = np.array([basis.ph[0]@(weights*pol), basis.tor[0]@(weights*tor)])
    sr = 2*np.sqrt(y*(1-y))*sy
    expansion = (-1j*z*u-beta_r*sr)/s**2
    gradient = np.array([1j*expansion/np.sqrt(y), 0.])
    # The shear is transverse in the round reference metric. The S gradient
    # survives the divergence of the mixed extrinsic curvature in the scaled metric.
    return s**3/gamma*(2*gradient-minus_div/(2*s)+sr*(lie+1j*z*shear[0, 1:])/s**2)


def _enthalpy(resp, y, bath):
    """Total optical energy plus diagonal angular pressure on the stationary state."""
    a = resp.p.mode.a
    geom = corrections(a, resp.state[1], resp.p.gamma)
    def value(key):
        return electron_profile._fit(a.y, geom[key], 2*a.field_order)(y)
    return 4*bath/3+value("energy")+np.array([value("p11"), value("p22")])


def _frame(dq, de, momentum, enthalpy, current, flux):
    """First-order transformation from any nearby observer to zero total flux."""
    v = momentum/enthalpy
    return dq-v@current, de-2*v@flux


def measure(resp, z, w, profile, observer):
    """Read a physical, already unscaled first-angle column, with unit charged norm."""
    d, mode = resp.d, resp.p.mode
    m, ref = profile["markers"]["flow"], observer["at_marker"]
    y, s, sy = m["y"], m["scale"], m["scale_y"]
    require(y == ref["y"] and 0 < y < 1 and s > 0, "common interior reference orbit")
    point = np.array([y])

    def radial(n):
        return selection_modes.radial(point, 1, 0, n)[0][0]

    f = radial(d.m)
    u = f[1:]@w[d.s:d.q.start]
    shear = np.einsum("i,ijk->jk", w[d.q], coupled_geometry.basis(point, d.pairs)[0])
    charge = radial(len(mode.R))@(mode.R@w[:d.n])
    # Fixed covectors in the strained spatial metric add a direct contribution.
    direct = -.5*np.sum(shear*np.asarray(m["optical_pressure"]))
    beam = f@(d.columns[:, :d.m].T@w[d.c:d.s])+direct
    rho, intensity = m["signed_charge"], m["optical_density"]
    dq, de = (charge-3*rho*u/s)/s**3, (beam-4*intensity*u/s)/s**4
    qy = (m["signed_charge_y"]-3*rho*sy/s)/s**3
    ey = (m["optical_density_y"]-4*intensity*sy/s)/s**4
    require(ey != 0, "regular passing-energy level")

    # Both background radial fluxes vanish, so a radial tilt drops out at this order.
    momentum = _momentum(y, s, sy, resp.p.gamma, z, u, shear, w[d.r+d.m:])
    enthalpy = _enthalpy(resp, y, profile["bath"])
    require(np.all(enthalpy > 0), "positive angular enthalpy")
    current, flux = np.asarray(ref["current"])/s**3, np.asarray(ref["ray_momentum"])/s**4
    q, e = _frame(dq, de, momentum, enthalpy, current, flux)
    normal, energy = dq-qy*de/ey, q-qy*e/ey

    # Check a common radial coordinate change and an independent first-order boost.
    dy = .125+.25j
    relabel = (q+qy*dy)-qy*(e+ey*dy)/ey
    b = np.array([.125j, -.25])
    qb, eb = _frame(dq-b@current, de-2*b@flux, momentum-enthalpy*b, enthalpy, current, flux)
    errors = dict(boost_error=max(abs(qb-q), abs(eb-e)), relabel_error=abs(relabel-energy),
                  trace_error=abs(np.trace(shear)))
    require(max(errors.values()) < 1.e-10, "relative level and observer checks")
    return dict(normal=abs(normal), energy=abs(energy), charge=abs(dq), beam=abs(de),
                charge_energy=abs(q), beam_energy=abs(e), level_shift=abs(de/ey),
                level_shift_energy=abs(e/ey), shear_energy=abs(direct),
                tilt=np.linalg.norm(momentum/enthalpy), momentum=np.linalg.norm(momentum),
                minimum_enthalpy=np.min(enthalpy), **errors)
