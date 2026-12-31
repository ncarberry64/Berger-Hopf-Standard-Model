"""Frozen two-state reduction, energy flows and phase tests for the closed path."""
from dataclasses import replace
from math import pi, sin, sqrt

import numpy as np
from scipy.optimize import brentq

from .gap_metric import require
from .passage_cycle import schedule, propagate, PARTS
from .passage_modes import Path, cap_ratio, radial


def two_state(h, index):
    """Solve the mean-energy Schur equation without dividing by the small splitting."""
    i = [0, index]
    j = [k for k in range(len(h)) if k not in i]
    pair, coupling, rest = h[np.ix_(i, i)], h[np.ix_(i, j)], h[np.ix_(j, j)]
    e = np.trace(pair)/2
    for _ in range(5):
        a = e*np.eye(len(j))-rest
        reduced = pair+coupling@np.linalg.solve(a, coupling.T)
        e = np.trace(reduced)/2
    require(abs(e-np.trace(pair+coupling@np.linalg.solve(e*np.eye(len(j))-rest, coupling.T))/2)
            < 1.e-12 and np.min(abs(e-np.linalg.eigvalsh(rest))) > .005,
            "third level too close to eliminate")
    return reduced[0, 0]-reduced[1, 1], reduced[0, 1]


def crossings(path, plan):
    """Verify each passage brackets a change in diagonal ordering, including the shift."""
    centers = {}
    for i, (label, a, _) in enumerate(plan.stations):
        index = len(path.y) if i == 0 else i
        def delta(z):
            return two_state(path.state(z).h, index)[0]
        lo, hi = a*(1-1.e-4), a*(1+1.e-4)
        require(delta(lo) < 0 < delta(hi), "diagonal match not bracketed")
        x = brentq(delta, lo, hi, xtol=1.e-13)
        detuning, mix = two_state(path.state(x).h, index)
        require(abs(mix) > 0 and abs(detuning) < min(2.e-12, 0.05*abs(mix))
                and path.initial < lo < hi < plan.turn,
                "projection crossing")
        centers[label] = dict(relative_diagonal_shift=(x-a)/a,
                              exchange_magnitude=abs(mix),
                              old_center_detuning_over_twice_exchange=delta(a)/(2*abs(mix)))
    return centers


def channels(s, n):
    """The matter, field and work readings used in refinement comparisons."""
    p = s["probabilities"]
    return np.r_[p[:n], p[n:].sum(), s["energy"], s["geometry_to_system"], s["exchange"]]


def difference(first, second, n):
    return max(float(max(abs(channels(first[k], n)-channels(second[k], n)))) for k in first)


def delay_law(turn):
    """Constructive extrema bounds for the two strongest return paths."""
    c, f = turn["coefficients"], turn["frequencies"]
    i, j = np.argsort(abs(c))[-2:]
    require(np.min(np.diff(f)) > 1.e-4, "distinct turn frequencies")
    # For each target phase choose a nonnegative time within one relative cycle.
    period = 2*pi/abs(f[i]-f[j])
    best = (np.angle(c[i]/c[j])/(f[i]-f[j])) % period
    worst = (best+period/2) % period
    def returned(t):
        return float(abs(c@np.exp(-1j*f*t))**2)
    return {
        "pair_period": period, "constructive_wait": best, "destructive_wait": worst,
        "return_at_constructive_wait": returned(best),
        "return_at_destructive_wait": returned(worst),
        "universal_upper_for_this_path": min(1., sum(abs(c))**2),
        "universal_lower_for_this_path": max(0., 2*max(abs(c))-sum(abs(c)))**2,
        "long_uniform_wait_mean": sum(abs(c)**2),
        "absolute_amplitude_outside_two_largest": sum(abs(c[k]) for k in range(len(c))
                                                     if k not in (i, j)),
    }


def summary(s):
    """Actual transfers and mechanical work are separated before taking differences."""
    before, turn, end = s["before_field"], s["turn"], s["finish"]
    loaded, at_later = s["after_field"], s["before_e"]
    returning, released = s["inward_field"], s["release"]
    return {
        "field_gain_at_first_hold": loaded["energy"][2]-before["energy"][2],
        "field_energy_after_first_hold": loaded["energy"][2],
        "field_energy_before_first_three_body_hold": at_later["energy"][2],
        "field_work_out_between_matches": loaded["geometry_to_system"][2]
                                          -at_later["geometry_to_system"][2],
        "net_transfer_into_field_between_matches": at_later["exchange"][2]-loaded["exchange"][2],
        "field_at_turn": turn["energy"][2],
        "field_return_at_inward_hold": returning["energy"][2]-released["energy"][2],
        "field_at_finish": end["energy"][2],
        "net_field_exchange": end["exchange"][2],
        "net_geometry_work_on_field": end["geometry_to_system"][2],
        "work_to_geometry_outward": -turn["geometry_to_system"].sum(),
        "work_from_geometry_inward": (end["geometry_to_system"]-turn["geometry_to_system"]).sum(),
        "total_energy_change": end["energy"].sum()-s["launch"]["energy"].sum(),
        "heavy_probability_at_finish": end["probabilities"][0],
    }


def check_matching(path, plan, transitions):
    """Reinsert poles and independently compare the signed kernel and frequency slope."""
    for label, a, _ in plan.stations:
        block = path.state(a)
        n = block.n
        approx = (block.h[:n, :n]-np.diag(block.diag[:n]))+block.poles
        require(float(np.max(abs(approx-block.target))) < 1.e-14, "duplicate field exchange")
        if label == "field":
            h = 1.e-4
            yp, ym = (path.state(a*np.exp(x)).q[0]**2 for x in (h, -h))
            require(abs((yp-ym)/(2*h)+4*block.weight[0]*(block.q[0]**2-3)) < 1.e-6,
                    "mode work derivative")
        else:
            channel = transitions["results"]["kernel"]["channels"][path.heavy+"_"+label]
            idx = 1 if label == "e" else 2
            omega = block.anchors[0, idx]
            require(abs(1/cap_ratio(omega, path.order)-float(channel["shooting_L_N"][0]))
                    < 1.e-6, "prior cap and radial basis disagree")


def ramp_cost(path, plan, start):
    """Bound on the integrated field coupling over a rising or falling ramp."""
    require(path.keep == 3 and radial(path.order)[0][2] < 64, "third-mode ceiling")
    # q in (sqrt(3), 8), total boundary fraction <= 1. Use both current signs.
    n = len(path.y)
    c = sqrt(.75*((8+2+1/8)+(n-1)*(8-2+1/8)))
    return c*plan.ramp*(1/start-1/plan.turn)/pi


def moving_bound(path, plan):
    """Upper bound on field population for ramps without stops, any phases."""
    angle = ramp_cost(path, plan, path.initial)
    return {key: sin(min(mult*angle, pi/2))**2
            for key, mult in (("outward", 1), ("round_trip", 2))}


def hold_bound(h, operator):
    """Only the off-diagonal part in the energy basis can change during a hold."""
    _, basis = np.linalg.eigh(h)
    observable = basis.T@operator@basis
    return 2*np.linalg.norm(observable-np.diag(np.diag(observable)), ord=2)


def retention(path, plan, trajectory):
    """Conditional floor throughout the outward and return legs between field holds."""
    n = len(path.y)
    unit = path.state(path.initial).diag[0]
    cost = 2*ramp_cost(path, plan, plan.stations[0][1])
    floor = .49
    require(sum(trajectory["after_field"]["probabilities"][n:]) >= floor, "field preparation")
    losses = {}
    for key, a, _ in (*plan.stations[1:], ("turn", plan.turn, 0)):
        block = path.state(a)
        field = np.diag(np.r_[np.zeros(n), np.ones(path.keep)])
        losses[key] = {
            "population": hold_bound(block.h, field),
            "proper_energy": hold_bound(block.h, block.parts()[2]/unit),
        }
    lower = max(0., floor-cost-sum(b["population"] for b in losses.values()))
    turn = path.state(plan.turn)
    energy = lower*turn.q[0]/turn.radius/unit
    require(lower > .40 and energy > 0, "stored field floor")
    return {"minimum_prepared_population": floor, "round_trip_ramp_cost": cost,
            "absolute_change_per_arbitrary_hold": losses,
            "population_floor_until_inward_hold": lower,
            "proper_energy_floor_until_inward_hold": energy}


def _stored(x, full=False):
    """Rounded presentation only. Near-zero checks precede serialization."""
    if isinstance(x, dict):
        precise = {"amplitudes", "vR", "duration", "frequencies", "coefficients",
                   "extra_pause", "turn_vR", "stations_A_and_hold", "initial_alpha"}
        return {key: _stored(v, full or key in precise) for key, v in x.items()}
    if isinstance(x, (list, tuple, np.ndarray)):
        return [_stored(v, full) for v in x]
    if isinstance(x, complex):
        return [_stored(x.real, full), _stored(x.imag, full)]
    if isinstance(x, str):
        return x
    return format(float(x), ".17g" if full else ".8g") if x else "0"


def experiment(weak, transitions, heavy, radius):
    path = Path.saved(weak, heavy, radius)
    n = len(path.y)
    plan = schedule(path, weak)
    check_matching(path, plan, transitions)
    centers = crossings(path, plan)
    nominal, error, _ = propagate(path, plan, 480)
    shifted, err, _ = propagate(path, plan, 480, delay=1)
    moving = replace(plan, stations=tuple((k, a, 0.) for k, a, _ in plan.stations))
    sweep, _, _ = propagate(path, moving, 480)
    coarse_sweep, _, _ = propagate(path, moving, 240)
    bound = moving_bound(path, moving)
    for leg, stop in (("outward", "turn"), ("round_trip", "finish")):
        require(sum(sweep[stop]["probabilities"][n:]) <= bound[leg], "field loading bound")
    require(error < 2.e-10 and err < 2.e-10, "energy accounting")
    law = delay_law(nominal["turn"])
    require(law["absolute_amplitude_outside_two_largest"] < .0001, "phase reduction")
    # Check the two paths inferred from the opposing phases before reporting them.
    for s, t in ((nominal, 0.), (shifted, plan.delay)):
        row = nominal["turn"]
        p = abs(row["coefficients"]@np.exp(-1j*row["frequencies"]*t))**2
        require(abs(s["finish"]["probabilities"][0]-p) < 1.e-10, "delay response")
    differences = {"no_holds_half_ramp_steps": difference(sweep, coarse_sweep, n)}
    for name, changed, res in [
        ("half_ramp_steps", path, 240),
        ("higher_radial_order", replace(path, order=20), 480),
        ("five_propagated_poles", replace(path, keep=5), 480),
        ("common_matching_frequency_3", replace(path, anchor=3.), 480),
    ]:
        result, _, _ = propagate(changed, plan, res)
        differences[name] = difference(nominal, result, n)
    require(max(differences.values()) < .001, "resolve motion or cap")
    return _stored({
        "stations_A_and_hold": {k: [a, t] for k, a, t in plan.stations},
        "turn_vR": plan.turn, "extra_pause": plan.delay, "initial_alpha": path.alpha_initial,
        "matter_order": [heavy, "exit_e"]+(["exit_mu"] if heavy == "tau" else []),
        "crossings": centers, "no_pause": summary(nominal), "half_cycle_pause": summary(shifted),
        "no_holds": summary(sweep), "no_holds_field_probability_ceiling": bound,
        "retention": retention(path, plan, nominal),
        "later_holds_energy_change": {
            k: nominal["after_"+k]["energy"]-nominal["before_"+k]["energy"]
            for k, _, _ in plan.stations[1:]},
        "no_holds_path": {k: v for k, v in sweep.items()
                          if not k.startswith("after_") and k != "release"},
        "phase": law, "maximum_absolute_changes": differences,
        "no_pause_path": nominal,
        "pause_path_after_turn": {k: shifted[k] for k in list(shifted)[list(shifted).index("turn"):]},
    })


def audit(weak, transitions):
    require(not weak["physical_prediction"] and not transitions["physical_prediction"]
            and transitions["results"]["crossing"]["earlier_than_all_free_three_body_equalities"],
            "review the preceding study")
    return {
        "scope": "normalized single charged excitation with explicitly prescribed motion",
        "complex_entries": "[real, imaginary], common phase removed",
        "assumptions": ["fixed real scalar, alpha=128*pi^2*(R/length_unit)^6",
                        "longitudinal positive spatial sign, three moving positive field modes",
                        "regular tree response matched at daughter frequencies, heavy at 3",
                        "one-body contact contraction removed, no other mass or vertex corrections"],
        "radial_order": 16, "steps_per_log_radius": 480,
        "conformal_time_per_log_radius": 48, "energy_order": list(PARTS),
        "units": "proper energies and work divided by free launch energy",
        "balance_absolute_residual_below_in_inverse_launch_radius": "2e-10",
        "history_selected_by_action": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
        "runs": {h+"_"+str(r): experiment(weak, transitions, h, r)
                 for h in ("tau", "mu") for r in (1, .1)},
    }
