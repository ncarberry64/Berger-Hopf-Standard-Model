"""Projected advection and split energy on the fixed seed comparison."""
from functools import lru_cache
from itertools import combinations

from sympy import Matrix, Poly, Rational as R, Symbol, diag, jacobi, simplify, sqrt

from .gap_metric import require
from .seed_patterns import projected

Y = Symbol("y")


def saved_blocks(report):
    result = {}
    for s, row in report["pulse"]["sectors"].items():
        b = Matrix.zeros(3)
        for ij, square in row["squared_edges"].items():
            i, j = map(int, ij)
            b[i, j] = b[j, i] = sqrt(R(square))
        result[s] = b
    return result


def speed(rows, b):
    """Least Haar norm subject to the individual projected pulse generators."""
    tones = {}
    for s, row in rows.items():
        i, = [i for i in (1, 2) if b[s][i, 0]]
        k, p = row[i]["k"], row[i]["q"]
        tones[k, p] = simplify(2*sqrt(k+1)*b[s][i, 0]/p)
    require(len(tones) == 4, "distinct origin requirements")
    weights = [(ell, 2) for ell in range(2, 17, 2)]
    table, rhs = [], []
    for s in ("N", "E", "U"):
        row = rows[s]
        i, j = sorted([1, 2], key=lambda i: -row[i]["q"])
        qi, qj = row[i]["q"], row[j]["q"]
        factor = sqrt(R(row[j]["k"]+1, row[i]["k"]+1))/b[s][i, j]
        table.append([simplify(factor*projected(row, row, [w])[i, j]) for w in weights])
        rhs.append(R(2, qi+qj))
    a, d = Matrix(table), Matrix(rhs)
    g = diag(*(R(2, k+1) for k, _ in weights))
    w = g.inv()*a.T*(a*g.inv()*a.T).inv()*d
    require(a*w == d and all((t.T*g*w)[0] == 0 for t in a.nullspace()), "minimum")
    # Two extra labels are necessary for the minimum-support version.
    hits = []
    for n in (1, 2):
        for cols in combinations(range(len(weights)), n):
            sub = a[:, list(cols)]
            if sub.rank() == sub.row_join(d).rank():
                hits.append(cols)
    require(hits == [(1, 7)], "sparse inverse")
    sparse = a[:, [1, 7]].gauss_jordan_solve(d)[0]
    tones.update(dict(zip(weights, w)))
    require(all(z != 0 for z in tones.values()), "active speed harmonics")
    return tones, sparse


@lru_cache(None)
def radial(k, q):
    """Remove y^(q/2) and the phase from a diagonal Wigner function."""
    return Poly(jacobi((k-q)//2, 0, q, 2*Y-1), Y)


def integral(poly):
    p = poly.integrate()
    return p.eval(1)-p.eval(0)


def cost(tones):
    return sum(R(2, k+1)*a**2 for (k, p), a in tones.items())


def pressure(tones):
    mean = Poly(0, Y)
    for p in sorted({p for k, p in tones}):
        r = sum(radial(k, q)*a for (k, q), a in tones.items() if p == q)
        mean += 2*r*r*Poly(Y**p, Y)
    require(integral(mean) == cost(tones), "Parseval")
    return mean


def compressed(row, tones):
    d = diag(*(sqrt(r["k"]+1) for r in row))
    m = Matrix.zeros(3)
    for (k, p), a in tones.items():
        m += a*projected(row, row, [(k, p), (k, -p)])
    a = d.inv()*m*d
    q = diag(*(v["q"] for v in row))
    return ((q*a+a*q)/2).applyfunc(simplify)


def audit(rows, prior):
    b = saved_blocks(prior)
    tones, sparse = speed(rows, b)
    avg = pressure(tones)
    shifts = {}
    rate = sum(R(p*p, 2*(k+1))*a*a for (k, p), a in tones.items())
    leakage = {}
    for s, row in rows.items():
        require(compressed(row, tones) == b[s], "projected speed")
        shifts[s] = [(r["k"]+1)*integral(avg*radial(r["k"], r["q"])**2*Poly(Y**r["q"], Y))
                     for r in row]
        leakage[s] = str(rate-(b[s]**2)[0, 0])
    diff = {u+d: [a-b for a, b in zip(shifts[u], shifts[d])] for u, d in ("UD", "NE")}
    ratio = sum(diff["UD"])/sum(diff["NE"])
    require(all(v[0] == 0 and min(v[1:]) > 0 for v in diff.values())
            and ratio > R(11, 26), "pressure obstruction")
    sparse_tones = {key: val for key, val in tones.items() if key[1] != 2}
    sparse_tones.update({(4, 2): sparse[0], (16, 2): sparse[1]})
    require(all(compressed(row, sparse_tones) == b[s] for s, row in rows.items()), "sparse")
    return dict(tones=[[k, p, str(a)] for (k, p), a in sorted(tones.items())],
                mean_square=str(cost(tones)), sparse_mean_square=str(cost(sparse_tones)),
                origin_rate_squared=str(rate), leading_leakage=leakage,
                pressure_difference={key: list(map(str, v)) for key, v in diff.items()},
                pressure_trace_ratio=str(ratio))
