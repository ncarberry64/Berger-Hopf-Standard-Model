"""Independent CAR, neutral-doublet, propagation and family tests."""

from fractions import Fraction as Q
import json

import pytest
import sympy as s

from bhsm.systems.charged import response
from bhsm.interface.ae31_c2_intrinsic_m4_lepton_action import charged_lepton_yukawa_operator


I = s.eye(2)
X = s.Matrix([[0, 1], [1, 0]])
Y = s.Matrix([[0, -s.I], [s.I, 0]])
Z = s.diag(1, -1)
WEIGHTS = ("1/6", "1/12", "1/60")  # exact test coordinates only


def test_action_inputs_and_json_replay():
    weights = charged_lepton_yukawa_operator()["eigenvalues_heavy_middle_light"]
    result = response(weights)
    assert json.dumps(response(weights), sort_keys=True) == json.dumps(result, sort_keys=True)
    assert result["status"] == "conditional" and not result["physical_prediction"]
    assert result["blocked"] and result["physical_poles"] is None
    assert result["physical_F2"] is result["physical_anomaly"] is None
    assert result["outputs"]["relative_rank"] == 2
    expected = list(map(lambda x: str(Q(str(x))), weights))
    assert result["outputs"]["scalar_filter_rows"]["family_diagonal"] == expected


@pytest.mark.parametrize("bad", [(1, 2, 3), (3, 3, 2), (3, 2, 0), (1, 2),
                                 [1, True, 0], "321", {1, 2, 3}])
def test_reject_unusable_family_data(bad):
    with pytest.raises((ValueError, TypeError)):
        response(bad)


def test_car_sign_and_scalar_state_cancellation():
    """Use ordinary Fock creation matrices, independent of the covariance formula."""
    destroy = s.Matrix([[0, 1], [0, 0]])
    a = [s.kronecker_product(destroy, I), s.kronecker_product(Z, destroy)]
    vacuum = s.eye(4)[:, 0]
    states = [(a[0].H - sign*a[1].H)*vacuum/s.sqrt(2) for sign in (1, -1)]
    # +X in the positive covariance is -X in the occupied spinor.
    def difference(op):
        return ((states[0].H * op * states[0])[0] - (states[1].H * op * states[1])[0])

    greater = s.Matrix(2, 2, lambda i, j: difference(a[i]*a[j].H))
    lesser = s.Matrix(2, 2, lambda i, j: difference(a[j].H*a[i]))
    assert greater == X and lesser == -X
    even, causal = s.symbols("even causal", real=True)
    u = s.Matrix(2, 2, s.symbols("u0:4"))
    force = -s.I*((even-s.I*causal/2)*u*greater + (even+s.I*causal/2)*u*lesser)
    assert (force + causal*u*X).expand() == s.zeros(2)


def test_potential_and_charged_partner():
    h, b, v, nu, lam = s.symbols("h b v nu lam", real=True)
    potential = lam*((v+h)**2/2+b**2/2-nu**2)**2
    hessian = s.hessian(potential, (h, b)).subs({h: 0, b: 0})
    assert hessian[0, 1] == 0
    assert s.expand(hessian[0, 0]-hessian[1, 1]) == 2*lam*v**2
    # Basis (charged L, charged R, neutrino L). The charged scalar returns
    # through the neutrino only, whose covariance is unchanged.
    delta = s.diag(s.Matrix(2, 2, s.symbols("d:4")), 0)
    for phase in (1, s.I):
        vertex = s.Matrix([[0, 0, 0], [0, 0, phase], [0, s.conjugate(phase), 0]])
        assert (vertex*delta*vertex)[:2, :2] == s.zeros(2)


def test_moving_mode_third_jet_before_and_after_energy_projection():
    """Keep the common geometry jets and arbitrary internal momentum explicit."""
    p, q, m, dp, dm, E = s.symbols("p q m dp dm E", real=True)
    c2, c3, mh2, mb2 = s.symbols("c2 c3 mh2 mb2", real=True)
    internal = q*Z + m*X
    state = [X, -s.I*internal*X, -(internal**2+s.I*(dp*Z+dm*X))*X/2]
    kernel = [s.zeros(2) for _ in range(4)]
    for vertex, mass_sq in ((X, mh2), (-Y, mb2)):
        for i, scalar in enumerate([1, c2, c3-mass_sq/6], 1):
            for j in range(4-i):
                kernel[i+j] -= scalar*vertex*state[j]*vertex
    assert kernel[1] == s.zeros(2)
    assert kernel[2].expand() == 2*s.I*m*I
    expected = (mh2-mb2)/6*X+s.I*(dm+2*c2*m)*I
    assert (kernel[3]-expected).expand() == s.zeros(2)

    # The normalized positive energy spinor is represented by a unit-trace
    # rank-one projector on either signed exterior channel.
    coeffs = response(WEIGHTS)["outputs"]["kernel"]
    for sign in (-1, 1):
        projection = (I+(sign*p*Z+m*X)/E)/2
        raw = (E/m*s.trace(projection*(kernel[3]+s.I*E*kernel[2]))).expand()
        assert s.re(raw) == (mh2-mb2)*s.Rational(coeffs["mass_splitting_per_delay_cubed"]) + (
            coeffs["phase_per_energy_squared"]*E**2)
    assert coeffs["opposite_neutral_linear_terms"] == [-1, 1]
    assert coeffs["imaginary_identity_per_mass_delay_squared"] == 2


def test_exact_modes_time_window_and_ratio_rows():
    out = response(WEIGHTS)["outputs"]
    tau = s.Symbol("tau")
    moment = s.integrate(tau**3, (tau, s.Rational(1, 2), 1))
    assert s.Rational(out["kernel"]["window_third_moment"]) == moment
    # Check filters against the unreduced expressions at several independent
    # symbolic scales, with no selected radius, v, lambda or measured masses.
    v, inv_r, lam = s.symbols("v inv_r lambda", positive=True)
    basis = (lam*v**2/3, v**2, inv_r**2)
    for j, entries in enumerate(out["coefficients_per_K_by_family_then_mode"]):
        y = s.Rational(WEIGHTS[j])
        energies = [y**2*v**2/2 + (n+s.Rational(3, 2))**2*inv_r**2 for n in (0, 1)]
        a, b = [sum(s.Rational(x)*e for x, e in zip(row, basis)) for row in entries]
        assert s.expand(a - y*(basis[0] - 2*energies[0])) == 0
        assert s.expand(b - y*(basis[0] - 2*energies[1])) == 0
        assert s.cancel((b-a)/(8*inv_r**2)) == -y
        assert s.cancel((energies[1]*a-energies[0]*b)/(energies[1]-energies[0])) == y*basis[0]

    for key in ("two_mode_rows", "scalar_filter_rows"):
        rows = out[key]
        diag = s.diag(*map(s.Rational, rows["family_diagonal"]))
        direct = s.Matrix([[0, 1, -1], [-1, 1, 0], [8, -9, 1]])*diag
        assert direct == s.Matrix([list(map(s.Rational, rows[k])) for k in ("t", "u", "R")])
        assert direct.rank() == 2
        assert direct[:2, 1:].det() == s.Rational(rows["mu_e_minor"]) > 0
