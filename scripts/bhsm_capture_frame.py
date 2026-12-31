"""One-time capture of the coordinates used to write the legacy even loads.

Run from the source checkout with PYTHONPATH=src, one BLAS thread and the
original SkylakeX build. Never overwrite archived reference files on replay.
"""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_even_loads as ref
from bhsm.systems import triad
from bhsm.systems.gap_metric import require


def pivots(v):
    i = np.argmax(abs(v), axis=0)
    return ((i+1)*np.sign(v[i, np.arange(len(i))])).astype("<i2")


def capture(n):
    r = triad.start(ref.old.inputs(), n, ref.original.SETTINGS[n])
    with np.load(ref.path(f"loads_{n}.npz"), allow_pickle=False) as old:
        require(np.array_equal(r.zs, old["zs"]), "original frequency bytes required")
    d = r.response.d
    # Optical path factors are not unique. Only store physical coordinates.
    data = dict(columns=np.asarray(r.ws)[:, np.r_[:d.c, d.s:len(d.g)]])
    for j, (_, vec) in enumerate(r.response.p.mode.sectors):
        data[f"primary_{j}"] = pivots(vec)
    for k in (0, 2, 3):
        sidebands = triad.dm.transitions(r.bg, (k, 0), 0., r.orders[1])
        for j, vec in enumerate(sidebands.bases):
            data[f"axial_{k}_{j}"] = pivots(vec)
    path = ref.path(f"frame_{n}.npz")
    out = BytesIO()
    np.savez_compressed(out, **data)
    raw = out.getvalue()
    if path.exists():
        require(raw == path.read_bytes(), "capture differs from saved frame")
    else:
        with path.open("xb") as dest:
            dest.write(raw)
    print(path.name, sha256(raw).hexdigest(), flush=True)


if __name__ == "__main__":
    for order in (16, 24):
        capture(order)
