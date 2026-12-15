"""Short-time comparison of the reflected AE3 cap trace with intrinsic spatial modes."""
from fractions import Fraction as Q

from .phase_bounds import check, val
from .round_stress import launch, neutral_mode, neutral_trace, pressure_identity


def cap_data(radius, z_sum, common):
    """Per-cap impedance and total intrinsic force in hatted angular coordinates.

    common factors out 2 pi² K_F5 R in the frozen W(0)=1 convention. The
    parent action traces one 16, while the source includes the occupied slots.
    """
    r, common = map(val, (radius, common))
    check(r > 0 and common > 0, "positive radius and per-cap scale required")
    t, mix, y = neutral_trace()
    check(mix == 0, "expected diagonal neutral trace")
    mode = neutral_mode(r, r, 0, 0, z_sum)
    return (common*t/3, common*y/3), (mode["J3"]/r, mode["JY"]/r)


def junction(impedance, force, inward_left, inward_right):
    """Outward flux sum less the net shared force, including any Higgs load in force."""
    z, f, left, right = map(val, (impedance, force, inward_left, inward_right))
    check(z > 0, "positive per-cap impedance required")
    return -z*(left+right)-f


def trace_rate(impedance, force, incident_left, incident_right):
    """Incident characteristics are u_t+u_x, with depth x increasing into each cap."""
    z, f, left, right = map(val, (impedance, force, incident_left, incident_right))
    check(z > 0, "positive per-cap impedance required")
    rate = (f/z+left+right)/2
    check(junction(z, f, left-rate, right-rate) == 0, "transmission sign")
    return rate


def compatible_jet(impedance, force, force_rate, acceleration, split=0):
    """Two-sided data at a=dot a=0 on a frozen cap, through the first junction rate.

    Entries are u_x, u_tx and u_xx at zero depth. split tests the freedom
    to redistribute a normal derivative without changing its required sum.
    """
    z, f, df, k, d = map(val, (impedance, force, force_rate, acceleration, split))
    check(z > 0, "positive per-cap impedance required")
    left = (-f/(2*z)+d, -df/(2*z), k)
    right = (-f/(2*z)-d, -df/(2*z), k)
    check(trace_rate(z, f, left[0], right[0]) == 0
          and junction(z, df, left[1], right[1]) == 0, "incompatible formation data")
    # At the wall u_tt = u_xx for a=0 and p_x=0.
    check(trace_rate(z, df, left[1]+k, right[1]+k) == k, "trace acceleration")
    return left, right


def onset(impedance, force_coefficient, local_kinetic, order=0):
    """Leading powers for an empty retarded pair of caps vs an empty local mode."""
    z, f, m = map(val, (impedance, force_coefficient, local_kinetic))
    check(z > 0 and m > 0, "positive kinetic forms required")
    check(type(order) is int and order >= 0 and f != 0, "require a first nonzero coefficient")
    n = order+1
    return ((n, trace_rate(z, f, 0, 0)/n), (n+1, f/(m*n*(n+1))))


def wall_potential(radius):
    """Return A,B for the transformed frozen n=2 potential A+B/pi² at zero depth."""
    r = val(radius)
    check(r > 0, "positive radius required")
    return Q(7, 2)/r**2, -16/r**2


def propagation_cubic(radius, rate):
    """t³ trace contribution from propagation alone, for a constant net load."""
    v = val(rate)
    return tuple(-v*k/12 for k in wall_potential(radius))


def audit():
    """Exact dimensionless comparison. No parent coefficient or state is chosen."""
    z, f = cap_data(1, 1, 1)
    local = launch(((z[0], 0), (0, z[1])), (1, 0), (0, 1), 1, 1)
    controls = {}
    power = Q(0)
    for key, impedance, force in zip(("weak", "hypercharge"), z, f, strict=True):
        (_, rate), (_, quadratic) = onset(impedance, force, impedance)
        check(local[key+"_acceleration"] == 2*quadratic, "inconsistent local launch")
        left, right = compatible_jet(impedance, force, 0, 2*quadratic)
        power += force*rate
        controls[key] = {
            "per_cap_impedance": str(impedance),
            "integrated_force": str(force),
            "unsourced_smooth_flux_sum": str(junction(impedance, 0, 1, -1)),
            "smooth_shared_variation_residual": str(junction(impedance, force, 1, -1)),
            "empty_caps_trace_t1": str(rate),
            "propagation_t3_constant_and_inverse_pi_squared": [
                str(v) for v in propagation_cubic(1, rate)],
            "empty_local_trace_t2": str(quadratic),
            "compatible_inward_slopes": [str(left[0]), str(right[0])],
            "compatible_trace_t1": str(trace_rate(impedance, force, left[0], right[0])),
            "compatible_trace_t2": str(left[2]/2),
        }
    difference, _ = pressure_identity(power/2, 0, power/2, -power)
    check(power == Q(2, 5) and difference == -power, "missing wave-front work")
    return {
        "scope": "short-time frozen reflected coexact caps, conditional shared variation",
        "control": "unit R, sum z and common impedance factor, local inertia set equal numerically",
        "trace_16_diagonal": [str(v) for v in z],
        "controls": controls,
        "empty_caps_energy_t1": str(power),
        "paired_interaction_t1": str(-power),
        "conditional_shape_work_conjugate_t1": str(difference),
        "wall_potential_constant_and_inverse_pi_squared": [str(v) for v in wall_potential(1)],
        "empty_caps_onset_order_for_force_order_n": "n+1",
        "empty_local_onset_order_for_force_order_n": "n+2",
        "finite_rescaling_matches_empty_onset": False,
        "compatible_one_sided_jets_can_match_local_through_t2": True,
        "incident_data_selected": False,
        "physical_source_incidence_selected": False,
        "global_propagator_derived": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
