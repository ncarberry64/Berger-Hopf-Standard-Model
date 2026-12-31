"""Constrained mean, doubled and mixed angular response in the stationary optical frame."""
from itertools import combinations_with_replacement
from types import SimpleNamespace as NS
import numpy as np
from scipy import linalg as la

from . import deformation_basis as db, deformation_fields as df, deformation_matter as dm
from . import deformation_gravity as gravity, deformation_maxwell as maxwell
from . import deformation_optical as rays, deformation_spin as spin
from . import timing_kinetic as kin
from .gap_metric import require


def start(response, column, z, orders):
    i = np.argmax(abs(column[:response.d.n]))
    w = column/column[i]
    bg = df.background(response)
    first = df.fundamental(bg, response, z)
    fields = df.first_fields(bg, response, first, w)
    dm.start(bg, response, fields, w)
    grid = kin.Orbits(response, *orders)
    flow = kin.first_order(grid, w)
    return NS(response=response, w=w, bg=bg, z=z, fields=fields, grid=grid, flow=flow,
              cache={}, first=first)


def sources(bg, tests, trans, groups):
    """Hamiltonian gradient on the fields and spin columns."""
    metric = df.select(tests, slice(tests.ix.m))
    loads = np.zeros((3, tests.ix.size), complex)
    charge = np.zeros(len(trans.diag), complex)
    for waves in groups:
        loads[0, :tests.ix.m] += gravity.residual(bg, waves, metric)
        loads[1] += maxwell.residual(bg, waves, tests)
        f, x = dm.source(bg, waves, tests, trans)
        loads[2] += f
        charge += x
    return loads, charge


def field_matrix(bg, tests):
    dim = tests.ix.m
    h = spin.static(bg, tests)+maxwell.linear(bg, tests)
    h[:dim, :dim] += gravity.linear(bg, df.select(tests, slice(dim)))
    return h


def solve(run, key, saved, count, spin_count):
    """Solve the two signs of both charged columns and all fields at one frequency."""
    bg, z = run.bg, rays.frequency(key, run.z)
    basis = db.basis(key, count)
    tests = df.even_fields(bg, basis, z)
    ix = tests.ix
    trans = dm.transitions(bg, key, z, spin_count)
    c = dm.vertex(bg, tests, trans)
    op = field_matrix(bg, tests)
    motion, load, checks = rays.optical(run.grid, run.flow, run.cache, basis, run.z, saved)
    sky = slice(ix.h.start, ix.m)
    op[sky, sky] += motion
    groups = [[run.fields[i], run.fields[j]] for i, j in combinations_with_replacement(run.fields, 2)
              if df.add(i, j) == key]
    loads, charge = sources(bg, tests, trans, groups)
    rhs = loads.sum(axis=0)
    rhs[sky] += load
    use = tests.keep
    # A complex symmetric frequency problem. The vertex is independent of frequency.
    reduced = op-c.conj().T@(c/trans.diag[:, None])
    source = rhs-c.conj().T@(charge/trans.diag)
    wave = np.zeros(ix.size, complex)
    matrix = reduced[np.ix_(use, use)]
    scale = np.maximum(np.max(abs(matrix), axis=1), 1.)**-.5
    wave[use] = scale*la.solve(matrix*np.outer(scale, scale), -scale*source[use])
    matter = -(c@wave+charge)/trans.diag
    residual = op@wave+c.conj().T@matter+rhs
    field = df.synthesize(tests, wave)
    dm.attach(field, trans, matter)
    if key == df.O:
        mirror = field
    else:
        mirror = df.select(field, None, reverse=True)
        mirror.ket, mirror.bra = field.bra, field.ket
    checks.update(retained=max(abs(residual[use])), charge=max(abs(trans.diag*matter+c@wave+charge)),
                  symmetry=np.max(abs(reduced-reduced.T)), vertex=np.max(abs(c.imag)))
    return NS(key=key, z=z, basis=basis, test=tests, trans=trans, wave=wave, matter=matter,
              field=field, mirror=mirror, checks=checks, omitted=residual[~use], residual=residual,
              loads=loads, optical=load, charge=charge, source=source)


def all_fields(run, saved, count, spin_count):
    return {key: solve(run, key, saved, count, spin_count) for key in df.EVEN}
