"""Independent spin connection, virtual work and spatial launch tests."""
from fractions import Fraction as Q
import json
from pathlib import Path

import pytest
import sympy as sp

from bhsm.systems.round_stress import audit, axial_flux, launch, neutral_mode, neutral_trace, pressure_identity

SIGMA = (sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -sp.I], [sp.I, 0]]), sp.diag(1, -1))


def _connection(A, C):
    # Koszul formula in the invariant frame, d omega_3=+2 omega_1 wedge omega_2.
    scales = (sp.Integer(A), sp.Integer(A), sp.Integer(C))

    def bracket(i, j, k):
        return -2*sp.LeviCivita(i, j, k)*scales[k]/(scales[i]*scales[j])

    def connection(i, j, k):
        return (bracket(i, j, k)-bracket(j, k, i)+bracket(k, i, j))/2

    return tuple(sum((-connection(i, j, k)*SIGMA[j]*SIGMA[k]/4
                      for j in range(3) for k in range(3)), sp.zeros(2)) for i in range(3))


@pytest.mark.parametrize("A,C", [(1, 1), (2, 3), (3, 1)])
def test_invariant_weyl_spinor_and_flux(A, C):
    covariant = _connection(A, C)
    symbol = sum((-sp.I*op*grad for op, grad in zip(SIGMA, covariant)), sp.zeros(2))
    w, b = Q(1, 3), Q(-1, 5)
    source = neutral_mode(A, C, w, b, Q(3, 5))
    assert symbol == source["p"]*sp.eye(2)
    assert source["curl"] == Q(2*C, A*A)
    X, Y, Z = SIGMA
    t3 = (Z-sp.eye(2))/4
    hyper = -sp.eye(2)-t3
    gauge = (w*t3+b*hyper)/C
    up = sp.diag(1, 0)
    swap = sp.kronecker_product((4*X+3*Z)/5, up)
    alpha = sp.kronecker_product(Z, Z)
    d3 = sp.kronecker_product(sp.eye(2), covariant[2])-sp.I*sp.kronecker_product(gauge, sp.eye(2))
    h = sp.kronecker_product(2*X-Y, sp.eye(2))+sp.kronecker_product(Z, symbol)
    h -= sp.kronecker_product(Z*gauge, Z)
    upper = h.extract([0, 2], [0, 2])
    assert (upper == source["identity_coefficient"]*sp.eye(2)+
            source["Z_coefficient"]*Z+2*X-Y)
    flux = -sp.I*d3/2+(alpha*h+h*alpha)/4
    assert sp.trace(swap*flux) == source["paired_flux"]
    assert axial_flux(C, w, b, "3/5", "-3/5") == 0
    assert axial_flux(C, w, b, "3/5", 0) == source["paired_flux"] != 0


def test_directional_stress_from_symmetric_spinor_bilinear():
    w, b = Q(1, 2), Q(2, 3)
    A, C = 3, 2
    I = sp.eye(2)
    X, _, Z = SIGMA
    alpha = [sp.kronecker_product(Z, op) for op in SIGMA]
    gauge = (w*(Z-I)/4-b*(3*I+Z)/4)/C
    grad = [sp.kronecker_product(I, v)+scale*axis for v, scale, axis in zip(
        _connection(A, C), (sp.Rational(1, 5), sp.Rational(1, 5), -1), alpha)]
    grad[2] -= sp.I*sp.kronecker_product(gauge, I)
    swap = sp.kronecker_product((3*X+4*Z)/5, sp.diag(1, 0))

    def component(i, j):
        op = alpha[i]*grad[j]-grad[j].H*alpha[i]+alpha[j]*grad[i]-grad[i].H*alpha[j]
        return sp.expand(-sp.I*sp.trace(swap*op)/4)

    row = neutral_mode(A, C, w, b, "4/5")
    assert sp.Matrix(3, 3, component) == sp.diag(row["P_perp"], row["P_perp"], row["P_parallel"])


def test_launch_matches_shape_derivative_at_fixed_momentum():
    # Differentiate a Hamiltonian with time-dependent isotropic coefficients,
    # radial mixing and a restoring term. Remove the isotropic round geometry.
    metric = sp.Matrix([[3, -1, 0], [-1, 4, 1], [0, 1, 5]])
    weak, hyper = sp.Matrix([1, -2, 0]), sp.Matrix([0, 0, 2])
    R, z = sp.Integer(3), sp.Rational(2, 3)
    rate = -(weak+3*hyper)*z/(2*R)
    t, h = sp.symbols("t h")
    K = (1+7*t)*metric*sp.exp(-2*h)
    position = metric.inv()*rate*t*t/2
    momentum = rate*t
    energy = (momentum.T*K.inv()*momentum)[0]/2
    energy -= rate.dot(position)*sp.exp(-h)
    energy += position.dot(position)*sp.exp(3*h)
    shape = -energy.diff(h).subs(h, 0)
    answer = launch([[int(v) for v in row] for row in metric.tolist()],
                    [1, -2, 0], [0, 0, 2], "2/3", 3)
    assert sp.simplify(shape.diff(t, 2).subs(t, 0)/2) == answer["parallel_minus_perp_t2"] < 0
    assert sp.simplify(energy.subs(h, 0).diff(t, 2).subs(t, 0)) == 0


def test_full_time_pressure_identity_by_canonical_equations():
    t, s, x, y, px, py = sp.symbols("t s x y px py")
    u, mom = sp.Matrix([x, y]), sp.Matrix([px, py])
    k0 = sp.Matrix([[2+t, 1], [1, 3+t*t]])
    ke = (mom.T*k0.inv()*mom)[0]*sp.exp(2*s)/2
    magnetic = ((x-y)**2+y*y)*sp.exp(2*s)
    gradient = (x*x+(2*x+y)**2)*sp.exp(-2*s)
    interaction = t*(x-5*y)*sp.exp(-s)
    h = ke+magnetic+gradient+interaction
    rate = mom.dot(sp.Matrix([h.diff(a) for a in mom]))-u.dot(sp.Matrix([h.diff(a) for a in u]))
    pressure = -h.diff(s)
    assert sp.expand(pressure+rate+4*magnetic) == 0
    point = {t: 3, s: 0, x: -1, y: 2, px: -4, py: 1}
    values = [Q(term.subs(point)) for term in (ke, magnetic, gradient, interaction)]
    assert pressure_identity(*values) == (pressure.subs(point), rate.subs(point))
    with pytest.raises(ValueError):
        pressure_identity(1, -1, 0, 0)


def test_change_of_radial_coordinates_and_helicity_balance():
    base = launch(((6, 0), (0, 10)), (1, 0), (0, 1), 1, 1)
    # w=2u+v, b=u-v.
    shifted = launch(((34, 2), (2, 16)), (2, 1), (1, -1), 1, 1)
    assert base == shifted
    assert neutral_trace() == (6, 0, 10)
    assert base["weak_acceleration"]/base["hypercharge_acceleration"] == Q(5, 9)
    assert base["parallel_minus_perp_t2"] == Q(-2, 5)
    assert base["interaction_energy_t2"]+base["electric_energy_t2"] == 0
    assert launch(((1,),), (1,), (1,), 0, 1)["parallel_minus_perp_t2"] == 0
    assert launch(((1,),), (-3,), (1,), 1, 1)["parallel_minus_perp_t2"] == 0


@pytest.mark.parametrize("metric", [((0, 0), (0, 1)), ((1, 1), (1, 1)), ((2, 0), (1, 2)),
                                    ((1, 2), (2, 1)), ((1,),), ((1., 0), (0, 1))])
def test_reject_unjustified_metric(metric):
    with pytest.raises(ValueError):
        launch(metric, (1, 0), (0, 1), 1, 1)


def test_guard_against_promoting_the_frozen_trace():
    path = Path(__file__).resolve().parents[1]/"artifacts/action_extension/BHSM_AE3_C2_PHOTON_SYMBOL_AUDIT.json"
    photon = json.loads(path.read_bytes())
    result = audit(photon)
    assert result["two_radial_modes_control"]["parallel_minus_perp_t2"] == "-6/25"
    assert result["photon"]["kinetic_normalization_supplied"] is False
    photon["claim_boundary"]["physical_photon_pole_derived"] = True
    with pytest.raises(ValueError):
        audit(photon)
    photon["claim_boundary"]["physical_photon_pole_derived"] = False
    photon["reference_Maxwell_shell_witness"]["N_on_reference_Maxwell_shell"] = 0
    with pytest.raises(ValueError):
        audit(photon)
