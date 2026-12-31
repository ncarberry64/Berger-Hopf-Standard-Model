"""Conditional transfer budgets on the N12 cap. See docs/nonround_return.md.

Count the full normal-frame trace at finite order, both spatial spin signs
and both frequency magnitudes. The positive comparison is separate from the
shifted canonical wave, whose coordinate Hamiltonian can be indefinite.
"""
from math import asin, asinh, ceil, exp, isclose, isfinite, pi, sin, sinh, sqrt

import numpy as np
from scipy.linalg import eigh
from scipy.special import eval_jacobi

from .gap_metric import require
from .nonround_action import geometry
from .nonround_field import assemble, basis
from .nonround_history import boundary, endpoints


def transverse(grid, n, c, r, k, mass):
    """Normal curl-two mass and stiffness in wall conformal time, one trace."""
    order = len(grid.trace)
    x = (4/pi)*grid.chi[:, None]
    j = np.arange(order)
    # Near the pole k*r is of order chi^4 and the regular mode is linear.
    jac = eval_jacobi(j, 0, 6, 2*x-1)
    f = x*jac
    g = jac.copy()
    g[:, 1:] += x*(j[1:]+7)*eval_jacobi(j[1:]-1, 1, 7, 2*x-1)
    g *= 4/pi
    w = grid.weights*k
    kinetic = (f.T*(w*c*r/n))@f
    stiff = (g.T*(w*n*r/c))@g+(f.T*(4*w*n*c/r))@f
    trace = np.ones(order)
    return kinetic, stiff+mass*np.outer(trace, trace), trace


def _forms(y, a, order):
    grid = basis(order, 96)
    n, c, left, right, shift = geometry(y, grid.chi)
    edge = boundary(y)
    radius = edge["R4"]
    factor = radius/edge["lapse"]
    n, shift = factor*n, factor*shift
    fiber = np.hypot(left, right)
    r = left*right/fiber
    t = (2*grid.chi-.5*np.sin(4*grid.chi))/pi
    k = 4*pi**2*fiber**5*4*t*(1-t)
    m = a*a/4
    normal = assemble(grid, n, 0., c, r, k, radius, m, radius)
    shifted = assemble(grid, n, shift, c, r, k, radius, m, radius)
    return normal, shifted, transverse(grid, n, c, r, k, m)


def traces(y, a, order=12):
    """Check the actual Hessian sign before forming a positive comparison."""
    normal, shifted, (mt, kt, b) = _forms(y, a, order)
    inertia = eigh(shifted.stiffness, shifted.mass, eigvals_only=True)
    m, z = normal.m, normal.grid.trace
    q2, x = eigh(normal.stiffness, normal.mass)
    t2, v = eigh(kt, mt)
    require(q2[0] > 0 and t2[0] > 0 and min(abs(inertia)) > 1.e-6,
            "normal positivity and resolved shifted inertia")
    q, t = np.sqrt(q2), np.sqrt(t2)
    l0 = z@np.linalg.solve(normal.mass, z)/m
    t0 = m*b@np.linalg.solve(mt, b)
    tinv = m*b@np.linalg.solve(kt, b)
    # Pair the two squared frequency magnitudes. No cancellation of residues.
    longitudinal = ((z@x)**2)@(q+1/q)/m
    curl = m*((b@v)**2)@(1/t)
    require(0 < l0 <= 3 and 0 < tinv <= 1 and
            longitudinal <= l0*max(q[-1]+1/q[-1], q[0]+1/q[0])*(1+1.e-10)
            and curl <= sqrt(t0*tinv)*(1+1.e-10), "spectral trace norm")
    return {
        "shifted_negative_directions": int(np.count_nonzero(inertia < 0)),
        "shifted_minimum_stiffness_over_inertia": float(inertia[0]),
        "longitudinal_q_range": [float(q[0]), float(q[-1])],
        "transverse_q_range": [float(t[0]), float(t[-1])],
        "longitudinal_trace_mass_inverse_over_m": float(l0),
        "transverse_m_trace_mass_inverse": float(t0),
        "longitudinal_both_signs": float(longitudinal),
        "transverse_both_signs": float(curl),
    }


def _tube(witness, certificate, start, end):
    """Diagnostics determine comparison widths. They cannot bound unsaved times."""
    fine = witness["fine_evolution"]
    proper = float(fine["child_proper_duration"])
    require(certificate["DIRECT_N12_COMPLETE_PERSISTENT_CHILD_CERTIFIED"]
            and not certificate["CONTINUUM_EVENT_CHILD_CERTIFIED"]
            and certificate["source_checkpoint_SHA256"] == witness["checkpoint_SHA256"]
            and proper == certificate["existing_physical_gates"]["positive_duration_proper_time"]
            and fine["completed"] and fine["first_exit"] is None and proper > 0,
            "archived N12 witness")
    d = max(row["configuration_displacement_norm"] for row in fine["rows"])
    dn = float(np.linalg.norm(end[74:86]-start[74:86]))
    r = boundary(start)["R4"]
    require(0 < d < .001 and 0 < dn < .001, "review N12 tube")
    return dict(configuration_distance=d, log_lapse_coefficient_distance=dn,
                proper_duration=proper, conformal_duration_ceiling=proper*exp(5*d)/r,
                continuous_containment_certified=False)


def rates(initial, a, daughters, tube):
    """Positive normal trace bounds throughout the conditional coefficient tube."""
    d, dn = tube["configuration_distance"], tube["log_lapse_coefficient_distance"]
    # Form ratios to launch in the two directions of the Loewner order.
    mass_factor = exp(40*d+2*sqrt(12)*dn)
    frequency_factor = exp(45*d+2*sqrt(12)*dn)
    wall_factor = exp(10*d)
    lo, hi = initial["longitudinal_q_range"]
    lo, hi = lo/frequency_factor, hi*frequency_factor
    l0 = initial["longitudinal_trace_mass_inverse_over_m"]*wall_factor*mass_factor
    longitudinal = min(3., l0)*max(hi+1/hi, lo+1/lo)
    curl = sqrt(initial["transverse_m_trace_mass_inverse"]*mass_factor*wall_factor)
    # For each incident spin the two chiral weights sum to one. Spectators
    # and the two normalized daughter spinors give the separate exit factor.
    c = wall_factor/(pi*a)**2
    row_sq = c*max(longitudinal, 3*curl)
    direct = 4*c*sqrt(4*16*daughters)
    return dict(longitudinal_both_signs_ceiling=longitudinal,
                transverse_both_signs_ceiling=curl,
                heavy_direct_contact_rate_ceiling=direct,
                heavy_escape_rate_ceiling=sqrt(2*row_sq+direct**2),
                field_exchange_rate_ceiling=sqrt((2+4*daughters)*row_sq))


def angle(probability):
    require(isfinite(probability) and 0 <= probability <= 1, "probability")
    return asin(sqrt(probability))


def _signed_matrix(source, y, state):
    """Hermitian part of the signed generator, omitting diagonal free terms."""
    block = source.block(y, 1+state[0])[0]
    q, p = source.qref, source.pref
    transform = np.block([[q, q], [-1j*p, 1j*p]])
    e = np.sqrt(2.25+2*block.m*source.yukawa**2)
    j = np.sqrt((1-source.sign*1.5/e)*np.r_[1., np.full(source.n-1, .5)]/8)/pi
    current = np.stack((j, -1j*sqrt(3)*source.sign*j))
    cross = current.conj().T@block.matrix[-2:, :-2]@transform
    return np.block([[current.conj().T@block.contact@current, cross],
                     [cross.conj().T, transform.conj().T@block.H@transform]])


def signed_rates(source, y, state):
    """Coordinate-time operator norms for the actual two-sign Source projection."""
    h = _signed_matrix(source, y, state)
    cut = source.n+source.o
    return {"heavy_to_rest": float(np.linalg.norm(h[0, 1:])),
            "positive_to_negative": float(np.linalg.norm(h[:cut, cut:], ord=2))}


def signed_budget(incoming_heavy, initial_negative, heavy_integral, mixing_integral):
    """Use integrated signed rates for a state of unit signed charge."""
    require(all(isfinite(x) and x >= 0 for x in
                (incoming_heavy, initial_negative, heavy_integral, mixing_integral))
            and incoming_heavy <= 1+initial_negative+1.e-10, "signed initial state and costs")
    r = asinh(sqrt(initial_negative))+mixing_integral
    negative = sinh(r)**2
    scale = sqrt(1+2*negative)
    change = heavy_integral*scale
    origin = sqrt(incoming_heavy)
    return {
        "negative_population_ceiling": negative,
        "heavy_modulus_change_ceiling": change,
        "heavy_charge_floor": max(0., origin-change)**2,
        "heavy_charge_ceiling": min(1+negative, (origin+change)**2),
    }


def restore(incoming, target, duration, rate):
    """One loaded arrival, including the missing reset amplitude for a contraction."""
    require(0 <= incoming < target <= 1 and isfinite(duration) and duration > 0 and
            isfinite(rate) and rate > 0, "restoration requires a genuine deficit and clock")
    need = angle(target)-angle(incoming)
    supply = duration*rate
    deficit = max(0., need-supply)
    return {
        "incoming_heavy_probability": incoming,
        "target_heavy_probability": target,
        "required_heavy_angle": need,
        "available_heavy_angle_ceiling": supply,
        "heavy_probability_ceiling": sin(min(pi/2, angle(incoming)+supply))**2,
        "minimum_mean_heavy_transfer_rate": need/duration,
        "minimum_conformal_duration": need/rate,
        "minimum_perfectly_accumulated_windows": ceil(need/supply),
        "missing_heavy_angle": deficit,
        "minimum_reset_cross_amplitude": sin(deficit),
    }


def _control(start, end, tube, a, daughters):
    end_a = a*boundary(end)["R4"]/boundary(start)["R4"]
    initial, final = traces(start, a), traces(end, end_a)
    limits = rates(initial, a, daughters, tube)
    require(initial["shifted_negative_directions"] > 0 and final["shifted_negative_directions"] > 0,
            "review shifted coordinate Hamiltonian")
    for name in ("longitudinal_both_signs", "transverse_both_signs"):
        require(max(initial[name], final[name]) <= limits[name+"_ceiling"], "endpoint check")
    return {"launch_vR": a, "initial": initial, "final": final, **limits}


def audit(passage, witness, certificate, state, motion):
    """Use the N12 witness and existing loaded passage without rerunning either."""
    require(not motion["physical_prediction"] and not passage["physical_prediction"]
            and not motion["results"]["joint"]["full_parent_clock_derived"], "saved scope")
    start, end = endpoints(witness, state)
    tube = _tube(witness, certificate, start, end)
    duration = tube["conformal_duration_ceiling"]
    comparison = {}
    for heavy, exits in (("tau", 2), ("mu", 1)):
        run = passage["results"]["cycle"]["runs"][heavy+"_1"]
        old = motion["results"]["joint"]["runs"][heavy]
        a = float(run["no_pause_path"]["launch"]["vR"])
        empty = _control(start, end, tube, a, exits)
        b = duration*empty["heavy_escape_rate_ceiling"]
        require(0 < b < pi/4, "short-window limit")
        empty.update(heavy_loss_probability_ceiling=sin(b)**2,
                     minimum_conformal_time_to_half_loss=pi/(4*empty["heavy_escape_rate_ceiling"]))
        arrival = run["pause_path_after_turn"]["inward_field"]
        p = list(map(float, arrival["probabilities"]))
        incoming = float(old["heavy_probability_on_inward_arrival"])
        target = float(old["prior_held_final_heavy_probability"])
        require(abs(sum(p)-1) < 1.e-7 and isclose(p[0], incoming, abs_tol=1.e-8)
                and target == float(run["half_cycle_pause"]["heavy_probability_at_finish"]),
                "matching saved delayed arrival and target")
        loaded = _control(start, end, tube, float(arrival["vR"]), exits)
        loaded.update(restore(incoming, target, duration, loaded["heavy_escape_rate_ceiling"]))
        # Any chance of hitting the target also requires unloading the field
        # to at most 1-target, even if all remaining matter becomes heavy.
        field = sum(p[1+exits:])
        loaded.update(incoming_field_probability=field,
                      required_field_unloading_angle=max(0., angle(field)-angle(1-target)),
                      available_field_angle_ceiling=loaded["field_exchange_rate_ceiling"]*duration)
        comparison[heavy] = dict(empty_launch=empty, loaded_arrival=loaded)
    return {
        "scope": "conditional finite normal-frame transfer comparison on N12 endpoints",
        "assumptions": [
            "one saved proper-time window, conditional configuration and lapse bounds",
            "constant scalar per preparation, reflected cap, retained angular sectors",
            "unitary comparison on normalized channels including both spin and frequency magnitudes",
            "no other off-block coupling or connection in the quoted ceilings",
        ],
        "radial_order": 12, "quadrature_points": 96, "tube": tube,
        "conformal_duration_ceiling": duration,
        "comparison": comparison, "shifted_hessian_positive": False,
        "history_selected_by_action": False, "massive_state_inherited_from_N12": False,
        "survival_counts_as_recovery": False, "repeated_windows_derived": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
