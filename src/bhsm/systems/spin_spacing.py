"""Conditional inverse material tests for site-dependent exchange and spacing."""
from math import acosh, exp, isfinite, sqrt

from .knot_spacing import overlap
from .phase_bounds import check

PLANCK = 6.62607015e-34  # J s, SI exact
SITE_PM = {"oxygen": (40., 2.), "bridge": (94., .3), "mixed": (64.6, 4.9)}
MIXED_GHZ = 28.9, 1.3
REFERENCE_PM, OUTER_PM = 720, 920
SOURCE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC6226279/"


def unequal(delta, n1, n2, L1, L2, hand1=1, hand2=1):
    """Magnetic cross energy divided by 18 pi² Z. All lengths in one unit."""
    check(min(L1, L2) > 0, "positive widths")
    mean = (L1+L2)/2
    return ((L1*L2/mean**2)**2 / mean
            * overlap(tuple(z/mean for z in delta), n1, n2, hand1, hand2))


def trace_slope(x):
    """-d log |trace(T)| / d log distance at fixed width, x=(d/2L)^2."""
    check(x >= 0 and x != 1, "trace node")
    return 2*x/(1-x)+8*x/(1+x)


def trace_node(r, decay):
    """Node distance forced by matching a log slope steeper than 6."""
    check(decay > 0 and r > 6*decay, "unique inner-branch inversion requires slope above six")
    g = r/decay
    x = g/(5+sqrt(25+g*(g-6)))
    return r/sqrt(x)


def site_comparison():
    a, da = SITE_PM["oxygen"]
    b, db = SITE_PM["bridge"]
    c, dc = SITE_PM["mixed"]
    def compare(rule):
        predicted = rule(a, b)
        return {"calculated_pm": predicted, "relative_error": abs(predicted-c)/c,
                "endpoint_span_pm": [rule(a-da, b-db), rule(a+da, b+db)]}
    limit = max(6., trace_slope((REFERENCE_PM/OUTER_PM)**2))
    needed = REFERENCE_PM/(c+dc)
    check(needed > limit and trace_node(REFERENCE_PM, c+dc) < OUTER_PM, "positive trace range")
    return {
        "bridge_over_oxygen": b/a,
        "arithmetic_transfer": compare(lambda x, y: (x+y)/2),
        "equal_log_attenuation_transfer": compare(lambda x, y: 2*x*y/(x+y)),
        "mixed_range_pm": [c-dc, c+dc],
        "required_log_slope": REFERENCE_PM/c, "lower_slope_at_slow_endpoint": needed,
        "fixed_width_trace_slope_supremum_with_one_sign": limit,
        "missing_log_slope_at_least_given_positive_variable_gain": needed-limit,
        "forced_zero_pm": trace_node(REFERENCE_PM, c),
        "largest_zero_with_printed_decay_endpoints_pm": trace_node(REFERENCE_PM, c+dc),
        "reference_positive_out_to_pm": OUTER_PM,
        "status": "slope of reported exponential fit, conditional on a continuous one-sign exchange",
    }


def mechanical(j_ghz, decay_pm):
    """Force difference and curvature scale if a within-site derivative follows the fit."""
    check(j_ghz > 0 and decay_pm > 0, "antiferromagnetic exchange and decay length")
    energy = PLANCK*j_ghz*1e9
    length = decay_pm*1e-12
    return energy/length*1e12, energy/length**2


def thermal(j_ghz, decay_pm, tau, bias):
    """Equilibrated isotropic dimer. tau=hJ/kT, bias=Zeeman energy/kT.

    Moment in units of the fully polarized moment. The bias and tau denote
    their values at the probe point, with T fixed for all derivatives.
    """
    check(tau > 0 and isfinite(tau) and isfinite(bias), "finite thermal control")
    shift = max(tau, abs(bias))
    ps, plus, zero, minus = (exp(z-shift) for z in (tau, bias, 0, -bias))
    total = ps+plus+zero+minus
    singlet, moment = ps/total, (plus-minus)/total
    corr = .25-singlet
    scale, stiffness = mechanical(j_ghz, decay_pm)
    return {
        "singlet_weight": singlet, "spin_correlation": corr, "moment_fraction": moment,
        "force_pN": corr*scale,
        "magnetic_stiffness_N_per_m": stiffness*(corr-tau*singlet*(1-singlet)),
        "moment_fraction_slope_per_pm": tau*singlet*moment/decay_pm,
    }


def audit():
    j, dj = MIXED_GHZ
    a, da = SITE_PM["mixed"]
    force, k = mechanical(j, a)
    bias = acosh((3*exp(1)-1)/2)
    control = thermal(j, a, 1, bias)
    check(abs(control["force_pN"]) < 1e-14 and control["magnetic_stiffness_N_per_m"] < 0,
          "vanishing force can coexist with softening")
    control["force_pN"] = 0.
    control["spin_correlation"] = 0.
    def clean(v):
        if isinstance(v, float):
            return format(v, ".10g")
        if isinstance(v, dict):
            return {name: clean(x) for name, x in v.items()}
        if isinstance(v, (list, tuple)):
            return [clean(x) for x in v]
        return v
    return clean({
        "source": SOURCE, "quantity": "Ti on MgO, exponential exchange fits",
        "inputs": {"exchange_GHz": MIXED_GHZ, "distance_pm": REFERENCE_PM,
                   "decay_pm": SITE_PM, "Planck_J_s": PLANCK},
        "status": "empirical constraints and conditional force conversion, no action fit",
        "assumptions": [
            "oxygen decay from original 2017 fit and 2018 article text",
            "endpoint sensitivity only, no independence or confidence claim",
            "force requires the fitted site trend to be a continuous local law",
            "thermal example uses equal Zeeman couplings and a reversible two-spin ensemble",
        ],
        "transfer": site_comparison(),
        "conditional_mechanics": {
            "triplet_minus_singlet_force_pN": force,
            "endpoint_span_pN": [mechanical(j-dj, a+da)[0], mechanical(j+dj, a-da)[0]],
            "singlet_stability_requires_host_stiffness_above_N_per_m": .75*k,
            "thermal_zero_force": {"tau": 1, "bias": bias, **control},
            "force_measured": False, "observed_force_pN": None, "relative_error": None,
        },
        "actual_equilibrium_spacing_selected": False,
        "physical_electron_length_inferred": False, "physical_prediction": False,
    })
