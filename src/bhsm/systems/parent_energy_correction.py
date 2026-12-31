"""Test a common signed energy correction. No target values enter a parent state."""
from fractions import Fraction as Q

from .gap_metric import require
from .parent_energy_cycle import number

NAMES = ("e", "mu", "tau")


def requirements(tree, reference):
    """Use only scale-free ratios, with the tau pinned as a common unit."""
    a, b = Q(tree["e_tau"]), Q(tree["mu_tau"])
    e, mu = Q(reference["e_tau"]), Q(reference["mu_tau"])
    de, dm = a-e, b-mu
    require(0 < e < mu < 1 and 0 < de < dm and 0 < a < b < 1,
            "held-out absolute corrections")
    # If both relative errors are at most epsilon, delta_observed <= eps*(e+mu).
    floor = (dm-de)/(e+mu)
    positive_only = dm/mu
    require(0 < floor < positive_only and dm/de > 62, "opposite ordering")
    return dict(e_reduction=number(de), mu_reduction=number(dm),
                required_mu_over_e_reduction=number(dm/de),
                mu_minus_e_reduction=number(dm-de), common_signed_minimax_floor=number(floor),
                mu_relative_error_floor_if_e_matched=number((dm-de)/mu),
                positive_gain_mu_relative_floor=number(positive_only),
                required_mu_e_ratio_factor=number(mu*a/(e*b)),
                tau_normalized_factors=[number(e/a), number(mu/b), 1.])


def shape(energy, family):
    """Signed relative change under an arbitrary common gain, after tau normalization."""
    a, b = float(family["e_tau"]), float(family["mu_tau"])
    e, mu, tau = (energy[k] for k in NAMES)
    diff_e, diff_mu = e-a*tau, mu-b*tau
    require(diff_e >= diff_mu > 0., "common correction moves the lighter slot further")
    return dict(e_shape=number(diff_e), mu_shape=number(diff_mu),
                mu_over_e_reduction=number(diff_mu/diff_e))


def audit(muon, supply, cycles, stationary):
    """Resolve the correction ordering before reading empirical comparisons."""
    family = muon["family"]
    effects = {}
    for label, cases in supply["cases"].items():
        for control, case in cases.items():
            energies = {k: case["branches"][k]["excess"] for k in NAMES}
            effects[label+"_"+control] = shape(energies, family)
    for case in cycles["cases"]:
        energies = {k: case["branches"][k]["excess"] for k in NAMES}
        effects["action_"+str(case["action"])] = shape(energies, family)
    energy = {k: stationary["cases"][k]["total"]-stationary["empty"]["total"] for k in NAMES}
    effects["stationary_contact"] = shape(energy, family)
    # Also test only the readjusted environmental contribution, excluding the bare pair.
    parent = {k: stationary["cases"][k]["parent_with_coupling"] for k in NAMES}
    effects["stationary_environment_only"] = shape(parent, family)
    demand = requirements(family, muon["post_comparison"])
    return dict(status="conditional exclusion of a common signed correction",
                assumptions=["one common tree multiplier and one signed response multiplier",
                             "positive tau denominator, no independent additive mass offset",
                             "each motion and its reference are a separate test"],
                before_comparison=effects, after_comparison=demand,
                empirical_reference="archived Operation Muon post-comparison ratios",
                relative_error=None, error_floor=demand["common_signed_minimax_floor"],
                pole_normalization_derived=False, physical_prediction=False)
