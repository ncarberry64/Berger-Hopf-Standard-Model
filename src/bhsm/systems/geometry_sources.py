"""Which parts of a stationary shift response can the saved sources supply?

The polynomial comparison is exact at first order in the shift on round S3.
It prescribes densities, not a new solution for a localized charged spinor.
"""
from fractions import Fraction as Q

import mpmath as mp
import sympy as sp

from .phase_bounds import check, val


D = sp.Symbol("D", real=True)
POYNTING = sp.Symbol("h", real=True)
W = 1-D**2
C2, S2 = (1+D)/2, (1-D)/2


def primitive(p):
    """Primitive of a polynomial vanishing at D=-1."""
    a = sp.Poly(sp.cancel(p), D).integrate().as_expr()
    return sp.expand(a-a.subs(D, -1))


def mean(p):
    """Round volume average of an angle-independent scalar."""
    return sp.factor(primitive(p).subs(D, 1)/2)


def profile_response(imbalance, h=POYNTING):
    """Linear shift response at fixed Eulerian current, in stripped units.

    The packet imbalance d=f_plus-f_minus must have zero mean. Smooth positive
    amplitudes require abs(d)<2, a separate condition to check before use.
    h=q*B0*R**2/(2*s) includes mechanical and electromagnetic momenta together.
    """
    d = sp.Poly(imbalance, D, domain="QQ").as_expr()
    check(mean(d) == 0, "unbalanced charge")
    A = primitive(d)
    # After one integration, the spin gradient and field momentum remove
    # the apparent obstruction in the opposite Hopf rotation. A vanishes
    # at both poles and the resulting shift derivatives are polynomials.
    u = sp.cancel((A-W*d/2-h*(1+D)*A)/(2*W*(1+D)))
    v = sp.cancel((-A-W*d/2+h*(1-D)*A)/(2*W*(1-D)))
    # Curl in the orientation of the stored Hopf radiation example.
    alpha = sp.cancel(-primitive(A*v)/(4*C2))
    tmp = primitive(A*u)
    beta = sp.cancel((tmp-tmp.subs(D, 1))/(4*S2))
    projection = mean(C2*alpha-S2*beta)
    norm = mean(sp.cancel(A**2/W))
    variance = mean(d*d)
    # Maxwell's second time derivative at the initial slice, without
    # assuming that the Cauchy spinors remain stationary.
    dd_alpha = 4*sp.diff(S2*A*v, D)
    dd_beta = -4*sp.diff(C2*A*u, D)
    dd_projection = mean(C2*dd_alpha-S2*dd_beta)
    check(sp.cancel(C2*u-S2*v-(1-h)*A/(2*W)) == 0 and
          sp.expand(dd_projection-4*projection) == 0 and
          sp.expand(projection-(1-h)*norm/4) == 0 and 0 <= 2*norm <= variance,
          "shift and electric energy identity")
    return {"electric": A, "shift_derivatives": (u, v), "magnetic": (alpha, beta),
            "projection": projection, "initial_acceleration": (dd_alpha, dd_beta),
            "initial_acceleration_projection": dd_projection, "inverse_norm": norm, "variance": variance}


def source_readings(electron, coupled, distribution):
    """Separate the electron and the deficit at fixed polarization.

    Use the actual gauge derivatives to recover the projected current, then
    split matter stress and axial momentum. No orbital evolution is run.
    """
    e = electron["results"]
    saved = e["electron"]
    launch = coupled["results"]["parent"]["responding"]["initial"]
    run = distribution["results"]["reciprocal"]["evolution"]
    end = run["modes"]["9"]["final"]
    row = saved["static_relative_equilibrium"]
    q = val(e["surface"]["charged_leg_structural_charge"])
    z0, r = val(launch["state_12"]), val(launch["C"])
    z = val(row["electron_z"])
    check(q == -1 and 0 < z0 < 1 and 0 < z < 1 and launch["C"] == launch["A"]
          and val(launch["tube_negative_charge"]) == -val(launch["tube_reference_deficit_charge"])
          and val(launch["w"]) == val(launch["b"]) == 0
          and saved["fixed_material_and_round_geometry"] and not saved["gravity_solved"]
          and run["reciprocal_density"] and not run["physical_parent_equations_solved"],
          "changed source comparison")
    j0 = 2*q*sum(val(launch[f"state_{k}"]) for k in (6, 9, 12))
    check(abs(j0-val(run["initial"]["electric_current"])) < Q("1e-18"),
          "launch current mismatch")
    w, b = val(row["projected_weak"]), val(row["projected_hypercharge"])
    d3, dy = val(row["weak_derivative"]), val(row["hypercharge_derivative"])
    j = -r*(d3+dy)
    check(max(abs(j-2*q*z), abs(j-val(row["electric_current"]))) < Q("1e-15"),
          "projected electron current")
    p_dirac = -(w-b)*z/(2*r)
    p_scalar = -(w-b)*(-z)/(2*r)
    gradient_twice = (w-b)*(d3-z/(2*r))
    difference = z*(w+3*b)/(2*r)+gradient_twice
    pt = (val(row["pressure_trace"])-difference)/3
    pl = pt+difference
    # 'charge' in this record is twice weak T3. 'momentum' is intrinsic matter only.
    weak = val(end["charge"])
    axial = -(val(end["w"])-val(end["b"]))*weak/(2*val(end["C"]))
    check(abs(axial-val(end["momentum"])) < Q("1e-54") and
          abs(val(end["Pl"])-val(end["Pt"])-val(end["pressure_difference"])) < Q("1e-18"),
          "distributed endpoint projection")
    check(p_dirac == -p_scalar != 0 and pl != pt and
          val(saved["externally_held_zero"]["intrinsic_current"]) == 0,
          "shift momentum and diagonal stress")

    def display(values):
        with mp.workdps(40):
            return {k: mp.nstr(mp.mpf(x.numerator)/x.denominator, 16) for k, x in values.items()}

    return {
        "round_electron_at_launch": {
            "positive_leg": {"structural_charge": "-1", "hopf_rotation": "1",
                             "spin_term_of_hopf_rotation": "1/2", **display({"current": q*z0})},
            "reference_deficit": {"structural_charge": "1", "hopf_rotation": "-1",
                                  "spin_term_of_hopf_rotation": "-1/2", **display({"current": q*z0})},
            "relative_charge_density": "0", "relative_momentum_density": "0",
            **display({"relative_current": 2*q*z0}),
        },
        "electron_relative_equilibrium": {
            **display({"current_from_common_connection": j, "dirac_axial_momentum": p_dirac,
                       "scalar_axial_momentum": p_scalar, "combined_axial_momentum": p_dirac+p_scalar,
                       "integrated_matter_Pt": pt, "integrated_matter_Pl": pl,
                       "matter_Pl_minus_Pt": difference}),
            "local_parent_shift_source_reconstructed": False,
        },
        "three_family_endpoint": display({
            "twice_weak_charge_defect": weak, "projected_matter_momentum_defect": axial,
            "pressure_difference": val(end["pressure_difference"]),
            "electric_energy": val(end["electric"]), "current": val(end["electric_current"]),
        }),
    }


def audit(electron, coupled, distribution):
    readings = source_readings(electron, coupled, distribution)
    ref = coupled["results"]["parent"]["responding"]["initial"]
    check("dimensionless kappa=8, zero cosmological term, expanding branch"
          in coupled["results"]["local"]["assumptions"], "Einstein comparison scale")
    zero = profile_response(0)
    witness = profile_response(D, 0)
    check(zero["projection"] == 0 and witness["projection"] == sp.Rational(1, 24)
          and witness["inverse_norm"]*2 == witness["variance"], "packet control")
    kinetic = coupled["results"]["local"]["kinetic_weights_at_unit_multiplier"]
    check(kinetic == [6, 10], "changed local field scale")
    with mp.workdps(40):
        r, z = mp.mpf(ref["C"]), mp.mpf(ref["state_12"])
        h = z/(4*mp.pi**2*sum(kinetic))
        ratio = 8*(1-h)/(48*mp.pi**2*z*r*r)
        return {
            "scope": "saved projected sources and separate round S3 packet tests",
            "assumptions": [
                "stationary metric test at first order in shift, fixed spatial metric and unit lapse",
                "smooth positive and reference densities add to two in normalized volume",
                "local U(1) Cauchy spinors, direct field along the positive curl axis",
                "normal-observer current held fixed only for the stationary magnetic comparison",
                "no full metric, spinor or material equilibrium",
            ],
            **readings,
            "conditional_compact_shift": {
                "test_profile_difference": "D", "coordinate": "D=cos(2r_angle)",
                "coincident_profiles_projection": str(zero["projection"]),
                "zero_current_initial_data": {
                    "z": "0", "structural_charge": "-1", "spin_orientation": 1,
                    "initial_B": "0", "initial_B_rate": "0",
                    "B_acceleration_projection_in_units_kappa_over_ZV_squared":
                        str(-witness["initial_acceleration_projection"]),
                    "stationary_shift_B_projection_in_units_kappa_R_squared_over_ZV_squared":
                        str(-witness["projection"]),
                },
                "separate_launch_scale_comparison": {
                    "dimensionless_kappa": "8", "radius": ref["C"], "positive_leg_z": ref["state_12"],
                    "local_field_scale": sum(kinetic), "h": mp.nstr(h, 16),
                    "stationary_shift_to_direct_ratio": mp.nstr(ratio, 16),
                    "absolute_ratio_upper_bound_in_this_class": mp.nstr(12*ratio, 16),
                },
                "selected_by_saved_data": False, "other_metric_terms_included": False,
            },
            "intrinsic_moment_derived": False, "physical_prediction": False,
            "empirical_reference": None, "relative_error": None,
        }
