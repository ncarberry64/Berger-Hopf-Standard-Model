"""Resolve the cubic return into the primary drive and each driven even field."""
from copy import copy
from types import SimpleNamespace as NS

import numpy as np

from . import timing_kinetic as kin, triad
from .gap_metric import require


def _mixed(flow, one, pair, frequency):
    """Bilinear optical coupling of one fundamental and one induced field.

    This is deformation_return.mixed_path with separate temporal labels and
    the actual composite frequency. The unforced quadratic brightness and its
    later advection belong to the direct source and are excluded here.
    """
    grid, v = flow.grid, flow.v
    i = flow.first[one]
    require(kin.add(i.key, pair.key) == kin.A and abs(i.z+pair.z-frequency)<1.e-10,
            "one fundamental and one driven even harmonic")
    h, q, beta = pair.motion
    u = kin.mv(q, v)
    l = -.5*kin.dot(v, u)
    g = grid.jet(h+l-beta, pair.key)
    b = grid.invert(grid.direct(g, pair.key), pair.key, pair.z)
    f = b+grid.i0*(h-l)

    mixed = .5*kin.dot(i.u, u)-i.l*l
    source = grid.direct(grid.jet(mixed+h*i.l+i.h*l, kin.A), kin.A)
    source += grid.advect(i.jet, i.key, g, pair.key)
    source += grid.advect(grid.jet(b, pair.key), pair.key, i.g, i.key)
    returned = grid.invert(source, kin.A, frequency)
    lapse = returned+grid.i0*mixed+i.b*l+b*i.l
    cross = returned+i.b*h+b*i.h-grid.i0*mixed-i.f*l-f*i.l
    vector = i.u*f[..., None]+u*i.f[..., None]
    vector -= (grid.i0/3)[..., None]*(kin.mv(i.q, u)+kin.mv(q, i.u))
    stress = -kin.outer(v, v)*cross[..., None, None]+kin.outer(v, vector)
    # The shear test tensor is symmetric, as in triad_optical.Flow.cubic.
    stress -= (grid.i0/3)[..., None, None]*kin.outer(i.u, u)
    return NS(first=i.b, brightness=returned, lapse=lapse, terms={}, stress=.5*stress)


def _optical(flow, sol, triple, pairs, z):
    """Project the complete and mixed forces together, keeping the raw drive."""
    # Hold a single triple's completed optical arrays at a time. The direct
    # quadratic terms are shared with the caller's existing flow.
    local = copy(flow)
    local.completed = {}
    combined = local.cubic(triple, sol, target=z)
    local.completed.clear()
    parts = [_mixed(flow, key, pair, z) for key, pair in pairs.items()]
    full, *loads = kin.project(flow.grid, [combined, *parts])
    # Column one includes lapse and shear variation at the actual frequency.
    mixed = {key: load[:, 1].copy() for key, load in zip(pairs, loads, strict=True)}
    return {0: full[:, 1]-sum(mixed.values()), **mixed}


def split(run, flow, sol, triples):
    """Return scaled pencil forces for each requested signed monomial.

    Key 0 includes every drive built solely from primary fields. Key i is the
    feedback of singleton i with the driven pair obtained by removing i once.
    Repeated labels have just one such term. No resonant approximation or
    retargeting to another pole has been subtracted from these forces.
    """
    bg = run.bg
    mat = triad.matrix(run.first, bg)
    triples = [tuple(p) for p in triples]
    results = {}
    for number, original in enumerate(triples, 1):
        p = tuple(sorted(original))
        require(len(p)==3 and p[0]<0<p[1], "first-harmonic return")
        z = triad.frequency(run.zs, p)
        pairs = {}
        for i in sorted(set(p)):
            rest = list(p)
            rest.remove(i)
            pairs[i] = sol[tuple(rest)]

        optical = _optical(flow, sol, p, pairs, z)
        tests = copy(run.first)
        tests.z = z
        trans = triad.dm.transitions(bg, kin.A, z, 0, run.response.p.mode)
        base = NS(tests=tests, trans=trans, matrix=mat(z),
                  interaction=triad.dm.vertex(bg, tests, trans))
        groups = {0: [run.fields[j] for j in p]}
        groups.update({i: [run.fields[i], pair.field] for i, pair in pairs.items()})
        pieces = {}
        for label, group in groups.items():
            fields, charge = triad.solve.sources(bg, tests, trans, [group])
            force, _ = triad.ret.condense(run, base, fields.sum(axis=0), charge)
            pieces[label] = force+optical[label]
        results[original] = pieces
        print("Even return", number, "of", len(triples), original, flush=True)
    return results
