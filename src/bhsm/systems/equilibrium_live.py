"""Test dynamic equilibrium after the saved buildup. No state is steered toward a target."""
import numpy as np

from .cycle_drag import harmonic
from .equilibrium_memory import History
from .exchange_levels import Levels, real_imag
from .gap_metric import require
from .motion_path import protection
from .organize_flow import Response, array, environment, number
from .recurrence_live import Reader, refine

CASES = ("reference", "matched", "fine", "trace")


class Observations:
    def __init__(self, levels):
        self.l = levels
        self.samples = []
        self.offset = Response(levels.layer).offset

    def __call__(self, x, source, a, b, strain, pressure, dx):
        l = self.l
        c = l.amplitudes(x)
        dc = l.amplitudes(dx)
        speed = np.linalg.norm(dc-c*np.vdot(c, dc)/np.vdot(c, c))
        field = (a+b-self.offset)/l.layer.loop.scale
        self.samples.append((c, speed, field))

    def report(self, row):
        l = self.l
        c, speed, field = map(np.asarray, zip(*self.samples))
        weights = abs(c)**2
        p = weights[:, l.e > 0].sum(axis=1)
        g = weights[:, l.first]
        def band(v):
            return array([np.min(v), harmonic(v, 0).real, np.max(v)])
        end = protection(l.e, weights[-1:], row["live"])[0]
        prod = 2*c[:, l.first, None].conj()*c[:, l.first-np.arange(1, 4)]
        v = np.array([harmonic(prod[:, k], 14+2*k) for k in range(3)])
        return dict(ground=number(g[-1]), ground_band=band(g), sign_band=band(p),
                    speed=band(speed), geometric_mean=array(harmonic(field, 0).real),
                    projected=band(field@l.layer.loop.read), endpoint=array(end),
                    paired=real_imag(v), minimum_field=number(min(np.linalg.norm(field, axis=1))))


def advance(reader, levels, memory, state, *, correct=True):
    obs = Observations(levels)
    row, new = reader.flight(state, detail=True, observe=obs)
    restored, info = memory.recover(new)
    row["representation"] = info
    row["integrated_live"] = row["live"]
    if correct:
        row["live"] = number(row["live"]+info["energy_change"])
        new = restored
    row.update(obs.report(row))
    return row, new


def run(electron, record, case, count=288, tick=None):
    require(case in CASES and record["restart"]["turns"] == 864, "saved release at 864")
    layer = environment(electron, 5, 7, 10)
    levels, reader = Levels(layer), Reader(layer)
    start = record["restart"]
    memory = History(layer, start["model"]["cells"])
    corrected = case != "reference"
    if corrected:
        start, _ = memory.recover(start, match=case != "trace")
    if case == "fine":
        start = refine(start)
        memory = History(layer, start["model"]["cells"])
    rows, state = [], start
    for _ in range(count):
        row, state = advance(reader, levels, memory, state, correct=corrected)
        rows.append(row)
        if tick is not None:
            tick(row)
    _, end = memory.recover(state)
    return dict(case=case, first=865, last=state["turns"], periods=rows, restart=state,
                end_check=end, levels=array(levels.e), synchronized=corrected)
