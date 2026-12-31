"""Spatial trace and scalar force of one moving charged projection.

See docs/parent_pressure.md. Both outputs are integrated proper quantities,
in units of inverse initial radius, in the same order as Block.parts().
"""
from dataclasses import replace
from math import pi

import numpy as np
from scipy.linalg import expm

from .gap_metric import require
from .passage_cycle import PARTS, values
from .passage_modes import Path, radial


def _residue_slopes(d, b2, q, w, beta):
    """dq and dlog(w) per log(beta), using the entire free radial resolvent."""
    y = q*q
    u = w*(y-3)
    diff = d[None, :]-y[:, None]
    # Eliminate the almost singular Neumann denominator with the loaded
    # secular equation, also when beta is too small to resolve d_j - y_j.
    np.fill_diagonal(diff, np.inf)
    t = u[:, None]/diff
    np.fill_diagonal(t, (w/beta-t@b2)/b2[:len(q)])
    square = t*t*b2
    moment = (t*square).sum(axis=1)/square.sum(axis=1)
    return -.5*u/q, (1-w)*(2*w-1+2*moment)


def _matching_slopes(d, b2, omega):
    """3f(y) and d(3f)/dy in the first band, finite through y=d[0]."""
    y = omega**2
    offset = d[0]-y
    inv = 1/(d[1:]-y[..., None])
    den = b2[0]+offset*(inv@b2[1:])
    return offset/den, -(b2[0]+offset**2*((inv*inv)@b2[1:]))/den**2


def derivatives(path, a, block):
    """Return (Pi = 3pV, scalar force) as two arrays of five symmetric operators.

    a=vR. For v=s*v0 use path.initial=s*v0*R_i and unchanged alpha_initial,
    so block.radius=R/R_i. The scalar coordinate is log(s), at fixed R.
    """
    n, q, w = block.n, block.q, block.weight
    r, beta = block.radius, path.beta(a)
    require(r == a/path.initial and n == len(path.y) and len(q) == path.keep,
            "inconsistent parent path and block")
    d, b = radial(path.order)
    b2 = b*b
    dq, dw = _residue_slopes(d, b2, q, w, beta)
    e = block.diag[:n].copy()
    e[1:] -= 3
    de = (.5*a*a)*np.square(path.y)/e
    signs = np.full(n, -1.)
    signs[0] = 1.
    x = signs*1.5/e
    amp = np.sqrt(.5*(1-x))/(pi*a)
    amp[1:] /= np.sqrt(2)
    # First coordinate log A, second log beta, before frame and clock.
    ax = (x-1)*(x+2)*.5
    v = block.h[:n, n:]
    vx = v*ax[:, None]
    vb = v*(dq/(signs[:, None]+q)+.5*(dw-dq/q))
    omega = block.anchors
    f, fy = _matching_slopes(d, b2, omega)
    den = f+beta*(3-omega**2)
    z = 1+signs[:, None]*omega
    scale = (-3*beta)*np.outer(amp, amp)/den
    nonlocal_target = scale*z*z.T
    regular = block.target-block.poles
    dx = regular*(ax[:, None]+ax)
    db = nonlocal_target*(f/den)
    diff = omega[..., None]-q
    pj = v[:, None, :]*v[None, :, :]/diff
    if path.anchor is None:
        domega = np.zeros_like(omega)
        domega[0, 1:] = domega[1:, 0] = de[1:]
        domega[1:, 1:] = .5*(de[1:, None]+de[1:])
        dz = signs[:, None]*z.T
        dx += domega*(scale*(dz+dz.T)-nonlocal_target*(2*omega*(fy-beta)/den)
                      + (pj/diff).sum(axis=2))
    cross = vb[:, None, :]*v[None, :, :]
    db -= ((cross+cross.swapaxes(0, 1)+pj*dq)/diff).sum(axis=2)

    # For 4 d_log(beta) + [G, .], the matter-field block receives -V G.
    g = block.frame[n:, n:]
    mix = 4*vb-v@g
    charge = (q[None, :]-q[:, None])*g
    np.fill_diagonal(charge, 4*dq)
    pi_op = np.zeros((5, *block.h.shape))
    force = np.zeros_like(pi_op)
    pi_op[0, 0, 0] = 2.25/e[0]
    force[0, 0, 0] = -de[0]
    np.fill_diagonal(pi_op[1, 1:n, 1:n], 3+2.25/e[1:])
    np.fill_diagonal(force[1, 1:n, 1:n], -de[1:])
    pi_op[2, n:, n:] = np.diag(q)-charge
    force[2, n:, n:] = .5*charge
    np.fill_diagonal(pi_op[3, n:, n:], 1.5)
    px = regular-dx-4*db
    fs = -dx+2*db
    pi_op[4, :n, :n] = .5*(px+px.T)
    force[4, :n, :n] = .5*(fs+fs.T)
    pi_op[4, :n, n:] = v-vx-mix
    force[4, :n, n:] = -vx+.5*mix
    pi_op[4, n:, :n] = pi_op[4, :n, n:].T
    force[4, n:, :n] = force[4, :n, n:].T
    return pi_op/r, force/r


def operators(path, a, block):
    """Integrated spatial trace, minus the log-radius derivative at fixed v."""
    return derivatives(path, a, block)[0]


def scalar_force(path, a, block):
    """Minus the log-scalar derivative at fixed radius."""
    return derivatives(path, a, block)[1]


def _difference(path, a, block, scalar):
    """Independent local secant of transported proper energies for validation."""
    def trial(delta):
        factor = np.exp(delta)
        moved = replace(path, initial=path.initial*factor) if scalar else path
        frame = expm((.5 if scalar else -1)*delta*block.frame)
        return frame.T@moved.state(a*factor).parts()@frame

    h = .001
    return (trial(2*h)-8*trial(h)+8*trial(-h)-trial(-2*h))/(12*h)


def audit(weak, passage):
    """Read all saved complex states, preserving coherence and all five sectors."""
    cycle = passage["results"]["cycle"]
    require(not passage["physical_prediction"] and not cycle["physical_prediction"]
            and cycle["energy_order"] == list(PARTS) and cycle["radial_order"] == 16
            and set(cycle["runs"]) == {"tau_1", "tau_0.1", "mu_1", "mu_0.1"},
            "review charged projection")
    readings = {}
    count = points = 0
    correction = 0.
    for key, run in cycle["runs"].items():
        family, unit = key.split("_")
        path = Path.saved(weak, family, float(unit))
        unit_energy = path.state(path.initial).diag[0]
        require(path.alpha_initial == float(run["initial_alpha"]), "changed cap load")
        cache, rows = {}, {}
        for prefix in ("no_holds_path", "no_pause_path", "pause_path_after_turn"):
            for label, station in run[prefix].items():
                a = float(station["vR"])
                if a not in cache:
                    block = path.state(a)
                    ops = derivatives(path, a, block)
                    for scalar, op in zip((False, True), ops):
                        diff = op-_difference(path, a, block, scalar)
                        require(np.array_equal(op, op.swapaxes(1, 2))
                                and np.max(abs(diff)) < 2.e-9
                                and np.max(abs(diff[4])) < 1.e-11,
                                "charged work derivative")
                    cache[a] = block, ops
                    points += 1
                block, ops = cache[a]
                state = np.array(station["amplitudes"], float)@np.array([1., 1j])
                expected = np.array(station["energy"], float)*unit_energy
                probabilities = np.array(station["probabilities"], float)
                coherence = complex(*np.array(station["coherence"], float))
                require(abs(np.vdot(state, state)-1) < 1.e-11
                        and max(abs(values(block.parts(), state)-expected)) < 1.e-7
                        and max(abs(abs(state)**2-probabilities)) < 1.e-8
                        and abs(state[block.n]*state[0].conjugate()-coherence) < 1.e-8,
                        "saved complex state or energy")
                count += 1
                frame = (block.h@block.frame-block.frame@block.h)/block.radius
                correction = max(correction, abs(np.vdot(state, frame@state).real))
                if prefix == "no_pause_path" and label in (
                        "launch", "after_field", "before_e", "turn", "release", "finish"):
                    pi_value, force = (values(op, state) for op in ops)
                    rows[label] = {
                        "Pi": round(float(pi_value.sum()), 9),
                        "scalar_force": round(float(force.sum()), 9),
                        "field_Pi": round(float(pi_value[2]), 9),
                        "field_scalar_force": round(float(force[2]), 9),
                    }
        readings[key] = rows
    require(count == 100 and correction > .01, "saved pressure sample")
    return {
        "scope": "integrated spatial trace and logarithmic scalar force of one projection",
        "units": "inverse initial radius",
        "saved_states_checked": count, "distinct_path_points": points,
        "absolute_matrix_difference_below": 2.e-9,
        "absolute_interaction_difference_below": 1.e-11,
        "max_abs_Pi_change_if_frame_omitted": round(float(correction), 9),
        "prescribed_no_pause_readings": readings,
        "physical_prediction": False,
    }
