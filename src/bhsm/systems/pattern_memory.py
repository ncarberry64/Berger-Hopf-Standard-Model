"""Finite-flight return test for the full reflected shear distribution."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_waves import Waves

ARCHIVE = "artifacts/systems/moving_response.json"
DIGEST = "ff9e38eafbb5ced6c7182f5a97c64bbdc622092c09edc432f93038a139b0ea03"


def folded(trips, q):
    """Strain differences at a common phase, most recent flight last."""
    a = np.asarray(trips)
    require(-1 < q < 1 and a.ndim == 3 and a.shape[0] > 0 and a.shape[2] == 2,
            "reflected shears")
    row = np.zeros(a.shape[1:])
    for trip in a:
        row = q*row+trip
    return row


def split_trace(values, stride):
    """Two adjacent flights including both copies of their shared endpoint."""
    require(len(values) == 2*stride+1, "two traces")
    return np.stack([values[:stride+1], values[stride:]])


def compare(record, occupied, empty, layer, waves, cols, stride):
    """Check the unforced difference and the earlier, separate pulse response."""
    info = occupied["model"]
    require(info == empty["model"] and info["eps"] == .25 and info["cells"] == 384
            and occupied["turns"] == empty["turns"] == 1158, "incoming shear geometry")
    q = 1-2*info["eps"]
    trace = np.asarray(occupied["trace"])-np.asarray(empty["trace"])
    departure = waves.scale*trace[:, layer.n+np.array([1, 7])]
    # Underlying states were matched only at 1156, not again at 1157.
    actual = np.asarray(record["background"]["excess"]["trace"])[:, cols]
    trips = split_trace(actual, stride)
    expected = -(1-q)*folded(trips, q)
    require(max(abs(actual[0])) < 1.e-14 and info["cells"] % stride == 0, "common initial strain")
    same = slice(None, None, info["cells"]//stride)
    error = np.max(abs(departure[same]-expected))
    require(error < 1.e-13 and np.max(abs(waves.scale*trace[same, -3::2]-trips[1])) < 1.e-13,
            "two-flight constant shear coefficients")
    # One further trip could clear the whole sky only with this displacement.
    required = q*departure[0]/(1-q)
    mismatch = actual[-1]-required
    require(max(abs(mismatch)) > 1.e-5, "next reset fails continuity")

    first, second = record["launches"]
    magnetic = first["magnetic"]
    pulses = split_trace(np.asarray(magnetic["trace"])[:, cols], stride)
    correction = record["recovery"]["with_magnetic"]["correction"]
    for k, amp in zip(("uniform", "quadrupole", "magnetic"), correction, strict=True):
        pulses[1] += amp*np.asarray(second[k]["trace"])[:, cols]
    size_check = max(np.asarray(magnetic["change_on_halving"])[cols])
    middle = pulses[0, -1]
    require(max(abs(middle)) > 1000*size_check and max(abs(middle-pulses[1, 0])) < 1.e-11,
            "late pulse leaves shear displacement continuous")
    remaining = -(1-q)*folded(pulses, q)
    return dict(archive_error=float(error), actual_shear=actual[-1].tolist(),
                required_next_start=required.tolist(), continuity_defect=mismatch.tolist(),
                magnetic_middle_shear=middle.tolist(), magnetic_step_change=float(size_check),
                corrected_constant_peak=np.max(abs(remaining), axis=0).tolist())


def audit(electron, start):
    """Reuse the 1156–1158 histories. No orbit, probe or pressure solve is repeated."""
    raw = (Path(__file__).resolve().parents[3]/ARCHIVE).read_bytes().replace(b"\r\n", b"\n")
    require(sha256(raw).hexdigest() == DIGEST, "previous magnetic response")
    old = json.loads(raw)
    require(start["initial_turn"] == 1156 and start["turns"] == 1158
            and start["checkpoint"] == old["checkpoint"], "paired unforced archive")
    layer = model(electron, start["trials"]["e"]["model"]["mu"]).layer
    waves = Waves(layer)
    mask = waves.split > 0
    constant = np.flatnonzero(mask & (np.linalg.norm(waves.rot, axis=1) == 0))
    minimum = np.linalg.eigvalsh(waves.q[mask][:, mask])[0]
    require(np.array_equal(constant, [1, 7]) and minimum > .17 and
            np.array_equal(waves.k[constant], np.eye(4)[[1, 3]]), "independent shear symbols")
    cols = [old["outputs"].index(k) for k in ("strain1", "strain3")]
    cases = {k: compare(old["results"]["flights"][k], start["trials"][k],
                        start["empty"][k], layer, waves, cols, old["trace_intervals_per_return"])
             for k in ("e", "mu", "tau")}
    return dict(status="conditional finite-time optical shear memory",
                assumptions=["same initial shear sky, same flight clock and partial reflection",
                             "continuous strain and velocity, no independent pulse into the sky",
                             "two earlier stages of probing separate from unforced comparisons",
                             "reported displacements and constant ray coefficients in physical strain units"],
                archived_path=ARCHIVE, archived_sha256_lf=DIGEST, q=.5, cases=cases,
                face_minimum=float(minimum), empirical_reference=None, relative_error=None,
                physical_prediction=False, encapsulation_proved=False)
