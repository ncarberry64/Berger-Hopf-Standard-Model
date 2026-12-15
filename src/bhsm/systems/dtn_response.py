"""DTN pressure-path inverse and elastic arithmetic check. See docs/dtn_response.md."""
from math import isfinite

MU_OVER_K = 0.67171381472  # CODATA 2022, Bohr magneton in K/T
G = 2.26
FIELD = (0.78, 0.03)  # d(mu0 Hc2)/dP, T/kbar
CELL = (-0.038, 0.003)  # dc/dP at 1.8 K, angstrom/kbar


def required(field, cell, g=G):
    """Effective path slope in K/angstrom assuming fixed g and interchain exchange."""
    if not all(map(isfinite, (field, cell, g))) or g <= 0 or cell == 0:
        raise ValueError("positive g and nonzero spacing derivative required")
    return g*MU_OVER_K*field/cell


def forward(d, j, cell=CELL[0], g=G):
    """d and j denote derivatives of D/kB and Jc/kB along the pressure path."""
    return (d+4*j)/required(1, cell, g)


def elastic():
    """Apply Eq. S.21 as printed, keeping room-temperature and cold inputs separate."""
    xx, xy, xz, zz = 26.1, 15.3, 12.4, 14.2
    factor = (xx+xy)/(xx+xy-2*xz)
    young = zz-2*xz*xz/(xx+xy)
    return {
        "room_temperature_xx_xy_xz_zz_GPa": [xx, xy, xz, zz],
        "room_temperature_Ezz_GPa": round(young, 6),
        "printed_factor": 4.76, "factor_from_listed_values": round(factor, 6),
        "printed_hydrostatic_c_modulus_GPa": [23.1, 1.7],
        "printed_Ezz_GPa": [4.9, 0.4],
        "conditional_Ezz_GPa_fixed_factor": [round(t/factor, 6) for t in (23.1, 1.7)],
        "earlier_extrapolation_to_zero_K_GPa": [7.5, 0.7],
        "low_temperature_factor_known": False,
    }


def audit():
    field, df = FIELD
    cell, dc = CELL
    limits = [required(field+s*df, cell+t*dc) for s in (-1, 1) for t in (-1, 1)]

    def comparison(d, j):
        return {"D_and_Jc_slopes_K_per_angstrom": [d, j],
                "field_slope_T_per_kbar": round(forward(d, j), 6),
                "minus_measured_T_per_kbar": round(forward(d, j)-field, 6)}

    return {
        "scope": "DTN pressure path below instability, constant g and Ja",
        "source": "https://doi.org/10.1038/s41467-024-46527-x",
        "g": G, "mu_B_over_k_B_K_per_T": MU_OVER_K,
        "field_slope_T_per_kbar": list(FIELD), "cell_slope_angstrom_per_kbar": list(CELL),
        "D_plus_4Jc_K_per_kbar": round(G*MU_OVER_K*field, 6),
        "D_plus_4Jc_K_per_angstrom": round(required(field, cell), 6),
        "endpoint_sensitivity_K_per_angstrom": [round(f(limits), 6) for f in (min, max)],
        "prior_as_quoted_in_SI": comparison(0, -2.5),
        "pressure_model": comparison(-4.1, -6.5),
        "null_direction_D_Jc": [-4, 1], "elastic": elastic(),
        "individual_slopes_identified_by_Hc2": False,
        "elastic_factor_used_for_field_constraint": False,
        "independent_validation_of_pressure_fit": False,
        "single_electron_scale_identified": False, "physical_prediction": False,
    }
