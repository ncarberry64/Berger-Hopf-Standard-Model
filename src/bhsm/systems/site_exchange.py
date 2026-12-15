"""Screen scalar distance laws against fitted Co dimer couplings on Cu2N.

Only magnitudes enter. Supplementary Table 1 and the main text attribute
different signs to the two equal-length examples. See docs/site_exchange.md.
"""
from fractions import Fraction as Q


TABLE = ("https://static-content.springer.com/esm/art%3A10.1038%2Fncomms10046/"
         "MediaObjects/41467_2015_BFncomms10046_MOESM1431_ESM.pdf")
# (nitrogen coordinate, vacancy coordinate) in surface cells, signed J in meV
# as printed in Supplementary Table 1. Keep precision for a last-digit check.
PRINTED = {
    "diagonal": (1, 1, "0.8"),
    "oblique": (Q(3, 2), Q(1, 2), "-0.35"),
    "vacancy": (0, 2, "-0.22"),
    "nitrogen": (2, 0, "-2.0"),
    "long_diagonal": (Q(3, 2), Q(3, 2), "0.12"),
}


def _squared(site):
    n, v, _ = PRINTED[site]
    return Q(n*n+v*v)


def _interval(site, rounding):
    """Printed magnitude with optional half-last-digit sensitivity allowance."""
    printed = PRINTED[site][2]
    value = abs(Q(printed))
    half = Q(1, 2*10**len(printed.split(".")[1])) if rounding else Q(0)
    return value-half, value+half


def equal_distance(large, small):
    """Sharp separate minimax errors of a common scalar for two magnitudes."""
    hi, lo = Q(large), Q(small)
    if not hi >= lo > 0:
        raise ValueError("ordered positive exchange magnitudes required")
    mean = (hi+lo)/2
    return {
        "ratio": hi/lo,
        "difference_meV": hi-lo,
        "absolute_minimax_common_meV": mean,
        "absolute_error_floor_meV": (hi-lo)/2,
        "relative_errors_at_absolute_optimum": ((hi-mean)/hi, (mean-lo)/lo),
        "relative_minimax_common_meV": 2*hi*lo/(hi+lo),
        "relative_error_floor": (hi-lo)/(hi+lo),
    }


def trace_test(rounding=False):
    """Necessary ratio bounds on either side of the trace zero at d=2L.

    Exclude the strong nitrogen-direction dimer. Allow an arbitrary common
    scale and width. Use the least adverse ratios in the sensitivity box.
    """
    A, B, C, D = "diagonal", "oblique", "vacancy", "long_diagonal"
    a, b, c, d = map(_squared, (A, B, C, D))
    if not 0 < a < b < c < d:
        raise ValueError("ordered positive squared lengths required")
    ra = _interval(B, rounding)[1]/_interval(A, rounding)[0]
    rc = _interval(C, rounding)[0]/_interval(D, rounding)[1]
    lower = (c-b)/(c-a)*((c+a)/(c+b))**4
    upper = (d/c)**3
    return {
        "B_over_A": ra, "B_over_A_lower_if_C_below_node": lower,
        "C_over_D": rc, "C_over_D_upper_if_C_at_or_above_node": upper,
        "both_branches_excluded": ra < lower and rc > upper,
        "relative_error_floor": max(Q(0), min((lower-ra)/(lower+ra), (rc-upper)/(rc+upper))),
    }


# Deliberately chosen after inspection, as non-identifiability witnesses only.
# beta = (cell / (2L))**2 and positive amplitude in meV.
WITNESSES = ((Q(8, 25), Q(15)), (Q(5, 2), Q(230)))
ALLOWANCE = Q(1, 10)


def example(beta, amplitude):
    """Magnitude-only trace template with the strongest bond excluded."""
    if beta <= 0 or amplitude <= 0:
        raise ValueError("positive scale ratio and amplitude required")
    rows = {}
    for site in ("diagonal", "oblique", "vacancy", "long_diagonal"):
        x = beta*_squared(site)
        if x == 1:
            raise ValueError("strain derivative undefined at a magnitude zero")
        observed = _interval(site, False)[0]
        value = amplitude*abs(1-x)/(1+x)**4
        slope = value*2*x*(5-3*x)/((1+x)*(x-1))
        rows[site] = {"template_meV": value, "change_per_unit_axial_strain_meV": slope,
                      "relative_error": abs(value-observed)/observed,
                      "residual_meV": value-observed}
    return {"beta": beta, "amplitude_meV": amplitude,
            "width_squared_in_cells": Q(1, 4)/beta, "rows": rows,
            "max_absolute_error_meV": max(abs(r["residual_meV"]) for r in rows.values())}


def _record(value):
    if isinstance(value, Q):
        return format(float(value), ".12g")
    if isinstance(value, dict):
        return {k: _record(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_record(v) for v in value]
    return value


def audit():
    """Report central values and display-rounding sensitivity, never fit the action."""
    if _squared("nitrogen") != _squared("vacancy"):
        raise ValueError("the diagnostic needs equal nominal distances")
    tests = {}
    for key, rounding in (("printed", False), ("display_sensitivity", True)):
        equal = equal_distance(_interval("nitrogen", rounding)[0], _interval("vacancy", rounding)[1])
        shape = trace_test(rounding)
        if not (equal["absolute_error_floor_meV"] > 0 and shape["both_branches_excluded"]):
            raise ValueError("recheck the material comparison")
        tests[key] = {"equal_length": equal, "trace_without_nitrogen_pair": shape}
    fits = [example(b, a) for b, a in WITNESSES]
    if (max(f["max_absolute_error_meV"] for f in fits) > ALLOWANCE or
            not (fits[0]["rows"]["vacancy"]["change_per_unit_axial_strain_meV"] > 0 >
                 fits[1]["rows"]["vacancy"]["change_per_unit_axial_strain_meV"])):
        raise ValueError("strain counterexamples lost")
    tests["illustrative_tolerance"] = {
        "absolute_allowance_per_value_meV": ALLOWANCE,
        "equal_length": equal_distance(_interval("nitrogen", False)[0]-ALLOWANCE,
                                       _interval("vacancy", False)[1]+ALLOWANCE),
        "examples_chosen_from_data_without_nitrogen_pair": fits,
        "conditions": "magnitude only, illustrative errors, amplitude and width fixed under strain",
    }
    return _record({
        "status": "conditional comparison with fitted exchange parameters",
        "reference": {"article": "https://doi.org/10.1038/ncomms10046",
                      "table": TABLE, "location": "Supplementary Table 1, p. 1, J column",
                      "table_pdf_sha256": "93874ba684c707d3fd1226f41b6857729b6709aa2cace5d80835e03c238e3e15",
                      "nominal_cell_angstrom": "3.6", "geometry": "Fig. 2e",
                      "use": "absolute values only, sign conflict with main text and Supplementary Fig. 1"},
        "rows": {name: {"N_v_cells": (str(n), str(v)), "squared_distance_cells": str(_squared(name)),
                        "signed_table_J_meV": j} for name, (n, v, j) in PRINTED.items()},
        "assumptions": [
            "ideal square site grid and one scalar magnitude per nominal separation",
            "second screen only: common amplitude times absolute held-field trace / 3, common L > 0",
            "display sensitivity uses half a last printed digit, not experimental uncertainty",
        ],
        **tests,
        "isolated_host_contribution_identified": False, "equilibrium_spacing_derived": False,
        "physical_exchange_law_derived": False, "physical_prediction": False,
    })
