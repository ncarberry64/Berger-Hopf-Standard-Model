"""Exact cubic reduction of a supplied real, simple inverse-kernel jet."""

from fractions import Fraction as Q
from itertools import combinations_with_replacement
from math import factorial, prod


def _q(x):
    if type(x) not in (int, str, Q):
        raise TypeError("use exact rational coefficients")
    return Q(x)


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def _act(a, v):
    return tuple(_dot(row, v) for row in a)


def _product(a, b):
    return tuple(tuple(_dot(row, col) for col in zip(*b)) for row in a)


def _inverse(a, *, minimum=False):
    """No row swaps for a symmetric curvature, so the pivot signs test positivity."""
    n = len(a)
    rows = [list(row)+[Q(int(i == j)) for j in range(n)] for i, row in enumerate(a)]
    for i in range(n):
        if minimum and rows[i][i] <= 0:
            raise ValueError("rest curvature must be positive definite")
        j = next((k for k in range(i, n) if rows[k][i]), None)
        if j is None:
            raise ValueError("singular bordered symbol")
        rows[i], rows[j] = rows[j], rows[i]
        rows[i] = [x/rows[i][i] for x in rows[i]]
        for k in range(n):
            if k != i:
                rows[k] = [x-rows[k][i]*y for x, y in zip(rows[k], rows[i])]
    return tuple(tuple(row[n:]) for row in rows)


def _add(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def _residual(symbol, vectors, shifts, degree):
    """Coefficients of D(delta E(w),w)r(w) before adding this order's unknowns."""
    result = {}
    for (power, *w), matrix in symbol.items():
        if power+sum(w) > degree:
            continue
        terms = {k: _act(matrix, v) for k, v in vectors.items() if sum(k)+sum(w) <= degree}
        for _ in range(power):
            out = {}
            for i, vec in terms.items():
                for j, change in shifts.items():
                    if not change or sum(i)+sum(j)+sum(w) > degree:
                        continue
                    k = _add(i, j)
                    out[k] = _add(out.get(k, (0,)*len(vec)), tuple(change*x for x in vec))
            terms = out
        for i, vec in terms.items():
            if sum(w)+sum(i) == degree:
                k = _add(w, i)
                result[k] = _add(result.get(k, (0,)*len(vec)), vec)
    return result


def _implicit(symbol, left, right, size):
    zero = (0,)*size
    d0 = symbol[(0,)+zero]
    slope = _act(symbol[(1,)+zero], right)
    norm = _dot(left, slope)
    if not norm or any(_act(d0, right)) or any(_act(zip(*d0), left)):
        raise ValueError("check both null legs and nonzero energy derivative")
    bordered = [row+(x,) for row, x in zip(d0, slope)] + [right+(Q(0),)]
    inverse = _inverse(bordered)
    shifts, vectors = {}, {zero: right}
    for degree in (1, 2, 3):
        residual = _residual(symbol, vectors, shifts, degree)
        for indices in combinations_with_replacement(range(size), degree):
            alpha = tuple(indices.count(i) for i in range(size))
            source = residual.get(alpha, (0,)*len(right))
            solved = _act(inverse, tuple(-x for x in source)+(0,))
            if norm*solved[-1] != -_dot(left, source):
                raise ArithmeticError("left contraction differs from bordered solve")
            shifts[alpha] = solved[-1]
            if degree < 3 and any(solved[:-1]):
                vectors[alpha] = solved[:-1]

    def derivative(*indices):
        alpha = tuple(indices.count(i) for i in range(size))
        return prod(map(factorial, alpha))*shifts[alpha]

    return derivative, norm


def project(coefficients, *, rest_energy, left, right):
    """Differentiate one spin-resolved positive simple branch at rest.

    Keys count powers (delta E, environment, B, p1, ..., pd). Values are
    square real rational matrices of ordinary Taylor coefficients. Absent
    monomials mean exact zeros through degree three. B uses a fixed direction
    and unit. Read the moment only after any orbital subtraction.
    """
    left, right = tuple(map(_q, left)), tuple(map(_q, right))
    m = _q(rest_energy)
    if not coefficients or not right or len(left) != len(right) or m <= 0:
        raise ValueError("require a positive rest energy, symbol and compatible legs")
    size = len(next(iter(coefficients)))-1
    if not 3 <= size <= 5:
        raise ValueError("require one to three momentum coordinates")
    symbol = {}
    for key, matrix in coefficients.items():
        if (len(key) != size+1 or any(type(i) is not int or i < 0 for i in key)
                or sum(key) > 3):
            raise ValueError("invalid cubic Taylor index")
        rows = tuple(tuple(map(_q, row)) for row in matrix)
        if len(rows) != len(right) or any(len(row) != len(right) for row in rows):
            raise ValueError("invalid matrix dimensions")
        symbol[key] = rows
    if (0,)*(size+1) not in symbol or (1,)+(0,)*size not in symbol:
        raise ValueError("supply constant and energy coefficients explicitly")
    E, norm = _implicit(symbol, left, right, size)
    axes = range(2, size)
    if any(E(i) for i in axes):
        raise ValueError("expansion point is moving, recenter momentum first")
    curvature = tuple(tuple(E(i, j) for j in axes) for i in axes)
    inertia = _inverse(curvature, minimum=True)
    drift = _act(inertia, tuple(-E(i, 0) for i in axes))
    dk = tuple(tuple(E(i, j, 0)+_dot(drift, (E(i, j, k) for k in axes))
                     for j in axes) for i in axes)
    dm = _product(_product(inertia, dk), inertia)
    moment = -E(1)
    change = -E(1, 0)-_dot(drift, (E(1, i) for i in axes))
    return {
        "kinetic_pairing": str(norm), "energy": str(m), "energy_change": str(E(0)),
        "rest_momentum_change": list(map(str, drift)),
        "inertia": [list(map(str, row)) for row in inertia],
        "inertia_change": [[str(-v) for v in row] for row in dm],
        "moment": str(moment), "moment_change": str(change),
        "energy_times_moment_change": str(m*change+moment*E(0)),
    }


def _controls():
    """Two exact Taylor controls with matching zeroth-order readouts."""
    # Keys (energy shift, environment, field, momentum).
    simple = {(0, 0, 0, 0): [[0]], (1, 0, 0, 0): [[2]], (2, 0, 0, 0): [[1]],
              (0, 0, 0, 2): [[-1]], (0, 1, 0, 0): [[-2]], (0, 2, 0, 0): [[-1]],
              (0, 0, 1, 0): [[2]]}
    coupled = {
        (0, 0, 0, 0): [[0, 0], [0, 1]], (1, 0, 0, 0): [[2, 0], [0, 1]],
        (0, 1, 0, 0): [[-2, 1], [1, 0]], (0, 0, 0, 1): [[0, 1], [1, 0]],
        (0, 0, 1, 0): [[2, 0], [0, 0]], (1, 1, 0, 0): [[-2, 0], [0, 0]],
        (0, 1, 0, 2): [[-1, 0], [0, 0]], (0, 0, 0, 3): [[-1, 0], [0, 0]],
        (0, 0, 1, 1): [[-2, 0], [0, 0]],
    }
    first = project(simple, rest_energy=1, left=[1], right=[1])
    other = project(coupled, rest_energy=1, left=[1, 0], right=[1, 0])
    keys = ("energy", "energy_change", "inertia", "moment")
    if any(first[k] != other[k] for k in keys) or any(
            first[k] == other[k] for k in ("inertia_change", "moment_change")):
        raise ArithmeticError("independent response control failed")
    return {"isotropic_shell": first, "coupled_return": other}


def audit(saved):
    """Use only the earlier conditional log directions, never fit a scale."""
    family = saved["mass_magnetic"]
    t, u = (tuple(map(_q, family[name])) for name in ("d_t", "d_u"))
    if len(t) != 2 or len(u) != 2 or saved["lepton"]["order"] != ["tau", "mu", "e"]:
        raise ValueError("incompatible family convention")
    if family["physical_moment"] is not None or saved["lepton"]["physical_poles"] is not None:
        raise ValueError("requires the conditional shared response")
    if [8*(-b)-a for a, b in zip(t, u)] != family["d_R"]:
        raise ValueError("inconsistent log contrasts")
    return {
        "status": "conditional",
        "conditional_local": {
            "directions": family["directions"], "rows": ["mu/e", "mu/tau"],
            "log_inertia_ratios": [list(map(str, row)) for row in (t, u)],
            "log_tree_moment_magnitude_ratios": [[str(-x) for x in row] for row in (t, u)],
            "assumptions": "Lorentz shell, fixed common charge, minimal spin-half coupling",
        },
        "exact_control": _controls(),
        "physical_pole": None, "physical_inertia": None, "physical_moment": None,
        "physical_prediction": False,
        "blocked": ["common real dispersion branch, rest frame and calibrated field",
                    "complete inverse jet with spin and orbital resolution and error bounds"],
    }
