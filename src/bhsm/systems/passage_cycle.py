"""Coherent motion through the charged and three-body matches on one path."""
from dataclasses import dataclass
from fractions import Fraction as Q
from math import ceil, exp, log, pi, sqrt

import numpy as np
from scipy.optimize import brentq

from .gap_metric import require
from .passage_modes import Path

PARTS = ("heavy", "three_body", "charged_field", "spectator_neutrino", "interaction")


@dataclass(frozen=True)
class Schedule:
    stations: tuple
    turn: float
    delay: float
    ramp: float


def schedule(path, weak, ramp=48.):
    """All dwells fixed before propagation. No adjustment to maximize a return."""
    table = weak["results"]["levels"]["channels"]
    endpoints = []
    for label in (("e", "mu") if path.heavy == "tau" else ("e",)):
        row = table[path.heavy+"_"+label]
        a = sqrt(2*float(Q(row["first_MR_squared"])))/path.y[0]
        square = float(row["resonant_R_squared_times_spin_summed_matrix_element_squared"]["+-"])
        endpoints.append((label, a, pi/(4*sqrt(square))))

    def gap(a):
        b = path.state(a)
        return b.diag[0]-b.diag[b.n]

    first = brentq(gap, path.initial, endpoints[0][1], xtol=1.e-11)
    start = path.state(first)
    g = start.h[0, start.n]
    turn = endpoints[-1][1]*1.005
    require(g > 0 and gap(turn) > 0 and ramp > 0, "crossing order")
    return Schedule((("field", first, pi/(4*g)), *endpoints), turn, pi/gap(turn), ramp)


def phase_step(h, duration):
    """Spectral exponential with an irrelevant common phase removed."""
    d, v = np.linalg.eigh(h-h[0, 0]*np.eye(len(h)))
    return (v*np.exp(-1j*d*duration))@v.conj().T


def values(parts, state):
    return np.real((parts@state)@state.conj())


def _split_step(block, dx, duration):
    """Moving-frame half steps surround fixed-geometry unitary evolution."""
    n = block.n
    u = np.eye(len(block.h), dtype=complex)
    if dx and len(u) > n+1:
        u[n:, n:] = phase_step(-1j*block.frame[n:, n:], dx/2)
    return u, phase_step(block.h, duration), block.parts()


def propagate(path, plan, resolution=240, delay=0., start=None):
    """Outward ramps and holds, then inward ramps with only the field hold repeated.

    delay is in half cycles of the free heavy/first-pole separation at the turn.
    All work and energies are expressed as fractions of the free launch energy.
    """
    require(resolution > 0 and delay >= 0, "passage settings")
    initial = path.state(path.initial)
    dim, n = len(initial.h), initial.n
    state = np.eye(dim, dtype=complex)[:, 0] if start is None else np.array(start, complex)
    require(state.shape == (dim,) and abs(np.vdot(state, state)-1) < 1.e-12,
            "initial normalization")
    unit = initial.diag[0]
    origin = values(initial.parts(), state)
    work = np.zeros(5)
    transfer = np.zeros(5)
    station = {}
    ramp_cache = []
    control = np.eye(dim, dtype=complex)
    previous = initial.parts()
    defect = 0.
    position = path.initial

    def step(operators, backwards=False):
        nonlocal state, transfer, defect, control, previous, work
        frame, fixed, parts = operators
        if backwards:
            frame = frame.T
        work += values(parts-previous, state)
        # At fixed states, changing an energy operator or its frame does work.
        # The fixed-geometry unitary between these two frame changes transfers
        # energy among the sectors, with zero total change.
        rotated = frame.conj().T@parts@frame-parts
        work += values(rotated, state)
        x = frame@state
        y = fixed@x
        delta = values(parts, y)-values(parts, x)
        transfer += delta
        work += values(rotated, y)
        previous = parts
        control = (frame@fixed@frame)@control
        defect = max(defect, abs(delta.sum()))
        state = frame@y

    def segment(end, backwards=False):
        nonlocal work, position, previous
        if backwards:
            a0, a1, ops = ramp_cache.pop()
            require(position == a1 and end == a0, "unmatched reverse ramp")
            for op in reversed(ops):
                step(op, True)
        else:
            length = log(end/position)
            require(length > 0, "outward motion")
            count = max(4, ceil(length*resolution))
            dx = length/count
            ops = []
            for k in range(count):
                midpoint = position*exp((k+.5)*dx)
                op = _split_step(path.state(midpoint), dx, dx*plan.ramp)
                step(op)
                ops.append(op)
            ramp_cache.append((position, end, ops))
        end_parts = path.state(end).parts()
        work += values(end_parts-previous, state)
        previous = end_parts
        position = end

    def save(name, duration=0.):
        nonlocal defect
        block = path.state(position)
        if duration:
            step(_split_step(block, 0., duration))
        energy = values(block.parts(), state)
        residual = energy-origin-work-transfer
        defect = max(defect, abs(transfer.sum()), np.max(abs(residual)),
                     abs(1-np.vdot(state, state)), abs((energy-origin-work).sum()))
        station[name] = dict(
            vR=position, duration=duration, probabilities=abs(state)**2,
            amplitudes=state.copy(),
            energy=energy/unit, geometry_to_system=work/unit, exchange=transfer/unit,
            coherence=state[n]*state[0].conjugate(),
        )

    save("launch")
    for label, a, duration in plan.stations:
        segment(a)
        save("before_"+label)
        save("after_"+label, duration)
    segment(plan.turn)
    at_turn = state.copy()
    save("turn", plan.delay*delay)
    control = np.eye(dim, dtype=complex)
    for label, a, duration in reversed(plan.stations):
        segment(a, True)
        save("inward_"+label)
        if label == "field":
            save("release", duration)
    segment(path.initial, True)
    save("finish")
    # Independent variable-delay law, using unitary transport into and out
    # of the turn. The inward geometry without the pause is identical.
    ht = path.state(plan.turn).h
    frequencies, v = np.linalg.eigh(ht-ht[0, 0]*np.eye(dim))
    coefficients = (control[0]@v)*(v.T@at_turn)
    returned = coefficients@np.exp(-1j*frequencies*plan.delay*delay)
    defect = max(defect, abs(returned-state[0]))
    station["turn"].update(frequencies=frequencies, coefficients=coefficients)
    require(not ramp_cache and defect < 2.e-10, "unitarity or work failure")
    return station, defect, state
