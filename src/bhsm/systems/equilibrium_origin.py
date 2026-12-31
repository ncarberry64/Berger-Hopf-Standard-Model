"""Hindsight tests at stored resolution. Never advance or repair the release."""
from hashlib import sha256
import json

import numpy as np
from scipy.interpolate import make_interp_spline

from . import motion_mean, motion_speed
from .exchange_budget import envelope
from .exchange_levels import Levels
from .gap_metric import require
from .organize_flow import Response, environment, number
from .preparation_waves import Waves
from .recirc_loop import T

INPUTS = {
    "artifacts/systems/cycle_test.json": "21ce30ec785f1f1cc575f894f4a243ace92ef8232cb9511620ff4ea679f84e32",
    "artifacts/systems/recurrence_history.json": "371ea747704c94134ceb4888a4b7babe24518e177df1ddb037712cee114cefbc",
    "artifacts/systems/level_exchange_history.json": "889a233c40bcf6e979174bb591e2fd5fe56c2d846a1c1fe78663b1f1db516baa",
}
LIVE = 13.034
RADIUS2 = LIVE+53+.42


def _read(root, name):
    path = f"artifacts/systems/{name}.json"
    raw = (root/path).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == INPUTS[path], "matched predecessor "+name)
    return json.loads(raw)


def suffix(turns, margin):
    """End of the last failure of a sufficient strict inequality."""
    good = margin > 0
    require(np.isfinite(margin).all() and good[-1] and not good.all(), "mixed suffix test")
    last = np.flatnonzero(~good)[-1]
    return dict(first_pass=int(turns[good][0]), last_fail=int(turns[last]),
                last_margin=number(margin[last]), since=int(turns[last+1]),
                margin=number(min(margin[last+1:])))


def allowance(levels, observable, beta, gamma, cells):
    """Below-chord allowance for a real observable of a normalized column."""
    layer = levels.layer
    m, r = layer.loop, layer.r
    weight = np.sqrt(np.diag(Response(layer).shape))
    angular = np.sqrt(2*m.a)/layer.unit
    scale = np.sqrt(r.a.lam/r.omega2)
    energy = np.diag(levels.e)

    def upper(a, free, b):
        def comm(v):
            return 1j*(v@a-a@v)

        op = free+comm(levels.mass)
        linear = np.concatenate((
            comm(levels.spin)*angular[:, None, None]/np.sqrt(.5),
            comm(levels.magnetic)*scale[:, None, None]/np.sqrt(.6),
            comm(levels.direct)*weight[:, None, None]/np.sqrt(.25)))
        electric, strain, cross, mixed = motion_speed.envelopes(levels, weight, angular, scale, 1j*a)
        extra = (electric+strain*np.sqrt(RADIUS2/.25)+cross*RADIUS2/(2*np.sqrt(.5*.6))
                 +mixed*RADIUS2/(2*np.sqrt(.25*.6)))
        op += (linear@linear).sum(axis=0)/(4*b)-2*b*energy
        return b*(LIVE+.42)+np.linalg.eigvalsh(op)[-1]+extra

    speed = 1j*(energy@observable-observable@energy)
    current = upper(observable, 0, beta)
    curvature = upper(speed, 1j*(energy@speed-speed@energy), gamma)
    step = T/cells
    return dict(disturbance=number(current), curvature=number(curvature),
                allowance=number(current*step/2+curvature*step**2/8))


def separation(levels, rows, changes, cells):
    turns = np.array([x["turn"] for x in rows])
    q = np.eye(levels.size)-2*levels.p.T@levels.layer.r.mass@levels.p
    results = {}
    for name, op, beta, gamma in (("centroid", levels.v[0]/np.sqrt(3), .006, .1),
                                  ("contrast", q, .015, .69)):
        bound = allowance(levels, op, beta, gamma, cells)
        low = np.array([r[name][0] for r in rows])
        results[name] = dict(nodes=suffix(turns, low), grid=bound,
                             between=suffix(turns, low-bound["allowance"]),
                             refinement_142_144=changes[name])
    cap = motion_mean.inequality(levels, motion_mean.CHARGE, 1., 0., .00045)
    cap += .00045*(LIVE-motion_mean.LIVE)/.8
    mean = np.array([r["contrast"][1] for r in rows])
    results.update(mean_cap=number(cap), mean_screen=suffix(turns, mean-cap))
    return results


def occupation(rows):
    """Two-ended angle bound, then credit the motion transverse to that angle."""
    turns = np.array([x["turn"] for x in rows])
    g = np.array([x["occupations"][3] for x in rows])
    i = int(np.flatnonzero(turns == 145)[0])
    length = np.array([x["rate_integral"] for x in rows[i:]])
    ray = np.array([x["ray_change"] for x in rows[i:]])
    theta = np.arcsin(np.sqrt(g[i-1:]))
    left, right = theta[:-1], theta[1:]
    center = (left+right)/2
    lower, upper = center-length/2, center+length/2
    gap = 2*(np.cos(right-left)-1+ray**2/2)/(np.cos(left)*np.cos(right))
    reserve = np.minimum(np.sin(2*lower), np.sin(2*upper))**2*gap/4
    require(min(lower) > 0 and max(upper) < np.pi/2 and min(gap) > 0
            and min(length**2-reserve) > 0, "regular two-ended angle chart")
    protected = np.sin(center-np.sqrt(length**2-reserve)/2)**2
    threshold = (1+np.sqrt(1-(31/32)**2))/2
    weight = motion_speed.WEIGHT
    tail = suffix(turns[i:], protected-weight)
    active = turns[i:] >= tail["since"]
    length_slack = 2*(center-np.arcsin(np.sqrt(weight)))-length
    live = motion_mean.LIVE
    require(rows[tail["since"]-turns[0]-1]["live"] < live, "rotation budget at entrance")
    q = (13-live-.111)/66
    ratio = .0051/np.sqrt(weight*q)+.66*np.sqrt((66-(13-live-.42)/(1-weight))/weight)
    return dict(overlap_threshold=number(threshold), overlap=suffix(turns[i:], protected-threshold),
                weight=weight, endpoints=suffix(turns, g-weight),
                length_only=suffix(turns[i:], np.sin(lower)**2-weight),
                transverse=tail, length_slack=number(min(length_slack[active])),
                negative_floor=number(q), rotation_floor=number(13-ratio),
                speed_floor=number((13-ratio)*np.sqrt(weight*q)))


def cut(layer, saved, correction, *, check_join=True):
    """Instantaneous cut from both sides and a forward bound independent of local velocity."""
    m, skin, w = layer.loop, layer.skin, Waves(layer)
    n, p = layer.n, len(skin.k2)
    trace = np.asarray(saved["trace"])
    eps, cells = saved["model"]["eps"], saved["model"]["cells"]
    z = np.asarray(saved["state"])[layer.size:]
    _, _, memory, _, v, d, _, _, delay, _ = np.split(z, np.cumsum([n, n, n, p, p, 4, 4, w.n, w.n]))
    gap = trace[0, :n]-memory-skin.u@v
    shear = w.split*(trace[0, n:n+w.n]-delay+w.k@d)
    back = (trace[-1, :n]-skin.u@v)/(1-2*eps)
    stress = w.split*(trace[-1, n:n+w.n]+w.k@d)/(1-2*eps)
    err = max(np.linalg.norm(back-gap), np.linalg.norm(shear-stress))
    if check_join:
        require(err < 1.e-10, "two-sided contact reconstruction")
    factor = 2*eps*(1-eps)/T
    delta = np.sqrt(min(skin.floor(a) for a in (gap, gap-correction)))
    spline = make_interp_spline(np.linspace(0., T, cells+1), trace, k=5)
    old = max(np.linalg.norm(spline.c[:, -layer.degree-4:-4]/np.sqrt(m.a), axis=1))
    slopes = spline.derivative().c[:, :n]
    dep = np.sqrt(np.max(np.sum(slopes*(slopes@skin.residual), axis=1)))
    rot = max(np.linalg.norm(m.rot@a) for a in (memory, memory+correction))
    force = np.linalg.norm((m.rot@m.k)*np.sqrt(m.a), 2)*(old+np.sqrt(2*RADIUS2))
    drift = dep+np.sqrt(np.linalg.eigvalsh(skin.residual)[-1])*(rot+force)
    duration = delta/drift
    require(0 < duration < T, "forward mismatch cone")
    return dict(turn=saved["turns"], join_error=number(err),
                stored_rate=number(factor*(gap@m.q@gap+shear@w.q@shear)),
                unavoidable_gap=number(delta), drift_cap=number(drift),
                duration=number(duration), extra_loss_floor=number(factor*delta**2*duration/3))


def supports(layer, anchors, blocks):
    d, m = motion_mean.geometry(layer), layer.loop
    cuts, windows = [], []
    previous = None
    for saved in anchors:
        moment, info = motion_mean.endpoint(layer, saved)
        _, correction = motion_mean.endpoint(layer, saved, discrepancy=True)
        cuts.append({**info, **cut(layer, saved, correction)})
        if previous is not None:
            rows = blocks[len(windows)]
            jump = (moment-previous)/(T*len(rows))
            proxy = -d@np.mean([x["mean_source"] for x in rows], axis=0)
            field = proxy+jump
            pressure = np.mean([x["mean_load"] for x in rows], axis=0)*np.sqrt(6)/m.scale
            residual = np.mean([x["static_residual"] for x in rows], axis=0)
            out = dict(first=rows[0]["turn"], last=rows[-1]["turn"],
                       mean_signal=number(m.read@field), end_term=number(m.read@jump),
                       field_norm=number(np.linalg.norm(field)),
                       mean_pressure=number(np.linalg.norm(pressure)),
                       relative_residual=number(np.linalg.norm(residual)/np.linalg.norm(pressure)))
            if "geometric_mean" in rows[0]:
                measured = np.mean([x["geometric_mean"] for x in rows], axis=0)
                out["measured_error"] = number(np.linalg.norm(measured-field))
            windows.append(out)
        previous = moment
    return dict(cuts=cuts, windows=windows)


def counterexamples(origin, rows):
    first = origin["periods"]
    all_rows = first+rows

    def data(name, old=None):
        return np.array([x[old or name] for x in first]+[x[name] for x in rows])

    contact, shear = data("contact", "contact_loss"), data("shear", "shear_loss")
    transfer = data("net_to_parent")
    loss = contact+shear
    cumulative = np.cumsum(loss)
    residual = np.linalg.norm([x["static_residual"] for x in rows], axis=1)
    require(max(abs(cumulative-data("total_loss", "cumulative_loss"))) < 1.e-7
            and max(abs(np.array([x["live"] for x in rows])+cumulative[len(first):]
                        -origin["energy"])) < 1.e-7, "matched energy ledger")

    def least(values):
        j = int(np.argmin(values))+len(all_rows)-len(values)
        return dict(turn=all_rows[j]["turn"], value=number(min(values)), loss=number(loss[j]))

    return dict(initial_gap=origin["initial_mismatch"], first_loss=number(loss[0]),
                negative_transfers=int(sum(transfer < 0)),
                first_return=int(np.flatnonzero(transfer < 0)[0]+1),
                nearest_zero_transfer=least(abs(transfer)), smallest_loss=least(loss),
                smallest_pressure_residual=least(residual),
                smallest_ray_change=least(data("ray_change", "charged_ray_change")),
                min_contact=number(min(contact)), min_shear=number(min(shear)),
                min_shear_two=number(min(data("shear_two"))),
                min_shear_four=number(min(data("shear_four"))),
                last_loss=number(loss[-1]), total_loss=number(cumulative[-1]),
                angular_error=max([origin["checks"]["angular"]]+[x["checks"]["angular"] for x in rows]))


def audit(electron, record, root):
    """Join the disjoint summaries at their shared restart boundaries."""
    beat = _read(root, "cycle_test")["results"]["beat"]
    history = _read(root, "recurrence_history")
    parts = [history["early"], history["late"], _read(root, "level_exchange_history"), record]
    anchors = [beat["restart"]]+[part["restart"] for part in parts]
    blocks = [part["periods"] for part in parts]
    model = anchors[0]["model"]
    origin = beat["matched"]
    require([x["turns"] for x in anchors] == [36, 144, 288, 432, 864]
            and all(x["model"] == model for x in anchors)
            and (model["winding"], model["degree"], model["radial_order"],
                 model["cells"], model["eps"]) == (5, 7, 10, 192, .25)
            and origin["energy"] < LIVE, "matched path")
    for block, start, end in zip([origin["periods"]]+blocks, [0]+[x["turns"] for x in anchors[:-1]], anchors):
        require([x["turn"] for x in block] == list(range(start+1, end["turns"]+1)), "disjoint trips")
        loss = block[-1]["total_loss" if start else "cumulative_loss"]
        require(abs(sum(end["state"][-5:-3])-loss) < 1.e-7, "loss at restart")
    layer = environment(electron, 5, 7, 10)
    levels = Levels(layer)
    require(model["mass"] == layer.mass and model["scale"] == layer.loop.scale
            and model["mu"] == layer.r.a.mu and np.array_equal(levels.e, record["levels"])
            and envelope(layer, Response(layer))["shell_floor"] > LIVE, "release energy shell")
    rows = sum(blocks, [])
    return dict(first=1, last=864, first_charge_grid=37, first_rate_integral=145,
                failures=counterexamples(origin, rows),
                separation=separation(levels, rows, parts[0]["late_refinement"], model["cells"]),
                occupation=occupation(rows), **supports(layer, anchors, blocks),
                conditional=True, interval_certified=False, encapsulation_proved=False,
                physical_prediction=False)
