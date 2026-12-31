"""Separate axial and cross-axis feedback in the closed smooth comparison."""
import numpy as np

from . import deformation as deform
from . import deformation_fields as df, deformation_marker as marker
from . import deformation_momentum, deformation_solve as solve, deformation_return as ret
from . import timing_feedback, timing_kinetic as kin, timing_pressure
from .gap_metric import require


def axial_run(response, v, z, orders):
    """Keep the positive wave and its real image, removing both images of the other axis."""
    run = solve.start(response, v, z, orders[2:])
    keys = (df.A, df.neg(df.A))
    run.fields = {k: run.fields[k] for k in keys}
    vel, *maps = run.flow
    run.flow = (vel, *({k: values[k] for k in keys} for values in maps))
    return run


def axial(run, saved, orders):
    """Rebuild all quadratic sectors and the cubic return to the first wave."""
    grid, d, z = run.grid, run.response.d, run.z
    motion = kin.transport(grid, run.flow, z, both=False)
    direct = kin.project(grid, [motion])[0]
    keys = [df.O, (2, 0)]
    rows = [timing_pressure.sector(grid, run.flow, motion, key) for key in keys]
    traces = max(row[1] for row in rows)
    profiles = np.stack([row[0] for row in rows])
    source = dict(keys=keys, rows=timing_pressure.NAMES,
                  profiles=np.stack([profiles.real, profiles.imag], axis=-1))
    # The original pencil and adjoint are shared. Recompute the optical force
    # with only the retained axis, including both signs of flight momentum.
    base = ret.fixed(run, saved)
    base.optical = direct[:, 1]
    light = direct[d.r:d.r+d.m, -1]/d.scale[d.r:d.r+d.m]
    sol = {k: solve.solve(run, k, source, *orders[:2]) for k in keys}
    out = ret.returned(run, sol, base, saved, direct_brightness=light)
    layers, rho = marker._data(run, sol, out.physical)
    loc = marker._evaluate(run, layers, rho, 84)
    other = marker._evaluate(run, layers, rho, 68)
    mom = deformation_momentum.audit(run, sol)
    mean = sol[df.O].field
    norms = []
    for j in (0, 1):
        change = sum(np.sum(abs(f.ket[j].rows)**2, axis=(-2, -1)) for f in run.fields.values())
        part = np.sum(run.bg.ket[j].rows.conj()*mean.ket[j].rows, axis=(-2, -1))
        norms.append(run.bg.w@(2*part.real+change))
    checks = dict(solved=max(max(s.checks.values()) for s in sol.values()),
                  omitted=max(np.max(abs(s.omitted), initial=0.) for s in sol.values()),
                  cubic=max(out.checks.values()), unused_gravity=abs(out.defect),
                  angular_momentum=mom["maximum"], charge_norms=max(abs(np.array(norms))),
                  trace=traces, zero=loc["zero_error"], interpolation=abs(loc["rate"]-other["rate"]),
                  direct_totals=max(abs(profiles[0, [0,2,3], 0]-motion.mean*[1,-1,-1])))
    # The mean induced brightness is already available from the independent
    # longitudinal momentum test. Form the canonical moments before averaging.
    intensity = motion.second[df.O]+sol[df.O].induced
    lat = np.stack([abs(grid.orbit(time)[0])**2 for time in grid.times])
    weight = ((1-lat)*grid.y-lat*grid.x)/2
    moments = np.asarray([grid.average(intensity*h) for h in (1., grid.x, grid.y, weight)])
    checks["imaginary"] = max(abs(moments.imag))
    checks["rigid"] = max(abs(motion.mean-moments[:3]))
    checks["inventory"] = abs(grid.average(.75*intensity*grid.i0**(-.25)
                        -3/32*sum(abs(b)**2 for b in motion.first_all.values())*grid.i0**(-1.25)))
    require(max(checks.values()) < 5.e-8, "axial momentum, norms, inventory and field equations")
    return dict(orders=orders, checks=checks, rates=deform.pair(np.array([out.rate,loc["rate"],out.flow])),
                ray_changes=moments.real, charge_shift=loc["positive_charge"].real,
                shift=loc["moving_cut"].real, bulk=loc["bulk"].real)


def growth(sigma, self_rate, other_rate, a, b):
    """First-axis logarithmic growth through order two, per optical time."""
    return sigma + self_rate*a*a + other_rate*b*b


def audit(raw, moment):
    """Use angular selection and axis exchange to reconstruct unequal bends."""
    response, _, z, col, _ = timing_feedback.resume(raw)
    saved = raw["timing"]["results"]
    two = raw["deformation"]["results"]["scan"][-2:]
    trials = []
    for row in two:
        run = axial_run(response, col, z, row["orders"])
        result = axial(run, saved, row["orders"])
        del run
        result["cross"] = np.asarray(row["timing"]["rate"])-result["rates"]
        trials.append(result)
    high, fine = trials
    change = max(np.max(abs(fine[k]-high[k])) for k in ("rates", "cross"))
    e, x, y, m = fine["ray_changes"]
    reconstructed = np.array([2*e, x-y, y-x, 2*m])
    checks = dict(moment=max(abs(reconstructed-moment["scan"][-1]["total"])),
                  population=abs(2*fine["charge_shift"]-two[-1]["marker"]["positive_charge"][0]),
                  refinement=change)
    require(checks["refinement"] < 1.e-4 and max(checks["moment"], checks["population"]) < 5.e-8,
            "independent axial and joint response")
    self_rate, cross_rate = fine["rates"][:, 1], fine["cross"][:, 1]
    a = .01
    # Endpoints of the affine rate on a square in amplitude squared.
    corners = np.stack([growth(z.imag, self_rate, cross_rate, i, j) for i in (0., a) for j in (0., a)])
    floor = corners.min(axis=0)
    require(min(floor)>0 and max(self_rate)<0 and min(cross_rate)>0, "rate signs on tested square")
    return dict(scan=trials, checks=checks, observable_order=two[-1]["timing"]["order"],
                rate_columns=["frequency shift", "growth shift"], linear_growth=z.imag,
                axis_cap=a, minimum_growth=floor, minimum_fraction=floor/z.imag,
                equal_fraction=corners[-1]/z.imag, maximum_growth=corners.max(axis=0),
                scope="cubic first harmonic for either axis, arbitrary origins, no independent transients",
                physical_prediction=False, empirical_reference=None, relative_error=None)
