"""Directional sensitivity of measured components to motions of one parent."""
import numpy as np
from scipy.linalg import eigh

from .equilibrium_memory import parts
from .gap_metric import require
from .pattern_history import frame, ray_direction
from .pattern_motion import SIGNALS, analyze, sample
from .preparation_waves import Waves


def compare(matrices, v):
    """Final over initial RMS in one tangent direction."""
    return {k: np.sqrt((v@r["grams"][-1]@v)/(v@r["grams"][0]@v)) for k, r in matrices.items()}


def bracket(matrices, *, late=False):
    """A dual combination supplies the lower bound. One direction supplies the upper."""
    # Mathematical witnesses from a preliminary minimax search on the returned Grams.
    names = ["column", "pressure", "strain"]
    weights = [.51580237, .41856269, .06563494]
    v = np.array([.82262154, .5685879, -.00126535])
    low, high = .986939, .986941
    if late:
        names = ["exchange", "pressure", "strain"]
        weights = [.226549965576, .007680048825, .765769985599]
        v = np.array([.350188336308, .357659088435, .865706708753])
        low, high = .968796, .968797
    v /= np.linalg.norm(v)
    combo = np.zeros((2, 3, 3))
    for key, weight in zip(names, weights, strict=True):
        g = np.array(matrices[key]["grams"])
        combo += weight*g[[0, -1]]/np.trace(g[0])
    margin = np.min(np.linalg.eigvalsh(combo[1]-low**2*combo[0]))
    result = compare(matrices, v)
    require(margin > 1.e-9 and max(result.values()) < high, "joint response bracket")
    return dict(lower=low, upper=high, active=names, weights=weights, minimum_eigenvalue=margin,
                witness=v.tolist(), gains=result, dual_eigenvalues=eigh(combo[1], combo[0], eigvals_only=True).tolist())


def audit(response, start, raw, previous):
    """Use recorded forces, with earlier pressure and total acceleration as controls."""
    cut = start["trials"]["e"]
    l = response.layer
    base = sample(response, raw["trials_e"])
    families = {(i, j): sample(response, raw[f"d{i}_{j}"]) for i in range(3) for j in (1, -1, 2, -2)}
    results, later = analyze(base, families)
    require(set(results) == set(SIGNALS) and max(r["relative_step_change"] for r in later.values()) < 2.e-6,
            "two disturbance sizes")
    q = frame(parts(l, np.asarray(cut["state"]))[6])
    ray = ray_direction(response, cut)
    force = previous["results"]["flights"]["e"]["recovery"]["direct"]["measured"][5:9]

    def axis(x):
        p = q@x
        return p/np.linalg.norm(p)

    w = Waves(l)
    pressure = -w.scale*base["pressure"][0]
    total = pressure-w.freq2*base["strain"][0]-w.k.T@base["sky"][0]
    axes = dict(sky=ray, load=axis(pressure), acceleration=axis(total), previous_pressure=axis(-np.array(force)))
    controls = {k: dict(direction=v.tolist(), gains=compare(results, v)) for k, v in axes.items()}
    require(np.linalg.norm(axes["acceleration"]-ray_direction(response, cut, total=True)) < 1.e-10,
            "direct total force")
    late = dict(outputs=later, joint=bracket(later, late=True),
                controls={k: compare(later, v) for k, v in axes.items()},
                early_witness=compare(later, np.array(bracket(results)["witness"])),
                windows=[[1, 4], [13, 16]])
    early = dict(status="conditional fixed-speed tangent comparisons on the electron release",
                assumptions=["rotation in the three-dimensional tangent of the four strain rates",
                             "unchanged incident histories and total energy at the cut",
                             "RMS over the final and first of four trips on the 384-cell clock"],
                basis=q.tolist(), outputs=results, controls=controls, joint=bracket(results),
                physical_prediction=False, stability_proved=False, empirical_reference=None, relative_error=None)
    return early, late
