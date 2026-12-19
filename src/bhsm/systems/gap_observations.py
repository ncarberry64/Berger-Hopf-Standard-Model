"""Reversible response tests for a gapped magnetic branch and a separate pressure scan."""
from math import isfinite

from .graphene_registry import BOHR, check, fmt
from .spin_spacing import PLANCK

CHARGE_C = 1.602176634e-19  # positive elementary charge, exact SI
KB = 1.380649e-23  # J/K, exact SI
FLUX_WB = PLANCK / CHARGE_C  # h/e in a Chern insulator
MEV_J = CHARGE_C * 1e-3
GAP_MEV = 2.5  # Tschirhart et al., p. 4, transport gap used as the energy window
REFERENCE_MUB = 1.4  # their rounded conversion
PROXY_MUB = 3.0  # approximate scale marked as greater than or about 3, not a bound
HALL_FIT_K = (26, 4)  # Serlin et al., Fig. 2D
PRESSURES_GPA = (.01, .40, .68)  # Inbar et al., Fig. 4
REDUCTION = .17  # approximate relative M-point bandwidth loss at the last pressure


def sheet_change_nA(chern, delta_mu_meV):
    """Signed change of moment per area in the ideal common gap, not lead current."""
    check(type(chern) is int and isfinite(delta_mu_meV), "integer C and finite energy required")
    return chern * delta_mu_meV * MEV_J / FLUX_WB * 1e9


def window_test(chern, start, end, pair):
    """Compare fixed chemical potentials with moving edges for affine edge motion in meV.

    A constant-C insulating branch throughout the interpolation is an assumption.
    With affine edges the endpoint check guarantees a common open energy interval.
    """
    a, b = pair
    check(all(isfinite(x) for p in (start, end, pair) for x in p), "finite endpoints required")
    check(all(lo < a < b < hi for lo, hi in (start, end)), "pair must stay strictly inside gap")
    widths = [hi-lo for lo, hi in (start, end)]
    full = [sheet_change_nA(chern, w) for w in widths]
    return {
        "fixed_pair_change_nA_at_either_spacing": fmt(sheet_change_nA(chern, b-a)),
        "edge_to_edge_changes_nA": list(map(fmt, full)),
        "difference_from_moving_edges_nA": fmt(sheet_change_nA(chern, widths[1]-widths[0])),
    }


def magnetic_gap(cell):
    """New gap comparison using the saved device area. No peak moment fit."""
    check(cell["source"] == "https://arxiv.org/pdf/2006.08053#page=2"
          and cell["area_nm2"] == 130 and cell["nominal_filling"] == "3.068",
          "saved magnetic device required")
    area = cell["area_nm2"] * 1e-18
    jump = sheet_change_nA(1, GAP_MEV)
    moment = jump * 1e-9 * area / BOHR
    hall, spread = HALL_FIT_K
    return {
        "sources": ["https://arxiv.org/pdf/2006.08053#page=4",
                    "https://arxiv.org/pdf/1907.00261#page=3"],
        "status": "conditional conversion for C=+1, finite-temperature proxy comparison",
        "area_nm2": cell["area_nm2"], "gap_meV_as_used_by_magnetometry_paper": GAP_MEV,
        "figure_2_gate_scan": {"temperature_K": 2.2, "field_mT": 44},
        "Hall_activation_fit_K_and_spread": list(HALL_FIT_K),
        "Hall_activation_endpoint_range_meV": [fmt(t*KB/MEV_J) for t in (hall-spread, hall+spread)],
        "equivalent_sheet_change_nA": fmt(jump),
        "calculated_change_muB_per_cell": fmt(moment),
        "paper_rounded_calculation_muB_per_cell": REFERENCE_MUB,
        "relative_error_to_rounded_calculation": fmt(abs(moment/REFERENCE_MUB-1)),
        "indirect_linecut_proxy": {
            "rough_scale_muB_per_cell": PROXY_MUB,
            "fractional_shortfall_to_scale": fmt(1-moment/PROXY_MUB),
            "required_ideal_gap_for_that_scale_meV": fmt(GAP_MEV*PROXY_MUB/moment),
            "status": "proxy reported as roughly 3 or more, no direct moment error bound",
        },
        "measured_edge_current_nA": None, "relative_error_to_measured_current": None,
    }


def pressure_scan():
    """Endpoint estimate from reported bandwidth loss in a different device."""
    span = PRESSURES_GPA[-1] - PRESSURES_GPA[0]
    return {
        "source": "https://arxiv.org/pdf/2208.05492#page=9",
        "status": "reversible applied load, normalized secant assuming first pressure as baseline",
        "sample_twist_deg": 2.7, "temperature_K": 300,
        "pressure_frames_GPa": list(PRESSURES_GPA), "reported_approx_M_width_loss": REDUCTION,
        "normalized_width_secant_per_GPa": fmt(-REDUCTION/span),
        "remote_bands_move_away_from_zero_bias": True,
        "one_positive_scale_about_zero_matches_both_trends": False,
        "calculated_BHSM_width_loss": None, "relative_error": None,
    }


def audit(magnetic_cell):
    """Combine independent checks without transferring a pressure coefficient."""
    start, end, pair = (-1, 1), (-1, 2), (-.5, .5)
    return {
        "assumptions": [
            "fixed projected area, reversible branch and common chemical-potential reference",
            "zero-temperature insulating limit with unchanged signed integer Chern number",
            "magnetic device and pressure device distinct, no joint calibration",
        ],
        "constants_SI": {"e_C": CHARGE_C, "h_J_s": PLANCK, "k_B_J_per_K": KB,
                         "mu_B_J_per_T": BOHR, "h_over_e_Wb": fmt(FLUX_WB)},
        "streda": {
            "status": "conditional identity for per-area grand potential",
            "slope_nA_per_meV_for_C_plus_one": fmt(sheet_change_nA(1, 1)),
            "mu_derivative_of_field_pressure_slope_inside_gap": 0,
            "field_pressure_slope_itself_known": False,
            "illustration": {"status": "synthetic affine gap endpoints, C=+1",
                             "initial_edges_meV": list(start), "final_edges_meV": list(end),
                             "fixed_pair_meV": list(pair), **window_test(1, start, end, pair)},
        },
        "magnetic_gap": magnetic_gap(magnetic_cell),
        "pressure_scan": pressure_scan(),
        "simultaneous_moment_current_and_pressure_measured": False,
        "physical_prediction": False,
    }
