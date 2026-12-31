"""Exact hidden beat pressure and self momentum in the unit optical chart."""
from functools import lru_cache
from itertools import product

import numpy as np
from sympy import Matrix, Poly, Rational as R, jacobi

from .gap_metric import require
from .seed_split_cost import readouts, required
from .seed_velocity import Y, integral

# Tuples are (radial index, signed phi weight, signed psi weight).
BALANCED = ((1, -4, 1), (1, 3, 2), (0, 4, -3), (1, -1, 4),
            (0, 2, -5), (0, -1, -6), (0, 0, 7))
SEPARATOR = Matrix([-18138, 58071, 6598, 51294, 100000])
y = Poly(Y, Y)
z = 1-y


@lru_cache(None)
def density(j, a, b):
    p = Poly(jacobi(j, b, a, 2*Y-1), Y)
    w = y**a*z**b*p**2
    return w.to_field().mul_ground(1/integral(w))


def column(polys, index):
    j, m, p = index
    w = density(j, abs(m), abs(p))
    return Matrix([integral(w*r) for r in polys])


def coefficients(index):
    j, m, p = index
    c, q = -(2*j+abs(m)+abs(p)+2), m-p
    t = 1-R(q*q, c*c)
    norm = 2*c*(c+1)*t
    gain = 2*q*t/(3*(c*c-4))
    return c, norm, gain


@lru_cache(None)
def self_source(index):
    """Two covariant angular momenta per unit complex amplitude, torus mean."""
    j, m, p = index
    a, b, q = abs(m), abs(p), m-p
    c, norm, _ = coefficients(index)
    h = Poly(jacobi(j, b, a, 2*Y-1), Y, domain='QQ')
    base = y**a*z**b
    scale = 1/integral(base*h**2)
    v = (a*z-b*y)*h+2*y*z*h.diff()
    l = 2*((p*y+m*z)*h-R(q, c)*v)
    ym = -v-c*y*h+R(q*m, c)*h
    zn = -v+c*z*h+R(q*p, c)*h
    first = (base*l*zn).exquo(z).mul_ground(scale/2)
    second = -(base*l*ym).exquo(y).mul_ground(scale/2)
    require(integral(first) == m*norm/(2*c) and integral(second) == p*norm/(2*c),
            "two rigid angular momenta")
    return first, second


@lru_cache(None)
def polynomials(k):
    return (Poly(jacobi(k, 0, 1, 2*Y-1), Y, domain='QQ'),
            Poly(jacobi(k, 0, 1, 1-2*Y), Y, domain='QQ'))


def shear(first, second):
    """Hopf component of the nonrigid torus shift. Rigid moments tested separately."""
    w = Poly(0, Y, domain='QQ')
    require(first.eval(0) == second.eval(1) == 0, "regular axes")
    for k in range(1, max(first.degree(), second.degree())):
        f, g = polynomials(k)
        response = R(k+1, 3*k*(k+2))
        w += response*(integral(first*f)*y*f-integral(second*g)*z*g)
    return w


@lru_cache(None)
def reaction(index):
    _, _, gain = coefficients(index)
    a, b = [p.mul_ground(1/gain**2) for p in self_source(index)]
    return Matrix([integral(a), integral(b)]), shear(a, b)

def family_reaction(rows, index):
    rigid, w = reaction(index)
    visible = []
    for s in "DENU":
        for r in rows[s]:
            if r["q"]:
                weight = density((r["k"]-r["q"])//2, r["q"], 0)
                visible.append(r["q"]*integral(w*weight))
    return rigid.col_join(Matrix(visible))


def reduce_rows(matrix, prime):
    return np.array([[int(v.p)*pow(int(v.q), -1, prime) % prime for v in row]
                     for row in matrix.tolist()], dtype=np.int64)


def singular(a, inverse):
    """Batched exact square elimination. A zero pivot records a failed certificate."""
    prime = len(inverse)
    batch = np.arange(len(a))
    bad = np.zeros(len(a), dtype=bool)
    for j in range(a.shape[1]):
        pivot = j+np.argmax(a[:, j:, j], axis=1)
        a[:, j], a[batch, pivot] = a[batch, pivot].copy(), a[:, j].copy()
        factor = inverse[a[:, j, j]]
        bad |= factor == 0
        normal = (factor[:, None]*a[:, j]) % prime
        a[:, j+1:] = (a[:, j+1:]-a[:, j+1:, j, None]*normal[:, None, :]) % prime
    return bad


def directions():
    for p in range(1, 8):
        yield [((7-p-abs(m))//2, m, p) for m in range(p-7, 8-p, 2)]


def full_rank(rows):
    """One column per |psi weight|, up to conjugation. Check one 7x7 minor mod 10007."""
    prime = 10007
    choices = [reduce_rows(Matrix([family_reaction(rows, i)[:7] for i in g]), prime)
               for g in directions()]
    a = np.array(list(product(*choices)), dtype=np.int64)
    inv = np.array([0]+[pow(k, -1, prime) for k in range(1, prime)])
    require(not singular(a, inv).any(), "self momentum rank")
    return dict(prime=prime, nonsingular=len(a), degree=7,
                rows=["phi", "psi", "D2", "E1", "E2", "N1", "N2"])


def paired_response(rows, polys, target):
    """Allow arbitrary reflection-even drift and test the one surviving odd moment."""
    n1, n2 = rows["N"][1:]
    odd = density(1, 1, 0)-density(0, 3, 0)
    require((n1["k"], n1["q"], n2["k"], n2["q"]) == (3, 3, 3, 1)
            and (odd-16*y*z*(1-2*y)).is_zero, "neutral odd contrast")
    columns, groups = [], []
    for group in directions():
        start = len(columns)
        for i in group:
            rigid, w = reaction(i)
            torque = list(rigid)+[integral(w*odd)]
            moments = list(column(polys, i))
            columns.append(moments+torque)
            if i[2] != 7:
                columns.append(moments+[-v for v in torque])
        groups.append(range(start, len(columns)))
    # Simultaneous conjugation leaves a zero response zero. Fix the last sign.
    labels = np.array(list(product(*groups)), dtype=np.int16)
    tested = len(labels)
    counts = []
    rhs = target.col_join(Matrix.zeros(3, 1)).T
    for prime in (10007, 10009):
        inv = np.array([0]+[pow(k, -1, prime) for k in range(1, prime)])
        table, h = reduce_rows(Matrix(columns), prime), reduce_rows(rhs, prime)
        failed = []
        for block in np.array_split(labels, max(1, len(labels)//8192)):
            mats = np.empty((len(block), 8, 8), dtype=np.int64)
            mats[:, :7] = table[block]
            mats[:, 7] = h
            failed.append(block[singular(mats, inv)])
        labels = np.vstack(failed)
        counts.append(dict(prime=prime, unresolved=len(labels)))
        if not len(labels):
            break
    # The only leftover is the pure j=0 set with every p positive.
    # Its psi current has strict common sign, so positive weights cannot balance it.
    require(tested == 322560 and labels.tolist() == [[g.start for g in groups]]
            and all(columns[k][6] < 0 for k in labels[0]), "symmetric compensation obstruction")
    return dict(matrices=tested, elimination=counts, common_sign=1,
                symmetric_response_sufficient=False)


def spectrum(polys):
    return {(n, j, n-p-2*j, p): column(polys, (j, n-p-2*j, p))
            for n in range(1, 8) for p in range(1, n+1) for j in range((n-p)//2+1)}


def optimum(table, h, archived):
    """Averaged bound. Solve one exact primal and its dual, with the same active set."""
    support = [(5, 2, 0, 1), (6, 1, 3, 1) if archived else (6, 2, 1, 1),
               (7, 0, 0, 7), (7, 1, 4, 1), (7, 3, 0, 1)]
    a = Matrix.hstack(*(table[key] for key in support))
    weights = a.inv()*h
    dual = a.T.inv()*Matrix.ones(5, 1)
    require(min(weights) > 0 and a*weights == h, "primal solution")
    require(max(dual.dot(col) for col in table.values()) == 1 and
            dual.dot(h) == sum(weights), "sharp degree seven bound")
    return dict(indices=support, weights=list(map(str, weights)), dual=list(map(str, dual)),
                mean=float(sum(weights)))


def audit(rows, price):
    polys = readouts(rows)
    table = spectrum(polys)
    ceiling = max(SEPARATOR.dot(col) for key, col in table.items() if key[0] < 7)
    require(ceiling < 0, "low frequency separator")
    require({abs(p) for j, m, p in BALANCED} == set(range(1, 8)), "different hidden orders")
    require(all((abs(m-u), abs(p-v)) != (1, 1)
                for _, m, p in BALANCED for _, u, v in BALANCED), "other four rotations")
    moments = Matrix.hstack(*(column(polys, i) for i in BALANCED))
    feedback = Matrix.hstack(*(family_reaction(rows, i) for i in BALANCED))
    solve = moments.col_join(feedback[:2, :]).inv()
    cases = {}
    for name, item in price["radial_at_rest"].items():
        target = required(rows, R(item["x"]))
        margin = SEPARATOR.dot(target)
        require(margin > 0, "low degree obstruction")
        beta = solve*target.col_join(Matrix.zeros(2, 1))
        require(min(beta) > 0 and moments*beta == target, "instantaneous cross pressure")
        residue = feedback*beta
        require(residue[:2] == [0, 0] and any(residue[2:]), "balanced but locally visible")
        cases[name] = dict(target=list(map(str, target)), margin=str(margin),
                           paired=paired_response(rows, polys, target),
                           averaged=optimum(table, target, name == "archived"),
                           traveling=dict(beta=list(map(str, beta)), mean=float(sum(beta)),
                                          scaled_odd=str(residue[6]-residue[5]/3),
                                          scaled_diagonal=list(map(float, residue[2:]))))
    return dict(cases=cases, separator=list(map(int, SEPARATOR)), below_seven_max=str(ceiling),
                traveling_modes=BALANCED, self_test=full_rank(rows), self_hidden=False,
                source_selected=False)
