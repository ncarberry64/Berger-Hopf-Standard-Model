"""Exact support restrictions on massless first-block angular and shear sources."""
from fractions import Fraction as Q
from itertools import combinations
from math import comb

import numpy as np

from .directional_vertices import Rotation, Strain, frames
from .gap_metric import require
from .loop_launch import Overlap
from .recurrence_levels import add, column, integral, mul, pair, poly


def shear(k, l, r):
    """Residual pressure at temporal 2r, stripped of a common 2*sqrt(42)."""
    u, d = column(k)
    a, b = column(l)
    y, z = [0, 1], [1, -1]
    load = add(mul(-5, z, u, a), mul([6, -5], y, z, d, b),
               mul(-5, y, z, add(mul(u, b), mul(d, a))))
    f = [1+(Q(1, 504) if r == 1 else -Q(1, 756)), -5, 5]
    return integral(mul([0]*5+[1], f, load))


def edges(r):
    return [(k, k+r) for k in range(-10, 11-r) if (k < 0) == (k+r < 0)]


def rows(r):
    """Each column is a product of two freely evolving level amplitudes."""
    out = []
    for k, l in edges(r):
        col = pair(k, l)[2]
        require(all(x == 0 for x in col[:r-1]), "angular selection")
        if r < 3:
            col.append(shear(k, l, r))
        out.append(col[r-1:])
    return list(zip(*out))


def _full_rank(blocks):
    """Elimination on a batch of square minors, retaining an integer nonzero witness."""
    width = blocks.shape[1]
    for i in range(width-1):
        rows = np.flatnonzero(blocks[:, i, i] == 0)
        if len(rows):
            pivot = i+np.argmax(blocks[rows, i:, i] != 0, axis=1)
            blocks[rows, i], blocks[rows, pivot] = blocks[rows, pivot], blocks[rows, i]
        tail = blocks[:, i+1:, i+1:]
        tail[:] = (tail*blocks[:, i:i+1, i:i+1] -
                   blocks[:, i+1:, i:i+1]*blocks[:, i:i+1, i+1:]) % PRIME
    return blocks[:, -1, -1] != 0


PRIME = 1000003


def minors(matrix):
    """Check every maximal column subset modulo a fixed prime."""
    a = np.array([[_residue(x) for x in row] for row in matrix], dtype=np.int64)
    selected = np.array(list(combinations(range(a.shape[1]), len(a))))
    failed = []
    for start in range(0, len(selected), 4096):
        idx = selected[start:start+4096]
        good = _full_rank(a.T[idx])
        failed.extend(idx[~good])
    return len(selected), failed


def _residue(x):
    return x.numerator*pow(x.denominator, -1, PRIME) % PRIME


def _weights(moments):
    """Interpolation weights at the integers 0,...,15 over the prime field."""
    result = []
    for i in range(len(moments)):
        p = mul(*([-j, 1] for j in range(len(moments)) if j != i))
        denom = sum(a*i**k for k, a in enumerate(p))
        result.append(_residue(sum(a*b for a, b in zip(moments, p))/denom))
    return np.array(result, dtype=np.int64)


def _velocity(p):
    """Exact coefficients of (196-L)^(-1) L p in the layer polynomial basis."""
    v = [Q(0)]*len(p)
    for k in reversed(range(len(p))):
        d = 2*k*(2*k+3)
        load = d*p[k]
        if k+1 < len(p):
            load -= 2*(k+1)*(2*k+3)*(p[k+1]+v[k+1])
        v[k] = Q(load, 196-d)
    return v


def _face():
    """Laurent modes of the unnormalized age profiles in the algebra a + i s b."""
    z = range(16)
    wy = _weights([Q(1, 2*k+1) for k in z])
    wt = _weights([Q(1, k+1) for k in z])
    ws = _weights([Q(comb(2*k, k), 4**k) for k in z])
    y, t, q = np.indices((16,)*3, dtype=np.int64).reshape(3, -1)
    weight = ((wy[y]*wt[t] % PRIME)*ws[q] % PRIME)*y*t % PRIME
    b = y*t-(1-y)*(1-t)*(1-q)
    c = 2*y-1-b
    square = -4*y*(1-y)*(1-t)*q % PRIME
    powers = np.zeros((8, 2, 15, len(y)), dtype=np.int64)
    powers[0, 0, 7] = 1
    for i in range(1, 8):
        p = powers[i-1]
        left, right = np.roll(p, 1, axis=1), np.roll(p, -1, axis=1)
        mixed = right-left
        term = np.stack((square*mixed[1], mixed[0]))
        powers[i] = ((2*(1+b)*p+c*(left+right)+term) % PRIME)*pow(4, -1, PRIME) % PRIME
    return weight, square, powers


def mixed_witness():
    """Nonzero determinant for the resonant mixed edge at temporal frequency 14."""
    w, square, powers = _face()
    p = [poly(j, 1, 0) for j in range(1, 8)]
    modes = np.array([sum(a*h for a, h in zip(f, powers)) % PRIME for f in p])
    s = np.array([_residue(Q(-i, 7+i)) if i != -7 else 0 for i in range(-7, 8)])
    sky = modes[:6]*s[None, None, :, None] % PRIME
    v = [_velocity(f) for f in p[:6]]
    face_rate = [sum(_residue(a)*h[0].sum(axis=0) for a, h in zip(f, powers)) for f in v]
    sky[:, :, 0] = -sky.sum(axis=2)
    sky[:, 0, 0] += face_rate
    sky %= PRIME
    def inner(k, weight):
        left = (modes[:, k]*weight % PRIME).reshape(7, -1)
        return left@sky[:, k].reshape(6, -1).T
    response = (-inner(0, w)+inner(1, w*square % PRIME)) % PRIME
    for j in range(1, 8):
        for i in range(6):
            scale = Q(j*(j+2), 6*(j+1)) if i == j-1 else Q(0)
            layer = sum(Q(3*a, 2*k+3) for k, a in enumerate(mul(p[j-1], v[i])))
            response[j-1, i] += _residue(scale-layer/48)
    witness = np.column_stack((response, [_residue(x) for x in pair(-1, 0)[2]])) % PRIME
    require(_full_rank(witness[None])[0], "mixed transition excluded by the angular map")
    return int(witness[-1, -1])


def _det(matrix):
    a = [list(row) for row in matrix]
    d = Q(1)
    for j in range(len(a)):
        pivot = next((i for i in range(j, len(a)) if a[i][j]), None)
        if pivot is None:
            return Q(0)
        if pivot != j:
            a[j], a[pivot] = a[pivot], a[j]
            d = -d
        d *= a[j][j]
        for i in range(j+1, len(a)):
            scale = a[i][j]/a[j][j]
            for k in range(j+1, len(a)):
                a[i][k] -= scale*a[j][k]
    return d


def _circuit(cols):
    """Signed minors spanning the null line of a full-rank one-extra-column matrix."""
    return [(-1)**j*_det(cols[:j]+cols[j+1:]) for j in range(len(cols))]


def _real_sign_test(next_cols, products):
    # A positive combination could be reduced to at most (rank + 1) columns.
    width = len(next_cols[0])+1
    for idx in combinations(range(len(products)), width):
        minors = _circuit([next_cols[j] for j in idx])
        signs = [products[i]*m for i, m in zip(idx, minors)]
        require(min(signs) < 0 < max(signs), "no positive dependence at twice the gap")


def _exclude(s, step, blocks):
    """Eliminate a residual support by consistency of products across two gaps."""
    def selected(r):
        return [(e, col) for e, col in zip(edges(r), zip(*blocks[r])) if set(e) <= s]
    pairs, cols = map(list, zip(*selected(step)))
    doubles, next_cols = map(list, zip(*selected(2*step)))
    path = [(pairs.index((i, i+step)), pairs.index((i+step, j))) for i, j in doubles]
    width = len(cols[0])
    first = _circuit(cols[:width+1])
    if len(cols) == width+1:
        _real_sign_test(next_cols, [first[i]*first[j] for i, j in path])
        return
    require(len(cols) == width+2, "at most two free product coordinates")
    a = first+[Q(0)]
    b = [Q(0)]+_circuit(cols[1:])
    # For real projective coordinates, it suffices to check each sign interval once.
    roots = sorted(set(-x/y for x, y in zip(a, b) if y))
    for t in [roots[0]-1]+[(x+y)/2 for x, y in zip(roots, roots[1:])]+[roots[-1]+1]:
        f = [x+t*y for x, y in zip(a, b)]
        _real_sign_test(next_cols, [f[i]*f[j] for i, j in path])
    # For non-real coordinates, a weighted product matrix must have rank at most one.
    q = [(a[i]*a[j], a[i]*b[j]+b[i]*a[j], b[i]*b[j]) for i, j in path]
    fixed, anchor = ([0, 1, 2, 3, 4], 6) if step == 1 else ([0, 2], 1)
    coeff = []
    for i, j in combinations(range(len(q)), 2):
        if {i, j}.intersection([*fixed, anchor]):
            continue
        left = _det([next_cols[k] for k in [*fixed, i, j]])
        coeff.append(left*_det([q[anchor], q[i], q[j]]))
    require(min(coeff) > 0 or max(coeff) < 0, "rank at least two")


def _enumerate(blocks):
    """Exhaust all nonempty supports using necessary counts at each gap."""
    masks = np.arange(1, 1<<21, dtype=np.uint32)
    bits = np.array([i.bit_count() for i in range(1<<16)], dtype=np.uint8)
    def count(x):
        return bits[x & 65535]+bits[x >> 16]
    for r, mat in blocks.items():
        start = sum(1 << (k+10) for k, _ in edges(r))
        present = start & masks & (masks >> r)
        if r == 7:
            present |= (1 << 9) & masks & (masks >> 1)
        valid = (present == 0) | (count(present) > len(mat))
        if r == 5:
            valid |= present == (1 << 1)+(1 << 14)
        masks = masks[valid]
    size = count(masks)
    small = masks[(size > 4) & (size <= 11)]
    for mask in small:
        s = {i-10 for i in range(21) if int(mask) & (1<<i)}
        step = min(r for r in range(1, 7) if any(set(e) <= s for e in edges(r)))
        _exclude(s, step, blocks)
    dense = masks[size > 11]
    require(not np.any((dense & (dense >> 1) & ((1<<20)-1-512)) == 0),
            "dense candidates need adjacent products")
    require(np.all(dense & ((1<<21)-1-(((1<<13)-1)<<4))),
            "dense candidates need levels outside the central thirteen")
    return masks[size <= 4], small, dense


def _verify(electron, blocks):
    """Compare stripped integrals with the actual angular and shear vertices."""
    r = Overlap(electron, 10)
    n = r.a.m
    _, u = np.linalg.eigh(r.base[:n, :n])
    u *= np.sign(u[np.argmax(abs(u) > 1.e-9, axis=0), np.arange(n)])
    spin = np.stack([Rotation(r, j).t[:n, :n] for j in range(1, 8)])
    pressure = np.stack([Strain(r, f).t[:n, :n] for f in frames(r.a, 2)[2][1::2]])
    j = (u.T@spin@u)*2/np.sqrt(np.arange(2., 9.))[:, None, None]
    shear0, shear2 = u.T@pressure@u
    norm = {k: float(pair(k, k)[0]) for k in range(-10, 11)}
    for gap, mat in blocks.items():
        arr = np.array(mat, dtype=float)
        raw = j[gap-1:]
        if gap <= 2:
            mix = np.sqrt(14)*(1/504 if gap == 1 else -1/756)
            raw = np.vstack([raw, ((shear2+mix*shear0)/np.sqrt(42))[None]])
        for i, (k, l) in enumerate(edges(gap)):
            measured = raw[:, k+10, l+10]
            expected = arr[:, i]/np.sqrt(norm[k]*norm[l])
            require(np.max(abs(measured-expected)) < 1.e-9, "charged matrix elements")


def _small(masks):
    """All remaining products share a single frequency and form paths."""
    counts = [0]*4
    by_gap = {0: 0, 5: 0, 7: 0}
    for mask in masks:
        s = [j-10 for j in range(21) if int(mask) & (1<<j)]
        counts[len(s)-1] += 1
        gaps = [j-i+6*(i < 0 <= j) for i, j in combinations(s, 2)]
        close = [g for g in gaps if g <= 7]
        require(not close or (len(close) > 1 and len(set(close)) == 1), "one cancellation")
        by_gap[close[0] if close else 0] += 1
        if 5 in close:
            require(s == [-9, -4, 4, 9], "exceptional products")
    return counts, by_gap


def audit(electron):
    """Exact support certificate in the massless comparison, with a vertex check."""
    blocks = {r: rows(r) for r in range(1, 8)}
    _verify(electron, blocks)
    records = []
    for r, mat in blocks.items():
        count, failed = minors(mat)
        exceptions = [list(c) for c in combinations(range(11), 3)
                      if 1 in c and 9 in c] if r == 5 else []
        require([list(f) for f in failed] == exceptions, "maximal minor check")
        records.append(dict(frequency=2*r, same_sign_pairs=len(mat[0]),
                            rank=len(mat), tested=count, dependent=len(failed)))
    for row in blocks[5]:
        require(33*row[1] == 1720*row[9], "exact proportionality")
    pivot = mixed_witness()
    sparse, removed, open_masks = _enumerate(blocks)
    counts, groups = _small(sparse)
    return dict(status="conditional free matter support classification through eleven levels",
                assumptions=["winding five in the first massless block, angular degree seven",
                             "angular momentum and shear from matter alone",
                             "lossless angular and shear compatibility, inertia 1/48"],
                levels=21, prime=PRIME, minors=records, mixed_last_pivot=pivot,
                checked_nonempty_supports=(1<<21)-1, excluded_by_product_consistency=len(removed),
                compatible_sizes_one_to_four=counts, no_restricted_gaps=groups[0],
                tuned_gap_ten=groups[5], tuned_gap_fourteen=groups[7],
                excluded_sizes=list(range(5, 12)), larger_unclassified=len(open_masks),
                central_thirteen_max_size=2, vertex_error_below=1.e-9,
                interacting_classification=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
