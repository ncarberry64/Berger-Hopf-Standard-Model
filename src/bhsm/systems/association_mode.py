"""One axial harmonic, its moving mean and its double on the saved smooth solution."""
from types import SimpleNamespace as NS
import numpy as np
from scipy import linalg as la

from . import coupled_response as cp, reciprocal_flow as rf, support_axes
from . import deformation_fields as df, deformation_solve as solve, deformation_marker as marker
from . import deformation_momentum, deformation_matter as matter, deformation_return as ret
from . import timing_pressure, timing_kinetic as kin, timing_feedback, timing_series
from .gap_metric import require


def pole(raw, index, n):
    a, state = cp.fp.ec.build(raw["electron"], raw["circulation"])
    rows = raw["reciprocal_flow"]["results"]["cases"]["saved"]["resolutions"]
    row = next(r for r in rows if r["orders"][0] == min(n, 24))
    resp = cp.Response(a, state, row["orders"] if n != 28 else (28, 36, 80, 28, 88, 28))
    mode = row["modes"][index]
    fixed = complex(mode["frequency"], mode["growth"])
    x = resp.initial(raw["evolving_flow"]["results"]["phase"]["refined"])
    z, v = rf.residue(resp.d, fixed, x)
    require(abs(fixed-z) < (1.e-10 if n != 28 else .01*fixed.imag), "same pole from the whole pencil")
    return resp, v, z


def linear(raw, index, n):
    resp, v, z = pole(raw, index, n)
    w = v/v[np.argmax(abs(v[:resp.d.n]))]
    bg = df.background(resp)
    first = df.fundamental(bg, resp, z)
    fields = df.first_fields(bg, resp, first, w)
    matter.start(bg, resp, fields, w)
    return NS(response=resp, bg=bg, fields={k: fields[k] for k in (df.A, df.neg(df.A))}, z=z, w=w)


def build(raw, index, n, orders=None):
    resp, v, z = pole(raw, index, n)
    if orders is None:
        orders = ORDERS[n]
    return support_axes.axial_run(resp, v, z, orders)


ORDERS = {16: (24, 30, 50, 64), 20: (28, 34, 58, 76), 24: (32, 38, 66, 88)}


def quadratic(run, orders):
    """Rebuild both driven components from this mode, with no imported response."""
    grid = run.grid
    motion = kin.transport(grid, run.flow, run.z, both=False)
    keys = [df.O, (2, 0)]
    rows = [timing_pressure.sector(grid, run.flow, motion, key) for key in keys]
    profiles = np.stack([row[0] for row in rows])
    source = dict(keys=keys, rows=timing_pressure.NAMES,
                  profiles=np.stack([profiles.real, profiles.imag], axis=-1))
    sol = {k: solve.solve(run, k, source, *orders[:2]) for k in keys}
    return sol, motion


def diagnostics(run, sol, motion):
    grid, d = run.grid, run.response.d
    layers, rho = marker._data(run, sol, None)
    loc = marker._evaluate(run, layers, rho, 84)
    mom = deformation_momentum.audit(run, sol)
    intensity = motion.second[df.O]+sol[df.O].induced
    inventory = grid.average(.75*intensity*grid.i0**(-.25)
                       -3/32*sum(abs(b)**2 for b in motion.first_all.values())*grid.i0**(-1.25))
    norms, phases, changes = [], [], []
    mean = sol[df.O].field
    for j in range(2):
        v = run.bg.ket[j].rows
        w = mean.ket[j].rows
        phase = run.bg.w@np.sum(v.conj()*w, axis=(-1,-2))
        change = sum(np.sum(abs(f.ket[j].rows)**2, axis=(-1,-2)) for f in run.fields.values())
        norms.append(abs(run.bg.w@change+2*phase.real))
        phases.append(phase.imag)
        changes.append(np.sqrt(run.bg.w@np.sum(abs(w-1j*phase.imag*v)**2, axis=(-1,-2))))
    checks = dict(angular=mom["maximum"], charge_norms=max(norms), inventory=abs(inventory),
                  solved=max(max(s.checks.values()) for s in sol.values()),
                  omitted=max(np.max(abs(s.omitted), initial=0.) for s in sol.values()),
                  linear=max(abs(d.h@run.w-run.z*(d.g@run.w))),
                  linear_dipole=abs(timing_feedback.dipole(run.response,run.w,run.z)),
                  charge_reality=abs(loc["positive_charge"].imag))
    return dict(frequency=run.z.real, growth=run.z.imag, checks=checks,
                charged_norm=la.norm(run.w[:d.n]), mean_phase=phases, remainder_norm=changes,
                sign_change=loc["positive_charge"].real, rest_charge=loc["reference_charge"].real,
                cut=timing_series.pair(loc["y_zero"][0]), circumference=timing_series.pair(loc["circle"][0]))


def feedback(run, sol, motion):
    """Build the transpose test and all third-order first-harmonic sources afresh."""
    resp, bg = run.response, run.bg
    d, z3 = resp.d, run.z+2j*run.z.imag
    tests = run.first
    tests.z = z3
    tr = matter.transitions(bg, df.A, z3, 0, resp.p.mode)
    a, b, c = d.dipole
    row = np.zeros_like(run.w)
    row[:d.c] = resp.p.gamma*a
    row[d.s:d.q.start] = -b
    row[d.q] = resp.p.gamma*d.dipole_tensor
    row[d.r:d.r+d.m] = -c
    row[d.r+d.m:] = 6*d.geom.motion[0]*z3
    dual = timing_series.forced(d, z3, (row*d.scale)[:, None])[:, 0]
    groups = [[run.fields[df.A], run.fields[df.A], run.fields[df.neg(df.A)]]]
    loads, charge = solve.sources(bg, tests, tr, groups)
    force = kin.project(run.grid, [motion])[0]
    base = NS(trans=tr, tests=tests, matrix=solve.field_matrix(bg, tests),
              interaction=matter.vertex(bg, tests, tr), z3=z3,
              dual=dual, optical=force[:, 1], loads=loads, charge=charge)
    light = force[d.r:d.r+d.m, -1]/d.scale[d.r:d.r+d.m]
    out = ret.returned(run, sol, base, None, direct_brightness=light)
    layers, rho = marker._data(run, sol, out.physical)
    loc = marker._evaluate(run, layers, rho, 84)
    check = marker._evaluate(run, layers, rho, 76)
    rates = np.array([out.rate, loc["rate"], out.flow])
    return dict(rates=timing_series.pair(rates),
                rate_order=["charged", "circumference", "passing_density"],
                max_relative_per_amplitude_squared=max(abs(rates))/(2*run.z.imag),
                checks=dict(out.checks, dipole=abs(out.defect),
                            interpolation=abs(loc["rate"]-check["rate"])),
                residual_scale=max(abs(out.forcing)), response_norm=la.norm(out.response))
