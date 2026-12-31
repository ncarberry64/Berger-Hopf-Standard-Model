"""A sufficient averaging length independent of beat phases and circuit timing."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"src"))

import numpy as np
from scripts import bhsm_replacement_work as driver
from bhsm.systems.gap_metric import require


def complex_matrix(paired):
    a = np.asarray(paired)
    return a[..., 0]+1j*a[..., 1]


def window_bound(row, key):
    """All backward double box averages longer than this increase continuously."""
    z = np.array([complex(m["frequency"], m["growth"]) for m in row["modes"]])
    rates = 2*z.imag
    require(min(rates) > 0, "growing branches")
    gram = complex_matrix(row["shapes"][key]["gram"])
    norm = np.sqrt(gram.diagonal().real)
    g = gram/np.outer(norm, norm)
    lam = 1j*(z.conj()[:, None]-z[None, :])
    bounds = 4*abs(g/lam)
    np.fill_diagonal(bounds, 0.)
    x = np.sqrt(rates*bounds.sum(axis=1))
    require(max(x) < 1., "sufficient spectral separation")
    lengths = -np.log1p(-x)/rates
    return dict(optical_length=max(lengths), circuits=max(lengths)/(2*np.pi), rows=lengths.tolist())


def read():
    data = json.loads((ROOT/driver.OUTPUT).read_bytes())
    require(data["checkpoint"] == driver.BASE and data["inputs_sha256_lf"] == driver.INPUTS,
            "same moving solution")
    return [dict(n=r["n"], **{k:window_bound(r, k) for k in ("shear", "charge")})
            for r in data["results"]["resolutions"]]


if __name__ == "__main__":
    print(json.dumps(read(), allow_nan=False, indent=2))
