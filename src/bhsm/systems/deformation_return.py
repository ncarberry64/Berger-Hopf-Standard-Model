"""Cubic return of the forced second harmonics, in the original constrained pencil."""
from types import SimpleNamespace as NS
from itertools import combinations_with_replacement

import numpy as np
from scipy import linalg as la
from . import deformation_fields as df, deformation_matter as dm, deformation_solve as solve
from . import timing_series, timing_feedback, timing_charge, timing_kinetic as kin
from .gap_metric import require


def new_motion(grid, sol):
    """The new lapse, shift contraction and tensor at a fixed reference covector."""
    key, basis, wave, ix = sol.key, sol.basis, sol.wave, sol.test.ix
    lapse, shear, shift = [], [], []
    for time in grid.times:
        x, y, v = grid.orbit(time)
        ph = (x/abs(x))**key[0]*(y/abs(y))**key[1]
        f, b, t = basis.evaluate((abs(x)**2).ravel())
        lapse.append(ph*(f@wave[ix.h]).reshape(x.shape))
        beta = np.einsum("nki,k->ni", b, wave[ix.b]).reshape(v.shape)
        shift.append(ph*kin.dot(beta, v))
        q = np.einsum("nkij,k->nij", t, wave[ix.q]).reshape((*v.shape, 3))
        shear.append(ph[..., None, None]*q)
    return np.stack(lapse), np.stack(shear), np.stack(shift)


def mixed_path(run, sol, key):
    """Mixed term in null transport with one old and one induced shape.

    The original third-order force already includes the iteration through
    the old second-order *population*. Add only the variation due to the
    second-order *geometry* and its linear population response.
    """
    grid, z = run.grid, run.z
    v, h, q, _ = run.flow
    i, j = key, sol.key
    a, tensor, shift = new_motion(grid, sol)
    u, w = kin.mv(q[i], v), kin.mv(tensor, v)
    l, m = -.5*kin.dot(v, u), -.5*kin.dot(v, w)
    first = run.cache["first"][i]
    metric = grid.jet(a+m-shift, j)
    second = grid.invert(grid.direct(metric, j), j, sol.z)
    mixed = .5*kin.dot(u, w)-l*m
    source = grid.direct(grid.jet(mixed+a*l+h[i]*m, df.A), df.A)
    source += grid.advect(run.cache["first_jets"][i], i, metric, j)
    source += grid.advect(grid.jet(second, j), j, run.cache["metric_jets"][i], i)
    b = grid.invert(source, df.A, z+2j*z.imag)
    lapse = b+grid.i0*mixed+first*m+second*l
    f = first+grid.i0*(h[i]-l)
    g = second+grid.i0*(a-m)
    cross = b+first*a+second*h[i]-grid.i0*mixed-f*m-g*l
    term = f[..., None]*w+g[..., None]*u
    term -= (grid.i0/3.)[..., None]*(kin.mv(q[i], w)+kin.mv(tensor, u))
    stress = -kin.outer(v, v)*cross[..., None, None]+kin.outer(v, term)
    stress -= (grid.i0/6.)[..., None, None]*(kin.outer(u, w)+kin.outer(w, u))
    return NS(first=run.cache["first"][df.A], brightness=b, lapse=lapse, terms={},
              stress=.5*stress, velocity=v)


def fixed(run, saved):
    """Prepare original columns and the unchanged all-first-harmonic cubic sources once."""
    r, bg, w, z = run.response, run.bg, run.w, run.z
    d = r.d
    z3 = z+2j*z.imag
    tests = run.first
    tests.z = z3
    ix = tests.ix
    tr = dm.transitions(bg, df.A, z3, 0, r.p.mode)
    mat = solve.field_matrix(bg, tests)
    interaction = dm.vertex(bg, tests, tr)
    record = saved["cubic"][-1]
    old, dual = timing_feedback.continuation(r, w, z, record)
    force = np.zeros_like(w)
    ids = np.r_[:d.c, d.s:len(w)]
    force[ids] = np.asarray(record["forcing"])@[1., 1j]
    # The replacement spinors now carry their own normalization and produce
    # the new Maxwell harmonics. Remove both partial matter sources.
    optical = force-timing_charge.depletion(r, w)-timing_charge.second(r, w, z)
    require(max(abs(optical[:d.c])) < 1.e-11, "separate archived optical force")
    optical[:d.c] = 0.
    groups = [[run.fields[key] for key in group]
              for group in combinations_with_replacement(run.fields, 3)
              if tuple(map(sum, zip(*group))) == df.A]
    loads, charge = solve.sources(bg, tests, tr, groups)
    return NS(trans=tr, tests=tests, matrix=mat, interaction=interaction, z3=z3,
              old=old, dual=dual, old_force=force, optical=optical, loads=loads,
              charge=charge, reference=complex(*record["omitted_dipole"]))


def condense(run, base, fields, charge):
    """Eliminate the electric multiplier and longitudinal displacement in a known source."""
    ix, d = base.tests.ix, run.response.d
    longitudinal = np.r_[ix.V.start:ix.V.stop, ix.L.start:ix.L.stop]
    correction = la.solve(base.matrix[np.ix_(longitudinal, longitudinal)], -fields[longitudinal])
    revised = fields+base.matrix[:, longitudinal]@correction
    f = np.zeros(len(d.g), complex)
    f[:d.n] = charge+base.interaction[:, longitudinal]@correction
    f[d.n:d.n+d.k], f[d.n+d.k:d.c] = revised[ix.A], revised[ix.P]
    f[d.s:d.q.start], f[d.q] = revised[ix.u][1:], revised[ix.q]
    f[d.r:d.r+d.m], f[d.r+d.m:] = revised[ix.h], revised[ix.b]
    return f*d.scale, run.bg.gamma*revised[0]


def recover(run, base, x, source):
    """Reconstruct physical fields, including the nonlinear Gauss response."""
    tests, d = base.tests, run.response.d
    ix = tests.ix
    y = d.scale*x
    wave = np.zeros(ix.size, complex)
    wave[ix.u][1:] = y[d.s:d.q.start]
    wave[ix.h], wave[ix.b] = y[d.r:d.r+d.m], y[d.r+d.m:]
    wave[ix.q] = y[d.q]
    wave[ix.A], wave[ix.P] = y[d.n:d.n+d.k], y[d.n+d.k:d.c]
    el = np.r_[ix.V.start:ix.V.stop, ix.L.start:ix.L.stop]
    rhs = source+base.interaction.conj().T@y[:d.n]+base.matrix@wave
    wave[el] = la.solve(base.matrix[np.ix_(el, el)], -rhs[el])
    field = df.synthesize(tests, wave)
    dm.attach(field, base.trans, y[:d.n])
    return field, wave


def returned(run, sol, base, saved, *, direct_brightness=None):
    """Reintroduce the derived deformations. All terms here are per unit amplitude cubed."""
    bg, r, z = run.bg, run.response, run.z
    d, z3 = r.d, base.z3
    pairs = [(i, sol[df.add(df.A, df.neg(i))]) for i in run.fields]
    optical = kin.project(run.grid, [mixed_path(run, other, i) for i, other in pairs])
    times = [base.optical]
    direct = [0.]
    field_source = base.loads.sum(axis=0)
    matter_source = base.charge.copy()
    f, e = condense(run, base, field_source, matter_source)
    times.append(f)
    direct.append(e)
    for (i, other), sky in zip(pairs, optical, strict=True):
        loads, matter = solve.sources(bg, base.tests, base.trans, [[run.fields[i], other.field]])
        fields = loads.sum(axis=0)
        f, e = condense(run, base, fields, matter)
        field_source += fields
        matter_source += matter
        times.append(f+sky[:, 1])
        direct.append(e)
    forces = np.stack(times, axis=1)
    cols = timing_series.forced(d, z3, forces)
    x = cols.sum(axis=1)
    total = forces.sum(axis=1)
    parts = base.dual@forces+direct
    actual = timing_feedback.dipole(r, x, z3)+sum(direct)
    third, wave = recover(run, base, x, field_source)
    test = base.matrix@wave+base.interaction.conj().T@x[:d.n]+field_source
    spin = base.trans.diag*x[:d.n]+base.interaction@wave+matter_source
    # Paths have no direct conformal-scale or electromagnetic derivative.
    checks = dict(dual=abs(actual-sum(parts)), scale=abs(bg.gamma*test[0]-actual),
                  other_scale=max(abs(bg.gamma*test[1:base.tests.ix.u.stop])),
                  Maxwell=max(abs(test[base.tests.ix.m:])), spin=max(abs(spin)),
                  retained=max(abs(z3*(d.g@x)-d.h@x-total)))
    j = np.argmax(abs(run.w[:d.n]))
    charged = 2j*z.imag*cols[j]
    p = d.columns[:, :d.m].T
    first = p@run.w[d.c:d.s]
    if direct_brightness is None:
        known = complex(*saved["cubic"][-1]["total"][2])/(2j*z.imag)
        density = p@(x[d.c:d.s]-base.old[d.c:d.s])
    else:
        # Fresh direct path calculation, including a single incident angular mode.
        known = 0.
        density = p@x[d.c:d.s]+direct_brightness
    density += sum(k[d.r:d.r+d.m, -1]/d.scale[d.r:d.r+d.m] for k in optical)
    correction = first.conj()@density/np.vdot(first, first)
    return NS(physical=third, coefficients=wave, response=x, forcing=total, checks=checks,
              direct=sum(direct), defect=actual, parts=parts, rate=sum(charged),
              charged=charged, flow=2j*z.imag*(known+correction))
