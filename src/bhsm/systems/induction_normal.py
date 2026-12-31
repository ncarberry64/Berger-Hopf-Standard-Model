"""Causal odd displacement response with the retained propagating cap fields."""
from fractions import Fraction as Q
from math import pi

import numpy as np
from numpy.polynomial.legendre import Legendre
from scipy.linalg import eigh
from scipy.special import roots_legendre

from .gap_metric import fmt, require


def odd_system(count=16, order=144):
    """Odd weighted Maxwell form, mass and the first variation of the reading."""
    require(count > 1 and order >= 4*count, "radial resolution")
    t, w = roots_legendre(order)
    x, w = (t+1)*pi/4, w*pi/4
    c, s = np.cos(x), np.sin(x)
    F = (2*x+np.sin(2*x))/pi
    L = 1-F*F
    zeta = 512*(43264-3675*pi**2)/(11025*pi**5)
    beta = 15*c*L**2/(2*pi*zeta)
    d_beta = beta*(3*s+16*F*c**3/(pi*L))
    poly = [Legendre.basis(2*j+1) for j in range(count)]
    v = np.array([c*q(s) for q in poly])
    v_x = np.array([c*c*q.deriv()(s)-s*q(s) for q in poly])
    mass = (v*(w*L*c))@v.T
    stiffness = (v_x*(w*L*c))@v_x.T+(v*(4*w*L/c))@v.T
    return stiffness, mass, v@(w*d_beta)


def normal_curvature():
    """Second variation of the dressed squared normal form under displacement."""
    z, w = roots_legendre(96)
    x, w = (z+1)*pi/4, w*pi/4
    c, s = np.cos(x), np.sin(x)
    F = (2*x+np.sin(2*x))/pi
    L = 1-F*F
    g = c*L
    dg = -s*L-8*F*c**3/pi
    return 2*(w@(dg*dg+(s*dg+c*g/2)**2))/(w@(g*g))


def response(system, gamma, held):
    """Free release of the algebraic contact after a unit static displacement."""
    stiffness, mass, load = system
    require(gamma > 0 and held > 0, "positive coupling and held stiffness")
    v = np.linalg.solve(stiffness, load)
    alpha = gamma*(load@v)/held
    require(0 < alpha < 1, "unstable odd release")
    operator = stiffness-(gamma/held)*np.outer(load, load)
    spectrum, modes = eigh(operator, mass)
    weights = (1-alpha)*gamma/held*(load@modes)**2/spectrum
    require(spectrum[0] > 0 and abs(weights.sum()-alpha) < 1.e-10, "response weights")
    return spectrum, weights, gamma*(v@mass@v)


def audit(induction, parent, finite, knot):
    normal = knot["results"]["parent_support"]["normal"]
    launch = parent["results"]["antipodal"]
    require(launch["launch_momentum_density_zero"] and launch["net_electric_charge"] == 0
            and not induction["sustained_induction_established"]
            and not finite["results"]["return"]["pointwise_parent_solved"], "separate launches")
    trace = induction["coefficients"]["launch_R_pressure_trace"]
    zeta = float(finite["results"]["return"]["zeta"])
    require(8 < Q(trace) < 9 and 1.061 < zeta < 1.062, "instantaneous geometry")
    limits = normal["bounds"]
    ratio = Q(limits["gamma_over_S_squared_upper"])*3*Q(limits["odd_release_upper"])/Q("2.99")
    gap = Q(12)-Q(".122")
    require(ratio < Q(".06") and (1-ratio)*gap > Q("11.16"), "causal stability bounds")
    system = odd_system(normal["basis_per_parity"])
    rows = {}
    for name, data in normal["rows"].items():
        held = float(data["curvature_with_fields_held"])
        gamma = float(data["field_source_norm"])
        spectrum, weights, inertia = response(system, gamma, held)
        require(abs(held*(1-weights.sum())-float(data["curvature_with_fields_adjusted"])) < 1.e-7
                and spectrum[0] > 11.16 and 0 < inertia < held*weights.sum()/float(gap),
                "release and static limits")
        rows[name] = {
            "maximum_fraction_after_release": fmt(weights.sum()),
            "first_squared_frequency": fmt(spectrum[0]),
            "induced_inertia_in_cap_time": fmt(inertia),
            "fraction_at_half_cap_time": fmt(weights@np.cos(.5*np.sqrt(spectrum))),
        }
    return {
        "scope": "conditional odd linear response about the archived separate and joint equilibria",
        "assumptions": ["fixed round caps, same displaced contact and field reading",
                        "weighted finite energy, algebraic contact for release test",
                        "no independent kinetic term, damping or adjustable stiffness added"],
        "antipodal_launch_instantaneous_R0_geometric_curvature_if_projected": trace,
        "antipodal_launch_field_memory_identified": False,
        "dressed_squared_normal_curvature": fmt(normal_curvature()),
        "squared_normal_energy_coefficient_selected": False,
        "continuum_release_fraction_below": "0.06",
        "continuum_constrained_squared_frequency_above": "11.16",
        "numerical_odd_modes": normal["basis_per_parity"], "rows": rows,
        "physical_inertia_derived": False, "pole_stress_resolved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
