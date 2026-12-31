from fractions import Fraction as Q
import json
from pathlib import Path

import pytest
from sympy import I, Matrix, Rational, diag, im, trace

from bhsm.systems.weak_mixing import CURRENT, KEYS, audit, moments, recover


X = (0, 2, 5)
Y = (1, 4, 8)


def test_saved_weak_record_is_recovered_conditionally(tmp_path):
    record = audit()
    assert json.loads(json.dumps(record)) == audit()
    assert record["status"] == "conditional" and not record["physical_prediction"]
    assert record["physical_CKM"] is record["decay_rates"] is None
    assert record["transition_probabilities"] == [
        ["1", "0", "0"], ["0", "1", "0"], ["0", "0", "1"]]
    assert record["J_squared"] == record["M11_deficit"] == "0"
    assert Q("8.377") < Q(record["sum_off_diagonal_gain"]) < Q("8.378")
    a2 = Q("1.157054135733433")**2
    x, y = (12+36*a2)/(56+64*a2), 48/(64+16*a2)
    for key in KEYS:
        assert Q(record["mixed_traces"][key]) == 1+x**int(key[0])*y**int(key[1])
    path = tmp_path/CURRENT
    path.parent.mkdir(parents=True)
    path.write_bytes(Path(CURRENT).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    # This is accepted after LF normalization and leads to the missing second record.
    with pytest.raises(FileNotFoundError):
        audit(tmp_path)
    path.write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed weak input"):
        audit(tmp_path)


def test_independent_complex_operator_traces_and_cp_orientation():
    # Rotate both left spaces separately and transport the weak identification.
    c, s = Rational(4, 5), Rational(3, 5)
    u = Matrix([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    d = Matrix([[1, 0, 0], [0, c, s], [0, -s, c]])
    ph = Matrix([[c, 0, I*s], [0, 1, 0], [I*s, 0, c]])
    v = d*ph*u
    results = []
    for t in (v, v.conjugate()):
        a, b, w = u*diag(*X)*u.H, d*diag(*Y)*d.H, u*t*d.H
        m = {k: str(trace(a**int(k[0])*w*b**int(k[1])*w.H).expand()) for k in KEYS}
        answer = recover(X, Y, m)
        j = im(t[0, 0]*t[1, 1]*(t[0, 1]*t[1, 0]).conjugate())
        assert j != 0 and answer["J_squared"] == str(j**2)
        assert answer["transition_probabilities"] == [
            [str(abs(z)**2) for z in r] for r in t.tolist()]
        results.append((m, j))
    assert results[0][0] == results[1][0] and results[0][1] == -results[1][1]


def test_missing_moment_controls_are_interior_and_change_exactly_one_reading():
    data = audit()
    x, y = (data["normalized_costs"][name] for name in ("up", "down"))
    flat = [["1/3"]*3]*3
    baseline = moments(x, y, flat)
    assert recover(x, y, baseline)["J_squared"] == "1/108"
    for key in KEYS:
        m = dict(baseline)
        m[key] += Q(data["omission_controls"]["single_moment_increment"][key])
        result = recover(x, y, m)
        assert Q(result["J_squared"]) > 0
        p = result["transition_probabilities"]
        assert max(abs(Q(t)-Q(1, 3)) for r in p for t in r) == Q(1, 12)
        assert moments(x, y, p) == m and m[key] != baseline[key]


def test_single_trace_bound_is_sharp_and_includes_vanishing_entries():
    p = [["3/4", "1/4", 0], ["1/4", "3/4", 0], [0, 0, 1]]
    result = recover(X, Y, moments(X, Y, p))
    assert result["J_squared"] == "0"
    assert Q(result["sum_off_diagonal"]) == Q(1, 2)
    assert Q(result["M11_deficit"])*Q(result["sum_off_diagonal_gain"]) == Q(1, 2)


def test_nonunitary_table_fails_even_when_all_marginals_match():
    p = [[Q(1, 2), Q(1, 2), 0], [0, Q(1, 2), Q(1, 2)], [Q(1, 2), 0, Q(1, 2)]]
    m = {k: sum(X[i]**int(k[0])*Y[j]**int(k[1])*p[i][j]
                for i in range(3) for j in range(3)) for k in KEYS}
    with pytest.raises(ValueError, match="unitary"):
        recover(X, Y, m)
    with pytest.raises(ValueError, match="bistochastic"):
        moments(X, Y, [[0]*3]*3)
    with pytest.raises(ValueError, match="bistochastic"):
        recover(X, Y, {**m, "11": -1})


def test_reject_degeneracies_approximate_values_and_missing_traces():
    m = dict.fromkeys(KEYS, 1)
    with pytest.raises(ValueError, match="distinct ordered"):
        recover((0, 1, 1), Y, m)
    with pytest.raises(ValueError, match="distinct ordered"):
        recover(X, (0, 5, 2), m)
    with pytest.raises(TypeError, match="exact"):
        recover(X, Y, {**m, "12": 0.4})
    del m["22"]
    with pytest.raises(ValueError, match="four"):
        recover(X, Y, m)
