"""Persistent common electric contact, with tangential slip and a responding footprint."""
from math import atan, isfinite, log1p, pi, sqrt

from .gap_metric import fmt, require
from .knot_stability import lift_cost


def electric(R, L, slip, strength, dimension):
    """Full electrostatic energy, including each self term once. Normal gap is always zero."""
    require(all(isfinite(v) and v > 0 for v in (R, L, strength))
            and isfinite(slip) and dimension in (2, 3), "invalid contact")
    s = R+L
    if dimension == 2:
        K = strength/(4*pi)
        interaction = 1/sqrt(s*s+slip*slip)
    else:
        K = strength/(2*pi*pi)
        interaction = atan(slip/s)/slip if slip else 1/s
    return K*(1/(4*R)+1/(4*L)-interaction)


def surface_kernel(R, L, strength):
    """For a literal 2D sheet in 3D, use only Maxwell energy and tangential variations."""
    require(all(isfinite(x) and x > 0 for x in (R, L, strength)), "positive widths and strength")
    K = strength/(4*pi)
    return {"tangential_stiffness": K/(R+L)**3,
            "width_force_on_occupied": K*(1/(4*R**2)-1/(R+L)**2),
            "width_force_on_environment": K*(1/(4*L**2)-1/(R+L)**2)}


def supported(mass, L, strength, cost):
    """A 3D spatial chart of the EM surface. Relative displacement stays tangential."""
    require(all(isfinite(x) and x > 0 for x in (mass, L, strength, cost)), "positive controls")
    K = strength/(2*pi*pi)

    def root(r):
        return K*mass*r*((r/(r+L))**2-.25)-cost

    lo, hi = L, max(4*L, 4*cost/(K*mass))
    require(root(lo) < 0 < root(hi), "missing bracket")
    for _ in range(80):
        mid = (lo+hi)/2
        if root(mid) > 0:
            hi = mid
        else:
            lo = mid
    R = (lo+hi)/2
    t = R/(R+L)
    kinetic = cost/(2*mass*R*R)
    electrostatic = electric(R, L, 0., strength, 3)
    # Subtract only the energy of this same unperturbed support at its fixed width.
    relative = kinetic+K*(.25/R-1/(R+L))
    tangent = 2*K/(3*(R+L)**3)
    radial = K*(3*t*t-2*t**3-.25)/R**3
    opening = K*(.25/L**2-1/(R+L)**2)
    dilation = -2*kinetic-electrostatic
    require(abs(root(R)) < 1.e-12*cost and t > .5 and relative < 0 and opening > 0
            and radial > 0 and abs(dilation+L*opening) < 1.e-12*abs(dilation),
            "conditional contact balance")
    return {"R": R, "R_over_L": R/L, "mass_times_R": mass*R, "binding_over_mass": -relative/mass,
            "slip_stiffness_over_mass_cubed": tangent/mass**3,
            "width_stiffness_over_mass_cubed": radial/mass**3,
            "required_inward_force_times_L_squared": opening*L**2,
            "joint_log_dilation_derivative_times_L": dilation*L,
            "slip": 0, "normal_gap": 0}


def audit(op, prior, separate_stability):
    """Use the same support width for all three without adjusting it to any target mass."""
    masses = [1., float(op["family"]["mu_tau"]), float(op["family"]["e_tau"])]
    name = "structural_unit_charge_Z16"
    A = float(prior["results"]["inverse"]["causal_one_leg"][name]["q_squared_over_Z"])
    cost = .5+lift_cost(1.)
    require(cost == 2. and A == 1/16, "saved conventions")
    checks = {}
    threshold = float(separate_stability["controls"][name]["slow_mR_ten"][
        "gain_exclusion_strictly_below"])
    for slot, m in zip(("tau", "mu", "e"), masses, strict=True):
        row = supported(m, 1., A, cost)
        row["orientation_gain"] = A/row["mass_times_R"]
        require(row["orientation_gain"] < threshold and row["mass_times_R"] > 800,
                "contact comparison with orientation test")
        checks[slot] = {k: fmt(v) for k, v in row.items()}

    # Dimensionless energy bound independent of the footprint. No data enter above.
    max_fraction = (A/(4*pi))**2/2
    log_budget = -9*log1p(-max_fraction)
    target = float(op["post_comparison"]["R_ref"])
    require(0 < log_budget < target, "relative shift comparison")
    return {
        "status": "conditional direct electric contact, fixed background width in the radial test",
        "assumptions": ["one common electric potential for the occupied leg and reference deficit",
                        "zero normal gap, free common translation, relative tangential slip",
                        "3D charge profiles on the spatial chart, one slow Pauli trial per run",
                        "support held at L times tree tau mass equal to one as a unit control",
                        "profile ratio c=1, no intrinsic magnetic or scalar energy added in this test"],
        "q_squared_over_Z": fmt(A), "cost": fmt(cost), "fixed_L_trials": checks,
        "surface_sheet_unit_width_slip_stiffness": fmt(surface_kernel(1., 1., A)["tangential_stiffness"]),
        "fixed_support_binding_fraction_upper": fmt(max_fraction),
        "log_invariant_change_upper_if_used_as_mass_shift": fmt(log_budget),
        "external_frozen_log_target": fmt(target),
        "relative_shortfall_at_least": fmt(1-log_budget/target),
        "common_electric_field_retained": True, "electrical_decoupling_assumed": False,
        "positive_relative_slip_and_trial_width_curvatures": True,
        "joint_dilation_stabilized_by_electrostatics": False,
        "occupation_and_deficit_form_net_unit_charge": False,
        "shape_or_spin_minimum_established": False, "physical_prediction": False,
    }
