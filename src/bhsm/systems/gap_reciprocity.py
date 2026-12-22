"""Reversible charging, moment and force on a fixed equilibrium branch."""
from sympy import Matrix, Rational, eye


def _rational_matrix(values):
    a = Matrix(values)
    if not all(x.is_Rational for x in a):
        raise ValueError("use exact rational inputs")
    return a


def relaxation(stiffness, force_slopes, modes=None):
    """Return dx/d(V,B) and the relaxed minus clamped response of (Q,m).

    Columns of modes span the permitted motions. Only these modes need
    positive stiffness, so external clamps are imposed before inversion.
    """
    k = _rational_matrix(stiffness)
    w = _rational_matrix(force_slopes)
    if k.rows == 0 or k != k.T or w.shape != (k.rows, 2):
        raise ValueError("expected symmetric stiffness and two force slopes")
    s = eye(k.rows) if modes is None else _rational_matrix(modes)
    if s.rows != k.rows or s.cols == 0:
        raise ValueError("expected a nonempty basis of motions")
    h = s.T*k*s
    if not h.is_positive_definite:
        raise ValueError("positive stiffness required on independent free modes")
    motion = s*h.inv()*s.T*w
    return motion, w.T*motion


def example(branch=1):
    """Dimensionless derivatives of the polynomial in docs/gap_reciprocity.md."""
    if branch not in (-1, 1):
        raise ValueError("choose one of the two time-reversed branches")
    k = Matrix([[3, 1], [1, 2]])
    w = Matrix([[2, branch], [1, -branch]])
    cross = Rational(branch, 2)
    clamped = Matrix([[5, cross], [cross, -3]])
    return k, w, clamped


def prescribed_motion(x, controls, dx, dcontrols, branch=1):
    """Rates of top-region charge and moment on a prescribed path in the example."""
    _, w, chi = example(branch)
    x, y, dx, dy = map(_rational_matrix, (x, controls, dx, dcontrols))
    if any(v.shape != (2, 1) for v in (x, y, dx, dy)):
        raise ValueError("two gap displacements and two controls required")
    # Mixed term in F is -branch*(x1-x2)*V*B.
    z = Matrix([branch, -branch])
    swap = Matrix([[0, 1], [1, 0]])
    force_slopes = w + z*(swap*y).T
    clamped = chi + z.dot(x)*swap
    return force_slopes.T*dx + clamped*dy


def _rows(matrix):
    return [[str(v) for v in row] for row in matrix.tolist()]


def audit():
    k, w, chi = example()
    middle = Matrix([1, -1])
    free_motion, free = relaxation(k, w)
    constrained_motion, constrained = relaxation(k, w, middle)
    _, parallel = relaxation(k, w[:, 0]*Matrix([[1, 2]]))
    if (free.det() != Rational(9, 5) or constrained.rank() != 1 or parallel.rank() != 1
            or not (free-constrained).is_positive_semidefinite):
        raise ValueError("mechanical response rank or stiffness discrepancy")
    x, y = middle/4, Matrix([Rational(1, 2), Rational(1, 3)])
    zero = Matrix([0, 0])
    return {
        "status": "conditional derivative identities and exact dimensionless controls",
        "assumptions": [
            "same smooth reversible branch, temperature, carrier ensemble and reference area",
            "charge conjugate to V, moment conjugate to B, internal opening force",
            "no other charge path for interpreting dQ/dt as current across the moving cut",
            "examples use prescribed derivatives, no carbon calibration or BHSM action fit",
        ],
        "order": ["voltage", "magnetic_field"],
        "at_origin_on_positive_branch": {
            "stiffness": _rows(k), "force_slopes": _rows(w), "clamped": _rows(chi),
            "both_gaps": {
                "motion": _rows(free_motion), "increment": _rows(free),
                "relaxed": _rows(chi+free), "determinant_of_increment": str(free.det()),
            },
            "middle_sheet_only": {
                "direction": _rows(middle), "motion": _rows(constrained_motion),
                "increment": _rows(constrained), "determinant_of_increment": str(constrained.det()),
            },
            "parallel_slopes_control": {
                "magnetic_to_charge_gradient_ratio": "2", "increment": _rows(parallel),
                "determinant_of_increment": str(parallel.det()),
            },
        },
        "prescribed_motion": {
            "gap_displacements": _rows(x), "velocity": _rows(middle),
            "controls": _rows(y), "control_rates": _rows(zero),
            "positive_branch_dQ_dt_dm_dt": _rows(prescribed_motion(x, y, middle, zero)),
            "negative_branch_dQ_dt_dm_dt": _rows(prescribed_motion(x, y, middle, zero, -1)),
        },
        "experimental_reference": None, "relative_error": None,
        "sustained_transport_derived": False, "branch_selected": False,
        "physical_prediction": False,
    }
