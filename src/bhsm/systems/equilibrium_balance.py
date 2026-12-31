"""Protected observables, live energy, replenishment and consistency diagnostics."""
import json

import numpy as np

from . import equilibrium_limit as limit
from . import equilibrium_live as live
from . import motion_mean, recurrence_joint
from .equilibrium_memory import History
from .gap_metric import require
from .motion_path import protection as floor
from .organize_flow import array, environment, number
from .recurrence_live import refine


def snapshots(layer, previous, root):
    def artifact(name):
        return json.loads((root/"artifacts"/"systems"/(name+".json")).read_bytes())
    a = artifact("cycle_test")
    b = artifact("recurrence_history")
    c = artifact("level_exchange_history")
    reader = History(layer)
    saved = [a["results"]["beat"], b["early"], b["late"], c, previous]
    return {str(part["restart"]["turns"]): reader.recover(part["restart"])[1] for part in saved}


def margins(initial, rows):
    ends = np.array([initial]+[r["endpoint"] for r in rows])
    change = np.diff(ends, axis=0)
    cost = change[:, 2]+2*change[:, 3]-30*change[:, 0]
    drift = cost+change[:, 8]
    margin = 4*(ends[:, 6]-.625)
    require(max(abs(np.diff(margin)+drift)) < 2.e-7, "transfer margin")
    future_min = np.minimum.accumulate(margin[::-1])[::-1]
    i = int(np.argmax(margin-future_min))
    j = int(i+np.argmin(margin[i:]))
    return dict(initial=number(margin[0]), final=number(margin[-1]),
                minimum=number(min(margin)), adverse=number(sum(cost)),
                maximum_drawdown=number(margin[i]-margin[j]),
                drawdown_interval=[rows[0]["turn"]-1+i, rows[0]["turn"]-1+j])


def protection(rows):
    def values(name):
        return np.asarray([r[name] for r in rows])
    lower = np.maximum(0., np.sqrt(values("ground_band")[:, 0])-values("max_two_step_defect"))**2
    geometric = np.linalg.norm(values("geometric_mean").mean(axis=0))
    pressure = values("static_residual").mean(axis=0)
    return dict(ground_min=number(lower.min()), ground_mean=number(values("ground_band")[:, 1].mean()),
                charge_sampled_min=number(min(values("contrast")[:, 0])),
                charge_mean=number(values("contrast")[:, 1].mean()), field=number(geometric),
                pressure_residual=array(pressure), speed_min=number(min(values("speed")[:, 0])),
                angular_error=number(max(x["checks"]["angular"] for x in rows)),
                final_ground=rows[-1]["ground"], last_live=rows[-1]["live"],
                last_contrast=rows[-1]["contrast"][-1])


def intervals(rows, size):
    def total(name):
        return np.array([r[name] for r in rows]).reshape(-1, size).sum(axis=1)
    net = total("net_to_parent")
    loss = total("contact")+total("shear")
    store = total("net_stored")
    require(max(abs(net-loss-store)) < 1.e-7, "exchange over grouped trips")
    return dict(length=size, count=len(net), returned=int(sum(net < 0)),
                minimum_supply=number(min(net)), minimum_loss=number(min(loss)),
                net_to_parent=array(net) if size >= 36 else [],
                mixing=array(loss) if size >= 36 else [])


def path(electron, layer, previous, case):
    rows = case["periods"]
    require(case["levels"] == previous["levels"] and case["last"] == case["restart"]["turns"] == 1152
            and [r["turn"] for r in rows] == list(range(865, 1153)), "uninterrupted continuation")
    saved = previous["restart"]
    if case["synchronized"]:
        saved, detail = History(layer).recover(saved, match=case["case"] != "trace")
        delta = detail["energy_change"]
        if case["case"] == "fine":
            saved = refine(saved)
    else:
        delta = 0.
    initial = previous["periods"][-1]["live"]+delta
    errors = np.array([r["representation"]["energy_change"] for r in rows])
    loss = np.array([r["contact"]+r["shear"] for r in rows])
    corrected = errors if case["synchronized"] else np.zeros_like(errors)
    balance = rows[-1]["live"]-initial+sum(loss)-sum(corrected)
    require(abs(balance) < 2.e-7, "closed energy including representation corrections")
    margin = None
    if case["case"] != "reference":
        c = np.array(previous["periods"][-1]["amplitudes"])
        begin = floor(np.array(previous["levels"]), np.sum(c**2, axis=0)[None, :], initial)[0]
        margin = margins(begin, rows)
    count = sum(r["representation"]["recorded"] < r["representation"]["minimum"] for r in rows)
    return dict(initial_live=number(initial), change_at_start=number(delta), balance=number(balance),
                loss=number(sum(loss)), repairs=number(sum(corrected)),
                absolute_repairs=number(sum(abs(corrected))), incompatible_before_repair=count,
                worst_fresh_defects=array(np.max([r["representation"]["defects"] for r in rows], axis=0)),
                protected=protection(rows), limit=limit.windows(rows), margin=margin,
                mean=motion_mean.measure(electron, rows, saved, case["restart"]),
                charge=recurrence_joint.charge_screen(layer, rows),
                ledger=recurrence_joint.summary(layer, rows),
                halves=[recurrence_joint.summary(layer, rows[i:i+144]) for i in (0, 144)],
                windows=[intervals(rows, width) for width in (1, 12, 36, 72, 144, 288)])


def compare(case, reference):
    count = len(case["periods"])
    require(count <= len(reference["periods"]), "comparison length")
    def difference(k):
        arr = np.array([r[k] for r in case["periods"]])-np.array([
            r[k] for r in reference["periods"][:count]])
        if k == "contrast":
            arr = arr[:, 1]
        if arr.ndim == 2:
            arr = np.linalg.norm(arr, axis=1)
        def rms(a):
            return number(np.sqrt(np.mean(a*a)))
        return dict(peak=number(max(abs(arr))), final=number(arr[-1]),
                    by36=[rms(x) for x in arr.reshape(-1, 36)])
    return {k: difference(k) for k in ("contrast", "ground", "geometric_mean", "mean_load",
                                      "contact", "shear", "live", "ray_change")}


def forward(layer, case):
    """Angular distance to the protection threshold, with the least favorable driving."""
    from . import equilibrium_origin, motion_speed
    from .organize_flow import Response
    from .recirc_loop import T

    levels, r = live.Levels(layer), layer.r
    i = levels.first
    p = np.zeros((levels.size, levels.size))
    p[i, i] = 1.
    scale = np.sqrt(r.a.lam/r.omega2)
    weight = np.sqrt(np.diag(Response(layer).shape))
    angular = np.sqrt(2*layer.loop.a)/layer.unit

    def off(v):
        return (v@(np.eye(levels.size)-p))[..., i, :]

    rows = np.vstack([angular[:, None]*off(levels.spin)/np.sqrt(.5),
                      weight[:, None]*off(levels.direct)/np.sqrt(.25),
                      scale[:, None]*off(levels.magnetic)/np.sqrt(.6)])
    a, b, c, d = motion_speed.envelopes(levels, weight, angular, scale, 1j*p)
    fixed = np.linalg.norm(off(levels.mass))+a
    linear = np.linalg.norm(rows, 2)+b/np.sqrt(.25)
    quadratic = .5*np.hypot(c/np.sqrt(.5*.6), d/np.sqrt(.25*.6))
    require(fixed < .002 and linear < .106 and quadratic < .001 and
            min(levels.e) == -26.5 and levels.e[i] == 6.5, "outward speed")

    def rate(g, h):
        radius = np.sqrt(h+.42+53-66*g)
        return .002+.106*radius+.001*radius**2

    path, end = case["periods"], case["restart"]
    cutoff = motion_speed.WEIGHT
    cells = end["model"]["cells"]
    require(min(x["ground_band"][0] for x in path) > cutoff and
            max(x["live"] for x in path) < 8.50, "protected samples")
    angle = np.arcsin(np.sqrt(min(x["ground_band"][0] for x in path)-1.e-6))
    interior = np.sin(angle-rate(cutoff, 8.50)*T/(2*cells))**2
    require(interior > cutoff, "no between-sample escape")

    col = levels.amplitudes(np.asarray(end["state"][:layer.size]))
    g = abs(col[i])**2/np.vdot(col, col).real
    require(abs(g-path[-1]["ground"]) < 1.e-7 and path[-1]["live"] < 8.19, "launch at 1152")
    theta = np.linspace(np.arcsin(np.sqrt(cutoff)), np.arcsin(np.sqrt(g-1.e-6)), 1025)
    duration = sum(np.diff(theta)/rate(np.sin(theta[:-1])**2, 8.19))
    return dict(fixed=number(fixed), linear=number(linear), quadratic=number(quadratic),
                interior=number(interior), start=number(g), duration=number(duration),
                trips=number(duration/T), contact=equilibrium_origin.cut(layer, end, 0., check_join=False))


def audit(electron, previous, archive, root):
    layer = environment(electron, 5, 7, 10)
    cases, probes = archive["cases"], archive["probes"]
    data = {k: path(electron, layer, previous, v) for k, v in cases.items()}
    for k in ("fine", "matched", "trace"):
        data[k]["forward"] = forward(layer, cases[k])
    controls = {}
    for k, trial in probes.items():
        rows = trial["periods"]
        require([r["turn"] for r in rows] == list(range(865, 1009)), "paired controls")
        controls[k] = dict(conditions=trial["disturbance"], protected=protection(rows),
                           differences=compare(trial, cases["matched"]),
                           loss=number(sum(r["contact"]+r["shear"] for r in rows)))
    _, repair = History(layer).recover(previous["restart"], match=True)
    return dict(snapshots=snapshots(layer, previous, root), synchronized_start=repair,
                paths=data, comparisons={k: compare(cases[k], cases["matched"])
                                         for k in live.CASES if k != "matched"},
                disturbances=controls, onset_identified=False, physical_electron_proved=False)
