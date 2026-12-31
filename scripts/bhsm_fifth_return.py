"""All quintic returns on the original constrained primary pencil.

The projected coordinate is b = a + P3(a) + P5(a), with a the linear amplitudes.
The flow in b has cubic part V3 and quintic part V5 - D V3[P3]. Here Vk is
the derivative of Pk along the linear flow minus the linear flow on Pk.
Both the raw chart and the converted coefficients are retained. These are
local coordinate rates on the prepared one-axis history. Stability remains open.
"""
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace as NS
import json
import os
import sys

for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from scipy import linalg as la

from scripts import bhsm_fifth_action as act, bhsm_fifth_third as f
from bhsm.systems import triad as tr
from bhsm.systems.gap_metric import require

pair = tr.timing_series.pair


def primary(s):
    """Frequency dependence is polynomial in the field block and linear on the diagonal."""
    r, t = s.r, s.t
    d = r.response.d
    w = np.column_stack(r.ws)[:d.n]
    # The existing cubic archive uses the unscaled pencil coordinates.
    require(np.all(d.scale[:d.n] == 1.), "charged projection units")
    left = la.pinv(w)
    require(la.norm(left@w-np.eye(3)) < 1.e-10, "charged coordinates")
    signs = np.empty(d.n)
    for slot, sign in zip(t.trans.slices, (-1, 1, 1, -1), strict=True):
        signs[slot] = sign
    return NS(r=r, t=t, matrix=tr.matrix(t.test, r.bg), left=left, signs=signs,
              vertex=tr.dm.vertex(r.bg, t.test, t.trans))


def solve(p, key, loads, charge, sky):
    """Solve combined and mean-only right hand sides together at their common frequency."""
    r, t = p.r, p.t
    d = r.response.d
    z = tr.frequency(r.zs, key)
    ts = tr.copy(t.test)
    ts.z = z
    base = NS(tests=ts, trans=t.trans, matrix=p.matrix(z), interaction=p.vertex)
    sources = [v.sum(axis=0) for v in loads]
    rhs, dip = zip(*(tr.ret.condense(r, base, v, c)
                     for v, c in zip(sources, charge, strict=True)))
    forces = np.column_stack(rhs)+np.column_stack(sky)
    xs = tr.timing_series.forced(d, z, forces)
    gx, hx = z*(d.g@xs), d.h@xs
    residual = gx-hx-forces
    scale = np.maximum(1., abs(gx)+abs(hx)+abs(forces))
    diag = t.trans.diag+z*p.signs
    result = []
    for j, source in enumerate(sources):
        x = xs[:, j]
        _, wave = tr.ret.recover(r, base, x, source)
        y = x[:d.n]*d.scale[:d.n]
        field = base.matrix@wave+p.vertex.conj().T@y+source
        spin = diag*y+p.vertex@wave+charge[j]
        check = dict(retained=max(abs(residual[:, j])),
                     relative=max(abs(residual[:, j])/scale[:, j]),
                     spin=max(abs(spin)), maxwell=max(abs(field[ts.ix.m:])),
                     scale=max(abs(r.bg.gamma*field[1:ts.ix.u.stop])),
                     dipole=abs(tr.timing_feedback.dipole(r.response, x, z)+dip[j]),
                     force=la.norm(forces[:, j]), size=la.norm(x),
                     field=la.norm(wave), matter=la.norm(y))
        result.append((dict(x=x, wave=wave, matter=y), check))
    return result


def derivative(v3, p3):
    """Coefficients of the real differential D V3[P3], treating every slot separately."""
    positions = {q: j for j, q in enumerate(f.FIFTH)}
    out = np.zeros((len(f.FIFTH), 3), complex)
    for q, value in zip(tr.TRIPLES, v3, strict=True):
        for j, label in enumerate(q):
            rest = q[:j]+q[j+1:]
            for key, column in zip(tr.TRIPLES, p3, strict=True):
                if label < 0:
                    key, column = tr.reverse(key), column.conj()
                row = positions[tuple(sorted(rest+key))]
                out[row] += value*column[abs(label)-1]
    return out


def rates(zs, keys, projection):
    z = np.array([tr.frequency(zs, key) for key in keys])
    return -1j*(z[:, None]-zs)*projection


def phases(a, terms):
    """Fourier coefficients of projected logarithmic rates at fixed magnitudes.

    Remove only the common spatial phase. Each index (i,j) multiplies
    exp(1j * (i*(phi1-phi3) + j*(phi2-phi3))).
    Equal integer carrier products lie on i=j, with i in {-1,0,1}.
    """
    out = {}
    for keys, values in terms:
        for key, value in zip(keys, values, strict=True):
            u = np.prod([a[abs(k)-1] for k in key])
            i, j = (key.count(n)-key.count(-n) for n in (1, 2))
            for target in range(3):
                k = (i-(target == 0), j-(target == 1))
                if k not in out:
                    out[k] = np.zeros(3, complex)
                out[k][target] += u*value[target]/a[target]
    return out


def bounds(coeff):
    """Exact carrier-matched extrema and triangle enclosures of the full real parts."""
    require(all(i != j or abs(i) <= 1 for i, j in coeff), "carrier phase harmonics")
    center = coeff[0, 0].real
    width = 0.
    for i, j in sorted(set(coeff) | {(-i, -j) for i, j in coeff}):
        if (i, j) > (0, 0):
            width += abs(coeff.get((i, j), 0.)+np.conj(coeff.get((-i, -j), 0.)))
    harmonic = coeff.get((-1, -1), 0.)+np.conj(coeff.get((1, 1), 0.))
    return dict(section=sum(coeff.values()).real, center=center,
                matched_cos=harmonic.real, matched_sin=-harmonic.imag,
                matched_min=center-abs(harmonic), matched_max=center+abs(harmonic),
                lower=center-width, upper=center+width)


def diagnostics(s, p, data):
    """Compute the chart correction with every cubic product before phase averaging."""
    zs, a = s.r.zs, np.abs(s.a)
    def project(source, keys, prefix=""):
        return np.stack([p.left@source[f"{prefix}matter_{j}"] for j in range(len(keys))])

    p3 = project(s.c, tr.TRIPLES)
    p5 = project(data, f.FIFTH)
    mean = project(data, f.FIFTH, "mean_")
    v3 = rates(zs, tr.TRIPLES, p3)
    direct = rates(zs, f.FIFTH, p5)
    mean_rate = rates(zs, f.FIFTH, mean)
    chain = -derivative(v3, p3)
    v5 = direct+chain
    data.update(zs=zs, launch=a, triples=np.array(tr.TRIPLES), fifth=np.array(f.FIFTH),
                projection3=p3, projection5=p5, projection_mean5=mean,
                rate3=v3, direct5=direct, mean5=mean_rate, chain5=chain, rate5=v5)
    parts = dict(cubic=(tr.TRIPLES, v3), direct=(f.FIFTH, direct),
                 mean_only=(f.FIFTH, mean_rate), chain=(f.FIFTH, chain),
                 quintic=(f.FIFTH, v5))
    terms = {name: phases(a, [entry]) for name, entry in parts.items()}
    samples = []
    for fraction in (1., 1/16, 1/64, 1/256):
        total = phases(a, [(tr.TRIPLES, fraction**2*v3), (f.FIFTH, fraction**4*v5)])
        total[0, 0] += -1j*zs
        samples.append(dict(fraction=fraction, total=bounds(total),
                            cubic=fraction**2*bounds(terms["cubic"])["section"],
                            quintic=fraction**4*bounds(terms["quintic"])["section"],
                            mean_only=fraction**4*bounds(terms["mean_only"])["section"]))
    return dict(launch=a, linear=zs.imag, reference={k: bounds(v) for k, v in terms.items()},
                phase="psi = 2 phi3 - phi1 - phi2 for matched terms only",
                meaning="Real parts of local projected coordinate rates. Section uses zero phases. "
                        "Full-phase lower and upper bounds use the triangle inequality.",
                samples=samples)


def compute(n):
    s = act.assets(n, 1)
    ac, ah = f.load(n, "action1")
    op, oh = f.load(n, "optical1")
    for tag in ("action1", "optical1"):
        doc = json.loads(f.path(f"{tag}_{n}.json").read_bytes())
        require(doc["inputs_sha256_lf"] == s.digest, "fifth-order input chain")
        require([tuple(row["key"]) for row in doc["results"]] == list(f.FIFTH), "product order")
    digest = sha256((s.digest+ah+oh).encode()).hexdigest()
    data, rows = {}, []
    p = primary(s)
    for j, key in enumerate(f.FIFTH):
        result = solve(p, key, [ac[f"loads_{j}"], ac[f"mean_loads_{j}"]],
                       [ac[f"charge_{j}"], ac[f"mean_charge_{j}"]],
                       [op["load"][j], op["mean"][j]])
        weight = np.prod([abs(s.a[abs(i)-1]) for i in key])
        row = dict(key=key, frequency=pair(tr.frequency(s.r.zs, key)), weight=weight)
        for name, (columns, check) in zip(("", "mean_"), result, strict=True):
            for label, value in columns.items():
                data[f"{name}{label}_{j}"] = value
            row[name+"checks"] = check
        rows.append(row)
        if (j+1) % 10 == 0:
            print(n, j+1, key, row["checks"]["relative"], flush=True)
    diag = diagnostics(s, p, data)
    diag["reference_dipole_triangle"] = {
        tag: sum(row["weight"]*row[tag]["dipole"] for row in rows)
        for tag in ("checks", "mean_checks")}
    return f.output(n, "return", digest, data, rows, diag)


if __name__ == "__main__":
    f.cli(compute, __doc__)
