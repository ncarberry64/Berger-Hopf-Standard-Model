"""Transport the archived family and Operation Muon results to the knot trial."""
from fractions import Fraction
from math import exp, isfinite, log, pi

from .gap_metric import fmt, require


def common_profile(mass, d, length_product, strength, dipole_ratio):
    """Compare profiles at D=d*m and m*R=length_product, strength=2*q^2/Z."""
    require(all(isfinite(x) and x > 0 for x in (mass, d, length_product, strength))
            and isfinite(dipole_ratio), "finite common profile")
    D, R = mass*d, length_product/mass
    return {"R": R, "gain": strength/(D*R), "moment_per_qs": dipole_ratio/D,
            "scaled_moment": 2*mass*dipole_ratio/D}


def moment_tensor(mu, symmetric_rate):
    """Integral X_i j_j in a flat patch. symmetric_rate is Qdot plus outward flux."""
    require(len(mu) == 3 and len(symmetric_rate) == 3 and
            all(len(row) == 3 for row in symmetric_rate), "three spatial components")
    x, y, z = mu
    axial = ((0, z, -y), (-z, 0, x), (y, -x, 0))
    require(all(symmetric_rate[i][j] == symmetric_rate[j][i]
                for i in range(3) for j in range(3)), "symmetric second moment rate")
    return [[axial[i][j]+symmetric_rate[i][j]/2 for j in range(3)] for i in range(3)]


def audit(families, shared, op, invariant, source):
    require(families["order"] == ["tau", "mu", "e"] and op["passed"]
            and not op["anomaly_input"] and not op["measured_lepton_mass_input_to_projection"]
            and op["physical_g_mu"] is None and op["physical_anomaly"] is None
            and not op["post_comparison"]["inputs_to_projection"], "conditional Operation Muon")
    frozen = op["family"]
    labels = [[r["k"], r["j"]] for r in families["slots"]]
    require(labels == frozen["slots"], "common family assignment")
    masses = [Fraction(1), Fraction(frozen["mu_tau"]), Fraction(frozen["e_tau"])]
    for row, mass in zip(families["slots"], masses):
        lo, hi = map(Fraction, row["tree_weight_relative_to_tau"])
        require(lo <= mass <= hi, "Operation Muon outside saved tree interval")
    require(abs(float(masses[1]/masses[2])-float(frozen["mu_e"])) < 1.e-12,
            "three ratios inconsistent")

    # Reuse a single trial. Only the scale of the coordinates changes.
    moment = next(float(r["dipole_over_qs_over_D"]) for r in source["controls"]
                  if float(r["gain"]) == .1 and float(r["core_over_R"]) == .5)
    rows = [common_profile(float(m), 2., 1., .2, moment) for m in masses]
    require(all(abs(r["gain"]-.1) < 1.e-14 and abs(r["scaled_moment"]-moment) < 1.e-14
                for r in rows), "mass scaling of the trial")
    mt, mm, me = [r["moment_per_qs"] for r in rows]
    require(abs(log(me/mt)-9*log(mm/mt)+54/pi) < 1.e-13, "reciprocal moment sum rule")

    # The previous calibrated comparison is used only after the tree identities.
    target = invariant["frozen_on_shell_reference_target"]
    needed = target["required_log_dressing_invariant"]
    require(target["reference_data_used_only_after_derivation"]
            and not target["target_inserted_into_action"]
            and abs(needed-float(op["post_comparison"]["R_ref"])) < 1.e-13,
            "independent reference records disagree")
    photon = float(op["matching"]["invariant_change"])
    require(photon < 0 < needed, "one photon and the reference have opposite shifts")

    coeff = op["coefficients"]
    contrast = float(coeff["C2_mu"])-float(coeff["C2_e"])
    require(abs(contrast-float(coeff["leading_charge_eliminated_difference"])) < 1.e-14,
            "charge-eliminated contrast")
    weights = op["integrals"]
    slope = 8*Fraction(weights["D_mu_e"])-Fraction(weights["D_mu_tau"])
    lo, hi = map(Fraction, shared["mass_magnetic"]["muon_C2_row_bounds"][1])
    require(lo < slope < hi and shared["mass_magnetic"]["d_R"] == [216, 0],
            "shape derivative outside the earlier interval")
    return {
        "scope": "one scaled magnetic trial per retained slot, independent local Pauli comparison",
        "order": families["order"], "k_j": labels,
        "controls": {"D_over_tree_mass": "2", "mass_times_R": "1", "two_q_squared_over_Z": "0.2",
                     "core_fraction": "0.5", "upper_normalized_only": True},
        "scaled_trials": [{k: fmt(v) for k, v in r.items()} for r in rows],
        "radius_e_over_mu_and_moment_e_over_mu": fmt(me/mm),
        "common_profile_scaled_moment_difference_mu_minus_e": "0",
        "effective_length_product_relative_to_tree_for_common_gain": fmt(exp(-needed)),
        "external_log_mass_comparison": fmt(needed),
        "one_photon_log_shift": fmt(photon),
        "remaining_log_difference_if_one_photon_included": fmt(needed-photon),
        "C2_mu_minus_e_local": fmt(contrast),
        "isolated_contrast_times_alpha_over_pi_squared": fmt(contrast*float(op["alpha_over_pi"])**2),
        "C2_mu_slope_fixed_mass_invariant": fmt(float(slope)),
        "flat_closed_first_moments_for_axial_unit_dipole": moment_tensor([0, 0, 1], [[0]*3]*3),
        "absolute_radius": None, "physical_mass_ratios": None, "physical_anomaly": None,
        "physical_g_mu": None, "family_selection_derived": False,
    }
