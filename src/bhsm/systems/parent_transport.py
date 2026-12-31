"""Independent positive-kernel audit of both moving-surface controls.

No space truncation or numerical integration enters the inequalities.
See docs/parent_transport.md for norms and localization of the degree.
"""
from fractions import Fraction as Q
from math import comb, factorial

from .gap_metric import require


def upper(T, a, b, c, n=40):
    """Picard paths with n or more factors bounded by an exponential tail."""
    require(T > 0 and a > 0 and min(b, c) >= 0 and n > 0, "positive kernel")
    # Each application is either b I or c I^2 for I the time integral.
    B, C = b*T, c*T**2
    total = sum(comb(j, k)*B**(j-k)*C**k/factorial(j+k+1)
                for j in range(n) for k in range(j+1))
    require(B+C < n+2, "increase comparison order")
    tail = (B+C)**n/factorial(n+1)/(1-(B+C)/(n+2))
    return a*T*(total+tail)


def _band(row, mass, D, L):
    """Rebuild forcing and feedback from the normalized leg and Maxwell gaps."""
    p = Q(5, 2)
    gain = (p+3*L)*(4*p+6*L)
    a = p*mass+Q(21, 10)*D/900
    b, c = mass+(p*D+gain)/900, gain/600
    require([a, b, c] == list(map(Q, row["comparison_coefficients"]))
            and L == Q(row["error_budget"]), "changed constants")
    bound = upper(row["conformal_duration"], a, b, c)
    require(bound < L, "bootstrap failed")
    return format(float(bound), ".9g")


def _concentration(mu, e):
    """The cap containing the preimage of the opposite target hemisphere."""
    require(e < Q("0.018")*mu, "error relative to mass")
    # If real inner product <= 0, sqrt(F) <= e + sqrt(z^2 + 2e^2).
    require(Q(".922")**2 > Q(".92")**2+2*Q(".018")**2, "dipole floor")
    r = Q("1.4")*mu
    require(r*r/2-r**4/24 > (Q(".94")*mu)**2, "radius")
    volume = 2*r**3/9
    # The actual column norms exceed .022 mu. Their bare relative
    # Maurer-Cartan form has operator norm at most K.
    K = Q(92)/mu
    require(2*(1+20*e) < Q(".022")*mu*K, "derivative margin")
    A = Q(12, 600)*(10+6*e)*e
    correction = volume*(2*A*K+2*A*K*K)
    require(correction < Q("1e-5") and volume*mu**2 < Q("1.1e-17"), "cap bound")
    return {
        "region": "preimage of opposite hemisphere after matching the comparison phases",
        "cap_angular_radius_below": "1.4 mu0",
        "occupied_probability_below": "1.1e-17",
        "degree_in_region_bare_coulomb": "-1/2",
        "absolute_covariant_degree_in_region_above": "0.49999",
        "absolute_correction_below": "1e-5",
        "region_is_a_material_cut": False,
    }


def audit(finite, flow, knot):
    data = finite["results"]
    saved = data["transport"]
    state = data["screened"]
    mu = Q(state["mu0"])
    angle = Q(1, 10000)
    e = Q(".08")*angle
    s = Q(21, 20)
    require(Q("0.00044") < mu < Q("0.00045") and
            mu == Q(flow["results"]["winding"]["controls"]["mu"]) and
            Q(state["q_squared_over_Z"]) == Q(knot["results"]["electric_contact"]["q_squared_over_Z"])
            == Q(1, 16) and saved["analytic_weight"] == str(s), "saved scales")
    require(5*s*s < Q(25, 4) and Q(28, 5)*s*s < Q(25, 4)
            and 14*s**4/4 < Q("2.1")**2, "band constants")
    launch, slip = saved["saved_launch"], saved["phase_offset"]
    require(launch["conformal_duration"] == 3 and slip["conformal_duration"] == 12
            and slip["occupied_relative_winding"] == -1 and state["all_cycles_on_prescribed_surface"],
            "different initial comparison")
    bounds = [_band(launch, Q(".001"), Q(1), Q(".017")),
              _band(slip, Q(0), angle, e)]
    # The exact self-adjoint multiplication cancels from L2 error growth.
    gain = Q("6.01")
    require(6+2*e < gain, "source coefficient")
    rms = upper(12, Q(1, 1800), gain/600, gain/400)
    require(rms < Q(".01") and Q(".99")/2-gain*rms > Q(".43"), "dipole survival")
    require(Q(".43")**2/(6*32*Q(22, 7)**2) > Q(".00009"), "Gauss energy")
    pressure = angle**2/(7200*mu)+Q(33, 8)*4*rms*angle
    require(pressure < Q(1, 60000), "pressure comparison")
    return {
        "status": "conditional analytic review on the prescribed round surface",
        "assumptions": ["unchanged signed pair and phase offsets", "zero free transverse data",
                        "one common intrinsic Maxwell field and constant physical mass"],
        "estimated_Picard_bounds_for_display": bounds,
        "slip_cycles": 12, "slip_interval": "(0,1/10000]",
        "leg_rms_error_divided_by_slip_below": "0.01",
        "signed_first_harmonic_rms_divided_by_slip_above": "0.43",
        "R_times_longitudinal_energy_divided_by_slip_squared_above": "0.00009",
        "change_in_R_times_trace_divided_by_mu0_below": "1/60000",
        "location": _concentration(mu, e),
        "arbitrary_time_unscreened_return_proved": False, "parent_motion_derived": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
