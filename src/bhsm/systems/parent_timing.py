"""Measure reach, residence, transfer and recovery without resetting the state."""
from dataclasses import replace
from math import asin, exp, log, pi, sin, sqrt

import numpy as np
from scipy.optimize import brentq

from .gap_metric import require
from .parent_mean import Join, Round, cap_volume
from .parent_clock import positive_floor, ORBIT
from .parent_dynamics import History, STATE, direct
from .passage_modes import Path


def bound(path, lo, hi, field, smin=.99):
    """Positive mean cap constraint gives a phase-independent angle budget."""
    n = len(path.y)
    c = sqrt(.75*((8+2+1/8)+(n-1)*(8-2+1/8)))
    ri = (path.alpha_initial/(128*pi*pi))**(1/6)
    length = (1/lo-1/hi)/(ri*sqrt(8/2625))
    angle = c*(lo**-2-hi**-2)/(2*pi*path.initial*ri*smin*sqrt(8/2625))
    p = asin(sqrt(field))
    return {"scalar_floor_assumed": smin, "time_at_most": length, "angle_at_most": angle,
            "field_probability_at_most": sin(min(pi/2, p+angle))**2,
            "heavy_probability_at_most": 1-sin(max(0., p-angle))**2}


def snapshot(m, t, y):
    energy, p, force, h, _, scalar, _, _ = m.evaluate(y)
    r = exp(y[0])
    c = np.ascontiguousarray(y[STATE:]).view(complex)
    prob = abs(c)**2
    return {
        "tau": t, "proper_time": y[2], "radius": r, "scale_speed": y[1],
        "scalar_change": y[3], "scalar_speed": y[4], "scalar_energy": scalar,
        "heavy": prob[0], "field": sum(prob[m.n:]), "products": sum(prob[1:m.n]),
        "amplitudes": [[z.real, z.imag] for z in c],
        "field_energy": 2*(h.diagonal()[m.n:]-1.5)@prob[m.n:]/r,
        "energy": energy, "trace": p, "force": force,
        "work_on_contents": y[5], "matter_to_scalar": y[6],
        "scale_to_field": y[7], "scalar_to_field": y[8], "internal_to_field": y[9],
    }


def encounters(m, sol, saved):
    """Bracket by free energies, using the evolved scalar and instantaneous cap pole."""
    start, end = 0., sol.t[-1]
    points = [start, *sol.t_events[1], end]
    rows = {}
    for left, right in zip(points, points[1:]):
        expanding = sol.sol(left)[0] < sol.sol(right)[0]
        def radius(t):
            y = sol.sol(t)
            return exp(y[0])*(1+y[3])
        for label, pair in saved["stations_A_and_hold"].items():
            def gap(t):
                if label != "field":
                    return m.path.initial*radius(t)-float(pair[0])
                y = sol.sol(t)
                block = direct(m.path, y[0], y[3])[0]
                return block.diag[0]-block.diag[m.n]
            if gap(left)*gap(right) >= 0:
                continue
            t = brentq(gap, left, right)
            a = radius(t)
            def edge(sign):
                return brentq(lambda t: radius(t)-a*(1+sign*1.e-4), left, right)
            duration = abs(edge(1)-edge(-1))
            entry = snapshot(m, t, sol.sol(t))
            entry.update(vR=a*m.path.initial, bracket_time=duration,
                         reference_hold=float(pair[1]))
            rows[("out_" if expanding else "in_")+label] = entry
    return rows


def check(m, sol):
    """Independent exact-matrix samples and normalization, work and constraint checks."""
    initial = snapshot(m, 0., sol.y[:, 0])
    rows = []
    times = np.linspace(0, sol.t[-1], 81)
    for t, y in zip(times, sol.sol(times).T):
        d = snapshot(m, t, y)
        e, tr, _, h, g, _, p, f = m.evaluate(y)
        b, pm, fm = direct(m.path, y[0], y[3])
        constraint = m.law.rates(d["radius"], e, tr)[0]
        rows.append([abs(d["heavy"]+d["field"]+d["products"]-1),
                     abs(e-initial["energy"]-y[5]),
                     abs(d["field_energy"]-initial["field_energy"]-sum(y[7:10])),
                     abs(constraint-y[1]**2)/(1+y[1]**2),
                     np.max(abs(h-b.h)), np.max(abs(g-b.frame)),
                     np.max(abs(p-pm)), np.max(abs(f-fm)), abs(y[3]), tr/e])
    largest = np.max(rows, axis=0)
    require(np.all(largest[:9] < [1.e-8, 2.e-8, 2.e-8, 2.e-7, 5.e-9, 5.e-9,
                                   5.e-7, 5.e-7, 1.e-8]), "refine dynamics or scalar response")
    return {"max_norm_error": largest[0], "max_work_error": largest[1],
            "max_field_work_error": largest[2], "max_relative_constraint_error": largest[3],
            "max_energy_matrix_error": largest[4], "max_frame_error": largest[5],
            "max_trace_matrix_error": largest[6], "max_force_matrix_error": largest[7],
            "min_trace_over_energy": np.min(rows, axis=0)[-1]}


def measure(m, sol, saved, use_events):
    rows = {"launch": snapshot(m, 0., sol.y[:, 0]),
            "finish": snapshot(m, sol.t[-1], sol.y[:, -1])}
    if use_events:
        rows.update(encounters(m, sol, saved))
    turns = sol.t_events[1]
    if len(turns):
        rows["turn"] = snapshot(m, turns[0], sol.sol(turns[0]))
    if isinstance(m.law, Join):
        require(not len(turns), "unexpected turn of positive mean")
        lo, hi = sorted([rows[k]["radius"] for k in ("launch", "finish")])
        ceiling = bound(m.path, lo, hi, rows["launch"]["field"])
        require(sol.t[-1] < ceiling["time_at_most"] and
                rows["finish"]["heavy"] < ceiling["heavy_probability_at_most"]+1.e-12,
                "mean residence test")
    else:
        require(len(turns) == 1, "closed cycle")
        ceiling = None
    samples = sol.sol(np.linspace(0., sol.t[-1], 1001))
    field = np.sum(samples[STATE+2*m.n:]**2, axis=0)
    return {"stations": rows, "checks_81_samples": check(m, sol),
            "conditional_join_bound": ceiling, "peak_field_1001_samples": field.max(),
            "peak_scalar_change_solver_nodes": max(abs(sol.y[3]))}


def trial(path, law, saved, start=1., end=1., state=None, refine=True):
    """Use a radius only as a stopping section. It exerts no force."""
    orientation = -1 if start > 1. or end < 1. else 1
    maximum = max(start, end, 1.)
    if isinstance(law, Round):
        maximum = 3.35 if law.strength == 1 else 54.
    def integrate(density, tolerance):
        m = History(path, law, maximum, density)
        sol = m.evolve(m.launch(start, orientation, state), end, tolerance)
        return m, sol
    m, sol = integrate(80, .2)
    result = measure(m, sol, saved, state is None and end >= 1)
    if refine:
        other, low = integrate(50, 1.)
        def row(t, model, solution):
            x = snapshot(model, t*solution.t[-1], solution.sol(t*solution.t[-1]))
            return np.array([x[k] for k in ("radius", "heavy", "field", "products",
                                           "energy", "field_energy", "trace", "work_on_contents",
                                           "internal_to_field")]+[x["tau"]])
        err = max(max(abs(row(t, m, sol)-row(t, other, low))) for t in np.linspace(0, 1, 101))
        require(err < 1.e-5, "history changes under refinement")
        result["max_refinement_change"] = err
    return result


def local_budget(join, trial, weight):
    """Grant arbitrary reshaping of positive shear and all added energy at each radius."""
    ri = join.initial
    rows = trial["stations"]
    initial = rows["launch"]["energy"]

    def shear(j):
        return 2*cap_volume(j)*join.shear/j**14

    def needed(r):
        j = 2*ri*r
        return (positive_floor(j)-shear(j))*ri/weight

    require(2*ri > 2 and weight > 0 and needed(1.) < initial, "local budget launch")
    first = rows["out_field"]["radius"]
    require(needed(first) > initial, "local budget exhausted before field")
    limit = brentq(lambda r: needed(r)-initial, 1., first)
    stations = {}
    for name, row in rows.items():
        if not name.startswith("out_"):
            continue
        r = row["radius"]
        j = 2*ri*r
        available = weight*row["energy"]/ri+shear(j)
        require(available < positive_floor(j), "check the sign of the missing moment")
        stations[name] = {
            "two_cap_requirement": positive_floor(j),
            "shear_budget": shear(j), "contents_budget": weight*row["energy"]/ri,
            "fraction_available": available/positive_floor(j),
            "maximum_log_radius_average_Pi_for_reach": (initial-needed(r))/log(r),
        }
    return {"source_weight": weight, "maximum_radius_ratio_if_contents_do_not_gain": limit,
            "first_match_radius_ratio": first, "stations": stations}


def rounded(x):
    if isinstance(x, dict):
        return {key: rounded(value) for key, value in x.items()}
    if isinstance(x, list):
        return [rounded(v) for v in x]
    if x is None:
        return None
    return float(format(float(x), ".10g"))


def audit(weak, passage, record):
    """Two orientations of the same mean and a separate closed Einstein control."""
    saved = passage["results"]["cycle"]["runs"]
    join = Join.saved(record)
    runs = {}
    for h in ("tau", "mu"):
        ref = saved[h+"_1"]
        path = Path.saved(weak, h, join.initial)
        end = float(ref["turn_vR"])/path.initial
        runs[h+"_contract"] = trial(path, join, ref, end=.95)
        runs[h+"_expand"] = trial(path, join, ref, end=end)
        path = Path.saved(weak, h, 1.)
        # Same shear and units, a different reference slice for the imported amplitudes.
        for label, key in (("immediate", "no_pause_path"), ("delayed", "pause_path_after_turn")):
            saved_in = ref[key]["inward_field"]
            state = np.array(saved_in["amplitudes"], float)@np.array([1., 1j])
            r = float(saved_in["vR"])/path.initial
            runs[h+"_loaded_"+label] = trial(path, replace(join, initial=1.), ref, r, 1., state)
        for unit in (1, .1):
            name = h+"_"+str(unit)
            path = Path.saved(weak, h, unit)
            strength = 1 if h == "tau" else 256
            runs[name+"_closed"] = trial(path, Round(strength), saved[name])
        require("out_e" in runs[h+"_expand"]["stations"]
                and "in_field" in runs[h+"_1_closed"]["stations"], "missing resonance")
    runs["mu_same_strength"] = trial(Path.saved(weak, "mu", 1.), Round(1), saved["mu_1"])
    # Alternative trace normalization suggested by the orbit-normalized action.
    ref = saved["tau_1"]
    path = Path.saved(weak, "tau", join.initial)
    runs["tau_orbit_weight"] = trial(path,
                                     replace(join, source_weight=(2*pi*pi)**2),
                                     ref, end=float(ref["turn_vR"])/path.initial)
    require("out_field" not in runs["mu_same_strength"]["stations"], "reach comparison")
    budget = {k: local_budget(join, runs[k], ORBIT if k == "tau_orbit_weight" else 1.)
              for k in ("tau_expand", "mu_expand", "tau_orbit_weight")}
    return {"runs": rounded(runs), "local_budget": rounded(budget),
            "scope": "conditional averaged scale equations with no pauses",
            "assumptions": ["pair of charge-conjugate copies, no mutual interaction",
                            "homogeneous radial scalar with test quartic 1/8, prepared at rest",
                            "positive heavy spatial sign, three longitudinal modes",
                            "mean join from archived shear or separate closed 4D comparison",
                            "local budget only for positive distributed contents, homogeneous trace rate and lapse"],
            "units": "proper energy in inverse initial radius, proper time in initial radius",
            "reference_Ri_join": join.initial, "shear": join.shear,
            "closed_strength": {"tau": 1, "mu": 256, "mu_same_strength": 1},
            "history_selected_by_full_action": False, "physical_prediction": False,
            "relative_error": None, "empirical_reference": None}
