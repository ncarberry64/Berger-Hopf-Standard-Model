"""Inverse constraints from bulk Fe49Rh51 phase transitions.

Numbers are traceable to the three sources in docs/material_strain.md.
The apparent jumps assume parallel shifts of the hysteresis branches relative
to coexistence. No microscopic length is fitted or inferred.
"""
from math import expm1, isfinite, log1p

# Stern-Taulats et al. arXiv:1405.7156v1, pp. 5-6. Units K/kbar, K/T.
PEAK_SLOPES = {"cooling": (6.4, -9.6), "heating": (5.4, -9.7)}
ENTROPY = 12.5  # J/(kg K), averaged, ambient-pressure and zero-field
ENTROPY_SPREAD = 1.0
# Same paper, Fig. 2. Temperature (K) at M = 45, 60, 75 emu/g. Read from
# vector strokes by linear interpolation. Columns are mu0 H = 1, 3, 5 T.
CROSSINGS = {
    "cooling": {45: (298.95, 279.57, 260.69), 60: (299.24, 280.11, 261.06),
                75: (299.53, 280.66, 261.36)},
    "heating": {45: (312.66, 293.57, 273.99), 60: (313.15, 293.97, 274.33),
                75: (313.69, 294.36, 274.60)},
}
# Gracia-Condal et al. Phys. Rev. Materials 2, 084413 (2018), p. 4.
COMPRESSION = (0.03, 0.01)  # K/MPa
FIELD = (-10.0, 0.4)  # K/T
PEAK_SHIFT = (3.1, 0.3)  # K for 100 MPa, shift of thermometric extrema
# J. Mater. Chem. C (2025), DOI 10.1039/D5TC00193E, abstract and Fig. 6.
VOLUME_JUMP = 0.008  # approximate fractional cell-volume increase
STRUCTURAL_TIME = (50, 6)  # s
PHASE_TIME = (50, 5)  # s


def apparent_jumps(pressure, field, entropy):
    """FM minus AFM, using positive pressure, b=mu0 H and mass-specific entropy."""
    if not all(map(isfinite, (pressure, field, entropy))) or min(pressure, -field, entropy) <= 0:
        raise ValueError("expected positive pressure slope and entropy, negative field slope")
    return {
        "specific_volume_m3_kg": entropy*pressure/1e8,
        "specific_moment_Am2_kg": -entropy*field,
        "offset_MPa_per_T": -100*field/pressure,
    }


def cubic_spacing(relative_volume):
    """Equal fractional spacing change on all three axes for a cubic cell."""
    if not isfinite(relative_volume) or relative_volume <= -1:
        raise ValueError("positive final cell volume required")
    return expm1(log1p(relative_volume)/3)


def _branch(name):
    pressure, field = PEAK_SLOPES[name]
    # Avoid extra precision from decimal input represented in binary.
    jumps = apparent_jumps(pressure, field, ENTROPY)
    threshold = CROSSINGS[name]
    one, three, five = threshold[60]
    slope = (five-one)/4
    sensitivity = [(r-l)/4 for l, _, r in threshold.values()]
    return {
        "pressure_K_per_kbar": pressure, "field_K_per_T": field,
        "apparent": {k: float(format(v, ".9g")) for k, v in jumps.items()},
        "field_crossing_60_emu_g_K_at_1_3_5_T": [one, three, five],
        "magnetometry_K_per_T": round(slope, 5),
        "slope_minus_calorimetry_K_per_T": round(slope-field, 5),
        "three_T_measured_minus_endpoint_interpolation_K": round(three-(one+five)/2, 5),
        "slope_range_45_60_75_emu_g_K_per_T": [round(x, 5) for x in (min(sensitivity), max(sensitivity))],
        "pure_dilation_100_MPa_axial_shift_K": round(pressure/3, 6),
    }


def audit():
    slope, spread = COMPRESSION
    shift, half_width = PEAK_SHIFT
    lattice, lattice_spread = STRUCTURAL_TIME
    fraction, fraction_spread = PHASE_TIME
    return {
        "scope": "collective Fe49Rh51 first-order transition, three distinct studies",
        "hydrostatic_and_field": {
            "source": "https://arxiv.org/pdf/1405.7156#page=6",
            "piece_relation": "separate cuts of one ingot for pressure and field calorimetry",
            "entropy_J_kg_K_and_reported_spread": [ENTROPY, ENTROPY_SPREAD],
            "apparent_jump_relative_entropy_sensitivity": ENTROPY_SPREAD/ENTROPY,
            **{name: _branch(name) for name in PEAK_SLOPES},
        },
        "uniaxial": {
            "source": "https://doi.org/10.1103/PhysRevMaterials.2.084413",
            "compression_K_per_MPa_and_reported_spread": list(COMPRESSION),
            "field_K_per_T_and_reported_spread": list(FIELD),
            "shift_100_MPa_K_and_propagated_slope_spread": [100*slope, 100*spread],
            "thermometric_extrema_shift_K_and_reported_spread": [shift, half_width],
            "thermal_extrema_minus_calorimetric_shift_K": round(shift-100*slope, 5),
            "local_field_offset_for_100_MPa_T": -100*slope/FIELD[0],
        },
        "neutron": {
            "source": "https://doi.org/10.1039/D5TC00193E",
            "approximate_delta_V_over_V": VOLUME_JUMP,
            "equivalent_cubic_delta_a_over_a": round(cubic_spacing(VOLUME_JUMP), 9),
            "hold_K": 333, "sampling_s": 12,
            "lattice_time_s_and_reported_spread": list(STRUCTURAL_TIME),
            "AFM_fraction_time_s_and_reported_spread": list(PHASE_TIME),
            "time_difference_s_endpoint_sensitivity": [
                (lattice-lattice_spread)-(fraction+fraction_spread),
                (lattice+lattice_spread)-(fraction-fraction_spread),
            ],
        },
        "hysteretic_peaks_establish_equilibrium": False,
        "smooth_magnetoelastic_derivative_recovered": False,
        "causal_order_identified": False, "single_electron_scale_identified": False,
        "physical_prediction": False,
    }
