"""Read the original traces without fitting a level or using overlap scores."""
import numpy as np

from .gap_metric import require


CELLS = 64  # intervals per return in both archived trace formats


def _rounded(values):
    return [round(float(x), 10) + 0.0 for x in values]


def _mean(rows):
    """Trapezoidal means over complete periods, counting each endpoint by half."""
    return (rows[:, :-1] + rows[:, 1:]).mean(axis=1) / 2


def _measure(values, cycles):
    """Retain within-return oscillations and changes at equal return phase."""
    rows = values[np.arange(cycles)[:, None] * CELLS + np.arange(CELLS + 1)]
    means = _mean(rows)
    return dict(mean=_rounded(means),
                centered_rms=_rounded(np.sqrt(_mean((rows - means[:, None])**2))),
                strict_reversals=(rows[:, :-1] * rows[:, 1:] < 0).sum(axis=1).tolist(),
                change_rms=_rounded(np.sqrt(_mean(np.diff(rows, axis=0)**2))))


def _read(run, current):
    trace, cycles = run["trace"], run["cycles"]
    grid = np.arange(cycles * CELLS + 1) / CELLS
    require(cycles >= 2 and np.array_equal(trace["turns"], grid), "saved return grid")

    def samples(key):
        values = np.asarray(trace[key], dtype=float)
        require(values.shape == grid.shape and np.isfinite(values).all(), "saved " + key)
        return values

    result = dict(cycles=cycles, current=_measure(samples(current), cycles),
                  signal=_measure(samples("signal"), cycles),
                  loss_increments=_rounded(np.diff(samples("loss")[::CELLS])))
    if current == "moment":
        result["contrast"] = _measure(samples("charge"), cycles)
    return result


def audit(opposing, preparation):
    """Summarize archived observations. Original preparation assumptions still apply."""
    fixed = opposing["results"]["response"]["runs"]
    moving = preparation["results"]["coupled"]["runs"]
    return dict(
        status="conditional sampled diagnostic",
        assumptions=["Original launches and dynamics retained",
                     "Moving layer includes reference stress subtraction",
                     "Uniform saved samples per optical return"],
        intervals_per_return=CELLS,
        opposing={key: _read(fixed[key], "moment") for key in ("neutral", "bare")},
        preparation={key: _read(moving[key], "current") for key in ("neutral", "joint", "push")},
        empirical_reference=None, relative_error=None, physical_prediction=False,
    )
