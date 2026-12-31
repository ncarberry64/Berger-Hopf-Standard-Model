"""Finite pressure and field response over the longer unforced continuation."""
import numpy as np

from .gap_metric import require
from .pattern_history import CELLS, LONG, FAMILIES
from .pattern_motion import SIGNALS, window, weights
from .pattern_memory import folded


def squared(a):
    return np.sum(abs(a)**2, axis=-1)


def shape(x, y):
    """Distance from the instantaneous complex line, normalized on each trajectory."""
    x = x/np.sqrt(squared(x))[:, None]
    y = y/np.sqrt(squared(y))[:, None]
    return y-x*np.sum(x.conj()*y, axis=-1)[:, None]


def response_rms(base, other):
    """Compare complete spatial readings, with no common score or adjustable weights."""
    rows = {}
    for k in SIGNALS:
        x = shape(base[k], other[k]) if k == "column" else other[k]-base[k]
        rms = np.sqrt([weights()@squared(x[window(j)]) for j in range(LONG)])
        require(np.all(rms > 0), "moving field sensitivity")
        rows[k] = dict(rms=rms.tolist(), ratios=(rms/rms[0]).tolist(),
                       last_four_over_first_four=np.linalg.norm(rms[-4:])/np.linalg.norm(rms[:4]))
    return rows


def memory(layer, base, other, cuts):
    """Compare the full folded shear with the two recorded constant ray coordinates."""
    strain = (other["strain"]-base["strain"])[:, 1::2]
    diff = np.array(cuts[1]["trace"])-np.array(cuts[0]["trace"])
    actual = diff[:, layer.n+np.array([1, 7])]
    path = np.stack([strain[window(j)] for j in range(LONG)])
    expected = -.5*folded(path, .5)
    rates = (other["rate"]-base["rate"])[:, 1::2]
    err = np.max(abs(expected-actual))
    require(err < 1.e-12 and np.linalg.norm(rates[0]) > 0, "reflected shear memory")
    return dict(max_error=err, peak_departure=np.max(abs(actual), axis=0).tolist(),
                initial_rate=rates[0].tolist(), exact_sky_reset_requires=(rates[0]/2**LONG).tolist(),
                final_rate=rates[-1].tolist())


def ledger(records):
    """Both unforced parents receive their own departures from the previous cut."""
    cases = {}
    for key in FAMILIES:
        a, b = [records[s+"_"+key] for s in ("trials", "empty")]
        excess = a["live"]-b["live"]
        balance = np.max(abs(excess-excess[0]+a["mixing"]-b["mixing"]))
        require(balance < 1.e-8 and np.all(b["contrast"] == 0.), "two-parent energy")
        cases[key] = dict(excess=excess[::CELLS].tolist(), occupied_loss=a["mixing"][-1],
                          empty_loss=b["mixing"][-1], contrast_minimum=min(a["contrast"]),
                          balance=balance)
    return cases
