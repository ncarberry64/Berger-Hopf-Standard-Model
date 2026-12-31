"""Static trace, angular Fourier extraction and dimensional conventions for Berger sensitivity."""
from math import pi

import numpy as np
import pytest

from bhsm.systems import deformation, deformation_fields as df, shape_trace as st
from scripts.bhsm_berger_hopf import inputs


@pytest.fixture(scope="module")
def sample():
    data = inputs()
    shape = float(data["baseline"]["results"]["family"]["shape"])
    fine = data["deformation"]["results"]["scan"][-1]
    return (*deformation.resume(data, fine), shape, fine)


def test_stationary_mass_and_curvature(sample):
    run, sol, third, shape, fine = sample
    result = st.audit(run, sol, third, shape)
    left, right = result["trace0_before_subtraction"]
    assert left > 0 > right
    np.testing.assert_allclose(left, -right, atol=1.e-18)
    assert result["trace0"] > 0 > result["trace2"]
    assert result["dlog_shape_H0"] < 0 < result["dlog_shape_H2"]
    assert max(result["checks"].values()) < 1.e-9
    np.testing.assert_allclose(result["cubic_scale_dipole"], fine["dipole"], rtol=0., atol=1.e-13)
    assert len(result["sectors"]) == 8
    assert not result["physical_prediction"] and not result["dynamical_shape_derived"]


def test_spectral_derivatives_of_both_mass_conventions(sample):
    shape = sample[3]
    slopes = st.log_slopes(shape)
    for family, (k, j) in zip(("tau", "mu", "e"), ((0, 0), (5, 2), (9, 3)), strict=True):
        def logarithms(t):
            a = shape*np.exp(t)
            cost = a*a*(k-2*j)**2+2*((2*j+1)*k-2*j*j)
            yukawa = np.log(16*np.sqrt(2*pi)/3969)-cost/(4*pi)
            vacuum = np.log(2*np.sqrt(2))-4*pi*pi-(a-1)/(4*pi*pi)
            return np.array([yukawa+vacuum, yukawa])
        eps = 1.e-5
        numerical = (logarithms(eps)-logarithms(-eps))/(2*eps)
        values = slopes[family]
        np.testing.assert_allclose(numerical, [values["tree_at_fixed_energy_unit"], values["fixed_v"]],
                                   atol=1.e-9, rtol=0.)
        assert values["fixed_v"] == values["fixed_tau_R"]
    assert slopes["tau"]["fixed_v"] == 0.
    assert slopes["tau"]["tree_at_fixed_energy_unit"] < 0.


def _direct(run, sol, third, positions):
    """Form physical fields before multiplication and interpolate the degree-twelve product."""
    phases = np.exp(2j*pi*np.arange(9)/9)
    def phase(key):
        return (phases[:, None]**key[0]*phases[None, :]**key[1])[..., None]
    bg = run.bg
    # Common background spin-row phases drop out of the local mass matrix.
    def evaluate(x):
        s, h = bg.S[positions], 1.
        psi = [c.rows[positions] for c in bg.ket]
        def add(v, factor):
            nonlocal s, h
            s = s+factor*v.u[positions]
            h = h+factor*v.h[positions]
            for j in (0, 1):
                psi[j] = psi[j]+factor[..., None, None]*v.ket[j].rows[positions]
        for key, v in run.fields.items():
            add(v, x*phase(key))
        for key, step in sol.items():
            add(step.field, x*x*phase(key))
            if key != df.O:
                add(step.mirror, x*x*phase(df.neg(key)))
        add(third, x**3*phase(df.A))
        factor = x**3*phase(df.neg(df.A))
        s += factor*third.u[positions].conj()
        h += factor*third.h[positions].conj()
        for j in (0, 1):
            psi[j] += factor[..., None, None]*third.bra[j].rows[positions]
        mass = 2*sum((-1)**i*(p[..., 0].conj()*p[..., 1]).real.sum(-1) for i, p in enumerate(psi))
        return bg.mu*h*s*mass
    nodes = np.cos(pi*(np.arange(13)+.5)/13)
    radius = .03
    values = np.stack([evaluate(radius*t) for t in nodes])
    poly = np.linalg.solve(np.polynomial.polynomial.polyvander(nodes, 12), values.reshape(13, -1))
    powers = (radius**np.arange(4))[:, None, None, None]
    return np.fft.fft2(poly[:4].reshape(4, 9, 9, -1)/powers, axes=(1, 2))/81


def test_full_angular_convolution(sample):
    run, sol, third, _, _ = sample
    t = st.density(run, sol, third)
    low = st.density(run, sol)
    assert len(low) == 14 and {k for k in t if k not in low} == {(3, df.A), (3, df.neg(df.A))}
    nodes = np.arange(1, len(run.bg.y), 11)
    direct = _direct(run, sol, third, nodes)
    for (order, (m, n)), profile in t.items():
        np.testing.assert_allclose(direct[order, m, n], profile[nodes], rtol=1.e-8, atol=1.e-14)
        if order < 3:
            np.testing.assert_array_equal(low[order, (m, n)], profile)
    assert np.max(abs(direct[1, 0, 0])) < 1.e-15
