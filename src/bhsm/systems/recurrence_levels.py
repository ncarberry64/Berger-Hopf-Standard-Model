"""Exact necessary restrictions in the free seven-level launch subspace."""
from fractions import Fraction as Q
from itertools import permutations
from math import comb

import numpy as np

from .gap_metric import require
from .organize_flow import environment, number
from .recurrence_live import coordinates


def add(*args):
    return [sum(v[i] for v in args if len(v) > i) for i in range(max(map(len, args)))]


def mul(*args):
    value = [1]
    for v in args:
        if not isinstance(v, list):
            v = [v]
        row = [0]*(len(value)+len(v)-1)
        for i, x in enumerate(value):
            for j, y in enumerate(v):
                row[i+j] += x*y
        value = row
    return value


def poly(k, left, right):
    """P_k^(right,left)(2y-1), in ascending powers."""
    return add(*(mul(comb(k+right, k-i)*comb(k+left, i), [0]*(k-i)+[1],
                     *([[-1, 1]]*i)) for i in range(k+1)))


def integral(p, end=Q(1)):
    return sum(Q(c, i+1)*end**(i+1) for i, c in enumerate(p))


def column(k):
    """Unnormalized radial eigenvector, with the endpoint factors stripped."""
    i = abs(k)
    u = poly(i, 5, 0)
    d = poly(i-1, 6, 1) if i else [0]
    return (u, d) if k >= 0 else (mul(i, u), mul(-i-6, d))


def pair(k, l):
    u, d = column(k)
    a, b = column(l)
    y, z, weight = [0, 1], [1, -1], [0]*5+[1]
    upper = mul(weight, u, a)
    lower = mul(weight, y, z, d, b)
    rho = add(upper, lower)
    mixed = mul(weight, y, z, add(mul(u, b), mul(d, a)))
    rows = []
    for j in range(1, 8):
        f = poly(j, 1, 0)
        g = mul((-1)**(j+1), poly(j, 0, 1))
        df, dg = [[i*v[i] for i in range(1, len(v))] for v in (f, g)]
        rows.append(integral(add(
            mul(rho, add(mul(11, f), g)),
            mul(add(upper, mul(-1, lower)), y, z, add(df, mul(-1, dg))),
            mul(mixed, add(mul(y, df), mul(z, dg))))))
    return integral(rho), integral(rho)-2*integral(rho, Q(1, 2)), rows


def determinant(rows):
    value = 0
    for order in permutations(range(len(rows))):
        term = 1
        for i, j in enumerate(order):
            term *= rows[i][j]*(-1)**sum(k > j for k in order[:i])
        value += term
    return value


def proof():
    labels = list(range(-3, 4))
    entries = {(k, l): pair(k, l) for k in labels for l in labels if l >= k}
    minors = []
    for r in range(1, 4):
        indices = [(k, l) for k, l in entries if (k < 0) == (l < 0) and l-k == r]
        raw = [entries[kl][2] for kl in indices]
        require(all(all(x == 0 for x in col[:r-1]) for col in raw), "vanishing active rows")
        rows = [col[r-1:r-1+len(indices)] for col in raw]
        minor = determinant(rows)
        require(minor != 0, "independent coherence pairs")
        minors.append(dict(harmonic=2*r, edges=indices, determinant=str(minor)))

    bound = Q(11, 128)
    equality = []
    minimum = 100.
    for k in labels[:3]:
        for l in labels[3:]:
            u, v, w = entries[k, k], entries[l, l], entries[k, l]
            a, b = u[1]-bound*u[0], v[1]-bound*v[0]
            det = a*b-w[1]**2
            require(w[0] == 0 and min(a, b, det) >= 0, "two-level separation")
            if det == 0:
                equality.append((k, l))
            # The mean first two angular components cannot cancel one another.
            require(determinant([u[2][:2], v[2][:2]]) != 0, "independent mean vectors")
            h, g = [np.sqrt(np.arange(2., 9.))*np.array(t[2], dtype=float)/float(t[0])
                    for t in (u, v)]
            p = np.clip((g@(g-h))/((g-h)@(g-h)), 0., 1.)
            minimum = min(minimum, np.linalg.norm(p*h+(1-p)*g))
    require(len(equality) > 0, "sharp bound on the two-level family")
    return dict(minors=minors, charge_floor=str(bound), equality=equality,
                mean_norm_minimum=number(minimum)), entries


def audit(electron):
    result, entries = proof()
    layer = environment(electron, 5, 7, 10)
    r = layer.r
    energies, modes, band = coordinates(layer)
    p = modes[:, band]
    p *= np.sign(p[np.argmax(abs(p) > 1.e-9, axis=0), np.arange(7)])
    upper = slice(0, r.a.m)
    raw = 2*(p.T@layer.spin[:, upper, upper]@p)
    q = np.eye(7)-2*p.T@r.mass[upper, upper]@p
    for (k, l), (norm, contrast, angular) in entries.items():
        w = float(entries[k, k][0]*entries[l, l][0])**.5
        expected = np.sqrt(np.arange(2., 9.))*np.array(angular, dtype=float)/w
        require(np.max(abs(raw[:, k+3, l+3]-expected)) < 1.e-9 and
                abs(q[k+3, l+3]-float(contrast)/w) < 1.e-10, "comparison with charged vertices")
    return dict(result, energies=np.round(energies[band], 1).tolist(),
                full_interacting_classification=False)
