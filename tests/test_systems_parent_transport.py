"""Independent checks on the full spatial continuation and location estimates."""
from fractions import Fraction as Q
import json
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

from bhsm.systems.parent_transport import audit, upper


def records():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"
    return [json.loads((folder/(key+".json")).read_bytes())
            for key in ("finite_surface", "flow_support", "knot_response")]


def test_independent_picard_bounds_cover_closed_solution():
    controls = records()[0]["results"]["transport"]
    with mp.workdps(110):
        for row in [controls["saved_launch"], controls["phase_offset"]]:
            t = row["conformal_duration"]
            p, q, r = map(Q, row["comparison_coefficients"])
            high = upper(t, p, q, r)
            a, b, c, bound = (mp.mpf(x.numerator)/x.denominator for x in (p, q, r, high))
            k = mp.sqrt(b*b/4+c)
            expected = a*mp.exp(t*b/2)*mp.sinh(t*k)/k
            assert 0 < bound-expected < mp.mpf("1e-14")


def test_left_invariant_scalar_and_vector_blocks():
    # Tensor powers of the quaternionic representation include all polynomial
    # bands through the chosen order, retaining multiplicities and trace parts.
    x, y, z = np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
    algebra = [np.kron(np.eye(2), -1j*v) for v in (x, y, z)]
    generators = [np.zeros((1, 1)) for _ in algebra]
    for n in range(4):
        a, b, c = generators
        eye = np.eye(4**n)
        lap = -sum(g@g for g in generators)
        grad = np.vstack(generators)
        curl = np.block([[-2*eye, -c, b], [c, -2*eye, -a], [-b, a, -2*eye]])
        np.testing.assert_allclose(curl@grad, 0, atol=1.e-12)
        casimir = np.kron(np.eye(3), lap)
        np.testing.assert_allclose(curl@casimir, casimir@curl, atol=1.e-12)
        assert max(np.linalg.eigvalsh(lap)) == pytest.approx(n*(n+2))
        waves = abs(np.linalg.eigvalsh(curl))
        assert min(waves[waves > 1.e-8]) > 2-1.e-10
        generators = [np.kron(g, np.eye(4))+np.kron(eye, base)
                      for g, base in zip(generators, algebra, strict=True)]


def test_angular_density_and_longitudinal_energy_from_unprojected_slip():
    # Direct Gauss integral using a four-dimensional spherical product rule.
    y = np.vstack([np.eye(4), -np.eye(4)])
    C, Z = y[:, 0], y[:, 3]
    mu = float(records()[0]["results"]["screened"]["mu0"])
    d = -mu/(2*np.hypot(1.5, mu))
    p = (1+d)/2
    z = -.8*mu
    a = np.sqrt((1+z)/2)*np.exp(.4j)
    b = np.sqrt((1-z)/2)*np.exp(.3j)
    first = np.array([[a, b.conjugate()], [b, a.conjugate()]])*np.sqrt([p, 1-p])
    second = np.array([first[1].conj(), -first[0].conj()])

    def density(leg, h):
        return np.sum(abs(leg)**2)+2*((C-1j*h*Z)*(leg[:, 0].conj()@leg[:, 1])).real

    for angle in (1.e-4, 1.e-6):
        rho = density(first, 1)-density(second*[1, np.exp(1j*angle)], -1)
        amp = 2*np.sqrt((1-d*d)*(1-z*z))*np.sin(angle/2)
        np.testing.assert_allclose(np.mean(rho*rho), amp**2/4, rtol=1.e-8)
        phi = rho/(96*np.pi**2)
        energy = np.mean(phi*rho)/2
        assert .00009 < energy/angle**2 < 1/7200


def test_preimage_bound_for_perturbed_columns():
    rng = np.random.default_rng(183)
    data = records()[0]["results"]["screened"]
    mu, d = float(data["mu0"]), float(data["d"])
    for z in (-.414*mu, -.92*mu):
        t = np.linspace(0, 2*mu, 1024)
        p = (1+d)/2
        a, b = np.sqrt([(1+z)/2, (1-z)/2])
        U = np.array([np.sqrt(p)*a-np.sqrt(1-p)*b*np.cos(t), np.sqrt(1-p)*b*np.sin(t)])
        W = np.array([np.sqrt(p)*b-np.sqrt(1-p)*a*np.cos(t), np.sqrt(1-p)*a*np.sin(t)])
        F = np.sum(U*U+W*W, axis=0)
        np.testing.assert_allclose(2*np.sum(U*W, axis=0),
                                   (F-z*z)/np.sqrt(1-z*z), atol=1.e-15)
        noise = rng.normal(size=(4, len(t)))+1j*rng.normal(size=(4, len(t)))
        noise *= 8.e-6/np.linalg.norm(noise, axis=0)
        u, w = U+noise[:2], W+noise[2:]
        mask = np.sum((w.conj()*u).real, axis=0) <= 0
        assert mask.any() and t[mask].max() < 1.4*mu
        assert np.max(np.sum(abs(w[:, mask])**2+abs(u[:, mask])**2, axis=0)) < mu**2


def test_review_checks_provenance_and_budgets():
    finite, flow, knot = records()
    obj = audit(finite, flow, knot)
    assert not obj["physical_prediction"]
    assert obj["location"]["absolute_covariant_degree_in_region_above"] == "0.49999"
    finite["results"]["transport"]["phase_offset"]["comparison_coefficients"][0] = "0"
    with pytest.raises(ValueError, match="changed constants"):
        audit(finite, flow, knot)
