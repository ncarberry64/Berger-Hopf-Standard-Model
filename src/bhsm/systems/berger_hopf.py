"""Distinguish the internal Berger input from spatial Hopf rotation and shear."""
from copy import deepcopy
from fractions import Fraction
from math import exp, pi, sqrt
from types import SimpleNamespace as NS

import numpy as np
from scipy import linalg as la

from bhsm.interface import ae3_c2_hopf_semigroup_transport as fiber
from bhsm.interface.twistor_berger_associated_bundle import berger_eigenvalue
from . import coupled_response as cp, deformation as restore, deformation_basis as harmonics
from . import deformation_fields as df, deformation_matter as matter, deformation_marker as marker
from . import deformation_optical as optics, deformation_return as feedback, deformation_solve as solve
from . import timing_feedback, timing_kinetic as kin, timing_series
from .gap_metric import require


def internal(family, mass):
    """Compare the frozen nine entries to the geometric scalar spectrum in both units."""
    saved = fiber.frozen_internal_semigroup_attachment()
    shape = float(family["shape"])
    require(shape == saved["frozen_internal_Berger_shape"], "internal scale")
    rows = []
    for sector, modes in family["modes"].items():
        reference = saved["sectors"][sector]
        require(modes == reference["modes"], "match the nine historical roles")
        for i, (k, j) in enumerate(modes):
            q = k-2*j
            cost = k*(k+2)+(shape**2-1)*q*q
            test = berger_eigenvalue(k, q, .5, .5/shape)
            require(abs(test-cost) < 1.e-12 and abs(cost-reference["frozen_internal_Berger_costs"][i])
                    < 1.e-12, "Berger spectrum convention")
            rows.append(dict(sector=sector, mode=[k, j], weight=q, cost=cost,
                             factor=exp(-cost/(4*pi)), round_factor=exp(-k*(k+2)/(4*pi))))
    e = next(x for x in rows if x["sector"] == "charged_lepton" and x["mode"] == [9, 3])
    tau, _, light = map(Fraction, family["kernel"]["inputs"]["Y"])
    mu = float(Fraction(3, 2)*light/tau)
    require(abs(mu-mass) < 1.e-17 and abs(mu-1.5*e["factor"]) < 1.e-15, "fixed electron input")
    return dict(shape=shape, modes=rows, mass=mu, round_mass=1.5*e["round_factor"])


def moment(r, z, index, radius, count):
    """Track just the neighboring simple pole, using a charged probe in the same basis."""
    d = r.d
    rhs = np.zeros((len(d.h), 1))
    rhs[index] = 1.
    moments = np.zeros((2, len(d.h)), complex)
    for dz in radius*np.exp(2j*pi*np.arange(count)/count):
        u = timing_series.forced(d, z+dz, rhs)[:, 0]
        moments[0] += dz*u/count
        moments[1] += dz**2*u/count
    require(abs(moments[0, index]) > 1.e-4, "nonzero response to the probe")
    delta = moments[1, index]/moments[0, index]
    x = moments[0]/moments[0, index]
    require(abs(delta) < radius/2, "local frequency")
    return z+delta, x


def round_control(previous, run, mu):
    """Change the internal electron weight only, then rebalance the stationary spatial source."""
    electron = deepcopy(previous["electron"])
    electron["results"]["hopf"]["local_static"]["mR"] = str(mu)
    a, state = cp.fp.ec.build(electron, previous["circulation"])
    require(state[3].bath < 4.5/a.lam and a.n == run.bg.a.n, "positive control inventory")
    r = cp.Response(a, state, run.response.orders)
    d = r.d
    i = np.argmax(abs(run.w[:run.response.d.n]))
    controls = [moment(r, run.z, i, radius, order) for radius, order in ((1.e-4, 12), (5.e-5, 16))]
    z, x = controls[-1]
    rho = r.p.mode.R@x[:d.n]
    original = run.response.p.mode.R@run.w[:run.response.d.n]
    checks = dict(frequency=abs(z-controls[0][0]), column=la.norm(x-controls[0][1])/la.norm(x),
                  retained=la.norm(z*(d.g@x)-d.h@x)/la.norm(x),
                  dipole=abs(timing_feedback.dipole(r, x, z)))
    overlap = abs(np.vdot(original, rho))/(la.norm(original)*la.norm(rho))
    require(max(checks.values()) < 1.e-8 and overlap > .99, "same resolved charged response")
    return dict(mass=a.mu, frequency=timing_series.pair(z), shift=timing_series.pair(z-run.z),
                fractional_growth_change=z.imag/run.z.imag-1, density_overlap=overlap,
                reference_charge=a.contrast(state[-1]), checks=checks)


def axes(y):
    """Explicit spatial directions in the increasing-y orthonormal frame."""
    return np.stack([np.stack((0*y, np.sqrt(y), s*np.sqrt(1-y)), axis=1) for s in (1, -1)])


def projection(bg, fine):
    """Resolve Hopf vectors, homogeneous strain and nonhomogeneous strain in reference Haar norm."""
    H = axes(bg.y)
    T = (3*H[..., None]*H[..., None, :]-np.eye(3))/sqrt(6)
    current = {}
    for field in ("J", "A", "B"):
        vector = getattr(bg, field)
        amplitude = np.einsum("y,syi,yi->s", bg.w, H, vector)
        norm2 = bg.w@np.sum(vector**2, axis=1)
        current[field] = dict(amplitudes=amplitude, shares=amplitude**2/norm2)
    amp = [current[k]["amplitudes"] for k in ("J", "A", "B")]
    require(max(abs(4*amp[1]-bg.lam*amp[0])) < 1.e-12 and
            max(abs(amp[2]-[2, -2]*amp[1])) < 1.e-12, "stationary Hopf Maxwell rows")
    total = 0.
    aligned = np.zeros(2)
    by_key = []
    for row in fine["sectors"]:
        key = tuple(row["key"])
        basis = harmonics.basis(key, fine["orders"][0])
        wave = np.asarray(row["solution"]["wave"]["q"])@[1., 1j]
        weight = 1 if key == df.O else 2
        amount = weight*np.vdot(wave, wave).real
        total += amount
        selected = np.array([weight*np.sum(abs(wave[basis.tensor_curl == s])**2) for s in (3, -3)])
        aligned += selected
        by_key.append(dict(key=key, weights=[sum(key), key[0]-key[1]], squared=amount, homogeneous=selected))
        if key == df.O:
            cols = basis.evaluate(bg.y)[2]
            gram = np.einsum("y,syij,ykij->sk", bg.w, T, cols)
            c = gram@wave
            require(np.max(abs(gram-np.array([basis.tensor_curl == j for j in (3, -3)]))) < 1.e-12
                    and max(abs(c.imag)) < 1.e-12, "orthonormal Berger tangent")
            mean = dict(amplitude=c.real, log_fiber_ratio=c.real*sqrt(3/8), shares=c.real**2/amount)
    require(set(tuple(row["key"]) for row in by_key) == set(df.EVEN), "both angular axes")
    return dict(signs=[1, -1], stationary=current, mean=mean, sectors=by_key,
                second_squared=total, homogeneous_shares=aligned/total,
                outside_fraction=1.-sum(aligned)/total)


def changes(run, fine, both_only=False):
    """Re-equilibrate all other mean rows if one or both axial shears are held fixed."""
    bg, grid = run.bg, run.grid
    count, spin_count = fine["orders"][:2]
    z = optics.frequency(df.O, run.z)
    basis = harmonics.basis(df.O, count)
    test = df.even_fields(bg, basis, z)
    ix = test.ix
    trans = matter.transitions(bg, df.O, z, spin_count)
    c = matter.vertex(bg, test, trans)
    matrix = solve.field_matrix(bg, test)
    # Only need the response to a change. The previously saved path loads cancel.
    zero = np.zeros_like(run.flow[1][df.A])
    direct, _, samples = optics._project(grid, basis, (zero, zero, np.zeros(zero.shape+(6,), complex), 0))
    sky = slice(ix.h.start, ix.m)
    matrix[sky, sky] += direct+optics._susceptibility(grid, basis, samples, run.z)
    op = matrix-c.conj().T@(c/trans.diag[:, None])
    slot = ix.q.start+np.flatnonzero(abs(basis.tensor_curl) == 3)
    require(np.array_equal(basis.tensor_curl[slot-ix.q.start], [3, -3]), "oriented axial slots")
    packet = next(s["solution"]["wave"] for s in fine["sectors"] if tuple(s["key"]) == df.O)
    old = (np.asarray(packet["q"])@[1., 1j])[slot-ix.q.start]
    keep = test.keep.copy()
    keep[slot] = False
    free = op[np.ix_(keep, keep)]
    scale = np.maximum(np.max(abs(free), axis=1), 1.)**-.5
    response = np.zeros((ix.size, 2), complex)
    response[slot] = np.eye(2)
    response[keep] = -scale[:, None]*la.solve(free*np.outer(scale, scale),
                                              scale[:, None]*op[np.ix_(keep, slot)])
    stiffness = (op@response)[slot]
    require(max(abs(stiffness-stiffness.T).ravel()) < 1.e-8, "reciprocal reaction")
    for clamp in ([[0, 1]] if both_only else [[0], [1], [0, 1]]):
        amplitudes = -old.copy()
        if len(clamp) == 1:
            i, j = clamp[0], 1-clamp[0]
            amplitudes[j] = -stiffness[j, i]*amplitudes[i]/stiffness[j, j]
        delta = response@amplitudes
        psi = -(c@delta)/trans.diag
        residual = matrix@delta+c.conj().T@psi
        free_rows = test.keep.copy()
        free_rows[slot[clamp]] = False
        checks = dict(free=max(abs(residual[free_rows])), omitted=max(abs(residual[~test.keep])),
                      spin=max(abs(trans.diag*psi+c@delta)), held=max(abs((old+delta[slot])[clamp])))
        field = df.synthesize(test, delta)
        matter.attach(field, trans, psi)
        yield NS(field=field, test=test, basis=basis, key=df.O, z=z, wave=delta,
                 checks=checks, clamp=clamp, mean=(old+delta[slot]).real,
                 reaction=timing_series.pair(residual[slot]))


def combine(x, change):
    """Only the displaced-surface readout is required for an increment."""
    def columns(left, right):
        return [NS(rows=a.rows+b.rows) for a, b in zip(left, right, strict=True)]
    return NS(u=x.u+change.u, q=x.q+change.q, bra=columns(x.bra, change.bra),
              ket=columns(x.ket, change.ket))


def first_response(run):
    """Prepare the linear cubic operator and the first brightness for the mean variation."""
    z3 = run.first.z
    trans = matter.transitions(run.bg, df.A, z3, 0, run.response.p.mode)
    base = NS(z3=z3, tests=run.first, trans=trans, matrix=solve.field_matrix(run.bg, run.first),
              interaction=matter.vertex(run.bg, run.first, trans))
    v, h, q, bv = run.flow
    key, grid = df.A, run.grid
    jet = grid.jet(h[key]-bv[key]-.5*kin.dot(v, kin.mv(q[key], v)), key)
    b = grid.invert(grid.direct(jet, key), key, run.z)
    run.cache.update(first={key:b}, first_jets={key:grid.jet(b, key)}, metric_jets={key:jet})
    return base


def returned(run, sol, third, fine, base, change):
    """Return only the mixed product of the original first wave and the mean increment."""
    r, z = run.response, run.z
    d = r.d
    path = feedback.mixed_path(run, change, df.A)
    sky = kin.project(run.grid, [path])[0]
    loads, spin = solve.sources(run.bg, base.tests, base.trans, [[run.fields[df.A], change.field]])
    source = loads.sum(axis=0)
    f, direct = feedback.condense(run, base, source, spin)
    f += sky[:, 1]
    x = timing_series.forced(d, base.z3, f[:, None])[:, 0]
    extra, _ = feedback.recover(run, base, x, source)
    new = dict(sol)
    new[df.O] = NS(field=combine(sol[df.O].field, change.field))
    reading = marker.marker(run, new, combine(third, extra))
    speed = np.asarray(fine["timing"]["rate"])@[1., 1j]
    density = d.columns[:, :d.m].T
    signal = density@run.w[d.c:d.s]
    increment = density@x[d.c:d.s]+sky[d.r:d.r+d.m, -1]/d.scale[d.r:d.r+d.m]
    delta = np.array([2j*z.imag*x[fine["motion"]["linear_index"]],
                      complex(*reading["rate"])-speed[1],
                      2j*z.imag*np.vdot(signal, increment)/np.vdot(signal, signal)])
    defect = timing_feedback.dipole(r, x, base.z3)+direct+complex(*fine["dipole"])
    checks = dict(**change.checks, returned=max(abs(base.z3*(d.g@x)-d.h@x-f)))
    require(max(checks.values()) < 1.e-7, "increment on unblocked equations")
    return dict(held=[(1,-1)[i] for i in change.clamp], mean=change.mean, reaction=change.reaction,
                checks=checks, change=timing_series.pair(delta), rate=timing_series.pair(speed+delta),
                boundary_growth_ratio_at_0p010=1+(speed+delta)[1].imag*1.e-4/z.imag,
                dipole=timing_series.pair(defect), dipole_size=abs(defect))


def spatial(run, sol, third, fine, both_only=False):
    """Hold the indicated mean strains at zero and follow the change of the measured bend."""
    base = first_response(run)
    return [returned(run, sol, third, fine, base, trial) for trial in changes(run, fine, both_only)]


def audit(previous):
    """Reuse the solved deformations. Vary one historical input or one set of spatial rows."""
    saved = previous["deformation"]["results"]
    fine = saved["scan"][-1]
    run, sol, third = restore.resume(previous, fine)
    inner = internal(previous["baseline"]["results"]["family"], run.bg.mu)
    reference = projection(run.bg, fine)
    branch = round_control(previous, run, inner["round_mass"])
    prior = previous["coupled_response"]["results"]["scan"][-2]["leading"]
    first = dict(frequency=timing_series.pair(run.z), growth_refinement=run.z.imag-prior["growth"],
                 control=branch, spatial_degree=run.bg.a.n)
    free = dict(rate=fine["timing"]["rate"], dipole_size=fine["dipole_size"],
                boundary_growth_ratio_at_0p010=fine["timing"]["samples"][-1]["growth_ratio"][1])
    results = spatial(run, sol, third, fine)
    # Keep the stored base fields fixed and refine only the incremental optical operator.
    orders = [56, 72]
    run.grid = kin.Orbits(run.response, *orders)
    run.flow = kin.first_order(run.grid, run.w)
    refined, = spatial(run, sol, third, fine, both_only=True)
    change = np.max(abs(refined["change"]-results[-1]["change"]))
    require(change < 1.e-6 and abs(refined["dipole_size"]-results[-1]["dipole_size"]) < 1.e-9,
            "refine the incremental return")
    space = dict(free=free, held=results, optical_orders=fine["orders"][2:],
                 refinement=dict(optical_orders=orders, both=refined, max_rate_change=change))
    return dict(internal=inner, linear=first, geometry=reference, spatial=space,
                assumptions=["same n=5 smooth spatial branch in the fixed projection",
                             "historical internal assignments and fixed overlap width",
                             "internal round control rebalances stationary paths at changed mass",
                             "spatial controls constrain only mean axial strains at original mass",
                             "equal amplitudes on both angular axes, cubic fundamental only"],
                rates_in_order=fine["timing"]["order"], applied_spatial_constraints_are_free_solutions=False,
                common_shape_derived=False, formation_selected=False, physical_stability_proved=False)
