"""Quadratic response to two independent angular triplets on one occupied surface."""
from itertools import product
from types import SimpleNamespace as NS
import numpy as np

from . import triad as tr, timing_pressure as pressure
from .gap_metric import require

df, kin = tr.df, tr.kin
PAIRS = tuple(product(tr.LABELS, repeat=2))


def extend(run):
    """Append positive psi harmonics 4,5,6 and their actual conjugates to a triad."""
    if len(run.zs) == 6:
        return
    require(len(run.zs) == 3, "start with the three phi harmonics")
    for i, (z, w) in enumerate(zip(run.zs, run.ws, strict=True), 4):
        tests = df.fundamental(run.bg, run.response, z)
        pair = df.first_fields(run.bg, run.response, tests, w)
        tr.dm.start(run.bg, run.response, pair, w)
        run.fields[i], run.fields[-i] = pair[df.B], pair[df.neg(df.B)]
    run.zs = np.r_[run.zs, -run.zs.conj()]


def incident(run, label, velocity):
    """Canonical Hamiltonian and transported brightness at a signed angular key."""
    g = run.grid
    index = abs(label)-1
    key = run.fields[label].key
    swap = index >= 3
    column = run.ws[index % 3]
    h, q, b = [], [], []
    for t, v in zip(g.times, velocity, strict=True):
        z, w, _ = g.orbit(t)
        lapse, strain, shift = kin.geometry(run.response, column, w if swap else z, swap)
        h.append(lapse)
        q.append(strain)
        b.append(kin.dot(v, shift))
    h, q, b = map(np.stack, (h, q, b))
    if label < 0:
        h, q, b = h.conj(), q.conj(), b.conj()
    jet = g.jet(h-b-.5*kin.dot(velocity, kin.mv(q, velocity)), key)
    light = g.invert(g.direct(jet, key), key, tr.frequency(run.zs, (label,)))
    return NS(key=key, h=h, q=q, jet=jet, light=light, adv=g.jet(light, key))


def optical_source(run, pair, v, first):
    """Both product orderings, with the two physical frequencies added."""
    grid = run.grid
    i, j = pair
    key = df.add(first[i].key, first[j].key)
    ij = [(i, j), (j, i)]
    h, q, light = [{k: getattr(first[k], name) for k in pair} for name in ("h", "q", "light")]
    e, g, trace, strain = pressure.terms(ij, grid, (v, h, q, None), light)
    source = grid.direct(grid.jet(g, key), key)
    for a, b in ij:
        source += grid.advect(first[a].adv, first[a].key, first[b].jet, first[b].key)
    b2 = grid.invert(source, key, tr.frequency(run.zs, pair))
    diag = [strain(b2, k, k) for k in range(3)]
    err = np.max(abs(sum(diag)-trace+.5*b2))
    tests = np.stack(diag+[2*strain(b2, a, b) for a, b in ((0, 1), (0, 2), (1, 2))], axis=-1)
    return e+b2, b2, tests, err


def sources(run, labels):
    velocity = np.stack([run.grid.orbit(t)[2] for t in run.grid.times])
    first = {k: incident(run, k, velocity) for k in sorted(set(sum(labels, ())))}
    return [optical_source(run, p, velocity, first) for p in labels]


def induced(run, cases):
    """Contract all solved Hamiltonians in one pass, without retaining full tensors."""
    grid = run.grid
    ix = cases[0].test.ix
    basis = cases[0].basis
    coeff = np.column_stack([c.wave[ix.h.start:ix.m] for c in cases])
    shape = (grid.steps, len(cases), *grid.x.shape)
    h = np.empty(shape, complex)
    for t, tau in enumerate(grid.times):
        columns = tr.optics._columns(grid, basis, tau)[0]
        h[t] = (columns@coeff).T.reshape(shape[1:])
    for i, c in enumerate(cases):
        c.induced = grid.invert(grid.direct(grid.jet(h[:, i], c.key), c.key), c.key, c.z)


def solve(run, sign, pairs=PAIRS, motions=False):
    """Solve all requested mixed products with key (1,sign), phi i and psi j."""
    extend(run)
    require(sign in (-1, 1) and all(p in PAIRS for p in pairs), "physical mixed keys")
    key = (1, sign)
    labels = tuple((i, sign*(3+j)) for i, j in pairs)
    basis = tr.db.basis(key, run.orders[0])
    tests = df.even_fields(run.bg, basis, 0.)
    fields = tr.matrix(tests, run.bg)
    src = sources(run, labels)
    loads, direct, blocks, k = tr.kernel(run.grid, basis, src)
    retained = [(s[1], s[3]) for s in src]
    del src
    result = {}
    for p, lab, load, (_, trace) in zip(pairs, labels, loads, retained, strict=True):
        z = tr.frequency(run.zs, lab)
        op = direct+np.einsum("k,kij->ij", 1/(z-k), blocks)
        result[p] = tr.driven(run, lab, basis, tests, fields(z), (op+op.T)/2, load, trace)
    cases = list(result.values())
    if motions:
        tr.motions(run.grid, cases)
    induced(run, cases)
    for case, lab, (light, _) in zip(cases, labels, retained, strict=True):
        run_local = NS(bg=run.bg, grid=run.grid, cache={"second": {key: light}},
                       fields={run.fields[i].key: run.fields[i] for i in lab})
        case.gradient = tr.momentum.evaluate(run_local, case, 6)
    return result


def load(run, sign, pairs, archive, motions=True):
    """Reconstruct fields and optionally motions without a new mixed solve."""
    from . import deformation as de
    require(tuple(archive["orders"]) == tuple(run.orders), "matched projection")
    extend(run)
    require(np.max(abs(run.zs-np.asarray(archive["frequencies"])@[1., 1j])) < 1.e-13,
            "matched poles")
    key = (1, sign)
    basis = tr.db.basis(key, run.orders[0])
    tests = df.even_fields(run.bg, basis, 0.)
    cases = {}
    for row in archive["rows"]:
        p = tuple(row["labels"])
        if p not in pairs or tuple(row["key"]) != key:
            continue
        packet = row["waveform"]
        z = tr.frequency(run.zs, (p[0], sign*(3+p[1])))
        require(abs(complex(*packet["frequency"])-z) < 1.e-13, "mixed frequency")
        t = tr.copy(tests)
        t.z = z
        field = de.unpack(t, packet, run.bg)
        wave = np.zeros(t.ix.size, complex)
        for name, values in packet["wave"].items():
            wave[getattr(t.ix, name)] = np.asarray(values)@[1., 1j]
        mirror = df.select(field, None, reverse=True)
        mirror.ket, mirror.bra = field.bra, field.ket
        cases[p] = NS(key=key, z=z, basis=basis, test=t, field=field, wave=wave, mirror=mirror)
    require(set(cases) == set(pairs), "all requested mixed fields")
    if motions:
        tr.motions(run.grid, list(cases.values()))
    return cases


def trial(launch):
    """Two independently phased triples, as in the two-axis release."""
    a = np.asarray(launch)*np.exp(1j*np.array([.4, -.7, 1.]))/16
    b = np.asarray(launch)*np.exp(1j*np.array([.8, .2, -.6]))*np.array([.5, 1., .75])/16
    return a, b


def mean_forms(bg, freq, values):
    """First interval and next minus first for the squared norm of a mixed field.

    Spatially integrate with the undisplaced proper measure. Both metric and clock
    corrections enter this isolated degree-four square at higher orders.
    """
    weight = bg.w*bg.S**3
    lapse = weight@bg.S/weight.sum()
    W = (values.reshape(len(freq), len(weight), -1)*np.sqrt(weight/weight.sum())[None, :, None])
    W = W.reshape(len(freq), -1)
    z = -1j*np.asarray(freq)
    duration = 2*np.pi/lapse
    exponent = duration*(z.conj()[:, None]+z[None, :])
    delta = np.expm1(exponent)
    base = 2*(W.conj()@W.T)*delta/exponent
    return base, base*delta


def diagnostic(r, archive):
    """Signs, launch-dependent checks and a phase-independent residual envelope."""
    a, b = trial(archive["launch"])
    result = []
    for sign in (1, -1):
        cases = load(r, sign, PAIRS, archive, motions=False)
        p = np.array([a[i-1]*(b[j-1] if sign == 1 else b[j-1].conjugate()) for i, j in PAIRS])
        freq = np.array([c.z for c in cases.values()])
        rows = [row for row in archive["rows"] if row["key"][1] == sign]
        require([tuple(row["labels"]) for row in rows] == list(cases), "pair order")
        grad = np.array([np.asarray(row["gradient"])@[1, 1j] for row in rows])
        errors = grad.sum(axis=1)
        norms = {}
        for name in ("q", "u", "D", "B"):
            x = np.stack([getattr(c.field, name) for c in cases.values()])
            avg, change = mean_forms(r.bg, freq, x)
            norms[name] = dict(first=(p.conj()@avg@p).real, change=(p.conj()@change@p).real,
                               min_change=np.linalg.eigvalsh(change)[0],
                               max_change=np.linalg.eigvalsh(change)[-1])
        result.append(dict(sign=sign, launch_max_residual=np.max(abs(p@errors)),
                           any_phase_launch_bound=np.max(abs(p)@abs(errors)),
                           rigid_bound=abs(p)@np.array([np.linalg.norm(row["rigid"]) for row in rows]),
                           square=norms))
    return result


def combine(plus, minus):
    """For p_ij = A_i B_j, put the A tensor conj(B) form on the p coordinates."""
    folded = minus.reshape(3, 3, 3, 3).transpose(0, 3, 2, 1).reshape(9, 9)
    return plus + folded


def certificate(plus, minus):
    """Weighted diagonal dominance on the binary entries of two Hermitian forms.

    Bound each component of each matrix separately under a 1 percent relative
    change. Bound the nominal modulus above by rational square-root rounding.
    Treat the two diagonal contributions with their signs.
    """
    from fractions import Fraction as F
    from math import isqrt
    h = plus
    k = combine(np.zeros_like(h), minus)
    diag = (h+k).diagonal().real
    if np.min(diag) <= 0:
        return None
    # Choose integer weights by approximately equalizing the normalized gaps.
    # The floating-point choice is only a candidate, checked below using rationals.
    size = abs(h+k) + .01*(abs(h)+abs(k))
    U = size / np.sqrt(np.outer(diag, diag))
    direction = np.linalg.solve(2*np.eye(len(h))-U, np.ones(len(h)))
    weights = [max(1, int(100*t/np.sqrt(d))) for t, d in zip(direction, diag, strict=True)]
    def real(x):
        return F(float(x.real))
    def norm(x):
        return abs(real(x))+abs(F(float(x.imag)))
    def upper(a, b):
        v = (a*a + b*b)*2**200
        return F(isqrt(v.numerator//v.denominator)+1, 2**100)
    lower, fractions = [], []
    for i, wi in enumerate(weights):
        base = real(h[i, i])+real(k[i, i])
        gap = base-F(1, 100)*(abs(real(h[i, i]))+abs(real(k[i, i])))
        for j, wj in enumerate(weights):
            if i != j:
                # Add the nominal entries exactly before the absolute value.
                # Use both orientations for the Hermitian part.
                off = F(0)
                for u, v in ((i, j), (j, i)):
                    x, y = h[u, v], k[u, v]
                    off += upper(real(x)+real(y), real(-1j*x)+real(-1j*y))
                    off += F(1, 100)*(norm(x)+norm(y))
                gap -= F(wj, 2*wi)*off
        lower.append(gap)
        fractions.append(gap/base)
    return dict(lower=float(min(lower)), relative=float(min(fractions)), weights=weights)


def mixed_forms(r, archive, name="q"):
    """Separate first and difference forms for each of the two mixed angular keys."""
    out = []
    for sign in (1, -1):
        cases = load(r, sign, PAIRS, archive, motions=False)
        x = np.stack([getattr(c.field, name) for c in cases.values()])
        out.append(mean_forms(r.bg, np.array([c.z for c in cases.values()]), x))
    return tuple(zip(*out))


def contrasts(run, archive):
    """Mixed density and coframe components including the quadratic frame terms."""
    from . import fourth_contrast as cx
    extend(run)
    first = {(i,): w for i, w in run.fields.items()}
    result = {}
    for sign in (1, -1):
        cases = load(run, sign, PAIRS, archive, motions=False)
        mixed = {tuple(sorted((i, sign*(j+3)))): c.field for (i, j), c in cases.items()}
        _, obs = cx.shapes(run.bg, {**first, **mixed})
        freq = np.array([f.z for f in mixed.values()])
        for name, x in obs.items():
            X = np.stack([x[key] for key in mixed])
            result.setdefault(name, []).append(mean_forms(run.bg, freq, X))
    return {name: tuple(zip(*forms)) for name, forms in result.items()}


def fixed_bound(launch, forms):
    """Exact triangle test on the stored launch magnitudes, for any phases."""
    from fractions import Fraction as F
    f = [F(float(x))/16 for x in launch]
    g = [x*y for x, y in zip(f, [F(1, 2), F(1), F(3, 4)], strict=True)]
    p = [a*b for a in f for b in g]
    # Both amplitude bases have the same absolute weights. Keeping the forms
    # separate here gives a conservative bound without cancellation.
    gap = F(0)
    for c in forms:
        for i, a in enumerate(p):
            for j, b in enumerate(p):
                z = c[i, j]
                term = F(float(z.real))
                if i != j:
                    term = -abs(term)-abs(F(float(z.imag)))
                gap += term*a*b
    return float(gap)
