"""Finite exact tests of what A x = b determines about P x, including moving probes.

Use small real rational projections on one common domain. For complex systems split
real and imaginary parts (including adjoints) first. No least-squares, gauge choice
or inference of a physical state from a singular system.
"""
from fractions import Fraction

from sympy import Matrix, Rational, eye, zeros


def _exact(matrix):
    def number(x):
        if type(x) not in (str, int, Fraction) and not isinstance(x, Rational):
            raise TypeError("use integers, exact rational numbers or decimal strings")
        return Rational(Fraction(x))
    return Matrix([[number(x) for x in row] for row in matrix])


def _row(vector):
    return [str(v) for v in vector]


def _evaluate(a, b, p):
    """Return dual certificates, unit-change witnesses and all identifiable directions."""
    if not a.rows or not a.cols or not p.rows or p.cols != a.cols or b.shape != (a.rows, 1):
        raise ValueError("invalid response dimensions")
    # Retain elementary row operations, including equations with no unknowns left.
    augmented, pivots = a.row_join(eye(a.rows)).rref()
    pivot = [c for c in pivots if c < a.cols]
    rank = len(pivot)
    change = augmented[:, a.cols:]
    if any(change[rank:, :] * b):
        raise ValueError("incompatible equations: left null vector detects nonzero source")
    # g is a right inverse only ON the image of A. Never return g*b as a physical state.
    g = zeros(a.cols, a.rows)
    for i, col in enumerate(pivot):
        g[col, :] = change[i, :]
    freedom = eye(a.cols) - g*a
    defect = p*freedom
    dual = p*g
    values = dual*b
    individual = []
    for i in range(p.rows):
        j = next((j for j in range(a.cols) if defect[i, j]), None)
        if j is None:
            individual.append({"value": str(values[i]), "unit_change": None})
        else:
            # A h=0 with p_i h=1. Any admissible base solution plus h is another.
            individual.append({"value": None, "unit_change": _row(freedom[:, j]/defect[i, j])})
    combinations = []
    for weights in defect.T.nullspace():
        y = weights.T * dual
        if y*a != weights.T*p:
            raise ArithmeticError("invalid response certificate")
        combinations.append({
            "weights": _row(weights), "equation_weights": _row(y),
            "value": str((y*b)[0]), "residual_gain_l1": str(sum(map(abs, y))),
        })
    return {"rank": rank, "free_coordinates": a.cols-rank,
            "individual": individual, "determined_basis": combinations}


def recover(equations, source, probes):
    """Rows of probes act on the SAME unknown. Entries of source are scalar."""
    return _evaluate(_exact(equations), _exact([[v] for v in source]), _exact(probes))


def mixed(equations, source, probes):
    """Recover D_uv(P x) from jets (value, u, v, uv) of A, b, P on one domain.

    All four source leaves are vectors, all other leaves matrices. Constraints,
    multipliers and return terms can be kept in A. All leaves must be specified.
    """
    def leaves(blocks):
        if len(blocks) != 4 or len({m.shape for m in blocks}) != 1:
            raise ValueError("expected four matching derivative leaves")
        return blocks
    a, u, v, uv = leaves(list(map(_exact, equations)))
    b = leaves([_exact([[x] for x in leaf]) for leaf in source])
    p, pu, pv, puv = leaves(list(map(_exact, probes)))
    if b[0].rows != a.rows or p.cols != a.cols:
        raise ValueError("response jet dimensions")
    zero = zeros(*a.shape)
    blocks = [(a, zero, zero, zero), (u, a, zero, zero), (v, zero, a, zero), (uv, v, u, a)]
    stack = Matrix.vstack(*(Matrix.hstack(*r) for r in blocks))
    return _evaluate(stack, Matrix.vstack(*b), Matrix.hstack(puv, pv, pu, p))
