"""Endpoint charge and current tests for any unitary trajectory. See closure_reset.md."""
from fractions import Fraction as Q
from math import factorial

from .gap_metric import require


LAMBDA = Q(".00317")
NONPHOTON = Q(".0001")
D, C, B = Q(".999999"), Q(".540303"), Q(".841469")
X, Y = Q(1, 8), Q(".278")
CHARGE, CURRENT = Q(".12149"), Q(".41489")


def cosine(x):
    """Taylor lower and upper bounds on [0,1]."""
    require(0 <= x <= 1, "angle range")
    lo = sum((-1)**n*x**(2*n)/factorial(2*n) for n in range(6))
    return lo, lo+x**12/factorial(12)


def dipole_overlap(x, target, c):
    """Squared fidelity ceiling for a lower bound on the final signed dipole."""
    require(0 < x < 1 and abs(target) <= 4 and abs(c) <= 1, "charge witness")
    return (1+x*x-x*target/2)*(1+c*x/2)


def current_overlap(y, target, b):
    """Here target is the signed v-current divided by three, as in cycle_return."""
    require(0 < y < 1 and abs(target) <= Q(4, 3) and abs(b) <= 1, "current witness")
    return (1+y*y-3*y*target/2)*(1+y*y-b*(3*y+y**3)/2)/(1-y*y)


def action_tests():
    mu = Q(".00045")
    dmin = (1-mu**2)*(1-(mu/30)**2)
    delta = mu**2/4
    sin_lo = sum(Q((-1)**n, factorial(2*n+1)) for n in range(6))
    require(dmin > D and cosine(Q(1))[1]+delta < C
            and dmin*(1-delta)*(sin_lo-delta) > B, "massive launch and beat")
    require(dipole_overlap(X, D, C) < cosine(CHARGE)[0]**2
            and current_overlap(Y, 0, B) < cosine(CURRENT)[0]**2,
            "separate necessary projective lengths")
    # Direct the correction toward the freely back-propagated observable.
    require((D-C)/4-(1+C/4)*Q(".15")**2 > 2*Q(".0446")
            and 3*B/4-Q(7, 4)*Q(".5")**2 > 2*Q(".096"),
            "signed response windows")


def costs(action):
    """Non-photon comparison allowance subtracted before charging the field."""
    a = action-NONPHOTON
    require(a > 0 and 1/(32*Q("3.14")**2) < LAMBDA, "positive photon transfer")
    energy = a*a/(2*LAMBDA)
    # Unit coefficient only. Initially B=0 and ||D|| <= 2 lambda/sqrt(3).
    require(Q(".00367")**2 > 4*LAMBDA**2/3, "initial displacement")
    current = (2*a-Q(".00367"))/LAMBDA
    return energy, current


def missing_charge(weight, length, test, lower):
    """Any shape with the saved mean trace cap. weight is integral of w^2."""
    require(Q(".723")*4*LAMBDA**2/3*weight < (length-NONPHOTON)**2,
            "energy to potential action")
    # cos(length)^2 >= 1-length^2.
    require(dipole_overlap(test, D-lower, C) < 1-length**2,
            "unreturned charge at the prescribed energy")


def audit(redistribution, cycle, recovery, restoration, induction, parent, finite):
    old = redistribution["results"]["inverse_current"]
    require(old["abs_s_at_most"] == cycle["results"]["rank"]["abs_s_at_most"] == "mu0/30"
            and old["time_closed"] == ["0", "1"]
            and old["mean_conformal_photon_trace_over_launch_inclusive"][1] == "0.723"
            and old["field_returns"] and not old["complete_recovery"]
            and cycle["results"]["pattern"]["current_moment_at_one_below"] == "-0.83"
            and recovery["results"]["scalar"]["longitudinal_energy_ratio"] == "16/15"
            and restoration["results"]["weights"]["weight_parameter"] == "s = 2 p_low - 1"
            and parent["results"]["antipodal"]["phase_on_both_deficits"] == "pi"
            and Q(".00044") < Q(induction["mu0"]) == Q(finite["results"]["screened"]["mu0"])
            < Q(".00045") and Q(finite["results"]["screened"]["q_squared_over_Z"]) == Q(1, 16),
            "matched antipodal launch, time and photon units")
    action_tests()
    rows = {}
    for name, threshold, mean, zero, peak, total in (
        ("dipole", CHARGE, "6.97", "27.8", "9.29", "75.4"),
        ("current_moment", CURRENT, "81.4", "325", "108", "260.5"),
    ):
        base, current = costs(threshold)
        require(3*base > Q(mean) and 12*base > Q(zero)
                and 4*base > Q(peak) and current > Q(total), "transfer thresholds")
        pulse = "490000" if name == "dipole" else "1670000"
        require(Q(".00367")/8000+LAMBDA*Q(5, 4)*Q(pulse)/(2*8000) < threshold-NONPHOTON,
                "necessary peak current on the single pulse class")
        rows[name] = {
            "projective_length_above": str(float(threshold)),
            "mean_raw_field_energy_above": mean,
            "mean_raw_field_energy_above_if_A_returns": zero,
            "peak_weighted_energy_times_inverse_weight_integral_above_if_A_returns": zero,
            "peak_displacement_energy_times_inverse_weight_integral_squared_above_if_A_returns": peak,
            "weighted_total_current_above_for_unit_kinetic_coefficient": total,
            "single_pulse_peak_total_RMS_current_above": pulse,
        }
    missing_charge(Q(1, 3), Q(".0019"), Q(".0019"), Q(".452"))
    missing_charge(Q(1, 12), Q(".001"), Q(".001"), Q(".4558"))
    return {
        "scope": "necessary unit-time response for the signed four-leg observables",
        "assumptions": ["same four launch legs, unitary propagation in the shared chart",
                        "energy corollaries use a round metric and initial temporal-gauge A=0",
                        "kinetic weight z(tau)>=1 with displacement D=-z A prime",
                        "extra electric current conserved with zero initial charge"],
        "abs_s_at_most": "mu0/30", "time_closed": ["0", "1"],
        "nonphoton_allowance_for_energy_and_current": "0.0001",
        "pulse_only": {"single_rise_and_fall": True, "inverse_area_at_most": "1/8000",
                       "peak_times_inverse_area_at_most": "5/4"},
        "targets": rows, "mean_trace_cap_over_launch": "0.723",
        "remaining_extra_dipole_above_if_displacement_returns_under_cap": "0.452",
        "remaining_extra_dipole_above_if_A_also_returns_under_cap": "0.4558",
        "nonphoton_allowance_derived_for_arbitrary_material": False,
        "sufficient_for_return": False, "winding_determined": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
