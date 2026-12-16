"""Leading shift response of a specified signed, polarized charge distribution.

Natural units in the identities. CODATA 2022 is used only in a separate
ordinary Einstein-Maxwell scale comparison, never in the reference action.
"""
from math import isfinite

CODATA = "https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=45"
ALPHA = 7.2973525643e-3
ELECTRON_EV = 0.51099895069e6
PLANCK_EV = 1.220890e28
J_PER_EV = 1.602176634e-19
EPSILON_0 = 8.8541878188e-12


def require(condition, description):
    if not condition:
        raise ValueError(description)


def fmt(number):
    require(isfinite(number), "nonfinite result")
    return "0" if number == 0 else format(number, ".10g")


def vertical_work(energy, work):
    """Energy decomposition with work = h times the internal dilation force."""
    require(isfinite(energy) and isfinite(work) and energy >= abs(work),
            "vertical work exceeds electrostatic energy")
    return (energy+work)/2, (energy-work)/2


def sheet_moment(transverse_eV, normal_eV=0., *, orientation=1, advected=False):
    """Moment in Bohr magnetons, signed electron q = -e.

    The optional advective term requires a separately conserved coordinate
    current rho*v. It must not be assigned to a generic corrugated sheet.
    """
    require(transverse_eV >= 0 and normal_eV >= 0 and isfinite(transverse_eV+normal_eV),
            "electric energies must be finite and positive or zero")
    require(orientation in (-1, 0, 1), "signed Pauli polarization")
    effective = transverse_eV + (normal_eV/2 if advected else 0)
    return -orientation*(4*ELECTRON_EV/(ALPHA*PLANCK_EV**2))*effective


def audit(magnetic_cell):
    unit = abs(sheet_moment(1.))
    low, high = magnetic_cell["reported_peak_muB_per_cell"]
    spin = magnetic_cell["spin_only_scale_at_filling_three_muB"]
    require(low > spin and high >= low, "magnetic scale comparison")
    return {
        "status": "conditional weak shift with separate ordinary SI scale comparison",
        "source": CODATA, "electron_energy_source": "https://physics.nist.gov/cgi-bin/cuu/Value?mec2mev",
        "SI_scale": {"alpha": fmt(ALPHA), "electron_rest_eV": fmt(ELECTRON_EV),
                     "ordinary_Planck_energy_eV": fmt(PLANCK_EV),
                     "J_per_eV": fmt(J_PER_EV), "epsilon0_F_per_m": fmt(EPSILON_0)},
        "assumptions": [
            "flat local spin gradient, one common charge and polarization for all signed legs",
            "first order in the Einstein coefficient, no other leading momentum current",
            "coordinate current pinned for the stack, external support not derived",
            "finite patch with returning edge currents for the magnetic moment",
            "different magnetic sample, no independent transverse energy measurement",
        ],
        "electric_energy_bound_muB_per_eV": fmt(unit),
        "reference_source": magnetic_cell["source"],
        "reference_peak_muB_per_cell": [low, high],
        "minimum_nonspin_scale_muB_per_cell": low-spin,
        "formal_transverse_eV_needed_at_low_residual": fmt((low-spin)/unit),
        "inversion_status": "extrapolation of the coefficient outside the weak-field domain",
        "same_sample_prediction_muB": None, "relative_error": None,
        "material_polarization_derived": False, "steady_spinor_derived": False,
    }
