"""Weight response on the antipodal two-level launch. See induction_winding.md."""
from fractions import Fraction as Q
from math import hypot, pi, sqrt

from .gap_metric import fmt, require
from .parent_dipole import scales


def data(mu, s):
    """At fixed radius, p=(1+s)/2 is the occupation weight of level one."""
    require(mu > 0 and abs(s) < 1, "two-level interior")
    e1, e2 = hypot(1.5, mu), hypot(2.5, mu)
    S, b, omega = scales(mu)
    z1, z2 = mu/e1, mu/e2
    lower = -(z1-z2)/(2+z1+z2)
    upper = (z1-z2)/(2-z1-z2)
    degree = None if s in (lower, upper) else (-1 if lower < s < upper else 0)
    lam = 1/(32*pi**2)
    C = 2*lam*b*b/3
    electric = C*(1-s*s)
    v = 4*lam*b*sqrt(1-s*s)/3
    released = 2*s*omega+C*s*s
    energy = 2*S+C-released
    drop = 2*s*mu*(z1-z2)
    trace = energy-2*mu*((1+s)*z1+(1-s)*z2)
    return dict(lower=lower, upper=upper, degree=degree,
                charge_dipole=b*sqrt(1-s*s), electric_cost=electric,
                R_energy=energy, R_pressure_trace=trace, released=released,
                constant_energy_field=sqrt(24*lam*released) if s >= 0 else None,
                constant_energy_trace_drop=drop if s >= 0 else None,
                normalized_weight_acceleration=-(C*omega*(1-s*s)+v*v*s/4),
                loss_acceleration=3*v*v/8,
                differential_acceleration_at_origin=-(4*lam*b/3)**2/4)


def _short_interval(mu, launch):
    """Retain the saved comparison including both a linked and an unlinked trial."""
    time = Q(launch["round_transport_interval_in_periods"])
    L = Q(launch["unscaled_band_error_below"])
    require(time == Q(1, 2000) and L == Q(".000014"), "saved interval and error")
    # Relative changes of free Bloch z from the actual starting axes.
    excursion = 2*time/128
    low = 1/(Q(3, 2)+mu**2/3)-Q(2, 5)-2*excursion
    high = Q(2, 3)-1/(Q(5, 2)+mu**2/5)+2*excursion
    require(low > Q(".266") and high < Q(".267"), "frequency separation")
    # Dividing squared-coefficient differences by sums gives block margins.
    budget = Q("1.42")*L/mu
    inside = (low-(2+2*mu)/30)/(4*Q("1.001"))-budget
    outside = ((2-2*mu)/4-high)/(4*Q("1.001"))-budget
    require(inside > Q(".004") and outside > Q(".012"), "block margins")
    # Extra electric datum on 0 <= s <= mu/4. A transverse wave starts at A=0.
    lam = 1/(32*Q("3.14")**2)
    loss = mu/2+(2*lam/3)*(mu/4)**2
    amplitude = Q(".0043")
    require(24*lam*loss < amplitude**2 and
            Q(21, 20)**6*30/12 < 4 and
            10*lam/3+2*amplitude*time < Q(10, 900), "transverse source reserve")
    return {
        "duration": str(time), "linked_for_abs_s_at_most_mu0_over": 30,
        "linked_rank_margin_over_mu0_above": ".004",
        "unlinked_at_s": "mu0/4", "unlinked_rank_margin_over_mu0_above": ".012",
        "also_holds_with_constant_energy_data_for_nonnegative_s": True,
        "transverse_amplitude_upper": str(amplitude),
    }


def audit(induction, parent, finite):
    saved = parent["results"]["antipodal"]
    mu = Q(induction["mu0"])
    require(mu == Q(finite["results"]["screened"]["mu0"])
            and Q(".00044") < mu < Q(".00045") and
            saved["phase_on_both_deficits"] == "pi" and saved["launch_momentum_density_zero"]
            and induction["change_of_total_rotation_charges"] == [0]*6, "antipodal launch")
    baseline = data(float(mu), 0)
    require(fmt(baseline["electric_cost"]) == saved["R_electric_energy_at_launch"]
            and fmt(baseline["R_pressure_trace"]) == induction["coefficients"]["launch_R_pressure_trace"]
            and fmt(baseline["charge_dipole"]) == induction["coefficients"]["charge_moment_at_launch"],
            "same pressure and charge controls")
    edge = data(float(mu), baseline["upper"])
    trial = data(float(mu), float(mu/4))
    require(edge["degree"] is None and trial["degree"] == 0
            and 0 < edge["released"] < trial["released"]
            and trial["R_pressure_trace"] > 8, "accessible loss of rank")
    return {
        "status": "conditional variation of the opposite-side launch",
        "assumptions": ["positive free particle levels, reversed antipodal holes, both spins",
                        "fixed physical mass on prescribed round motion, common Gauss field",
                        "zero free transverse launch data except in the equal-energy comparison"],
        "weight_parameter": "s = 2 p_low - 1",
        "degree_minus_one_open_interval": [fmt(baseline[k]) for k in ("lower", "upper")],
        "same_electric_data_opposite_s_degrees_at_half_z_difference": [0, -1],
        "R_energy_released_at_positive_edge": fmt(edge["released"]),
        "launch_R_energy_slope": fmt(-2*scales(float(mu))[2]),
        "unlinked_at_mu0_over_4": {k: fmt(trial[k]) for k in
                                    ("R_pressure_trace", "released", "constant_energy_field",
                                     "constant_energy_trace_drop")},
        "short_interval": _short_interval(mu, saved),
        "initial_acceleration": {k: fmt(baseline[k]) for k in
                                 ("normalized_weight_acceleration", "loss_acceleration",
                                  "differential_acceleration_at_origin")},
        "static_energy_barrier_required_in_weight_family": False,
        "dynamical_transition_proved": False, "sustained_restoration_proved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
