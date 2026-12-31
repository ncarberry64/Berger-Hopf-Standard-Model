"""Test instantaneous flux and field-line transport in the saved two-angle magnetic field."""
import numpy as np

from .circulation_moving import basis
from .gap_metric import require
from .parent_stationary_energy import model
from .pattern_closure import instantaneous
from .sustain_history import ARMS


def read(p, dp):
    """Line voltage on the central circle and linearized return on a transverse disk."""
    y = np.array([0., .5, 1.])
    q, dq = basis(y, 1, 0, len(p))
    grad = q+y[:, None]*dq
    a, mid, b = grad@p
    da, _, db = grad@dp
    require(abs(a) > 1.e-12 and abs(mid) > 1.e-12, "regular axis and center")
    # At y=1 the first longitude runs along the axis. The second is transverse.
    turns = b/a
    rate = (db-turns*da)/a
    return dict(modes=len(p), edge_gradient=[a, b], edge_gradient_rate=[da, db],
                center_gradient=mid, voltage=-2*np.pi*(q[1]@dp), axis_turns=turns,
                turns_rate=rate, trace=2*np.cos(2*np.pi*turns),
                trace_rate=-4*np.pi*np.sin(2*np.pi*turns)*rate)


def audit(electron, history):
    """Evaluate the actual potential rate, including its parent response, without a time step."""
    require(history["turns"] == 1431 and set(history["comparisons"]) == set(ARMS), "saved arms")
    rows = {"e": history["trials"]["e"], **history["comparisons"]}
    parent = model(electron, rows["e"]["model"]["mu"])
    layer = parent.layer
    results = {}
    for key, row in rows.items():
        state = np.asarray(row["state"])
        column = state[:layer.size]
        _, _, p, canonical = layer.r.unpack(column)
        dp = layer.r.unpack(instantaneous(parent, state, column)[1])[2]
        full = read(p, dp)
        lower = [read(p[:n], dp[:n]) for n in (14, 18, 22, 26)]
        require(len(p) == 27 and abs(full["trace"]-2) > .01, "isolated transverse fixed point")
        results[key] = dict(full=full, truncated=lower, canonical_only=read(p, canonical))
    return dict(status="instantaneous obstruction to smooth ideal transport in the optical model",
                assumptions=["signed charge-weighted potential and its full common-time rate",
                             "optical three-sphere with fixed spatial topology",
                             "smooth transport by a differentiable family of spatial diffeomorphisms",
                             "the instantaneous sector is invariant under both angular shifts"],
                cases=results, physical_prediction=False, empirical_reference=None, relative_error=None,
                grounding_verified=False, spacetime_topology_change_derived=False, restoring_force_derived=False)
