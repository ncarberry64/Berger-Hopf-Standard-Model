"""Second-degree lapse, shift and column checks of a shared two-axis history."""
import numpy as np

from . import triad as tr
from .axis_reflection import reflect
from .gap_metric import require

# Lapse, then the negative shift variation along each coordinate generator.
RIGID = np.array([[1., 0., 0.], [0., -.5, -.5], [0., -.5, .5]])
PHASE_A = np.array([.4, -.7, 1.])
PHASE_B = np.array([.8, .2, -.6])
RATIO_B = np.array([.5, 1., .75])


def exchange(values):
    """Field stress on the exchanged axis, in positive phi and psi components."""
    return values[..., [0, 2, 1]].conj()*[1., -1., -1.]


def _spin(bg, test, waves):
    """Vary each possible placement in the signed bilinear and operator."""
    adj = tr.df.select(test, slice(None), reverse=True, test=True)

    def variation(left, right, others):
        u, v = [tr.spin.bilinear(left.bra[j], right.ket[j]) for j in (0, 1)]
        signed = {k: x-v[k] for k, x in u.items()}
        return tr.dm.integrate(bg, tr.spin.op(bg, [adj, *others]), signed)

    total = variation(bg, bg, waves)
    for a, rest in tr.dm.subsets(waves):
        total += variation(a, bg, rest)+variation(bg, a, rest)
        for b, last in tr.dm.subsets(rest):
            total += variation(a, b, last)
    return total


def _local(bg, test, waves):
    """Only a single induced mean or two distinct signed primaries occur."""
    require(len(waves) == 1 or (len(waves) == 2 and waves[0] is not waves[1]), "multiplicity")
    return np.stack([tr.gravity.residual(bg, waves, test), tr.maxwell.residual(bg, waves, test),
                     _spin(bg, test, waves)])@RIGID.T


def _overlap(bg, left, right):
    return np.array([bg.w@np.sum(left.bra[j].rows.conj()*right.ket[j].rows, axis=(1, 2))
                     for j in (0, 1)])


def _axis(bg, test, field, waves, passing):
    test.z = field.z
    direct = _local(bg, test, waves)
    linear = _local(bg, test, [field])
    mean = _overlap(bg, bg, field)+_overlap(bg, field, bg)
    norm = _overlap(bg, *waves)+_overlap(bg, *waves[::-1])
    return np.vstack([direct+linear, passing]), np.stack([mean, norm]), direct


def _second_axis(run):
    """Reconstruct psi primary fields from the original normalized eigenvectors."""
    fields = {}
    for i, (w, z) in enumerate(zip(run.ws, run.zs, strict=True), 1):
        tests = tr.df.fundamental(run.bg, run.response, z)
        pair = tr.df.first_fields(run.bg, run.response, tests, w)
        tr.dm.start(run.bg, run.response, pair, w)
        fields[i] = pair[tr.df.B]
        fields[-i] = pair[tr.df.neg(tr.df.B)]
    return fields


def coefficients(run, sol, data, sky, whole):
    """Project the three excluded variations rather than imposing them."""
    other = _second_axis(run)
    checks, fields, numbers = [], [], []
    for j, p in enumerate(tr.BEATS):
        row = sol[p]
        ix = row.test.ix
        i = np.flatnonzero(~row.test.keep)
        require(np.array_equal(i, [ix.h.start, ix.b.start, ix.b.start+1]), "rigid rows")
        test = tr.df.select(row.test, i)
        k = i-ix.h.start
        x = row.wave[ix.h.start:ix.m]
        response = sky["direct"][k]+np.einsum("k,kij->ij", 1/(row.z-sky["k"]), sky["blocks"][:, k])
        passing = RIGID@(data[f"optical_{j}"][k]+response@x)
        a, u, direct = _axis(run.bg, test, row.field, [run.fields[l] for l in p], passing)
        b, v, mirror = _axis(run.bg, test, reflect(row.field), [other[l] for l in p], exchange(passing))
        checks.append([np.max(abs(direct-data[f"loads_{j}"][:, i]@RIGID.T)),
                       np.max(abs(mirror-exchange(direct))),
                       np.max(abs(b-exchange(a))), np.max(abs(v-u[:, ::-1].conj())),
                       np.max(abs(a[:, 1:]-whole[j+1, [0, 1, 2, 9]]))])
        fields.append([a, b])
        numbers.append([u, v])
    return np.array(fields), np.array(numbers), np.array(checks), other


def torus_norm(run, other, a, b):
    """Integrate simultaneous first-order spinors on a 5 by 5 phase torus."""
    angles = np.exp(2j*np.pi*np.arange(5)/5)
    result = []
    for owner in (0, 1):
        def primary(waves, amplitude):
            positive = sum(c*waves[i].ket[owner].rows for i, c in enumerate(amplitude, 1))
            negative = sum(c.conj()*waves[-i].ket[owner].rows for i, c in enumerate(amplitude, 1))
            phase = angles[:, None, None, None]
            return phase*positive+phase.conj()*negative
        # Factor out the same unperturbed angular phase from each spin row.
        local = primary(run.fields, a)[:, None]+primary(other, b)[None, :]
        result.append(run.bg.w@np.mean(np.sum(abs(local)**2, axis=(-2, -1)), axis=(0, 1)))
    return np.array(result)


def weights(zs, clock, a, b):
    """Independent positive phi and psi coefficients. Clock corrections start at degree four."""
    w = -1j*np.array([tr.frequency(zs, p) for p in tr.BEATS])/clock
    u = np.stack([a, b])
    launch = np.array([(1 if i == -j else 2)*u[:, -i-1].conj()*u[:, j-1] for i, j in tr.BEATS])
    w = np.column_stack([w, w.conj()])
    d = 2*np.pi*w
    x = np.expm1(d)
    return dict(launch=launch, middle=launch*(1+x), end=launch*np.exp(2*d),
                first=launch*x/d, change=launch*x*x/d)


def samples(field, numbers, values):
    """All sectors on each time slice, with pre-rounding defects."""
    def read(w, table):
        return np.einsum("ij,ijkl->kl", w, table).real
    out = {}
    for label, w in values.items():
        f, n = read(w, field), read(w, numbers)
        out[label] = dict(sectors=f, residual=f.sum(axis=0),
                          populations=n, number_defect=n.sum(axis=0))
    return out


def envelope(table, end):
    """Bound all phases through the final slice by absolute coefficient sums."""
    sums = np.sum(abs(end)[..., None]*abs(table.sum(axis=2)), axis=(0, 1))
    scale = np.sum(abs(end)[..., None]*abs(table).sum(axis=2), axis=(0, 1))
    return dict(absolute=sums, scale=scale, relative=sums/scale)


def assess(run, sol, data, sky, control, clock, launch):
    field, numbers, checks, other = coefficients(run, sol, data, sky, control)
    require(np.all(checks.max(axis=0) < [1.e-12, 1.e-12, 1.e-8, 1.e-12, 1.e-8]),
            "raw primary, reflected stress and earlier shift agreement")
    unit = launch/16
    a = unit*np.exp(1j*PHASE_A)
    b = unit*np.exp(1j*PHASE_B)
    cases = {}
    for label, second in (("single", 0*b), ("unequal", RATIO_B*b), ("equal", b),
                          ("mirror", a.conj())):
        vals = weights(run.zs, clock, a, second)
        out = samples(field, numbers, vals)
        err = torus_norm(run, other, a, second)-out["launch"]["populations"][1]
        require(np.max(abs(err)) < 1.e-18, "independent simultaneous torus norm")
        cases[label] = dict(readings=out, torus_error=err)
    end = weights(run.zs, clock, a, b)["end"]
    rows = envelope(field, end)
    norms = envelope(numbers, end)
    return dict(cases=cases, checks=checks, row_envelope=rows, number_envelope=norms,
                raw_rows=np.max(abs(field.sum(axis=2)), axis=1),
                raw_numbers=np.max(abs(numbers.sum(axis=2)), axis=1),
                phase_check_weighted=np.sum(checks*abs(end[:, :1]), axis=0),
                clock=clock, launch_reference=launch, orders=run.orders)
