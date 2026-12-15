"""Independent Hilbert-tensor checks for finite round-slice modes."""
from fractions import Fraction as Q
import json
from pathlib import Path

import pytest
import sympy as sp

from bhsm.systems import slice_stress as source

X = sp.Matrix([[0, 1], [1, 0]])
Y = sp.Matrix([[0, -sp.I], [sp.I, 0]])
Z = sp.diag(1, -1)
K = (X, Y, Z)
ID = sp.eye(2)
ZERO = (0, 0, 0)
tensor = sp.kronecker_product


def occupation(vec):
    return (ID + sum((v*a for v, a in zip(vec, K)), sp.zeros(2)))/2


@pytest.mark.parametrize("p", [3, -3])
@pytest.mark.parametrize("spin", [(0, 1, 0), (Q(3, 5), 0, Q(-4, 5))])
def test_tetrad_dirac_tensor_with_expansion(p, spin):
    # (+---), unit-normalized volume factor removed. Include the extrinsic
    # connection and spinor dilution rather than setting the radius rate to zero.
    h = sp.Rational(2, 7)
    rho = (Q(1, 3), Q(1, 4), Q(-1, 2))
    state = tensor(occupation(rho), occupation(spin))
    alpha = [tensor(Z, a) for a in K]
    beta = tensor(X, ID)
    t = -3*h*sp.eye(4)/2-sp.I*tensor(4*X+p*Z, ID)
    spatial = [sp.I*p*tensor(ID, a)/3+h*b/2 for a, b in zip(K, alpha)]
    dirac = sp.I*(t+sum((a*d for a, d in zip(alpha, spatial)), sp.zeros(4)))
    assert dirac.applyfunc(sp.expand) == 4*beta
    derivatives = [t]+[-d for d in spatial]
    operators = [sp.eye(4)]+alpha

    def unsym(i, j):
        a, b = operators[i], derivatives[j]
        return sp.I*sp.trace(state*(a*b-b.H*a))/4

    result = sp.Matrix(4, 4, lambda i, j: sp.expand(unsym(i, j)+unsym(j, i)))
    projected = source.stress(4, p, rho, 0, 0, ZERO)
    assert result[0, 0] == projected["energy"]
    assert result[1:, 1:] == projected["trace"]*sp.eye(3)/3
    assert result[1:, 0] == projected["flux"]*sp.Matrix(spin)
    assert result == result.T


@pytest.mark.parametrize("s", [-1, 1])
def test_killing_momentum_sign_and_normalization(s):
    axis = (Q(3, 5), 0, Q(4, 5))
    state = occupation(axis)
    generator = sp.zeros(2)
    for i in range(3):
        generator += axis[i]*sp.I*s*K[i]/2
        for j in range(3):
            nabla = sum(s*sp.LeviCivita(i, j, k)*axis[k] for k in range(3))
            generator += nabla*K[i]*K[j]/4
    # Unit radius angle generator -i L_K, compared with the Hilbert charge.
    test = source.stress(2, s*Q(3, 2), ZERO, 0, 0, ZERO)
    assert -sp.I*generator*state == test["flux"]*state == s*state
    assert -sp.I*generator*(ID-state) == -s*(ID-state)


def test_moving_measure_and_two_sided_state_tangent():
    t = sp.Symbol("t", real=True)
    m, r = 4+2*t, (1+t)/2
    p = -3/(2*r)
    # Choose a varying phase on the entire pure-state sphere.
    x, y, z = 2*t/(1+t*t), (1-t*t)/(1+t*t), 0
    h = m*X+p*Z
    occ = occupation((x, y, z))
    energy = sp.trace(h*occ)
    trace = sp.trace(p*Z*occ)
    result = source.stress(4, -3, (0, 1, 0), 2, 3, (2, 0, 0))
    for name, obs in [("energy", energy), ("trace", trace), ("mass_source", x),
                      ("flux", -1/r)]:
        assert result[name] == obs.subs(t, 0)
        assert result["d_"+name] == obs.diff(t).subs(t, 0)
        assert (obs/r**3).diff(t).subs(t, 0)/8 == result["d_"+name]-3*result[name]


def test_phase_recovery_and_nonstationary_scalar_work():
    rho = (Q(3, 5), Q(4, 5), 0)
    for p in (3, -3):
        data = source.evolve(4, p, rho, 7, Q(2, 5))
        assert source.recover(4, p, Q(2, 5), data["energy"], data["trace"], data["d_trace"]) == rho
    # Direct derivative of the canonical scalar kinetic + potential terms.
    volume, h, w, slope, potential = 7, Q(2, 5), Q(-2, 3), 11, 13
    acceleration = -3*h*w-slope-2*rho[0]/volume
    a = volume*(acceleration+3*h*w+slope)
    result = source.scalar_exchange(2, 2, w, 3, rho, h, a)
    rate = 3*h*volume*(w*w/2+potential)+volume*w*(acceleration+slope)
    trace = 3*volume*(w*w/2-potential)
    assert rate+h*trace == result["scalar_work"] == -result["lepton_work"] != 0
    assert result["equation_residual"] == result["total_balance_residual"] == 0
    assert source.scalar_exchange(2, 2, w, 3, rho, h, 0)["total_balance_residual"] != 0
    wrong = source.scalar_exchange(2, 2, 0, 3, rho, h, 0)
    assert wrong["total_balance_residual"] == 0 and wrong["equation_residual"] != 0


def test_saved_contrast_sign_pressure_and_bad_replay():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/baseline.json"
    kernel = json.loads(path.read_bytes())["results"]["family"]["kernel"]
    saved = source.audit(kernel)["saved_contrast"]
    difference = ((ID-X)/2)-((ID+X)/2)
    for weight, value in zip(kernel["inputs"]["Y"], saved["delta_energy_over_2sqrt2_d_v"]):
        h = Q(weight)*X+3*Z
        dd = -h*h*difference+2*h*difference*h-difference*h*h
        # Sum both signs per degeneracy index and divide by the stated scales.
        assert 2*sp.trace(h*difference)/4 == Q(value) < 0
        assert 2*sp.trace(3*Z*dd)/(4*4*9) == Q(value)
    kernel["outputs"]["two_mode_rows"]["family_diagonal"][0] = "0"
    with pytest.raises(ValueError, match="kernel"):
        source.audit(kernel)


def test_reject_incompatible_states():
    with pytest.raises(ValueError, match="tangent"):
        source.stress(4, 3, (1, 0, 0), 0, 0, (1, 0, 0))
    with pytest.raises(ValueError, match="occupation"):
        source.stress(4, 3, (1, 1, 0), 0, 0, ZERO)
    with pytest.raises(ValueError, match="trace-one"):
        source.recover(4, 3, 0, 4, 0, 1)
    with pytest.raises(ValueError, match="singular"):
        source.recover(4, 0, 0, 1, 0, 0)
