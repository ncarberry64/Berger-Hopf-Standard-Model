"""Independent checks for the charged trace and moving bulk work identities."""
import json
from pathlib import Path

import pytest
from sympy import Matrix, Rational as Q, diff, simplify, symbols

from bhsm.systems.passage_energy import Galerkin, Wall, audit, control


def test_nonzero_work_terms_and_frozen_projection():
    record = json.loads((Path(__file__).resolve().parents[1]
                         /"artifacts/systems/transitions.json").read_bytes())
    summary = audit(record)["control"]
    w = {k: Q(v) for k, v in summary["work"].items()}
    assert w["proper_geometry_work"] > w["proper_change"] > 0 > w["proper_current_work"]
    assert w["conformal_into_bulk"] < 0
    assert w["proper_change"] == w["proper_geometry_work"]+w["proper_current_work"]
    assert summary["frozen_projection_identity_checks"] == 3
    assert summary["bulk_trace_and_proper_residuals"] == [0]*3


def test_hamiltonian_partials_include_current_and_metric():
    p, pi, alpha, m, u, j, k, b = symbols("P pi alpha m J0 j K B", real=True)
    v = (pi-j/m)/(b/alpha+1/(3*m))
    phi = (u-p)/m
    x = -(j+v/3)/m
    bulk = (k*p**2+b*v**2)/(2*alpha)
    field = bulk+m*(phi**2+3*x*x)/2
    ham = ((pi-j/m)**2/(2*(b/alpha+1/(3*m))) + k*p*p/(2*alpha)
           + ((u-p)**2-3*j*j)/(2*m))
    assert simplify(ham-field-3*j*x) == 0
    for variable, target in (
        (pi, v), (p, k*p/alpha-phi), (u, phi), (j, 3*x),
        (alpha, (b*v*v-k*p*p)/(2*alpha**2)), (m, (3*x*x-phi**2)/2),
    ):
        assert simplify(diff(ham, variable)-target) == 0


def test_static_no_source_and_time_reverse():
    model, wall = control(), Wall(2, 3, 7, 0, 0)
    p, v, dt = Matrix([-1, 2]), Matrix([0, 1]), Q(2, 7)
    initial = model.endpoint(p, v, wall)
    second = model.advance(initial, wall, dt)
    result = model.balance(initial, second, dt)
    assert result["proper_change"] == result["proper_current_work"] == 0
    assert second["energy"] == initial["energy"] and second["bulk"] != initial["bulk"]
    reverse = model.advance(model.endpoint(second["q"], -second["v"], wall), wall, dt)
    assert reverse["q"] == p and reverse["v"] == -v


def test_shifted_energy_bound_is_an_exact_rearrangement():
    x, phi, m, j, dx, dm, dj, drho = symbols("x phi m j dx dm dj drho", real=True)
    y = x+j/m
    field_rate = dm*(x*x-phi*phi)/2+phi*drho-j*dx
    adjustment = j*x+j*j/(2*m)
    rate = sum(diff(adjustment, k)*dk for k, dk in ((j, dj), (m, dm), (x, dx)))
    target = dm*(y**2-phi**2)/2+phi*drho+y*(dj-dm*j/m)
    assert simplify(field_rate+rate-target) == 0


def test_moving_reversal_with_signed_spatial_source():
    model = Galerkin(Matrix([[2]]), Matrix([[7]]), Matrix([[1]]))
    w1, w2 = Wall(1, 2, 5, 1, 2), Wall(2, 9, 10, -1, 4)
    initial = model.endpoint(Matrix([2]), Matrix([1]), w1)
    final = model.advance(initial, w2, Q(1, 4))
    def reverse(state):
        w = state["wall"]
        return model.endpoint(state["q"], -state["v"], Wall(w.radius, w.alpha, w.m, w.charge, -w.j))
    f = model.balance(initial, final, Q(1, 4))
    r = model.balance(reverse(final), reverse(initial), Q(1, 4))
    assert all(f[k] == -r[k] for k in f)


def test_grounded_coordinates_and_wrong_trace():
    with pytest.raises(ValueError):
        Wall(1, 0, 3, 2, 1)
    with pytest.raises(ValueError):
        Galerkin(Matrix([[-1]]), Matrix([[3]]), Matrix([[1]]))
    model = control()
    wall = Wall(1, 2, 3, 0, 0)
    initial = model.endpoint(Matrix([1, 0]), Matrix([0, 0]), wall)
    final = model.advance(initial, wall, Q(1, 5))
    with pytest.raises(ValueError, match="canonical"):
        model.balance(initial, final, Q(1, 4))
    with pytest.raises(ValueError, match="trace flux"):
        model.balance(initial, dict(final, surface=final["surface"]+1), Q(1, 5))
