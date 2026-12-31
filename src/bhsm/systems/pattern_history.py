"""New parent-only directions at fixed energy and independently moving unforced parents."""
import numpy as np

from .channel_impulse import _initial_energy
from .cycle_beat import matched
from .equilibrium_memory import parts
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_history import history

CELLS, TRIPS, START = 384, 4, 1158
LONG, ANGLE = 16, .01
STEP = .001
FAMILIES = ("e", "mu", "tau")


def frame(velocity):
    """An orthonormal basis for all fixed-speed tangents including both shear directions."""
    u = np.asarray(velocity)/np.linalg.norm(velocity)
    # Three left quaternion products with the unit rate vector.
    a, b, c, d = u
    q = np.array([[-b, a, -d, c], [-c, d, a, -b], [-d, -c, b, a]])
    require(np.linalg.norm(q@u) < 1.e-12 and np.linalg.norm(q@q.T-np.eye(3)) < 1.e-12,
            "nonzero material rate and orthogonal basis")
    return q


def rotate(response, start, direction, angle):
    """Only the four canonical TT rates rotate. Sky, strain and excitation are unchanged."""
    state = np.array(start["state"])
    before = _initial_energy(response, state)
    v = parts(response.layer, state)[6]
    tangent = np.asarray(direction)@frame(v)
    require(abs(np.linalg.norm(tangent)-1) < 1.e-12, "unit disturbance")
    v[:] = np.cos(angle)*v+np.sin(angle)*np.linalg.norm(v)*tangent
    require(abs(before-_initial_energy(response, state)) < 1.e-12, "fixed initial energy")
    return dict(start, state=state.tolist())


def run(electron, start, direction=None, angle=None, *, tol=1.e-10, trips=TRIPS):
    """Return sampled canonical data for analysis and only the requested final cut."""
    spec = start["model"]
    require(start["turns"] in (START, START+TRIPS) and spec["cells"] == CELLS and spec["winding"] == 5
            and spec["eps"] == .25 and spec["strains"], "trip 1158")
    response = model(electron, spec["mu"])
    l = response.layer
    if direction is not None:
        start = rotate(response, start, direction, angle)
    states, end = [], {}
    h = history(l, cycles=trips, cells=CELLS, tol=tol, free_launch=matched(l), resume=start,
                save=end, record_state=states.append)
    mixing = h["cut"]+h["shear"]
    live = h["total"]-mixing
    def change(x):
        return np.max(abs(x-x[0]))
    checks = dict(norm=change(h["norm"]), angular=l.loop.scale*max(change(h["first"]), change(h["second"])),
                  energy=change(h["total"]), work=change(h["charged"]-h["pressure_work"]-h["angular_work"]))
    require(max(checks.values()) < 1.e-8 and end["turns"] == start["turns"]+trips
            and len(states) == trips*CELLS+1, "new coupled evolution")
    return dict(states=np.array(states), live=live, contrast=h["contrast"], mixing=mixing-mixing[0],
                checks=checks, end=end)


def experiments():
    """Only unforced data can become the next reference."""
    for key in FAMILIES:
        for case in ("trials", "empty"):
            yield case+"_"+key, case, key, None, None
    for i in range(3):
        for k in (1, -1, 2, -2):
            yield f"d{i}_{k}", "trials", "e", np.eye(3)[i], STEP*k


def ray_direction(response, start, *, total=False):
    """Turn of the material velocity from the tensor sky or from all three forces."""
    from .preparation_waves import Waves
    state = np.asarray(start["state"])
    d, v, moment = parts(response.layer, state)[5:8]
    w = Waves(response.layer)
    force = -w.k.T@moment
    if total:
        load = response.stress.evaluate(state[:response.layer.size], w.scale*d)[0]
        force = force-w.freq2*d-w.scale*load
    tangent = frame(v)@force
    require(np.linalg.norm(tangent) > 1.e-8, "nonzero projected force")
    return tangent/np.linalg.norm(tangent)


def extend(electron, previous):
    """Advance a stored four-trip continuation once, joining without a second preparation."""
    rest = run(electron, previous["end"], trips=LONG-TRIPS)
    require(np.array_equal(previous["states"][-1], rest["states"][0]), "same moving cut")
    rest["mixing"] += previous["mixing"][-1]
    for name in ("live", "mixing", "contrast", "states"):
        rest[name] = np.concatenate((previous[name], rest[name][1:]))
    rest["checks"] = {k: max(v, previous["checks"][k]) for k, v in rest["checks"].items()}
    return rest


def long_run(electron, start, key, early=None):
    if early is not None:
        return extend(electron, early)
    trial = start["trials"]["e"]
    source, sign = key.split("_")
    require(source in ("ray", "total") and sign in ("plus", "minus"), "two forces and signs")
    axis = ray_direction(model(electron, trial["model"]["mu"]), trial, total=source == "total")
    return run(electron, trial, axis, ANGLE if sign == "plus" else -ANGLE, trips=LONG)
