"""All-axis bound for the saved degree-one and degree-two log strain."""
from collections import defaultdict
from math import sqrt

import numpy as np

from . import deformation_basis as db, deformation_fields as df
from .gap_metric import require


def order_bound(bg, waves, count):
    """Parseval per signed curl, then a pointwise evaluation bound in each eigenspace."""
    groups = defaultdict(float)
    residual = 0.
    for key, tensor in waves.items():
        basis = db.basis(key, count)
        modes = basis.evaluate(bg.y)[2]
        c = np.einsum("y,ykij,yij->k", bg.w, modes.conj(), tensor)
        image = np.einsum("ykij,k->yij", modes, c)
        residual = max(residual, np.max(abs(image-tensor)))
        multiplicity = 1 if key == df.O else 2
        for curl, value in zip(basis.tensor_curl, c, strict=True):
            groups[int(curl)] += multiplicity*abs(value)**2
    require(residual < 1.e-10, "reconstruct the angular shear")
    total = sum(sqrt((k*k-4)*energy/5) for k, energy in groups.items())
    return dict(squared_by_curl={str(k): groups[k] for k in sorted(groups)},
                squared_norm=sum(groups.values()), projection_check=residual,
                max_frobenius_bound=total, length_log_bound=total/sqrt(2))


def audit(run, sol, fine, earlier):
    """Bound log length changes for any pair of reference unit directions at one point."""
    first = order_bound(run.bg, {k: run.fields[k].q for k in (df.A, df.B)}, run.response.d.pairs+1)
    second = order_bound(run.bg, {k: case.field.q for k, case in sol.items()}, fine["orders"][0])
    expected = earlier["geometry"]["second_squared"]
    require(abs(second["squared_norm"]-expected) < 1.e-12, "same five sectors")
    rows = []
    for a in (.005, .010):
        peak = a*first["length_log_bound"]+a**2*second["length_log_bound"]
        rows.append(dict(amplitude=a, max_absolute_log_ratio=peak, fractional_increase=np.expm1(peak)))
    return dict(first=first, second=second, samples=rows, order=2, higher_orders_bounded=False,
                interpretation="Two local directions at one point. No internal identification assumed.")
