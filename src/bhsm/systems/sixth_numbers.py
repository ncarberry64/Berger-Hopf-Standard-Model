"""Independent closed-slice population and proper-volume convolutions."""
from collections import Counter
from functools import lru_cache
from itertools import product

import numpy as np


@lru_cache(None)
def _parts(key):
    """Ordered splits of a signed monomial, including both empty ends.

    Each power can be shared between factors in exponent + 1 ways. The
    field columns already multiply ordinary monomials, without factorials.
    """
    counts = Counter(key)
    out = []
    for powers in product(*(range(n+1) for n in counts.values())):
        a = Counter(dict(zip(counts, powers, strict=True)))
        out.append((tuple(a.elements()), tuple((counts-a).elements())))
    return tuple(out)


def _mean(p):
    key = tuple(sorted(p))
    if len(key) not in (2, 4, 6) or key.count(0) or sum(np.sign(key)) != 0:
        raise ValueError("expected a second, fourth or sixth order spatial mean")
    return key


def interference(bg, fields, p):
    """Lower-field contribution to each population, rows by bra degree.

    Entry [k-1, j] integrates bra k against ket len(p)-k for charged
    column j. Add the two missing ends from the solved mean separately.
    The canonical spinors already absorb the spatial volume density.
    """
    key = _mean(p)
    terms = np.zeros((len(key)-1, 2), complex)
    for a, b in _parts(key)[1:-1]:
        for j in range(2):
            left = fields[a].bra[j].rows.conj()
            right = fields[b].ket[j].rows
            terms[len(a)-1, j] += np.einsum("i,ijk,ijk->", bg.w, left, right)
    return terms


def volume(bg, fields, p, u):
    """Coefficient of (V/V0) from the full cube of the spatial scale.

    The trace-free strain has unit metric determinant. Include the solved
    mean u in every slot of the cube and the stationary S at degree zero.
    """
    key = _mean(p)

    def scale(k):
        if not k:
            return bg.S
        return u if k == key else fields[k].u

    cube = np.zeros_like(bg.S, dtype=complex)
    for a, b in _parts(key):
        square = sum(scale(c)*scale(d) for c, d in _parts(b))
        cube += scale(a)*square
    return (bg.w @ cube)/(bg.w @ bg.S**3)
