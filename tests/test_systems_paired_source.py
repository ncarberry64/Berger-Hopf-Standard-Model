"""Closed-slice compensation, phase sensitivity and inverse tests without mass data."""
from fractions import Fraction as Q

import pytest
import sympy as sp

from bhsm.systems.paired_source import audit, invert, mixed, pair, reinstate
from bhsm.systems.slice_stress import evolve

Z = (0, 0, 0)


def test_one_occupation_swap_on_a_common_spinor():
    # A normalized occupied spinor and its orthogonal complement. The CAR
    # covariance uses the opposite projector in each state.
    plus = sp.Matrix([2, 1+sp.I])
    minus = sp.Matrix([-1+sp.I, 2])
    u, v = [(s*s.H/6).expand() for s in (plus, minus)]
    assert u+v == sp.eye(2) and (u*v).expand() == sp.zeros(2)
    for occupation in (u, v):
        c = sp.eye(2)-occupation
        assert (c*c).expand() == c and c.trace() == occupation.trace() == 1
    x, y, z = sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -sp.I], [sp.I, 0]]), sp.diag(1, -1)
    state = tuple(Q(sp.simplify((u*a).trace())) for a in (x, y, z))
    result = pair(5, 3, state, 0, 0, Z)
    for name, op in (("energy", 5*x+3*z), ("trace", 3*z), ("current", -z),
                     ("slope", -10*y), ("charge", -sp.eye(2)), ("flux", 2*sp.eye(2))):
        assert sp.simplify(((u-v)*op).trace()) == result[name]
    assert result["flux"] == result["charge"] == 0
    assert result["current"] != 0 and result["energy"] > 0


def test_both_tangents_recovered_without_supplying_mass_or_radius():
    state = (Q(2, 3), Q(1, 3), Q(2, 3))
    tangent = (Q(-1, 3), Q(2, 3), 0)
    args = (Q(13, 7), Q(8, 3), state, Q(2, 5), Q(-1, 4), tangent)
    row = pair(*args)
    limited = {prefix+key: row[prefix+key] for key in ("energy", "trace", "current", "slope")
               for prefix in ("", "d_")}
    assert reinstate(limited) == args
    assert invert(limited)["d_log_radius"] == Q(3, 32)
    assert row["d_current"] == 0 and row["V_d_current_density"] != 0
    assert row["d_charge"] == row["d_flux"] == 0
    assert row["d_field_source"] == -row["field_source"]*args[4]/args[1]


def test_exchange_identity_and_time_dependent_mass():
    m, p, speed, h = 4, 3, Q(5, 2), Q(1, 4)
    b = (Q(2, 3), Q(2, 3), Q(1, 3))
    x, y, z = b
    db = (-2*p*y, 2*(p*x-m*z), 2*m*y)
    row = pair(m, p, b, speed, -h*p, db)
    assert row["d_energy"]+h*row["trace"] == speed*row["mass_source"]
    assert row["d_trace"]+h*row["trace"] == -p*row["slope"]
    assert row["slope"] == row["d_current"]
    assert row["d_energy"] == 2*evolve(m, p, b, speed, h)["d_energy"]
    obs = [row[k] for k in ("energy", "trace", "current", "slope", "d_slope")]
    assert mixed(*obs, speed/m)["mass_squared"] == m*m
    reduced = mixed(*(v/3 for v in obs), speed/m)
    assert reduced["bloch_norm_squared"] == Q(1, 9)
    assert reduced["mass_squared"] == m*m
    with pytest.raises(ValueError, match="positivity"):
        mixed(*(2*v for v in obs), speed/m)


def test_false_purity_and_instantaneous_ambiguity():
    report = audit()
    assert report["inferred_mass_squared"] == ["25", "625/16"]
    assert report["proper_current_slopes"] == ["0", "-9"]
    control = report["dilution_control"]
    assert control["mass_squared"] == "100" and control["apparent_mass_squared_if_pure"] == "75/7"
    assert control["bloch_norm_squared"] == "1/4"


def test_unidentifiable_configurations():
    for state in ((0, 1, 0), (0, 0, 1)):
        with pytest.raises(ValueError):
            invert(pair(2, 3, state, 0, 0, Z))
    for state, tangent in [((0, 0, 1), (0, 0, 1)), ((0, 0, Q(1, 2)), Z)]:
        with pytest.raises(ValueError):
            pair(2, 3, state, 0, 0, tangent)
    with pytest.raises(ValueError, match="sector"):
        pair(2, -3, (0, 1, 0), 0, 0, Z)
    with pytest.raises(ValueError, match="zero current"):
        mixed(5, 0, 0, 2, 2, 0)
