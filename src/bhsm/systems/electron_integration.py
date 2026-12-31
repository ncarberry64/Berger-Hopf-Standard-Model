"""Test persistence and reachability on the saved smooth charged geometry."""
import numpy as np
from scipy import linalg as la

from . import coupled_response as cp, deformation, electron_exchange, electron_knot
from . import electron_profile, electron_observer, electron_relative, electron_sky
from .gap_metric import require


ORDERS = ((12, 19, 45, 12, 48, 12), (16, 24, 54, 16, 58, 16))


def _measure(response, z, vector, profile, observer):
    d = response.d
    column = vector/la.norm(vector[:d.n])
    g, h = d.g@column, d.h@column
    checks = dict(projected=float(np.max(abs(response.constraints@column[:d.r]))),
                  equation=float(np.max(abs(h-z*g))),
                  action=abs(np.vdot(column, g)), quadratic=abs(np.vdot(column, h)))
    require(max(checks.values()) < 1.e-7, "constrained complex mode and null quadratic forms")
    reading = electron_relative.measure(response, z, d.scale*column, profile, observer)
    return dict(orders=response.orders, frequency=z.real, growth=z.imag,
                checks=checks, relative=reading)


def _scan(a, state, population, saved, profile, observer):
    # Only the angular distribution of the paths changes in these two trials.
    target = (*state[:3], population, state[4])
    rows = []
    for orders in ORDERS:
        response = cp.Response(a, target, orders)
        # The old phase vector checks the reconstruction. The eigenproblem uses
        # the full constrained subspace, independent of the initial projection.
        frequencies, vectors, _ = response.modes(response.initial(saved))
        i = np.argmax(frequencies.imag)
        require(max(response.checks.values()) < 1.e-8, "all projected rows and omitted scale equation")
        reading = _measure(response, frequencies[i], vectors[:, i], profile, observer)
        rows.append(dict(reading, reconstruction=response.checks,
                         growing_count=int(np.sum(frequencies.imag > 1.e-8))))
    a0, a1 = rows
    require(min(r["growth"] for r in rows) > 0 and a0["frequency"]*a1["frequency"] > 0,
            "persistent growing sector in each finite trial")
    return dict(scan=rows, growth_change=abs(a0["growth"]-a1["growth"]),
                marker_change=abs(a0["relative"]["energy"]-a1["relative"]["energy"]))


def audit(raw):
    """Read the same reference state once. Keep the moving optical histories separate."""
    fine = raw["deformation"]["results"]["scan"][-1]
    run, sol, third = deformation.resume(raw, fine)
    a, state = stationary = (run.bg.a, run.bg.state)
    profile = electron_profile.audit(raw, stationary)
    observer = electron_observer.audit(stationary, profile)
    knot = electron_knot.measure(run, sol, third)
    original = _measure(run.response, run.z, run.w, profile, observer)
    least, high, sky = electron_sky.audit(a, state)
    saved = raw["evolving_flow"]["results"]["phase"]["refined"]
    trials = {name: _scan(a, state, population, saved, profile, observer)
              for name, population in (("least_variance", least), ("max_inventory", high))}
    return dict(profile=profile, observer=observer, knot=knot, sky=sky,
                relative_response=dict(
                    normalization="unit charged column norm, first angular sector",
                    marker="signed charge at fixed passing-energy density in total energy frame",
                    archived=original, trials=trials, second_order_release_established=False),
                separate_optical_histories=electron_exchange.audit(raw))
