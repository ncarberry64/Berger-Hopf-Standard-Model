"""Differentiate the free energy independently of the response formulas."""
import json

import pytest
from sympy import Matrix, Rational, diff, hessian, solve, symbols

from bhsm.systems import gap_reciprocity as gr
from bhsm.systems.knot_spacing import strain_response


X, Y, V, B = symbols("X Y V B", real=True)


def potential(s):
    return ((3*X**2+2*X*Y+2*Y**2)/2 - (2*X+Y)*V
            - s*(1+X-Y)*B - (5*V**2+s*V*B-3*B**2)/2 - s*(X-Y)*V*B)


@pytest.mark.parametrize("branch", [-1, 1])
@pytest.mark.parametrize("middle_only", [False, True])
def test_direct_minimization_and_second_derivatives(branch, middle_only):
    original = potential(branch)
    F = original.subs(Y, -X) if middle_only else original
    modes = [X] if middle_only else [X, Y]
    solution = solve([diff(F, z) for z in modes], modes, dict=True)[0]
    minimum = F.subs(solution)
    position = Matrix([solution[X], -solution[X] if middle_only else solution[Y]])
    base = {V: 0, B: 0}
    k, w, clamped = gr.example(branch)
    motion, gain = gr.relaxation(k, w, [1, -1] if middle_only else None)
    assert position.jacobian([V, B]).subs(base) == motion
    assert -hessian(original.subs({X: 0, Y: 0}), [V, B]) == clamped
    assert -hessian(minimum, [V, B]).subs(base) == clamped + gain
    assert gain.det() == (0 if middle_only else Rational(9, 5))
    if middle_only:
        slope, extra = strain_response(3, 2*branch)
        assert float(motion[0, 1]) == pytest.approx(slope)
        assert float(gain[1, 1]) == pytest.approx(extra)


@pytest.mark.parametrize("branch", [-1, 1])
def test_full_time_derivative_and_three_way_reciprocity(branch):
    F = potential(branch)
    Q, m = -diff(F, V), -diff(F, B)
    force = Matrix([-diff(F, z) for z in (X, Y)])
    assert force.diff(V).diff(B) == Matrix([branch, -branch])
    assert force.diff(V).diff(B) == Matrix([diff(Q, B, z) for z in (X, Y)])
    assert force.diff(V).diff(B) == Matrix([diff(m, V, z) for z in (X, Y)])
    assert (potential(-branch).subs(B, -B)-F).expand() == 0
    t = symbols("t", real=True)
    path = {X: 2+t, Y: 1-2*t, V: -1+3*t, B: 1+4*t}
    rates = Matrix([diff(z.subs(path), t).subs(t, 0) for z in (Q, m)])
    assert gr.prescribed_motion([2, 1], [-1, 1], [1, -2], [3, 4], branch) == rates
    assert gr.prescribed_motion([2, 1], [-1, 1], [0, 0], [0, 0], branch) == Matrix([0, 0])


def test_mode_basis_and_stability_guards():
    k, w, _ = gr.example()
    assert gr.relaxation(k, w, [[1, -2], [2, 1]]) == gr.relaxation(k, w)
    for k_bad in ([[1, 2], [2, 1]], [[1, 0], [1, 1]], [[1, 1], [1, 1]]):
        with pytest.raises(ValueError):
            gr.relaxation(k_bad, w)
    with pytest.raises(ValueError):
        gr.relaxation(k, w, [[1, 2], [1, 2]])
    with pytest.raises(ValueError):
        gr.example(0)
    # An unstable excluded mode is harmless only while the clamp is imposed.
    assert gr.relaxation([[1, 0], [0, -1]], w, [1, 0])[1] == Matrix([[4, 2], [2, 1]])


def test_parallel_counterexample_and_saved_controls():
    record = gr.audit()
    assert json.loads(json.dumps(record)) == record
    r = record["at_origin_on_positive_branch"]
    assert r["parallel_slopes_control"]["increment"] == [["7/5", "14/5"], ["14/5", "28/5"]]
    assert r["parallel_slopes_control"]["determinant_of_increment"] == "0"
    assert record["prescribed_motion"]["positive_branch_dQ_dt_dm_dt"] == [["5/3"], ["3"]]
    assert record["prescribed_motion"]["negative_branch_dQ_dt_dm_dt"] == [["1/3"], ["-3"]]
    assert not any(record[k] for k in ("physical_prediction", "sustained_transport_derived",
                                       "branch_selected"))
