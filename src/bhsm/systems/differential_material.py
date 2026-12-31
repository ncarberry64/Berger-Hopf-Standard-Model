"""Polar material reaction of the persistent tied return, in the existing cap comparison."""
import numpy as np

from . import mixed_induction as mi, renewal_profile as pr, renewal_stress as rs
from . import return_contact as rc
from .gap_metric import require


def moment(sol):
    """Label variation at fixed geometry and fixed canonical fields, before the join."""
    pat, m, dx = sol.contact, sol.material, sol.dx
    c, zeta = pat.caps, pat.ratio
    s = np.cos(c.x)
    h, _, read = pat.samples()
    state, y, v, z, w, sigma, _ = rc.unpack(pat.pose)
    b = (read[1]*z).sum(axis=0)
    neutral = mi.expect(state, rc.NEUTRAL)-c.inertia*(1+sigma/rc.SCALE)**2*b/4
    currents = (-mi.expect(state, mi.Q), neutral)
    readout = mi.expect(state, mi.T)*(h*h).sum(axis=1)/(2*zeta*s)
    field = np.zeros_like(s)
    for pos, vel, j, norm in zip((y, z), (v, w), currents, rs.CAPS):
        u, du, speed = c.basis.T@pos, c.slope.T@pos, c.basis.T@vel
        readout -= ((u/h)@j)/(s*zeta**2*np.sqrt(pat.r*norm))
        magnetic = (du/h)**2+(2*h*u/s[:, None])**2
        field += (magnetic/zeta**2-(h*speed)**2).sum(axis=1)
    shape = np.pi**2*pat.r*(6*(s*sol.shear_slope)**2+2*np.expm1(8*pat.strain)
                            -8*np.expm1(2*pat.strain))
    # Differentiate P=(15/8)(1-F²)² F' after integration by parts.
    occupied = -(15/8)*dx@(m.density*m.lam*(1-5*m.F**2)*readout)
    return np.array([dx@(s*m.F**2*field), 2*dx@(s*m.F**2*shape), occupied])


def join_lower(sol):
    """Sign of the nonlocal join contribution in the retained radius convention."""
    pat = sol.contact
    radius = 2*pat.ratio*pat.r
    volume = np.pi**4*radius**7/2
    weights = sol.dx*np.cos(pat.caps.x)**3
    least = 3/radius**2
    inertia_floor = volume*least**3*(weights@sol.material.lam)
    margin = least*inertia_floor**2
    require(margin > 1., "positive moment in the join comparison")
    return 2*pat.r*volume*(weights@sol.material.F**2)*(least**4/8)*(1-1/margin)


def gradient(u):
    """Direct and normalized-density coefficients after the integrated load is removed."""
    require(.5 < u < 1., "fractional tip")
    direct = 2*(3-u*(9*u-3))/(2*u+1)
    label = -(u*u+3)/(2*(8*u-4))
    return direct, label


def displacement(u):
    """Necessary dimensionless magnitude of electric displacement, no sign selection."""
    return np.sqrt(-sum(gradient(u))*(8*u-4)/(2*(u*u+3)))


def audit(renewal, sol):
    pat = sol.contact
    reference = renewal["results"]["profile"]["refined"]
    require(abs(pat.ratio-reference["radius_ratio"]) < 1.e-9 and
            abs(pat.omega-reference["omega"]) < 1.e-9, "same cap")
    u = pr.K/2
    require(abs(u-renewal["results"]["profile"]["exponents"]["bare_input"]) < 1.e-9,
            "same endpoint branch")
    parts = moment(sol)
    direct, label = gradient(u)
    net = direct+label
    require(min(parts) > 0. and 1.44 < parts.sum() < 1.45, "positive material moment")
    require(abs(net-(1067-203*np.sqrt(33))/128) < 1.e-13 and net < 0.,
            "residual material gradient")
    require(6*u < min(4., 2*pr.A+2, pr.A+3, 6*u+3), "faster regular flux decay")
    return dict(
        status="conditional material variation and necessary polar stress",
        assumptions=["saved tied angular state at fixed geometry and canonical momenta",
                     "same projected readout, scalar coefficients and angular shear cost",
                     "localized Lorentzian join, positive quartic term, radius twice the cap radius",
                     "stationary fractional tip with differentiated powers, no additional singular forces",
                     "independent fixed Gauss displacement in the electric comparison"],
        cap_moment=dict(waves=round(parts[0], 7), shear=round(parts[1], 7),
                        readout=round(parts[2], 7), sum=round(parts.sum(), 7)),
        join_moment_lower_in_comparison=round(join_lower(sol), 5),
        after_moment_cancellation=dict(
            angle_power=round(u, 10), direct=round(direct, 10), label=round(label, 10),
            net=round(net, 10), gradient_power=round(9*u-4, 10),
            relative_acceleration_coefficient_parent_time=round(-(2*u+1)*net/2, 10)),
        electric_comparison=dict(
            required_displacement_power=round(6*u, 10),
            required_scaled_magnitude=round(displacement(u), 10),
            field_power=round(4*u-4, 10), unweighted_density_power=round(6*u-4, 10),
            tied_charge_power=round(6*u+3, 10), bare_H1_little_o_power=round(2*pr.A+2, 10),
            sign_determined=False, regular_radial_field_sufficient=False),
        stationary_material_demonstrated=False, physical_prediction=False,
        empirical_reference=None, relative_error=None)
