"""Local disturbances about the moving buildup, separate from candidate returns."""
import numpy as np

from .equilibrium_live import advance
from .equilibrium_memory import History, energy, parts
from .exchange_levels import Levels
from .gap_metric import require
from .organize_flow import environment, number
from .preparation_force import Stresses
from .recurrence_live import Reader

PROBES = ("column_plus", "column_minus", "layer_plus", "layer_minus")


def disturb(levels, memory, saved, name):
    require(name in PROBES, "local controls")
    layer = levels.layer
    st = Stresses(layer, subtract_reference=False)
    m = layer.loop
    state = np.array(saved["state"])
    x = state[:layer.size]
    left, right, _, _, vel, d, _, _, _, work = parts(layer, state)

    def cost():
        a, b = layer.shifted(layer.sources(x)[2], left, right, vel)
        strain = memory.w.scale*d
        load = st.evaluate(x, strain)[0]
        return (layer.bare(x)+strain@load+layer.mass*(vel@vel)/2
                +((a*a+b*b)@(1/m.a))/2+energy(memory.angular, right))

    def marker():
        c = levels.amplitudes(x)
        q = levels.p@c
        return dict(ground=number(abs(c[levels.first])**2),
                    positive=number(sum(abs(c[levels.e > 0])**2)),
                    contrast=number(1-2*np.vdot(q, layer.r.mass@q).real))
    value, before = cost(), marker()
    step = .01 if name.endswith("plus") else -.01
    if name.startswith("column"):
        c = levels.amplitudes(x)
        j = slice(levels.first, levels.first+2)
        magnitudes = abs(c[j])
        co, si = np.cos(step), np.sin(step)
        new = np.array([[co, -si], [si, co]])@magnitudes
        require(min(new) > 0, "preserved relative phases")
        c[j] *= new/magnitudes
        q = levels.p@c
        x[:2*len(q)] = np.r_[q.real, q.imag]
    else:
        vel[1] += step
    change = cost()-value
    k = m.k*(~layer.mean[:, None])
    movable = right*(~layer.mean)
    dark = movable-m.bulk@k@np.linalg.solve(k.T@m.bulk@k, k.T@movable)
    factor = np.sqrt(1-change/energy(memory.angular, dark))
    prior = energy(memory.angular, right)
    right += (factor-1)*dark
    work[2] += energy(memory.angular, right)-prior
    defect = cost()-value
    require(abs(defect) < 1.e-11, "equal-energy perturbation")
    return dict(saved, state=state.tolist()), dict(before=before, after=marker(), step=step,
                                                  factor=number(factor), exchange=number(change),
                                                  error=number(defect))


def run(electron, record, name, count=144, tick=None):
    layer = environment(electron, 5, 7, 10)
    levels, reader = Levels(layer), Reader(layer)
    m = History(layer)
    initial, _ = m.recover(record["restart"], match=True)
    state, change = disturb(levels, m, initial, name)
    rows = []
    for _ in range(count):
        row, state = advance(reader, levels, m, state)
        if tick is not None:
            tick(row)
        keys = ("turn", "ground", "ground_band", "sign_band", "geometric_mean", "mean_load",
                "static_residual", "shear", "contact", "contrast", "speed", "live",
                "checks", "max_two_step_defect", "ray_change")
        data = {k: row[k] for k in keys}
        data["correction"] = row["representation"]["energy_change"]
        rows.append(data)
    return dict(case=name, disturbance=change, first=865, last=rows[-1]["turn"], periods=rows)
