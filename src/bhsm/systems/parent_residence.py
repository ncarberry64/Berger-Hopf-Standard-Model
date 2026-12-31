"""How long a closed round Einstein comparison can load the saved charged modes.

Zero cosmological term, compatible total stress, fixed real scalar. The
probability and transfer bounds apply to the saved three-mode projection
from an empty field, independently of phases or the cause of the pressure.
"""
from math import asin, expm1, isclose, isfinite, log, log1p, pi, sin, sqrt

from scipy.special import dawsn

from .gap_metric import require

# Relative bracket of passage_analysis.crossings, not a physical linewidth.
BRACKET = 1.e-4


def leg_limits(turn_ratio, epsilon=1.):
    """Conformal time and its integral weighted by Ri/R when 1+Pi/E >= epsilon."""
    require(isfinite(turn_ratio) and turn_ratio > 1 and isfinite(epsilon) and epsilon > 0,
            "positive pressure margin and outward excursion")
    length = log(turn_ratio)
    # u^2 >= exp(epsilon * log(Rmax/R)) - 1. Integrate up to the zero-speed end.
    duration = 2*asin(sqrt(-expm1(-epsilon*length)))/epsilon
    if epsilon == 1:
        weighted = 2*sqrt(turn_ratio-1)/turn_ratio
    else:
        # Replacing exp(x)-1 by x gives the Dawson integral bound.
        weighted = min(duration, 2*float(dawsn(sqrt(length)))/sqrt(epsilon))
    return duration, weighted


def _limits(rate, duration, weighted, coefficient):
    """Ceilings at nonnegative pressure, inverse margin for half occupancy."""
    result = {}
    for legs, name in ((1, "outward"), (2, "round_trip")):
        angle = legs*rate*weighted
        require(angle < pi/4, "absolute energy transfer bound needs a small angle")
        p = sin(angle)**2
        result[name] = {
            "conformal_time_ceiling": legs*duration,
            "field_probability_ceiling": p,
            # q < 8 and e_h(initial) >= 3/2. Exchange is total absolute variation.
            "field_energy_and_absolute_exchange_ceiling": 8*p/1.5,
            "epsilon_for_half_loading_at_most": (legs*rate*coefficient*4/pi)**2,
        }
    return result


def residence_margin(duration, bracket=BRACKET):
    """Ceiling on a positive margin throughout one stay, allowing a reversal."""
    require(isfinite(duration) and duration > 0 and isfinite(bracket) and 0 < bracket < 1,
            "residence time and bracket")
    width = log1p(bracket)-log1p(-bracket)
    return 16*width/duration**2


def _run(run, heavy, ramp):
    """Reuse saved launch, hold durations, crossing brackets and turn radius."""
    order = [heavy, "exit_e"]+(["exit_mu"] if heavy == "tau" else [])
    n = len(order)
    launch = run["no_pause_path"]["launch"]
    initial, turn = float(launch["vR"]), float(run["turn_vR"])
    require(run["matter_order"] == order and 0 < initial < turn
            and list(map(float, launch["probabilities"])) == [1.]+[0.]*(n+2),
            "saved three-mode empty field preparation")
    # Same two current signs and sum of weights as passage_analysis.ramp_cost.
    c = sqrt(.75*((8+2+1/8)+(n-1)*(8-2+1/8)))
    rate = c/(pi*initial)
    ratio = turn/initial
    saved = float(run["no_holds_field_probability_ceiling"]["outward"])
    require(isclose(saved, sin(rate*ramp*(1-1/ratio))**2, rel_tol=1.e-7),
            "saved projection norm or ramp changed")
    duration, weighted = leg_limits(ratio)
    coefficient = 2*float(dawsn(sqrt(log(ratio))))
    stations = {}
    labels = ["field", "e"]+(["mu"] if heavy == "tau" else [])
    require(set(run["stations_A_and_hold"]) == set(labels), "saved stations")
    last = initial
    for label in labels:
        a, hold = map(float, run["stations_A_and_hold"][label])
        shift = float(run["crossings"][label]["relative_diagonal_shift"])
        require(last < a*(1-BRACKET) < a*(1+BRACKET) < turn and abs(shift) < BRACKET,
                "saved crossing bracket")
        stations[label] = {
            "vR": a, "saved_conformal_hold": hold,
            "weighted_stress_magnitude_ceiling": residence_margin(hold),
        }
        last = a*(1+BRACKET)
    field_min = stations["field"]["vR"]*(1-BRACKET)
    local_time = pi**2*field_min/(4*c)
    return {
        "launch_vR": initial, "turn_ratio": ratio,
        "coupling_ceiling_at_launch": rate,
        "minimum_conformal_time_to_half_load": pi/(4*rate),
        "minimum_time_to_half_load_inside_field_bracket_from_empty": local_time,
        "epsilon_for_half_loading_inside_field_bracket_from_empty_at_most":
            residence_margin(local_time),
        "any_turn": _limits(rate, pi, 1., sqrt(2)),
        "saved_turn": _limits(rate, duration, weighted, coefficient),
        "stations": stations,
    }


def audit(passage):
    """Conditional bounds from the committed passage record, without replay."""
    cycle = passage["results"]["cycle"]
    require(not passage["physical_prediction"] and not cycle["physical_prediction"]
            and not cycle["history_selected_by_action"] and cycle["radial_order"] == 16
            and set(cycle["runs"]) == {"tau_1", "tau_0.1", "mu_1", "mu_0.1"},
            "review saved projection and scope")
    return {
        "scope": "conditional one-excursion bounds, forced holds used only as timing targets",
        "assumptions": [
            "closed round four-dimensional Einstein equations, zero Lambda, total compatible stress",
            "fixed scalar, empty three-mode field, R >= Ri through expansion and return",
            "nonnegative integrated pressure trace for time, probability and energy ceilings",
            "1+Pi/E >= epsilon > 0 for inverse limits, Pi is the integrated spatial trace",
        ],
        "energy_unit": "free heavy launch energy, exchange excludes geometric work",
        "relative_bracket_half_width": BRACKET,
        "nonnegative_pressure_conformal_time_in_one_bracket_at_most": sqrt(residence_margin(1.)),
        "static_required_Pi_over_E": -1,
        "runs": {key: _run(run, key.split("_")[0], cycle["conformal_time_per_log_radius"])
                 for key, run in cycle["runs"].items()},
        "history_selected_by_action": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
