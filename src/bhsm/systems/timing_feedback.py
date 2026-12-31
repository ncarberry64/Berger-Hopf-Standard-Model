"""Nonlinear timing test on the saved growing contribution with two angular axes."""
import numpy as np
from scipy import linalg as la

from . import coupled_response as cp
from . import timing_charge as charge
from . import timing_constraints, timing_orbits, timing_pressure
from . import timing_kinetic as kin
from . import timing_series as series
from .archive_frame import archive_frame
from .gap_metric import require
from .timing_series import pair


def resume(previous):
    """Restore the common tangent without repeating the earlier spectral search."""
    row = previous["coupled_response"]["results"]["scan"][-1]
    a, state = cp.fp.ec.build(previous["electron"], previous["circulation"])
    # The timing and deformation archives store the charged forcing in this
    # eigenbasis. Orient it before constructing the vertices and the pencil.
    with archive_frame(row["orders"][0]):
        response = cp.Response(a, state, row["orders"])
    z, column = cp.restore_leading(response, row)
    gradient = previous["joint_equilibrium"]["results"]["marker"]["charge_y_derivative"]
    marker = response.observable(gradient).sum(axis=0)
    return response, row, z, column, marker


def dipole(response, vector, z):
    """Independent scale dipole row, in the normalization of the linear checkpoint."""
    d = response.d
    vertex, stiff, mixed = d.dipole
    v = d.scale*vector
    gamma = response.p.gamma
    return (gamma*vertex@v[:d.c]-stiff@v[d.s:d.q.start]-mixed@v[d.r:d.r+d.m]
            +gamma*d.dipole_tensor@v[d.q]+6*d.geom.motion[0]@v[d.r+d.m:]*z)


def feedback(response, column, z, marker, sources):
    """Return the third-order stress to the matter, fields, paths and parent."""
    d = response.d
    i = np.argmax(abs(column[:d.n]))
    w = column/column[i]
    # Decompose the known cubic stress without counting any term twice.
    total_density = sources[d.r:d.r+d.m, -1]/d.scale[d.r:d.r+d.m]
    sources = sources[:, :-1]
    rhs = np.column_stack((sources[:, 2:], sources[:, 1]-sources[:, 2:].sum(axis=1),
                           charge.depletion(response, column), charge.second(response, column, z)))
    names = ["mean", "difference", "double", "sum", "direct_metric", "occupation", "even_Maxwell"]
    require(rhs.shape[1] == len(names), "both angular directions")
    z3 = z+2j*z.imag
    result = series.forced(d, z3, rhs)
    raw = result.sum(axis=1)
    residual = z3*(d.g@result)-d.h@result-rhs
    projections = d.columns[:, :d.m].T
    p1 = projections@w[d.c:d.s]
    # The lapse row of the stress is I L. The optical density readout is I.
    # The final two matter terms have no independent nonlinear ray population.
    p3 = projections@result[d.c:d.s]
    direct = sources[d.r:d.r+d.m, 2:]/d.scale[d.r:d.r+d.m, None]
    p3[:, :4] += direct
    p3[:, 4] += total_density-direct.sum(axis=1)
    q = np.stack((result[i], marker@result/(marker@w), p1.conj()@p3/np.vdot(p1, p1)))
    checks = dict(returned_equations=la.norm(residual, axis=0).max(),
                  initial_dipole=abs(dipole(response, w, z)),
                  first_force=max(abs(sources[d.s:, 0]-d.h[d.s:, d.c:d.s]@w[d.c:d.s])))
    # Each original reference column has its own occupation. On equal axes the
    # two decrements coincide. Include that derivative also in the omitted row.
    norm = np.vdot(w[:d.n], w[:d.n]).real
    vertex = d.dipole[0]
    defect = dipole(response, raw, z3)-.5*norm*response.p.gamma*(vertex@w[:d.c])
    return q, names, checks, defect, rhs, raw


def cubic(response, column, z, marker, orders, pressure=None):
    """Round trip from metric through nonlinear path redistribution to motion."""
    d = response.d
    i = np.argmax(abs(column[:d.n]))
    grid = kin.Orbits(response, *orders)
    fields = kin.first_order(grid, column/column[i])
    motion = kin.transport(grid, fields, z)
    require(list(motion.terms) == [(0, 0), (1, -1), (2, 0), (1, 1)], "source labeling")
    sources = kin.project(grid, [motion])[0]
    q, names, checks, defect, rhs, raw = feedback(response, column, z, marker, sources)
    if pressure is not None:
        pressure.update(timing_pressure.audit(grid, fields, motion))
    angular = response.angular((column/column[i])[:, None])[2, 0]
    checks.update(motion.checks, mean_angular=max(abs(motion.mean[1:]-angular*np.array([1., -1.]))))
    require(max(checks.values()) < 1.e-6, "transport and constrained return")
    signal = 2j*z.imag*q
    total = signal.sum(axis=1)
    w = response.d.scale*raw
    ids = np.r_[:d.c, d.s:len(d.g)]
    return dict(orders=orders, checks=checks, mean_path=motion.mean, names=names,
                observables=["charged component", "linear circle readout", "projected optical density"],
                parts=pair(signal), total=pair(total), phase_separation=total[0].real-total[2].real,
                omitted_dipole=pair(defect), omitted_dipole_size=abs(defect),
                dipole_closed=False, initial_unit_each_axis=abs(column[i]),
                returned_profile=dict(scale=pair(w[d.s:d.q.start]), tensor=pair(w[d.q]),
                                      lapse=pair(w[d.r:d.r+d.m]), shift=pair(w[d.r+d.m:])),
                forcing=pair(rhs.sum(axis=1)[ids]))


def audit(previous):
    """Use both normalizations of the response to screen for sustained recovery."""
    response, row, z, column, marker = resume(previous)
    base = response, row, z, column
    constraints = timing_constraints.audit(*base)
    orbits = timing_orbits.audit(row, response)
    charged = charge.audit(*base)
    data = response, column, z, marker
    small, pressure = {}, {}
    trials = [cubic(*data, (40, 52), small), cubic(*data, (48, 64), pressure)]
    coarse, fine = trials
    repeated = [series.repeated(*data, orders) for orders in ((48, 64), (54, 74))]
    a, b = [r["rate_in_measured_power"] for r in repeated]
    errors = dict(pressure=np.max(abs(pressure["profiles"]-small["profiles"])),
                  timing=np.max(abs(fine["total"]-coarse["total"])),
                  force=np.max(abs(fine["forcing"]-coarse["forcing"])),
                  dipole=abs(fine["omitted_dipole_size"]-coarse["omitted_dipole_size"]),
                  repeated=np.max(abs(a-b)/np.maximum(abs(b), 1.)))
    require(max(errors.values()) < 1.e-7, "refinement of nonlinear timing")
    # Retain one copy of the returned field and forcing for the next solve.
    for key in ("returned_profile", "forcing"):
        coarse.pop(key)
    return dict(constraints=constraints, orbits=orbits, charge=charged, cubic=trials,
                repeated=repeated, changes=errors, pressure=pressure, frequency=pair(z),
                assumptions=["saved stationary comparison and fastest growing tangent",
                             "equal unit dominant charged coefficient on each axis",
                             "causal growth without independent higher-order incoming modes",
                             "angular metric restricted to first harmonics",
                             "no change in path inventory", "no imposed detuning or damping"],
                nonlinear_geometry_complete=False, saturation_established=False)


def continuation(response, column, z, record):
    """Restore the forced column and the transpose test for extra condensed sources.

    The third frequency has the real part of the first and three times its
    growth. The second returned vector tests the independent dipole residual.
    It is a complex-linear pairing with no conjugation. A direct omitted-row
    source must be included separately.
    """
    d = response.d
    ids = np.r_[:d.c, d.s:len(d.h)]
    f = np.zeros(len(d.h), complex)
    f[ids] = np.asarray(record["forcing"])@[1., 1j]
    z3 = z+2j*z.imag
    vertex, stiff, mixed = d.dipole
    row = np.zeros_like(f)
    row[:d.c] = response.p.gamma*vertex
    row[d.s:d.q.start] = -stiff
    row[d.q] = response.p.gamma*d.dipole_tensor
    row[d.r:d.r+d.m] = -mixed
    row[d.r+d.m:] = 6*d.geom.motion[0]*z3
    w, adjoint = series.forced(d, z3, np.column_stack((f, row*d.scale))).T
    v = column/column[np.argmax(abs(column[:d.n]))]
    direct = -.5*np.vdot(v[:d.n], v[:d.n]).real*response.p.gamma*(vertex@v[:d.c])
    saved = complex(*record["omitted_dipole"])
    require(max(abs(adjoint@f+direct-saved), abs(dipole(response, w, z3)+direct-saved)) < 1.e-10,
            "saved third-order residual and transpose projection")
    return w, adjoint
