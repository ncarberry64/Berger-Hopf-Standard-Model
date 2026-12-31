"""Frozen pre-1174 comparisons and prospective windows for the continued trials."""
import numpy as np

from .gap_metric import require
from .pattern_history import LONG
from .pattern_motion import SIGNALS
from .sustain_history import ARMS, COUNT
from .sustain_read import entire


def windows(x):
    a = np.asarray(x)
    return a.reshape(-1, 4, *a.shape[1:]).mean(axis=1)


def interval(response, first, last, rows, old, key):
    """Each comparison keeps its own 1159-1162 RMS denominator."""
    def join(name):
        return np.concatenate([r[name] for r in rows])
    gains = {}
    for name in SIGNALS:
        initial = np.mean(np.square(old["rms"][name]["rms"][:4]))
        z = np.concatenate([r["rms"][name] for r in rows])
        gains[name] = np.sqrt(windows(z*z)/initial)
    scores = np.stack(list(gains.values()))
    initial = np.mean(old["pressure"]["pressure_rows"][:4], axis=0)
    rows4 = np.sqrt(windows(join("pressure_rows"))/initial)
    timing = {}
    for k in rows[0]["timing"]:
        values = np.concatenate([r["timing"][k] for r in rows])
        raw, left = values.sum(axis=0)
        timing[k] = np.sqrt(left/raw)
    levels = join("levels").sum(axis=0)
    energy = [rows[0]["energy"]["energy"][0]]+[r["energy"]["energy"][-1] for r in rows]
    energy = np.array(energy)
    budget = {}
    for k in ("pressure_work", "sky_work", "mixing"):
        budget[k] = sum(np.sum(r["energy"][k], axis=0) for r in rows)
    net = budget["pressure_work"].reshape(2, 2).sum(axis=0)-[0., budget["mixing"]]
    require(np.max(abs(net-energy[-1]+energy[0])) < 1.e-6*energy[0].sum(), "accumulated work")
    def angle(name):
        return np.concatenate([r["turn"][name] for r in rows])
    weights = angle("weight")
    angle2 = angle("angle_square")*weights
    turn = dict(rms_sine=np.sqrt(windows(angle2)/windows(weights)),
                share=windows(angle("aligned_share")*angle2)/windows(angle2),
                rms_acceleration=np.sqrt(windows(angle("acceleration_square"))))
    return dict(count=len(rows)*LONG, gains=gains, last={k: v[-1] for k, v in gains.items()},
                first=first["e"]["turns"]+1, end=last["e"]["turns"], pressure_gains=rows4,
                improved_windows=int(np.sum(scores.max(axis=0) < 1.)), energy=energy,
                energy_change=energy[-1]/energy[0]-1, total_change=energy[-1].sum()/energy[0].sum()-1,
                modal=entire(response, first, last, rows, key), budget=budget, timing_floor=timing,
                population_share=levels[0]/sum(levels), turn=turn)


def quality(records):
    cases = [row["cases"][k] for row in records for k in ARMS]
    def peak(key, name):
        return max(z[key][name] for z in cases)
    ledger = [y for row in records for y in row["ledger"].values()]
    checks = {k: max(y["checks"][k] for y in ledger) for k in ledger[0]["checks"]}
    checks["total_drift"] = max(np.ptp(np.concatenate([z["ledger"][k]["total"] for z in records]))
                                for k in ("e", *ARMS))
    checks["trace"] = peak("energy", "max_trace_error")
    checks["balance"] = peak("energy", "max_relative_residual")
    checks["dual_energy"] = max(abs(z["energy"]["energy"][-1][0]/(
        z["modes"]["diagonal"]["norm"]**2/2)-1) for z in cases)
    checks["moment"] = max(m["endpoint_error"] for z in cases for m in z["modes"].values())
    checks["turn"] = peak("turn", "relative_error")
    checks["turn_quadrature"] = peak("turn", "relative_quadrature")
    require(max(checks[k] for k in ("total_drift", "norm", "angular", "budget", "work", "trace")) < 1.e-8
            and checks["balance"] < 1.e-6 and checks["moment"] < 1.e-10
            and checks["dual_energy"] < 1.e-5 and checks["turn"] < 1.e-4
            and checks["turn_quadrature"] < 2.e-4, "resolution and conservation")
    return checks


def score(response, cuts, records, old):
    checks = quality(records)
    segments = {}
    mid = COUNT//2
    for label, i, j in [("first", 0, mid), ("second", mid, COUNT), ("whole", 0, COUNT)]:
        segments[label] = {k: interval(response, cuts[i], cuts[j], [row["cases"][k]
                                  for row in records[i:j]], old[k], k) for k in ARMS}
    return dict(checks=checks, segments=segments)
