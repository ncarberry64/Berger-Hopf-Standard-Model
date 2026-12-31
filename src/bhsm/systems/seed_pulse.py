"""One common real overlap on the archived family triplets, then unitary transport."""
from itertools import combinations, product

import numpy as np
from scipy.linalg import expm
from sympy import Matrix, Symbol, diag, simplify, sqrt

from .gap_metric import require
from .seed_patterns import projected, edges


def signed(keys):
    return [(k, p) for k, q in keys for p in sorted({q, -q})]


def overlap(rows, keys):
    """Change the old unnormalized coefficients into the orthonormal scalar basis."""
    d = diag(*(sqrt(r["k"]+1) for r in rows))
    return (d.inv()*projected(rows, rows, signed(keys))*d).applyfunc(simplify)


def minimal_profiles(rows):
    """Count real harmonics by (degree, absolute weight). One distinct origin per row."""
    starts = {s: {(v["k"], v["q"]) for v in row[1:]} for s, row in rows.items()}
    require(len(set.union(*starts.values())) == 8, "disjoint origins")
    middle = {}
    for s, row in rows.items():
        p, left, right = dict(edges(row, row))[1, 2]
        middle[s] = {(k, abs(p)) for k in range(left, right+1, 2)}
    require(not middle["N"].intersection(set.union(*starts.values())), "fifth needed")
    # Exact enumeration at the lower bound. The fifth must serve the N internal link.
    winners = []
    for front in product(*(sorted(starts[s]) for s in sorted(rows))):
        for last in sorted(middle["N"]):
            keys = sorted((*front, last))
            if not all(set(keys) & m for m in middle.values()):
                continue
            if all(overlap(row, keys)[1, 2] != 0 for row in rows.values()):
                winners.append(keys)
    require(len(winners) == 16, "connected minima")
    return sorted(winners)


def transport(rows, keys, angle):
    frames = {s: expm(1j*angle*np.array(overlap(r, keys), dtype=float))
              for s, r in rows.items()}
    return {pair: frames[pair[0]]@frames[pair[1]].conj().T for pair in ("UD", "NE")}


def kinetic(rows):
    x = Symbol("x")
    def values(s):
        return Matrix([r["K"]+x*r["slope"] for r in rows[s]])
    def cost(u, d):
        return ((u-d).dot(u-d)).expand()
    quark = cost(values("U"), values("D"))
    n = values("N")
    neg = quark+cost(n, values("E"))
    pos = quark+cost(Matrix([n[0], n[2], n[1]]), values("E"))
    optimum = -neg.coeff(x)/(2*neg.coeff(x, 2))
    require(-1 < optimum < 0 and neg.coeff(x, 2) > 0 and pos.coeff(x) > 0
            and pos.coeff(x, 2) > 0 and pos.subs(x, 0) == neg.subs(x, 0), "minimum")
    delta_q = sum(values("U")-values("D"))
    delta_l = sum(values("N")-values("E"))
    slope = delta_q-delta_l
    require(delta_l == -104 and slope.subs(x, -1) == 60 and slope.coeff(x) > 0,
            "independent partner offsets")
    # Remove the best scalar difference from each pair before minimizing.
    scalar = (delta_q**2+delta_l**2)/3
    left, right = [(branch-scalar).expand() for branch in (neg, pos)]
    point = -left.coeff(x)/(2*left.coeff(x, 2))
    require(-1 < point < 0 and left.coeff(x, 2) > 0 and right.coeff(x, 2) > 0
            and right.coeff(x) > 0 and left.subs(x, 0) == right.subs(x, 0), "centered minimum")
    return dict(negative=str(neg), nonnegative=str(pos), best_x=str(optimum),
                lower=str(neg.subs(x, optimum)), trace_UD=str(delta_q), trace_NE=str(delta_l),
                color_weak_coefficient=str(-slope/3), common_coefficient=str(-delta_l/3),
                centered=dict(negative=str(left), nonnegative=str(right), best_x=str(point),
                              lower=str(left.subs(x, point))))


def least_correction(upper, lower, m, derivative):
    """Least squared norm at one instant in the fixed transport convention."""
    k = (1j*derivative+m@lower-upper@m)@m.conj().T
    require(np.linalg.norm(k-k.conj().T) < 1.e-9, "unitary tangent required")
    return k/2, -m.conj().T@k@m/2


def audit(rows):
    winners = minimal_profiles(rows)
    keys = winners[0]  # lexicographically first among exact minimal connected sets
    matrices = {s: overlap(r, keys) for s, r in rows.items()}
    result, cubes = {}, {}
    for s, b in matrices.items():
        require(b == b.T and b.trace() == 0, "real symmetric")
        links = {str(i)+str(j): str(b[i, j]**2) for i, j in combinations(range(3), 2)
                 if b[i, j] != 0}
        require(len(set(links.values())) == len(links) == 2, "unequal chain")
        result[s] = dict(squared_edges=links, half_trace_square=str((b*b).trace()/2))
    require(len({v["half_trace_square"] for v in result.values()}) == 4, "separate blocks")
    for u, d in ("UD", "NE"):
        diff = matrices[u]-matrices[d]
        cube = simplify(diff[0, 1]*diff[1, 2]*diff[0, 2])
        require(cube.is_zero is False, "quartet")
        cubes[u+d] = str(cube)
    return dict(minimum=len(keys), connected_choices=len(winners), profile=keys, sectors=result,
                quartet_cubic=cubes, kinetic=kinetic(rows), physical_duration_selected=False)
