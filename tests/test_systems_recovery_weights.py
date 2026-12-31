"""Full launch vectors, including amplitudes outside the projected doublets."""
from copy import deepcopy
import json
from pathlib import Path

import numpy as np
from numpy.polynomial import Polynomial
import pytest

from bhsm.systems import recovery_weights as rw
from bhsm.systems.parent_excited import rest, SPIN


def records():
    root = Path(__file__).resolve().parents[1]/"artifacts/systems"
    return [json.loads((root/(name+".json")).read_bytes()) for name in
            ("restoration", "induction", "parent_response", "finite_surface", "baseline")]


@pytest.mark.parametrize("s,bend", [(0., 0.), (-.3, .035), (.43, -.04)])
def test_acceleration_by_applying_hamiltonian_to_each_mode(s, bend):
    # Nonconstant synthetic conformal factors amplify all metric terms.
    mu = .34
    angle = np.arange(1, 25)*np.pi/25
    t = np.cos(angle)
    weights = 2*np.sin(angle)**2/25
    a = Polynomial([1., 0., bend])
    nu = -.07*a**3
    F, G = a.integ(), (a*a).integ()
    axes = np.vstack((np.eye(3), -np.eye(3)))
    identity = np.eye(2)
    X, _, Z = SPIN
    alpha = [rest(k, mu) for k in (1.5, 2.5)]
    mix = np.sqrt([(1+s)/2, (1-s)/2])
    v = (alpha[0]@alpha[1])*np.sqrt(1-s*s)/(24*np.pi**2)
    projected = np.zeros((2, 4, 2), dtype=complex)
    second = np.zeros(2)
    for z, weight in zip(t, weights):
        for axis in axes:
            # The negative-frame gradient and the vector part of T are
            # related by an axial reflection with trace one.
            direction = np.sqrt(1-z*z)*axis
            texture = z*identity+1j*np.einsum("i,ijk->jk", direction, SPIN)
            grad = np.einsum("i,ijk->jk", direction*[1, 1, -1], SPIN)
            maps = [np.kron(identity, mat) for mat in (identity, texture)]
            initial, acted = [], []
            for i, k in enumerate((1.5, 2.5)):
                leg = mix[i]*maps[i]@np.kron(alpha[i][:, None], identity)
                mass = (nu(z)-k*a(z))*X+mu*Z+16*v/15*F(z)*identity
                H = np.kron(mass, identity)-.5j*a.deriv()(z)*np.kron(X, grad)
                initial.append(leg)
                acted.append(H@leg)
            change = -(2*v/15*a(z)**2+a(z)*nu.deriv()(z))*np.kron(identity, grad)
            for i in (0, 1):
                projected[i] += weight/6*maps[i].conj().T@sum(acted)
                second[i] += weight/6*(-np.vdot(acted[i], sum(acted))
                    -1j*np.vdot(initial[i], change@sum(initial))).real
    second += np.sum(abs(projected)**2, axis=(1, 2))
    direct = (1-s)*second[0]-(1+s)*second[1]

    def cov(x, y):
        return weights@(x*y)-(weights@x)*(weights@y)

    expected = rw.acceleration(mu, s, weights@a(t), cov(a(t), a(t)), cov(a(t), nu(t)),
                               weights@(t*F(t)), weights@(t*G(t)), cov(t*F(t), 2*nu(t)-4*a(t)))
    assert direct == pytest.approx(expected, abs=2e-14)


def test_round_derivative_and_continuum_sign():
    args = records()
    result = rw.audit(*args)
    mu = float(args[1]["mu0"])
    h = 6.e-5
    slope = (rw.acceleration(mu, h)-rw.acceleration(mu, -h))/(2*h)
    assert slope == pytest.approx(float(result["round_derivative_at_equal_weights"]), abs=1e-12)
    assert slope < -4.e-6
    assert -.0026 < rw.acceleration(mu, 0.) < -.0025
    assert not result["physical_prediction"] and not result["return_established"]
    changed = deepcopy(args)
    changed[1]["mu0"] = "0"
    with pytest.raises(ValueError):
        rw.audit(*changed)
