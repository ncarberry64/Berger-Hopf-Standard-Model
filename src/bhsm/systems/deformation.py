"""Self-consistent response through the quadratic shapes and cubic first harmonic."""
from types import SimpleNamespace as NS
import numpy as np
from scipy import linalg as la

from . import deformation_fields as df, deformation_solve as solve, deformation_return as feedback
from . import deformation_marker, deformation_momentum, deformation_size
from . import timing_feedback, timing_series
from .gap_metric import require

pair = timing_series.pair


def pack(tests, fields, trans, matter):
    """Keep Jacobi coefficients in the original frame, independent of eigenvector signs."""
    vectors = []
    for j, slot in enumerate(trans.slices):
        step = trans.bases[j]@matter[slot]
        vectors.append(dict(key=trans.rows[j].key, ket=bool(j % 2 == 0),
                            count=(len(step)//2+1-sum(k < 0 for k in trans.rows[j].key))//2,
                            coefficients=pair(step if j % 2 == 0 else step.conj())))
    return dict(wave={name: pair(fields[getattr(tests.ix, name)]) for name in df.NAMES},
                spin=vectors, frequency=pair(tests.z))


def unpack(tests, packet, bg):
    """Recover one physical Fourier coefficient on the stored parent grid."""
    c = np.zeros(tests.ix.size, complex)
    for name, values in packet["wave"].items():
        c[getattr(tests.ix, name)] = np.asarray(values)@[1., 1j]
    wave = df.synthesize(tests, c)
    wave.ket, wave.bra = [], []
    for item in packet["spin"]:
        r, s = item["key"]
        x = np.asarray(item["coefficients"])@[1., 1j]
        n = (len(x)//2+1-(r < 0)-(s < 0))//2
        require(n == item["count"], "physical Jacobi order")
        state = solve.spin.rows(bg.y, r, s, n, x)
        (wave.ket if item["ket"] else wave.bra).append(state)
    return wave


def resume(previous, fine):
    """Restore both orders without solving the field equations or the optical transport."""
    response, _, z, v, marker = timing_feedback.resume(previous)
    run = solve.start(response, v, z, fine["orders"][2:])
    sol = {}
    for row in fine["sectors"]:
        key = tuple(row["key"])
        packet = row["solution"]
        tests = df.even_fields(run.bg, solve.db.basis(key, fine["orders"][0]),
                               complex(*packet["frequency"]))
        field = unpack(tests, packet, run.bg)
        mirror = df.select(field, None, reverse=True)
        mirror.ket, mirror.bra = field.bra, field.ket
        sol[key] = NS(field=field, mirror=mirror)
    run.first.z = z+2j*z.imag
    third = unpack(run.first, fine["third"], run.bg)
    return run, sol, third


def motion_summary(run, sol, out):
    """Check both charged norms, including the mean occupation in each signed column."""
    mean = sol[df.O].field
    norms = []
    for j in (0, 1):
        current = run.bg.ket[j].rows
        part = np.sum(current.conj()*mean.ket[j].rows, axis=(-2, -1))
        change = sum(np.sum(abs(f.ket[j].rows)**2, axis=(-2, -1)) for f in run.fields.values())
        norms.append(run.bg.w@(2*part.real+change))
    i = np.argmax(abs(run.w[:run.response.d.n]))
    return dict(norms=norms, linear_index=i, cubic=pair(out.response[i]),
                angle_exchange=max(abs(sol[2, 0].field.h-sol[0, 2].field.h[::-1].conj())))


def sector(sol, keep):
    """Physical norms use the unit reference frame and orthonormal projected rows."""
    w, test = sol.wave, sol.test
    summary = dict(key=sol.key, frequency=pair(sol.z),
                   norms={k: la.norm(w[getattr(test.ix, k)]) for k in df.NAMES},
                   checks=sol.checks, omitted=pair(sol.omitted), load_norm=la.norm(sol.optical),
                   matter_norm=la.norm(sol.matter), geometric_loads=la.norm(sol.loads, axis=1))
    if keep:
        summary["solution"] = pack(test, w, sol.trans, sol.matter)
        summary["path_load"] = pair(sol.optical)
    return summary


def timing(z, result, marker):
    """Logarithmic rates with an explicit breakdown diagnostic for a putative zero."""
    coefficients = np.array([result.rate, complex(*marker["rate"]), result.flow])
    slope = coefficients.imag
    require(max(slope) < 0, "initial rate correction in all three signals")
    rates = -z.imag/slope
    gap = coefficients[1]-coefficients[2]
    ratio = abs(gap)*rates[1]/(2*z.imag)
    samples = []
    for amplitude in (.005, .010):
        change = coefficients*amplitude**2
        samples.append(dict(amplitude=amplitude, frequency_change=change.real,
                            growth_ratio=1+change.imag/z.imag))
    return dict(order=["dominant charged component", "proper circumference", "projected path density"],
                rate=pair(coefficients), boundary_minus_flow=pair(gap), samples=samples,
                apparent_growth_zeros=np.sqrt(rates), relative_correction_at_boundary_zero=ratio,
                unit_relative_correction_amplitude=np.sqrt(2*z.imag/abs(gap)),
                joint_zero_at_this_order=False, finite_stabilization_established=False)


def study(run, base, saved, orders, keep):
    sol = solve.all_fields(run, saved["pressure"], *orders[:2])
    out = feedback.returned(run, sol, base, saved)
    marker = deformation_marker.marker(run, sol, out.physical)
    size = deformation_size.audit(run, sol)
    momentum = deformation_momentum.audit(run, sol)
    motion = motion_summary(run, sol, out)
    checks = dict(
        solved=max(max(s.checks.values()) for s in sol.values()),
        omitted=max(np.max(abs(s.omitted), initial=0.) for s in sol.values()),
        returned=max(out.checks.values()), marker=max(marker["checks"].values()),
        geometry=max(size["checks"].values()), longitudinal=momentum["maximum"],
        normalization=max(abs(np.array(motion["norms"]))), exchange=motion["angle_exchange"])
    require(max(checks.values()) < 1.e-6, "field, matter, momentum and surface equations")
    record = dict(orders=orders, sectors=[sector(s, keep) for s in sol.values()],
                  longitudinal=momentum, marker=marker, geometry=size, motion=motion, checks=checks,
                  timing=timing(run.z, out, marker), dipole=pair(out.defect), dipole_size=abs(out.defect),
                  returned_checks=out.checks, dipole_parts=pair(out.parts), charged_parts=pair(out.charged),
                  part_order=["saved path return", "three fundamental factors", "mean",
                              "difference", "double", "sum"])
    if keep:
        record["third"] = pack(base.tests, out.coefficients, base.trans, out.response[:run.response.d.n])
        record["third"]["direct_scale_dipole"] = pair(out.direct)
        ids = np.r_[:run.response.d.c, run.response.d.s:len(out.forcing)]
        record["third"]["condensed_rhs"] = pair(out.forcing[ids])
    return record


def audit(previous):
    """Advance the smooth perturbation from the saved geometry and projected forces."""
    r, _, z, v, _ = timing_feedback.resume(previous)
    saved = previous["timing"]["results"]
    orders = [(8, 16, 36, 48), (18, 24, 42, 56), (24, 30, 50, 64)]
    trials = []
    for entry in orders:
        run = solve.start(r, v, z, entry[2:])
        if not trials:
            base = feedback.fixed(run, saved)
        trials.append(study(run, base, saved, entry, entry == orders[-1]))
        del run
    high, fine = trials[-2:]
    diff = np.max(abs(fine["timing"]["rate"]-high["timing"]["rate"]), axis=1)
    require(max(diff) < 1.e-4 and fine["dipole_size"] < 1.e-8, "refine timing and omitted dipole")
    require(fine["timing"]["relative_correction_at_boundary_zero"] > 1.,
            "apparent stopping point exceeds the relative expansion")
    return dict(assumptions=["smooth stationary opposed columns and fixed optical inventory",
                             "isolated growing contribution with equal dominant amplitude per axis",
                             "retarded particular solution on the stationary optical slicing",
                             "finite spatial and angular projections", "no material wall or new forcing"],
                orders=["scalar count", "Jacobi upper row", "flight quadrature", "half-period samples"],
                frequency=pair(z), previous_dipole_size=saved["cubic"][-1]["omitted_dipole_size"],
                scan=trials, final_rate_changes=diff, complete_second_sectors_in_projection=True,
                cubic_first_only=True, full_nonlinear_solution=False, stability_established=False)
