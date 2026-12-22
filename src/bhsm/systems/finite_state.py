"""A persistent relative degree on a prescribed, breathing round spatial surface.

This is a screened occupation difference. It does not sustain the metric.
See docs/finite_state.md for the uniform estimates and the location of the link.
"""
from fractions import Fraction as Q
from math import asin, pi, sqrt

from .gap_metric import fmt, require


def pair(a, b, d):
    """Return the two legs in the order of flow_winding, with opposite spin."""
    require(abs(abs(a)**2+abs(b)**2-1) < 1.e-10 and -1 < d < 1, "unit rest state and weights")
    r, s = sqrt((1+d)/2), sqrt((1-d)/2)
    u, v, w, t = r*a, s*b.conjugate(), r*b, s*a.conjugate()
    return (u, v, w, t), (w.conjugate(), t.conjugate(), -u.conjugate(), -v.conjugate())


def readout(a, b, d, mu):
    """Compute volume-integrated, radius-scaled observables of the signed state."""
    x, z = 2*(a.conjugate()*b).real, abs(a)**2-abs(b)**2
    require(-1 < d < 1 and abs(d) < -z < 1, "negative relative degree with nonzero dipole")
    return dict(energy=2*d*(1.5*x+mu*z), trace=3*d*x, scalar=2*d*z,
                axial_momentum=1, second_momentum=d, dipole_squared=(1-d*d)*(1-z*z),
                cap_angle=asin(sqrt((z*z-d*d)/(1-d*d))))


def audit(prior, knot, electron):
    """Use rational bounds on one period to control arbitrarily many returns."""
    old = prior["results"]["winding"]
    contact = knot["results"]["electric_contact"]
    require(old["relative_winding_sequence"] == [-1, 0, 1, -1]
            and not old["raw_local_continuity_exact"]
            and contact["common_electric_field_retained"]
            and electron["results"]["surface"]["charged_leg_structural_charge"] == "-1",
            "saved launch and current convention")
    mu = Q(old["controls"]["mu"])
    A = Q(old["controls"]["q_squared_over_Z"])
    require(0 < mu < Q(1, 2000) and A == Q(contact["q_squared_over_Z"]) == Q(1, 16),
            "saved mass and electromagnetic scale")
    k = Q(3, 2)
    energy_ceiling = Q(1501, 1000)
    require(k*k+mu*mu < energy_ceiling**2 and 1/energy_ceiling > Q(666, 1000),
            "frequency bound")
    require(k-k**3/6+k**5/120-k**7/5040 > Q(99, 100), "nonresonant period")
    err = (1+Q(100, 99))/8
    low, high = Q(414, 1000), Q(92, 100)
    require(err < Q(252, 1000) and 1/energy_ceiling-err > low and 1/k+err < high
            and k/energy_ceiling-mu*err > Q(99, 100), "uniform Floquet excursion")
    require((low-Q(1, 3))/2 > Q(1, 25) and high*mu < mu-mu**3/6,
            "nonzero columns and small cap")
    require(k*Q(99, 100)/energy_ceiling > Q(98, 100), "positive stress")
    return {
        "scope": "exact screened Dirac and Maxwell pair on a prescribed finite round metric",
        "assumptions": [
            "constant positive mass, conformal time, period one in the prescribed radius",
            "R/R0=1+epsilon sin^2(pi tau), 0<=epsilon<=1/8",
            "two signed orthogonal occupations, positive and negative energy components",
            "negative Floquet axis on the positive spatial sign, d=-mu0/(2 E0)",
            "identical pointwise currents, zero free electromagnetic data",
        ],
        "mu0": str(old["controls"]["mu"]), "q_squared_over_Z": str(A),
        "d": fmt(-float(mu)/(2*sqrt(float(k*k+mu*mu)))),
        "relative_winding": -1, "all_cycles_on_prescribed_surface": True,
        "rescaled_column_norm_strictly_above": "mu0/25",
        "half_degree_cap_angle_below": "mu0",
        "occupied_fraction_in_half_degree_cap_below": fmt(float(2*mu**5/9)),
        "cap_definition": "relative SU(2) degree density in the zero-potential gauge",
        "each_leg_integrated_probability": 1, "opposite_deficit": True,
        "signed_charge_and_current_identically_zero": True,
        "electric_contact_retained": True, "normal_gap": 0,
        "electric_slip_curvature_times_R_lower_estimate": fmt(
            float(A)*(1-float(mu)**2)**2/(24*pi**2)),
        "axial_angular_momentum": 1, "second_angular_momentum": "d",
        "integrated_pressure_trace_times_R_over_mu0_between": ["0.98", "1"],
        "zero_net_work_over_a_radius_period": True, "pressure_balanced_by_state": False,
        "saved_crossing_evolves_to_this_state_proved": False,
        "locally_bound_charged_electron": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
