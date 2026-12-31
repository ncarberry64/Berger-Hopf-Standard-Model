"""Conditional static charged-current matching in the intrinsic doublet sector.

All Hessians are divided by v². Currents use P_L, with unsplit weak-basis
color and family labels. No calibration, pole selection or empirical input.
"""
from fractions import Fraction as Q

from sympy import I, Matrix, Rational, eye, ones, re, zeros

from bhsm.interface.bhsm_standard_model_gauge_vertices import (
    multiplet_generators,
    su2_fundamental_generators,
)
from bhsm.interface.particle_chirality_anomaly_normalization import one_family_multiplets

from .gap_metric import require


def _weak_matrix(array):
    """Lift the retained generators before multiplying, rejecting off-grid entries."""
    def lift(x):
        a, b = Q(float(x.real)), Q(float(x.imag))
        require(2 % a.denominator == 2 % b.denominator == 0, "weak generator grid")
        return Rational(a) + I*Rational(b)

    return Matrix([[lift(x) for x in row] for row in array])


def retained():
    """Check the raising matrix and charge step on all six retained multiplets."""
    count = 0
    rows = {}
    weak_trace = 0
    for rep in one_family_multiplets(include_neutral_singlet=True):
        x, y, z = map(_weak_matrix, multiplet_generators(rep.name, "SU2"))
        up, down = x + I*y, x - I*y
        d = rep.complex_dimension
        expected = zeros(d)
        if rep.sp1_dimension == 2:
            for color in range(rep.su3_dimension):
                expected[2*color, 2*color+1] = 1
        q = z + Rational(rep.Y)*eye(d)
        require(up == expected and down == expected.T and up*down-down*up == 2*z
                and q*up-up*q == up, "weak generator mismatch for "+rep.name)
        pairs = [(i, j) for i in range(d) for j in range(d) if up[i, j]]
        rows[rep.name] = {
            "per_family_upper_lower_indices": [list(p) for p in pairs],
            "charges": [str(q[i, i]) for i in range(d)],
        }
        count += len(pairs)
        weak_trace += (z*z).trace()
    require(set(rows) == {"Q_L", "L_L", "u_c", "d_c", "e_c", "nu_c"}
            and count == 4 and weak_trace == 2, "retained weak multiplicity")
    return {"one_family": rows, "family_copies": 3, "charged_current_count": 3*count,
            "trace_T3_squared": str(3*weak_trace), "basis": "weak, color preserved"}


def doublet_hessian():
    """From |DH|² with H=v(0,1)/sqrt(2), unscaled connections in 1,2,3,Y order."""
    operators = [*map(_weak_matrix, su2_fundamental_generators()), eye(2)/2]
    responses = [generator[:, 1] for generator in operators]
    return Matrix(4, 4, lambda i, j: re((responses[i].H*responses[j])[0]))


def _matrix(rows):
    def exact(v):
        if isinstance(v, Rational):
            return v
        if type(v) not in (str, int, Q):
            raise TypeError("use exact rational entries")
        return Rational(Q(v))

    return Matrix([[exact(v) for v in row] for row in rows])


def _encode(matrix):
    return [[str(x) for x in row] for row in matrix.tolist()]


def projected_exchange(hessian, sources):
    """Compute v² P = E (H/v²)^(-1) Eᵀ / 2 for real, reduced charged modes.

    Require one initial doublet contribution and unit coupling of each
    weak-basis current to its connection. Additional columns can differ.
    """
    h, e = _matrix(hessian), _matrix(sources)
    require(h.rows > 0 and h == h.T and h[0, 0] == Rational(1, 4), "doublet block")
    require(e.rows > 0 and e.cols == h.rows and e[:, 0] == ones(e.rows, 1),
            "one unit doublet source per row")
    b = h[1:, 0]
    s = h[1:, 1:] - 4*b*b.T
    residual = e[:, 1:] - 4*ones(e.rows, 1)*b.T
    require(not s.rows or s.is_positive_definite, "positive reduced charged Hessian")
    correction = residual*s.inv()*residual.T/2 if s.rows else zeros(e.rows)
    p = 2*ones(e.rows) + correction
    universal = p == p[0, 0]*ones(e.rows)
    aligned = residual == zeros(*residual.shape)
    require(universal == all(e[i, :] == e[0, :] for i in range(e.rows))
            and aligned == (p == 2*ones(e.rows)), "exchange Gram identities")
    return {"H_over_v2": _encode(h), "source_rows": _encode(e),
            "schur_complement": _encode(s), "source_residual": _encode(residual),
            "PL_pair_times_v2": _encode(p), "universal": universal,
            "same_as_single": aligned}


def audit():
    ledger = retained()
    h = doublet_hessian()
    require(4*h == Matrix([[1, 0, 0, 0], [0, 1, 0, 0],
                           [0, 0, 1, -1], [0, 0, -1, 1]]), "doublet normalization")
    n = ledger["charged_current_count"]
    exchange = projected_exchange([[h[0, 0]]], [[1]]*n)
    require(exchange["same_as_single"], "tree current pairs")
    coefficient = Q(exchange["PL_pair_times_v2"][0][0])
    # P_L at each vertex gives 1/4 in the (1-gamma5) current convention.
    single = {
        "H_over_v2_order_W1_W2_W3_Y": _encode(h),
        "ordered_pairs": n*n,
        "PL_pair_times_v2": str(coefficient),
        "one_minus_gamma5_pair_times_v2": str(coefficient/4),
        "sqrt2_c_F_times_v2": str(coefficient/2),
        "c_F_squared_times_v4": str(coefficient**2/8),
    }
    h2 = [["1/4", "1/8"], ["1/8", 1]]
    controls = {
        "aligned": projected_exchange(h2, [[1, "1/2"]]*2),
        "universal_shift": projected_exchange(h2, [[1, 0]]*2),
        "equal_diagonals": projected_exchange(h2, [[1, 0], [1, 1]]),
    }
    return {
        "scope": "conditional AE3.1 single doublet, retained weak basis, local tree limit",
        "assumptions": ["common canonical scalar and external currents", "static local limit",
                        "no extra direct contact or loop terms",
                        "extra modes in controls are positive real finite examples only"],
        "retained": ledger, "single": single, "controls": controls,
        "physical_prediction": False, "empirical_input_used": False,
        "AE2_background_matched": False, "physical_c_F_frozen": False,
        "scale_calibrated": False,
    }
