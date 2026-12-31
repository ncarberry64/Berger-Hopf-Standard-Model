"""Read the nonround trajectories, constraints and the maximum of forward time."""
from math import pi

import numpy as np

from .gap_metric import require
from .nonround_flow import Coupled, follow
from .nonround_action import boundary as radius_lapse
from .nonround_source import Source
from .nonround_history import boundary, local, endpoints
from .nonround_return import signed_budget, signed_rates


def readout(model, x, clocks, detailed=False):
    """One snapshot in the common coordinates. Weights include quadrature."""
    y, z, source = x[:98], x[98:], model.source
    energy, grad, _ = source.evaluate(y, z, False)
    edge = boundary(y)
    ph = source.diagnostics(z)
    f = source.evaluate(y, z, profile=True)
    block = f["block"]
    chi = block.grid.chi
    normal = f["normal"]
    row = dict(coordinate_time=clocks[0], proper_time=clocks[1], conformal_time=clocks[2],
               work_shape=clocks[3], work_lapse=clocks[4], work_shift=clocks[5],
               energy=energy, wall_clock_generator=energy/edge["lapse"],
               boundary=edge, scalar_change=z[0], scalar_momentum=z[1], **ph,
               normal_bulk=sum(normal), momentum_norm=np.linalg.norm(grad[86:]),
               radial_transport=block.shift@f["momentum"])
    if not detailed:
        return row
    loc = local(y, source.points, proper_profile=source.proper)
    p = np.array([5., 32., 27.])/64
    added = -model.eps*(p@grad[74:77])
    outside_n = (-model.eps*(np.cos(52*chi)@f["bulk_lapse"]-f["wall"]))
    outside_b = (-model.eps*((np.sin(4*chi)*np.cos(48*chi))@f["bulk_shift"]))
    # Check the boundary mass equation directly in the clock convention.
    wall_phi, wall_x = np.array([
        block.wall(f["q"][:, k], source.unpack(z)[2][:, k], f["j0"][k], f["jx"][k])
        for k in range(2)]).T
    mismatch = max(max(abs(wall_phi-f["phi"])), max(abs(wall_x-f["tangent"])))
    charge = abs(ph["charge"]-1)
    residual = max(abs(loc["probe"]+added),
                   np.max(abs(np.array(loc["lapse"])-model.eps*grad[74:86])),
                   np.max(abs(np.array(loc["shift"])-model.eps*grad[86:])),
                   abs(loc["canonical_energy"]+model.eps*energy))
    require(residual < 1.e-7 and charge < 1.e-9 and mismatch < 1.e-11, "coupled registers")
    shell = {}
    for i in range(4):
        part = (chi >= i*pi/16) & (chi < (i+1)*pi/16)
        shell[str(i+1)] = dict(normal=sum(normal[part]),
                               lapse=sum(f["bulk_lapse"][part]),
                               shift=sum(f["bulk_shift"][part]),
                               spatial=f["shape"][:, part].sum(axis=1))
    row.update(flow=loc["flow"], radial_quarters=shell, wall_current=[f["j0"], f["jx"]],
               wall_fields=[wall_phi, wall_x], max_constraint=residual,
               gravity_probe=loc["probe"], source_probe=added,
               omitted_lapse_13=loc["omitted_lapse_13"]+outside_n,
               omitted_shift_12=loc["omitted_shift_12"]+outside_b)
    return row


def trial(source, endpoint, strength=1., **kwargs):
    model = Coupled(source, strength, source.points)
    run = follow(model, endpoint, **kwargs)
    samples = run.pop("samples")
    xi, xf = samples[0][0], samples[-1][0]
    rows = [readout(model, x, clocks, j in (0, len(samples)-1))
            for j, (x, clocks) in enumerate(samples)]
    start, end = rows[0], rows[-1]
    max_work = max(abs(d["energy"]-start["energy"]-d["work_shape"]
                       -d["work_lapse"]-d["work_shift"]) for d in rows)
    defects = max(abs(d["charge"]-1) for d in rows)
    require(defects < 1.e-9 and max_work < 1.e-7 and run["max_constraint"] < 1.e-7,
            "charge, work or acceleration constraints")
    require(run["time_slopes_either_side"][0] > 0 > run["time_slopes_either_side"][1]
            and abs(run["near_zero"]) < 1.e-11 and run["neighbor"] > 1.e-8
            and run["pivot_overlap"] > .1 and run["projected_force"] > 1.e-4,
            "review the stationary time")
    require(all(a["proper_time"] < b["proper_time"] for a, b in zip(rows, rows[1:])),
            "clock orientation")
    speeds = [signed_rates(source, x[:98], x[98:]) for x, _ in samples]
    dt = end["coordinate_time"]
    costs = [dt*max(row[k] for row in speeds) for k in ("heavy_to_rest", "positive_to_negative")]
    budget = signed_budget(start["heavy"], start["negative_reference"], *costs)
    require(budget["heavy_charge_floor"]-1.e-10 < end["heavy"] <
            budget["heavy_charge_ceiling"]+1.e-10, "signed charge comparison")
    return {
        "preparation_vR": source.a0, "proper_carrier": source.proper,
        "include_legendre_factor": source.legendre, "radial_order": source.o,
        "gravity_points": source.points, "strength": strength,
        "initial_correction_norm": np.linalg.norm(xi[:98]-endpoint),
        "initial_constraint_iterations": run.pop("launch"),
        "constraint_and_fold": run,
        "max_charge_error": defects, "max_work_error": max_work,
        "sample_based_signed_budget": {**budget, "integral_estimates": costs},
        "start": start, "finish": end,
        "largest_sampled_heavy_change": max(abs(d["heavy"]-start["heavy"]) for d in rows),
        "trace": [[row[k] for k in ("coordinate_time", "proper_time", "conformal_time", "heavy", "field_charge",
                                    "normal_bulk", "momentum_norm", "scalar_change")]
                  +[row["boundary"][k] for k in ("A", "B", "R4", "lapse")]
                  for row in rows],
        "initial_vector": xi, "terminal_vector": xf,
    }


def compare(ref, other):
    a, b = ref["finish"], other["finish"]
    diffs = {k: abs(a[k]-b[k]) for k in (
        "coordinate_time", "proper_time", "heavy", "normal_bulk", "momentum_norm", "energy")}
    diffs["radius"] = abs(a["boundary"]["R4"]-b["boundary"]["R4"])
    diffs["configuration_norm"] = np.linalg.norm(ref["terminal_vector"][:37]
                                                  -other["terminal_vector"][:37])
    return diffs


def lift(y, order):
    """Represent an unchanged physical profile in a strictly larger nested basis."""
    old = (len(y)-2)//8
    require(old < order and len(y) == 8*old+2, "nested chart")
    q = 3*old+1
    def pad(arr):
        return np.pad(arr.reshape(-1, old), ((0, 0), (0, order-old))).ravel()
    return np.r_[y[0], pad(y[1:q]), y[q], pad(y[q+1:2*q]), pad(y[2*q:])]


def shape_check(endpoint, weak, passage, order, pivot, switch, ds):
    """Refit higher constraints from the same spatial profile without prescribing an orbit."""
    y = lift(endpoint, order)
    source = Source(y, weak, passage, "tau", "delayed", 24, 96, True, True)
    model = Coupled(source)
    run = follow(model, y, 56, ds, pivot, switch)
    samples = run.pop("samples")
    start, finish = samples[0][0], samples[-1][0]
    clocks = samples[-1][1]
    final = finish[:model.dim]
    enlarged = lift(final, order+1)
    probe = Coupled(Source(enlarged, weak, passage, "tau", "delayed", 24, 96, True, True))
    new_constraints = probe.system(np.r_[enlarged, finish[model.dim:]])[3]
    heavy = source.diagnostics(finish[model.dim:])["heavy"]
    require(abs(run["near_zero"]) < 1.e-11 and run["neighbor"] > 1.e-9
            and run["clock_curvature"] < 0 and run["projected_force"] > 1.e-5
            and run["max_constraint"] < 1.e-7, "shape resolution test")
    return dict(order=order, pivot=pivot, switch=switch, step=ds,
                source_correction_norm=np.linalg.norm(start[:model.dim]-y),
                initial_lapse=radius_lapse(start[:model.dim])[1],
                constraint_and_fold=run, coordinate_time=clocks[0], proper_time=clocks[1],
                final_radius=radius_lapse(final)[0], heavy=heavy,
                next_lapse=new_constraints[order+1], next_shift=new_constraints[-1],
                initial_vector=start, terminal_vector=finish)


def audit(weak, passage, witness, state):
    end = endpoints(witness, state)[1]
    def run(h="tau", prep="delayed", order=24, points=96, proper=True, leg=True,
            strength=1., **kw):
        source = Source(end, weak, passage, h, prep, order, points, leg, proper)
        return trial(source, end, strength, **kw)
    config = dict(steps=72, ds=.42, pivot=18, switch=.000645)
    trials = {h+"_"+prep: run(h, prep, **config) for h in ("tau", "mu")
              for prep in ("empty", "immediate", "delayed")}
    ref = trials["tau_delayed"]
    controls = {
        "independent_pivot": run(steps=96, ds=.30, pivot=19, switch=.00064),
        "higher_order": run(order=32, points=128, **config),
        "frozen_carrier": run(proper=False, leg=False, **config),
        "omit_legendre": run(leg=False, **config),
        "no_added_source": run(strength=0., **config),
    }
    changes = {k: compare(ref, entry) for k, entry in controls.items()}
    shapes = [shape_check(end, weak, passage, 13, 20, .000016, .35),
              shape_check(end, weak, passage, 14, -20, .00022, .55)]
    for k in ("independent_pivot", "higher_order"):
        d = changes[k]
        require(d["coordinate_time"] < 1.e-6 and d["radius"] < 1.e-6
                and d["heavy"] < 1.e-7, "refine return comparison")
    return {
        "scope": "conditional finite shape, radial flow and charged-source evolution",
        "assumptions": ["archived fine endpoint as seed, corrected velocities and multipliers",
                        "reflected equal halves, intrinsic charge-conjugate pair",
                        "real radial scalar with quartic 1/8, one heavy spin sign",
                        "signed canonical longitudinal field, no externally imposed hold"],
        "state_order": "q37 v37 m24 scalar_delta scalar_momentum then real-imag pairs of matter, Q, P",
        "trace_order": "t proper conformal heavy field_charge normal_bulk momentum_norm scalar_change A B R4 lapse",
        "integration": config,
        "runs": trials, "tau_delayed_controls": controls, "absolute_changes": changes,
        "higher_shape_tests": shapes, "endpoint_time_converged_in_shape_order": False,
        "freeze_after_clock_fold": False, "continuation_past_fold": False,
        "verified_continuum_history": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
