"""Direct tests of work and propagation for nonidentical incoming tensor skies."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import sustain_balance as sb
from bhsm.systems.equilibrium_memory import parts
from bhsm.systems.parent_stationary_energy import model
from bhsm.systems.preparation_waves import Waves
from bhsm.systems.recirc_loop import T


@pytest.fixture(scope="module")
def case():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    electron = json.loads((folder/"electron.json").read_bytes())
    history = json.loads((folder/"parent_patterns_history.json").read_bytes())
    cut = history["trials"]["e"]
    r = model(electron, cut["model"]["mu"])
    return r, cut, history["comparisons"]["total_plus"]


def synthetic(r, cut, q, m, departure, u, p, previous):
    """Attach an exact solution of the tensor subsystem at a synthetic cut."""
    z = np.zeros_like(cut["state"])
    trace = np.zeros_like(cut["trace"])
    trace[:, r.layer.n:r.layer.n+12] = departure
    trace[:, -4:] = previous
    data = dict(strain=q, sky=m, delay=np.zeros_like(m), rate=u, pressure=p)
    for field, x in zip(("strain", "rate", "sky", "delay"), parts(r.layer, z)[5:9], strict=True):
        x[:] = data[field][0]
    return data, dict(cut, state=z.tolist(), trace=trace.tolist())


def blank(r, cut):
    q = np.zeros((2*sb.CELLS+1, 4))
    return synthetic(r, cut, q, np.zeros((len(q), 12)), 0., q, q, 0.)


def test_pressure_work_and_static_strain(case):
    r, cut, _ = case
    w = Waves(r.layer)
    base, first = blank(r, cut)
    q = np.zeros_like(base["strain"])
    u = np.zeros_like(q)
    t = np.arange(len(q))/sb.CELLS
    q[:, 0] = .2+t*t
    u[:, 0] = 2*t/T
    # Static shear retains nonzero raw sky but zero mismatch at the face.
    q[:, 1] = .25
    departure = -q[0, 1]*w.k[:, 1]
    m = np.broadcast_to(w.bulk@departure, base["sky"].shape)
    p = -(w.freq2*q+m@w.k)/w.scale
    p[:, 0] -= 2/(T*T*w.scale)
    a, other = synthetic(r, cut, q, m, departure, u, p, q[0])
    sol = sb.audit(r, base, a, first, other)
    energy = np.array(sol["energy"])
    np.testing.assert_allclose(energy[:, 1], .5*(w.freq2[1]-.8)*q[0, 1]**2)
    np.testing.assert_allclose(np.diff(energy[:, 0]), np.array(sol["pressure_work"])[:, 0])
    assert max(sol["mixing"]) < 1.e-25
    assert sol["max_relative_residual"] < 1.e-11
    assert sol["max_trace_error"] < 1.e-11


def test_nonzero_incident_shear_loses_three_quarters_each_turn(case):
    r, cut, _ = case
    w = Waves(r.layer)
    base, first = blank(r, cut)
    q = np.zeros_like(base["strain"])
    m = np.zeros_like(base["sky"])
    e = np.eye(12)[1]
    # The moving front behind the face carries half the earlier intensity.
    # Integrate each cosine and sine against this piecewise constant field.
    t = np.linspace(0., T, sb.CELLS+1)
    f = abs(w.rot).sum(axis=0)
    rot_integral = np.sin(np.outer(t, f))/np.where(f == 0., 1., f)
    rot_integral[:, f == 0.] = t[:, None]
    skew_integral = (np.cos(np.outer(t, f))-1)/np.where(f == 0., 1., f**2)
    gram = w.q@e
    partial = rot_integral*gram+skew_integral*(w.rot@gram)
    for j in range(2):
        m[j*sb.CELLS:(j+1)*sb.CELLS+1] = .5**j*(partial[-1]-.5*partial)/T
    a, other = synthetic(r, cut, q, m, e, q, -m@w.k/w.scale, 0.)
    sol = sb.audit(r, base, a, first, other)
    initial = .5*e@w.q@e
    np.testing.assert_allclose(sol["total"], initial*np.array([1., .25, .0625]))
    np.testing.assert_allclose(sol["mixing"], .75*initial*np.array([1., .25]))
    assert sol["max_relative_residual"] < 1.e-11
    assert sol["max_trace_error"] < 1.e-11
    with pytest.raises(ValueError, match="matched clock"):
        sb.audit(r, base, a, first, dict(other, turns=other["turns"]+1))


def test_saved_shear_carries_more_than_projected_moments(case):
    r, first, second = case
    h = sb.History(r.layer, sb.CELLS)
    n, w = r.layer.n, h.w
    trace = np.asarray(second["trace"])-first["trace"]
    previous = np.column_stack((trace[:, n:n+w.n], trace[:, -4:]))
    q, _, m, delay = parts(r.layer, np.asarray(second["state"])-first["state"])[5:9]
    costs, error = sb.rays(h, previous, q, m, delay)
    shear = m*w.split
    lower = .5*shear@np.linalg.solve(w.bulk, shear)
    assert error < 1.e-11
    assert costs[1] > lower > 0.
    assert costs[1] == pytest.approx(1.2351285083e-10, abs=1.e-17)
