"""Recurrence of saved waveforms and loss bounds at arbitrary phases."""
import numpy as np

from .gap_metric import require


CELLS = 64
STEP = 2 * np.pi / CELLS
KEYS = ("signal", "current", "contrast")


def _num(value):
    return float(f"{value:.9g}")


def _mean(data):
    """Trapezoidal mean of a waveform along the last axis."""
    return ((data[..., 1:] + data[..., :-1]) * .5).mean(axis=-1)


def _errors(data, lag):
    """All adjacent pairs at one trial duration, scaled per observed channel."""
    windows = np.lib.stride_tricks.sliding_window_view(data, lag + 1, axis=0)
    a, b = windows[:-lag], windows[lag:]
    common = _mean((a + b) / 2)[..., None]
    scale = .5 * (_mean((a - common)**2) + _mean((b - common)**2))
    shift = _mean((a - b)**2)
    return np.sqrt(np.divide(shift, scale, out=np.zeros_like(shift), where=scale > 0))


def _scan(data, loss, excess):
    """One common start and lag for each comparison. Include both endpoints."""
    best = {}
    count = 0

    def pair(i, lag, err):
        work = loss[i + lag] - loss[i]
        return dict(start=int(i), lag=lag, errors=dict(zip(KEYS, map(_num, err))),
                    first_loss=_num(work), first_power=_num(work / (lag * STEP)),
                    minimum_energy_change=_num(excess[i] - excess[i + lag] - work))

    for lag in range(CELLS, (len(data) - 1) // 2 + 1):
        errors = _errors(data, lag)
        count += len(errors)
        if lag == CELLS:
            first = pair(0, lag, errors[0])
        for key, score in (("probe", errors[:, 0]), ("source", errors[:, 1:].max(axis=1)),
                           ("common", errors.max(axis=1))):
            i = np.argmin(score)
            if key not in best or score[i] < best[key][0]:
                best[key] = (score[i], pair(i, lag, errors[i]))
    return dict(pairs=count, first=first, **{k: v[1] for k, v in best.items()})


def _bounds(loss):
    """Bounds for any monotone interpolation, allowing saved decimal rounding."""
    require(loss[0] == 0 and loss[-1] < 1 and np.all(np.diff(loss) >= 0),
            "saved mixing loss")
    n = len(loss) - 1
    # Nine significant figures below one. Deduct rounding at both endpoints.
    minimum = np.array([max(0., np.min(loss[k:] - loss[:-k]) - 1.e-9)
                        for k in range(1, n)])
    duration = STEP * np.minimum(np.arange(1, n) + 2, n)
    rates = minimum / duration

    def lower(value):
        return float(np.floor(1.e12 * value) / 1.e12)

    return dict(cell_loss=lower(minimum[0]), flight_loss=lower(minimum[CELLS - 2]),
                power_from_two_steps=lower(min(rates)),
                power_from_one_flight=lower(min(rates[CELLS - 2:])),
                mean_power=_num(loss[-1] / (n * STEP)))


def _read(run):
    trace, cycles = run["trace"], run["cycles"]
    grid = np.arange(CELLS * cycles + 1) / CELLS
    require(cycles >= 2 and np.array_equal(trace["turns"], grid), "saved return grid")
    rows = np.column_stack([trace[k] for k in (*KEYS, "loss", "excess")])
    require(len(rows) == len(grid) and np.isfinite(rows).all(), "saved cycle samples")
    data, loss, excess = rows[:, :3], rows[:, 3], rows[:, 4]
    return dict(cycles=cycles, bounds=_bounds(loss), **_scan(data, loss, excess))


def audit(record):
    """Read only the saved outputs, without running or choosing a charged orbit."""
    runs = record["results"]["flow"]["runs"]
    return dict(
        status="conditional finite record comparison",
        assumptions=["Original closed optical histories and nine significant figures",
                     "Nondecreasing cumulative mixing between samples",
                     "Two adjacent sampled waveforms, each at least one flight"],
        steps_per_flight=CELLS, flight_time=_num(2 * np.pi),
        runs={key: _read(runs[key]) for key in ("1", "3", "5", "7", "minus", "plus", "time", "fine")},
        integration_error_certified=False, asymptotic_locking_decided=False,
        empirical_reference=None, relative_error=None, physical_prediction=False,
    )
