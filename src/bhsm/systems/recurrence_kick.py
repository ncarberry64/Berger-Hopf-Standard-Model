"""Two small relative phase changes at the saved turn-144 state."""
import numpy as np

from .gap_metric import require
from .organize_flow import environment, number
from .recurrence_live import advance, column, coordinates, loaded


def rotate(layer, start, phase):
    _, modes, band = coordinates(layer)
    state = np.array(start["state"])
    level = np.r_[modes[:, band[3]], np.zeros(layer.r.a.m)]
    before, _ = column(layer, loaded(layer, start))
    after = before+np.expm1(1j*phase)*(level@before)*level
    require(abs(np.linalg.norm(before)-np.linalg.norm(after)) < 1.e-12, "phase preserves norm")
    state[:2*layer.r.size] = np.r_[after.real, after.imag]
    return dict(start, state=state.tolist())


def audit(electron, first, later):
    layer = environment(electron, 5, 7, 10)
    start = first["restart"]
    normal = later["periods"][:8]
    results = {}
    for label, phase in [("advance", .05), ("delay", -.05)]:
        changed = rotate(layer, start, phase)
        rows, _ = advance(layer, changed, len(normal), detail=True)
        def energy(row):
            return row["live"]+row["total_loss"]
        def delta(key):
            return number(max(np.max(abs(np.asarray(row[key])-ref[key]))
                              for row, ref in zip(rows, normal)))
        results[label] = dict(phase=phase, impulse_work=number(energy(rows[0])-energy(normal[0])),
                              min_charge=number(min(row["contrast"][0] for row in rows)),
                              min_centroid=number(min(row["centroid"][0] for row in rows)),
                              min_contact=number(min(row["contact"] for row in rows)),
                              min_shear=number(min(row["shear"] for row in rows)),
                              largest_step_defect=number(max(row["max_two_step_defect"] for row in rows)),
                              max_change={k: delta(k) for k in ("contrast", "source_two", "shear_two",
                                                               "geometric_size", "contact")},
                              periods=rows)
    return results
