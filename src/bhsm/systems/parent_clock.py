"""Round moving cap lapse test and reach of the archived nonround sample.

See docs/parent_clock.md. Energies in the local test are per cap. The bounds
on extra positive bulk energy assume homogeneous lapse and the continuum
action, without any identification of bulk and intrinsic trace energies.
"""
from fractions import Fraction as Q
from math import exp, isclose, isfinite, log, pi

from scipy.interpolate import PchipInterpolator

from .gap_metric import require


ORBIT = (2*pi**2)**2
PROBE = (Q(5, 64), Q(32, 64), Q(27, 64))


def _moment(k, localized):
    """Integral of P cos(4k chi), or pi^2 times its localized counterpart."""
    def primitive(m):
        if not localized:
            return 1/m
        return (2/m**3 - 1/(m-1)**2 + 1/(m+1)**2
                - (2/m - 1/(m-2) - 1/(m+2))/4)

    return sum(c*primitive(m+s*k) for s in (-1, 1)
               for c, m in ((3, Q(1, 2)), (-1, Q(3, 2))))/256


def _project(localized):
    return sum(c*_moment(k, localized) for k, c in enumerate(PROBE, 1))


def _lapse_test():
    weighted = _project(True)
    fraction = weighted/_moment(0, True)
    require(sum(c*(-1)**k for k, c in enumerate(PROBE, 1)) == 0
            and _project(False) == 0 and weighted > 0, "local lapse witness")
    # Degree 191 is integrated exactly. The analytic continuation estimate
    # applies to the exact GL96 rule, not the floating point implementation.
    error = (pi/2)*2*exp(90)*4.**(-192)/(1-1/4)
    require(error < 1.e-70 and float(weighted)/pi**2 > .002,
            "GL96 moment sign margin")
    return {
        "log_lapse_cosine_coefficients": list(map(str, PROBE)),
        "median_value": "0",
        "volume_moment": "0",
        "localized_moment_times_pi_squared": str(weighted),
        "fraction_of_localized_lapse_energy": str(fraction),
        "positive_bulk_energy_fraction_floor": str(4*fraction/3),
        "fixed_shape_shear_can_balance_two_distinct_radii": False,
        "GL96_exact_rule_moment_error_below": 1.e-70,
        "GL96_moving_zero_shift_exclusion_up_to_cap_radius": 100,
        "constant_lapse_continuum_round_constraint_satisfied": False,
    }


def positive_floor(radius):
    """Minimum orbit-integrated positive bulk energy over both reflected halves."""
    return 8*ORBIT*float(_project(True))*(3.5*radius**5+2401/(8*radius))/(3*pi**2)


def _station(radius, factor):
    """r is the cap radius in parent units, R4=r/2 in the round comparison."""
    r = radius
    require(0 < r <= 100 and factor >= 1, "comparison outside the moving GL96 radius test")
    inertia_factor = 1+343/r**6
    inertia = r**7*inertia_factor*float(_moment(0, True))/pi**2
    eta = 7/(2*r**2)+2401/(8*r**8)
    fr = inertia_factor/(8*ORBIT**2*inertia**2)
    moment = r**7*float(_project(True))/pi**2
    # The eta term alone gives a lower bound even when the full reflected
    # join uses one common FR inertia instead of independent cap inertias.
    floor = 4*moment*eta/3
    # Separately grant exact launch cancellation by a frozen TT profile.
    # The r^-14 decay then removes at most q^-6 of the later eta moment.
    remainder = 1-factor**-6
    return {
        "cap_radius": r,
        "retained_cap_lapse_variation": -moment*(eta+fr),
        "extra_positive_bulk_floor_normalized_per_cap": floor,
        "extra_positive_bulk_floor_orbit_integrated_per_cap": ORBIT*floor,
        "eta_fraction_still_required_after_launch_tuned_frozen_shear": remainder,
    }


def _sample(cycle, scale):
    rows = cycle["cycle_sample_rows"]
    require([r["provenance"] for r in rows] == ["reset"]+4*["controlled"]+["event_limit"]
            and cycle["fermion_Floquet_operator"]["Floquet_mass_eigenvalues"] == [0]*3,
            "archived symmetric child branch")
    times = [float(row["time"]) for row in rows]
    radii = [float(row["R4"]) for row in rows]
    require(times[0] == 0 and all(a < b for a, b in zip(times, times[1:]))
            and all(isfinite(t) for t in times+radii)
            and radii[0] > 0 and radii[-1] == radii[-2]
            and all(a <= b for a, b in zip(radii, radii[1:])), "controlled sample and extension")
    # The archived scale integrates a monotone interpolant of log R4.
    curve = PchipInterpolator(times, list(map(log, radii)))
    mean = exp(float(curve.integrate(0, times[-1]))/times[-1])
    saved = scale["cycle_matching_scale"]["cycle_log_mean_R4_in_ell_kappa"]
    require(isclose(mean, saved, rel_tol=1.e-11), "cycle log mean and sample disagree")
    return {
        "reset_R4": radii[0],
        "last_controlled_R4": radii[-2],
        "last_controlled_coordinate_time": times[-2],
        "extended_coordinate_time": times[-1],
        "archived_log_mean_R4": saved,
        "interpolated_radius_factor": radii[-1]/radii[0],
        "massive_passage_state": False,
        "continuous_solution_certified": False,
    }


def audit(passage, cycle, scale):
    """Consume the full passage, v15.86 sample and v15.89 matching artifacts."""
    sample = _sample(cycle, scale)
    geometry = passage["results"]["geometry"]
    lo, hi = map(Q, geometry["reference_vR"])
    require(geometry["alpha_over_kappa1_R6_pi_squared"] == 128, "round fiber coefficient")
    runs = {}
    for key, run in passage["results"]["cycle"]["runs"].items():
        start = float(run["no_pause_path"]["launch"]["vR"])
        initial = float(key.split("_")[1])
        require(lo < start < hi and initial > 0 and isclose(
            float(run["initial_alpha"]), 128*pi**2*initial**6, rel_tol=1.e-12),
            "saved round launch control")
        ratios = {label: float(row[0])/start for label, row in run["stations_A_and_hold"].items()}
        turn = float(run["turn_vR"])/start
        require(1 < ratios["field"] < min(v for k, v in ratios.items() if k != "field")
                and max(ratios.values()) < turn, "saved match order")
        ratios.update(launch=1., turn=turn)
        # Dimensionless excursions only. The two preparations are different.
        runs[key] = {
            "first_match_radius_factor": ratios["field"],
            "first_match_factor_divided_by_sample_span":
                ratios["field"]/sample["interpolated_radius_factor"],
            "sample_excursion_reaches_first_at_fixed_v":
                sample["interpolated_radius_factor"] >= ratios["field"],
            "round_station_tests": {k: _station(2*initial*q, q) for k, q in ratios.items()},
        }
    require(set(runs) == {"mu_1", "mu_0.1", "tau_1", "tau_0.1"}, "saved passage controls")
    return {
        "scope": "retained moving round lapse constraint and archived nonround radius comparison",
        "assumptions": [
            "identity profile, pure scale velocity, zero shift, no extra bulk momentum or energy",
            "median sources depend on the value of the lapse there",
            "positive correction floors use uniform lapse and the continuum eta contribution only",
            "separate frozen shear test assumes squared profile scaling as cap radius^-14",
            "nonround sample compared by fractional excursion only, with fixed v in passage",
        ],
        "local_constraint": _lapse_test(),
        "nonround_sample": sample,
        "runs": runs,
        "physical_prediction": False,
        "empirical_reference": None,
        "relative_error": None,
    }
