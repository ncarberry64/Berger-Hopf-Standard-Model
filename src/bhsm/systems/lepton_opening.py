"""Compare a free compact crossing, a continuum partial width and lepton readouts."""
from fractions import Fraction
from math import exp, isclose, log, pi, sqrt

from scipy.optimize import brentq

from .gap_metric import require
from .weak_rates import phase


def opening(r):
    """Dimensionless product B on the closed squared-mass-ratio interval."""
    require(0 <= r <= 1, "squared daughter to parent mass ratio")
    if r == 1:
        return 0.
    return (1+r)**2 * float(phase(Fraction(r))) / (1-r)**4


def invert_opening(b):
    """Invert the strictly decreasing product, including the two limiting values."""
    require(0 <= b <= 1, "opening product")
    return brentq(lambda r: opening(r)-b, 0., 1., xtol=1.e-20)


def crossing(r):
    """Absolute current fractions and ratio of the two matched finite harmonics."""
    require(0 < r < 1, "ordered positive masses")
    z_mu, z_e = (1-r)/(3+r), (1-r)/(1+3*r)
    return z_mu, z_e, z_e/z_mu


def _from_weak(weak):
    """Combine the two archived twelve-digit outputs before reading the other ratios."""
    data = weak["results"]
    channel = data["rates"]["channels"]["mu_e"]
    levels = data["levels"]["channels"]["mu_e"]
    require(data["matching"]["single"]["PL_pair_times_v2"] == "2"
            and data["levels"]["spin_sums_signs_in_order_pp_pm_mp_mm"] == [0, 8, 2, 0]
            and data["rates"]["total_width_derived"] is False
            and data["levels"]["continuous_decay_rate_inferred"] is False
            and weak["physical_prediction"] is False, "contact and free spectrum")
    width = float(channel["partial_width_over_M"])
    vr = float(levels["first_vR"])
    require(width > 0 and vr > 0, "partial width and crossing")
    product = 32*pi**3/27 * width * vr**4
    recovered = invert_opening(product)
    require(0 < recovered < 1, "nondegenerate archived ratio")
    strengths = levels["resonant_R_squared_times_spin_summed_matrix_element_squared"]
    plus, minus = float(strengths["+-"]), float(strengths["-+"])
    require(float(strengths["++"]) == float(strengths["--"]) == 0
            and plus > 4*minus > 0, "opposite-sign strengths")
    spin_ratio = plus/minus
    return product, recovered, spin_ratio


def audit(weak, muon):
    """Test agreement of three projections under common mass and charge assumptions."""
    product, recovered, spin_ratio = _from_weak(weak)
    require(muon["passed"] is True and muon["anomaly_input"] is False
            and muon["measured_lepton_mass_input_to_projection"] is False
            and muon["physical_anomaly"] is None, "conditional Operation Muon input")
    t = float(muon["family"]["log_mu_e"])
    orbit = exp(t)
    r = exp(-2*t)
    require(isclose(orbit, float(muon["family"]["mu_e"]), rel_tol=1.e-13)
            and isclose(r, float(Fraction(weak["results"]["rates"]["channels"]["mu_e"]["r"])),
                        rel_tol=2.e-11), "common tree ratios")
    predicted = opening(r)
    require(abs(product-predicted) < 1.e-11, "crossing and width disagree")
    zm, ze, harmonic = crossing(r)
    expected = (orbit+1/orbit)**2
    require(isclose(spin_ratio, expected, rel_tol=1.e-11), "crossing spin ratio")
    spin_orbit = (sqrt(spin_ratio)+sqrt(spin_ratio-4))/2
    coeff = muon["coefficients"]
    difference = float(coeff["C2_mu"])-float(coeff["C2_e"])
    require(isclose(difference, float(coeff["leading_charge_eliminated_difference"]),
                    rel_tol=1.e-13), "two-loop difference")
    # Logarithmic slope at this ordered branch, away from the nearly equal mass limit.
    fp = -8-12*r-24*r*log(r)+24*r*r-4*r**3
    slope = -2*r*(fp/float(phase(Fraction(r)))+2/(1+r)+4/(1-r))
    require(slope > 0, "positive slope in log mass ratio")

    def rounded(value):
        return float(format(value, ".12g"))

    return dict(
        status="conditional comparison across three separate limits",
        assumptions=["same retained charged masses with the historical charge anchor",
                     "lowest free round levels and massless neutrinos without medium work",
                     "flat tree partial width with common PL coefficient 2/v^2",
                     "common local field calibration for the soft orbital slopes",
                     "archived local lepton loops for the Pauli coefficient difference"],
        empirical_reference=None, relative_error=None,
        B_from_width_and_crossing=rounded(product), B_from_orbit_ratio=rounded(predicted),
        absolute_difference_below=1.e-11, d_log_B_d_log_orbit_ratio=rounded(slope),
        inverse_log_sensitivity=rounded(1/slope),
        orbital_slope_ratio_e_over_mu=rounded(orbit),
        orbital_ratio_from_rounded_weak_inputs=round(1/sqrt(recovered), 6),
        free_crossing=dict(abs_z_mu=rounded(zm), abs_z_e=rounded(ze),
                           abs_b_K_e_over_mu=rounded(harmonic), opposite_curl_signs=True,
                           strength_pm_over_mp=rounded(spin_ratio),
                           strength_ratio_relative_difference_below=1.e-11,
                           orbital_ratio_from_strengths=rounded(spin_orbit),
                           inverse_log_sensitivity=rounded((1+r)/(2*(1-r)))),
        archived_C2_mu_minus_e=rounded(difference),
        reverse_free_channel_open=False, electron_stability_proved=False,
        physical_lifetime=None, physical_anomaly=None, physical_prediction=False)
