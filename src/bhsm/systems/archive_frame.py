"""Recover the signed real coordinates of the archived charged sidebands."""
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import numpy as np

from .gap_metric import require

_DIGEST = {
    16: "470ea6f51c2eb089cb589e94da70578db1941a77824d1d9e215eb6a53750c32f",
    24: "0380b31d165830b69facce9d0916ce006e6a987d2d4eb8831fb8d38475bda4f0",
}


@lru_cache(maxsize=2)
def frame(n):
    path = Path(__file__).resolve().parents[3]/"artifacts"/"systems"/f"even_frame_{n}.npz"
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == _DIGEST[n], "archived coordinate frame")
    with np.load(BytesIO(raw), allow_pickle=False) as data:
        arrays = dict(data)
    for a in arrays.values():
        a.setflags(write=False)
    return arrays


_active = ContextVar("archived_primary", default=None)


@contextmanager
def archive_frame(n):
    """Orient only the response being rebuilt for an existing coefficient file."""
    token = _active.set(n)
    try:
        yield
    finally:
        _active.reset(token)


def orient(vec, pivots):
    """Signed 1-based indices refer to large entries in the original columns."""
    require(vec.shape == (len(pivots),)*2, "archived sector size")
    entries = vec[np.abs(pivots)-1, np.arange(len(pivots))]
    require(np.all(abs(entries) >= .99*np.max(abs(vec), axis=0)), "archived sector pivots")
    vec *= np.sign(entries)*np.sign(pivots)


def primary(vec, j):
    n = _active.get()
    if n is not None:
        orient(vec, frame(n)[f"primary_{j}"])


def restore(d, local, pole, physical, z):
    """Eliminate path coordinates in the local factorization before comparison."""
    x = physical[d.c:]
    rates = (z-d.rates)*d.g.diagonal()[d.c:d.s]
    optical = (d.h[d.c:d.s, d.s:]@x)/rates
    w = np.r_[physical[:d.c], optical, x]
    g = d.g@w
    residual = d.h@w-z*g
    # The pencil is complex symmetric. Compare the independent contour solve
    # with the frequency shift measured on the held-fixed archived column.
    shift = (w@residual)/(w@g)
    # First-order sensitivity to the charged spectral block is
    # ||w_ch||^2 / |w^T G w|. Budget one epsilon of its diagonal scale
    # per backend, with a separate unchanged limit on unexplained drift.
    sensitivity = np.linalg.norm(w[:d.n])**2 / abs(w@g)
    scale = max(abs(d.h.diagonal()[:d.n]))
    budget = max(1.e-13, 2*np.finfo(float).eps*scale*sensitivity)
    require(abs(pole-z) < budget and abs((pole-z)-shift) < 1.e-13,
            "archived eigenfrequencies")
    require(max(abs(residual)) < 1.e-10 and
            np.linalg.norm(w-local) < 1.e-9*np.linalg.norm(w), "archived mode residual")
    return w
