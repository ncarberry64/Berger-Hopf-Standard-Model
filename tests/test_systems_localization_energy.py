"""Check depth localization against endpoint, direct integral and larger-space controls."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.linalg import null_space
from scipy.special import eval_jacobi, roots_jacobi, roots_legendre

from bhsm.systems import axial_response, localization_energy as le, renewal_profile as pr


def saved(name):
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts"/"systems"/
                       (name+".json")).read_bytes())


@pytest.fixture(scope="module")
def sol():
    old, r, *_ = axial_response.inputs(*map(saved, ("parent_return", "mixed_flow",
                                                    "slice_path", "coupled")))
    return pr.form(old, r, 40, 288, 28)


@pytest.mark.parametrize("lam", [1.5, -2.5])
def test_cancel_both_tips_at_one_instant(sol, lam):
    """n=0 aligned and n=2 companion. Impose only the genuinely forbidden powers."""
    mu = sol.contact.caps.mu*sol.contact.ratio
    h, ell = np.arange(8), abs(lam)
    a, b = ell-.5, ell+.5
    t, w = roots_jacobi(10, a, b)
    scale = np.sqrt(eval_jacobi(h[:, None], a, b, t)**2@w)
    energy = np.hypot(h+b, mu)
    c, d = np.sqrt((1+mu/energy)/2), np.sqrt((1-mu/energy)/2)
    if lam < 0:
        c, d = -d, c
    leading = eval_jacobi(h, a, b, 1.)/scale
    rows = [c*leading, d*(-1)**h*leading]
    if ell+1 <= pr.A+.5:
        suppressed = eval_jacobi(h, b, a, 1.)/scale
        rows += [d*suppressed, c*(-1)**h*suppressed]
    rows /= np.linalg.norm(rows, axis=1)[:, None]
    state = null_space(rows)[:, 0]
    assert np.linalg.norm(rows@state) < 1.e-12
    assert np.linalg.norm(rows@(state*np.exp(-.2j*energy))) > .001


@pytest.mark.parametrize("polarized", [True, False])
def test_cut_matrices_by_direct_spinors(polarized):
    mu = .36  # resolve the mass-dependent odd terms
    h = np.arange(6)
    energies, inner, outer = le.matrices(1.5, 6, mu, polarized)
    c, d = np.sqrt((1+mu/energies)/2), np.sqrt((1-mu/energies)/2)
    if not polarized:
        c, d = np.ones_like(c), np.zeros_like(d)
    t, w = roots_legendre(64)

    def matrix(lo, hi):
        rho = (lo+hi)/2+t*(hi-lo)/2
        s, x = np.sin(rho), np.cos(rho)
        f = np.sqrt(2)*s**1.5*np.cos(rho/2)*eval_jacobi(h[:, None], 1, 2, x)
        g = np.sqrt(2)*s**1.5*np.sin(rho/2)*eval_jacobi(h[:, None], 2, 1, x)
        return ((f*w)@f.T*np.outer(c, c)+(g*w)@g.T*np.outer(d, d))*(hi-lo)/2

    norm = np.sqrt(np.diag(matrix(0., np.pi)))
    np.testing.assert_allclose(matrix(3*np.pi/8, 5*np.pi/8)/np.outer(norm, norm),
                               inner, atol=1.e-12)
    ends = matrix(0., np.pi/4)+matrix(3*np.pi/4, np.pi)
    np.testing.assert_allclose(ends/np.outer(norm, norm), outer, atol=1.e-12)
    values = np.linalg.eigvalsh(inner+outer)
    assert 0 < min(values) < max(values) < 1


@pytest.mark.parametrize("polarized", [True, False])
def test_infinite_tail_below_larger_variational_space(polarized):
    mu = .00049
    coarse = le.matrices(1.5, 32, mu, polarized)
    energy, inner, outer = le.matrices(1.5, 112, mu, polarized)
    for a, b in [(7.5, 6.5), (-7.5, -6.5)]:
        bound = le.lower(coarse, energy[32], a, b)
        trial = np.linalg.eigvalsh(np.diag(energy)-a*inner+b*outer)[0]
        old = np.linalg.eigvalsh(np.diag(energy[:32])-a*coarse[1]+b*coarse[2])[0]
        assert bound < trial < old


def test_fixed_snapshot_and_relaxed_spin(sol):
    result = le.audit(saved("differential"), sol)
    assert result["budget"] == pytest.approx(5.07299429)
    assert result["saved_common_field"] == pytest.approx(2.055074017)
    free, frozen = result["free_reference"], result["frozen_spatial_reference"]
    assert .738 < free["collar_contrast_upper"] < .739
    assert .897 < frozen["collar_contrast_upper"] < .898
    for case in (free, frozen):
        assert case["complete_n3_floor"] > 6.94
        assert case["retained_common_field_floor"] > 5.49
        assert case["cost_at_90_percent"] > result["budget"]+.015
    sharp = result["frozen_with_overlap"]
    assert .03014 < sharp["opposite_sign_amplitude_upper"] < .03015
    assert .7833 < sharp["collar_contrast_upper"] < .7834
    assert 5.901 < sharp["cost_at_90_percent"] < free["cost_at_90_percent"]
    assert sharp["extra_binding_at_90_percent"] > .8285
    assert not result["physical_prediction"]


def test_opposite_sign_overlap_and_sharp_cut_rotation():
    # Direct spectral overlap for a noncommuting mass-and-level example.
    d = np.array([-9., -3., -2., 2., 3., 9.])
    rng = np.random.default_rng(358)
    raw = rng.normal(size=(6, 6))
    v = raw+raw.T
    v *= .0585/np.linalg.norm(v/d, 2)
    energies, vectors = np.linalg.eigh(np.diag(d)+v)
    leakage = .0585/(2*np.sqrt(1-.0585))
    assert 0 < np.linalg.norm(vectors[:3, energies > 0], 2) <= leakage
    assert 0 < np.linalg.norm(vectors[3:, energies < 0], 2) <= leakage
    # Two real orthogonal states realize the worst measurement shift exactly.
    for q in [0., .3, .9, 1.]:
        angle = np.arccos(q)/2
        theta = np.arcsin(leakage)
        states = np.array([[np.cos(angle), -np.sin(angle)],
                           [np.sin(angle), np.cos(angle)]])
        rotation = np.array([[np.cos(theta), -np.sin(theta)],
                             [np.sin(theta), np.cos(theta)]])
        a, b = (rotation@states)[0]
        assert a*a-b*b == pytest.approx(le.transport_contrast(q, leakage), abs=1.e-14)
    with pytest.raises(ValueError):
        le.transport_contrast(1.01, leakage)
