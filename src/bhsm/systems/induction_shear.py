"""Early feedback through the invariant trace-free part of the parent metric.

Only terms linear in the Einstein coupling are compared. The two independent
controls disable the whole shape response or only its disturbance-dependent
part. See docs/induction_shear.md for the clocks, gauge and source conditions.
"""
from math import hypot, pi, sqrt

from .gap_metric import fmt, require
from .parent_dipole import scales


def shear(mu, s, driving_s=None):
    """Coefficients per gamma=kappa R/V at fixed comoving frame.

    s sets the actual charged launch. driving_s sets which launch drives the
    shear. Leaving it unset gives the responding case. Zero replays the
    undisturbed shape history for comparison.
    """
    if driving_s is None:
        driving_s = s
    require(mu > 0 and max(abs(s), abs(driving_s)) < 1, "interior preparation")
    _, b, omega = scales(mu)
    v2 = 2.5/hypot(2.5, mu)
    r = sqrt(1-s*s)
    lam = 1/(32*pi*pi)
    v = 4*lam*b*r/3
    # P_tf = -a (n n^T - I/3) in RV units. h2 = -a (n n^T - I/3)/2.
    a = 4*v2*(1-driving_s)
    d = 2*a/3
    # Fourth-order coefficients relative to the control with no tensor motion.
    direct = r*v*d*omega*b/24
    return {
        "invariant_pressure_strength": a,
        "axial_log_length_second_order": -a/3,
        "upper_spatial_eigenvalue_second_order": d,
        "charge_moment_fourth_order": r*d*b*(1+3*omega**2)/12,
        "relative_weight_fourth_order_direct": direct,
        "relative_weight_fourth_order_vector_potential": 2*direct,
        "relative_weight_fourth_order_total": 3*direct,
        "conformal_energy_work_second_order": -4*v2*(1-s)*a/3,
    }


def audit(induction, parent, finite):
    mu = float(induction["mu0"])
    require(induction["mu0"] == finite["results"]["screened"]["mu0"]
            and parent["results"]["antipodal"]["launch_momentum_density_zero"]
            and parent["results"]["antipodal"]["net_electric_charge"] == 0
            and induction["change_of_total_rotation_charges"] == [0]*6,
            "opposite-side initial conditions")
    base = shear(mu, 0)
    K = base["relative_weight_fourth_order_total"]
    require(K > 0 and base["axial_log_length_second_order"] < 0,
            "sign of shear and relative weight response")
    trials = {}
    for tag, s in (("negative", -mu/30), ("positive", mu/30)):
        live, replay = shear(mu, s), shear(mu, s, 0)
        delta = -K*s*(1-s*s)
        require(delta*s < 0 and abs(live["relative_weight_fourth_order_total"]
                                    -replay["relative_weight_fourth_order_total"]-delta) < 1.e-17,
                "matched disturbance sign")
        trials[tag] = {"s": fmt(s), "weight_feedback_fourth_order": fmt(delta)}
    return {
        "scope": "local shape response per unit positive gamma in the 4D Einstein comparison",
        "assumptions": ["same launch time, unit lapse and zero shift",
                        "no independent invariant tensor source, initial tensor shear and rate zero",
                        "Coulomb gauge in the fixed round frame, identical transverse initial data",
                        "linear order in geometry response, smooth conformal-time expansion"],
        "undisturbed_response_per_gamma": {k: fmt(v) for k, v in base.items()},
        "linear_weight_feedback_fourth_order_per_gamma": fmt(-K),
        "matched_disturbances_per_gamma": trials,
        "angular_charges_at_launch": [0]*6,
        "initial_relative_weight_feedback_is_restoring": True,
        "uniform_stability_established": False, "physical_parent_coupling_selected": False,
        "localized_electron_derived": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
