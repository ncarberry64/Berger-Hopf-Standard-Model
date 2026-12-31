"""Read natural turns, accumulated work and transmitting amplitudes from one continuation."""
import numpy as np

from . import sustain_balance, sustain_feedback, sustain_limit, sustain_motion
from .equilibrium_memory import parts
from .gap_metric import require
from .pattern_history import CELLS, LONG
from .pattern_motion import sample
from .preparation_history import errors
from .recirc_loop import T
from .sustain_history import ARMS


def read(response, x):
    a = sample(response, x)
    a["delay"] = parts(response.layer, x["states"].T)[8].T
    return a


def report(response, raw, cuts):
    base = read(response, raw["e"])
    ledger, cases = {}, {}
    for k, row in raw.items():
        h = row["h"]
        require(np.array_equal(row["states"][0], cuts[k]["state"]), "starting history")
        checks = errors(response.layer, h)
        totals = h["total"]
        live = totals-h["cut"]-h["shear"]
        ledger[k] = dict(checks=checks, live=live[::CELLS], total=totals[::CELLS],
                         contrast_min=h["contrast"].min(), contrast_max=h["contrast"].max(),
                         **{name: np.diff(h[name][::CELLS]) for name in
                            ("cut", "shear", "pressure_work", "angular_work", "charged")})
        if k == "e":
            continue
        other = read(response, row)
        m = sustain_motion.audit(response, base, other)
        budget = sustain_balance.audit(response, base, other, cuts["e"], cuts[k])
        action = sustain_limit.block(response, cuts["e"], cuts[k], raw["e"]["end"],
                                     row["end"], base, other)
        cases[k] = dict(**m, energy=budget, modes=action)
    return dict(ledger=ledger, cases=cases, first=cuts["e"]["turns"]+1, last=raw["e"]["end"]["turns"],
                visibility=sustain_feedback.observation(response, base))


def entire(response, initial, end, rows, key):
    """Joint cancellation test on the whole window from endpoints and the actual source power."""
    duration = len(rows)*LONG*T
    x, y = (np.subtract(c[key]["state"], c["e"]["state"]) for c in (initial, end))
    result = {}
    for k, (w, drive, project) in sustain_limit.sectors(response.layer).items():
        a, b = project(x), project(y)
        impulse = np.exp(-1j*duration*w)*b-a
        power = np.mean([r["modes"][k]["observed_rms"]**2 for r in rows])
        g = sustain_limit.gram(w, drive, duration)
        initial_floor = sustain_limit.minimum_rms(g, a, duration)
        result[k] = dict(start_norm=np.linalg.norm(a), norm=np.linalg.norm(b),
                         ratio=np.linalg.norm(b)/np.linalg.norm(a),
                         observed_rms=np.sqrt(power), start_rms_floor=initial_floor,
                         coherent_share=sustain_limit.minimum_rms(g, impulse, duration)**2/power,
                         parallel_reduction=-np.vdot(a, impulse).real/np.linalg.norm(a)**2,
                         relative_impulse=np.linalg.norm(impulse)/np.linalg.norm(a),
                         same_duration_future=sustain_limit.requirement(w, drive, b, duration))
    return result
