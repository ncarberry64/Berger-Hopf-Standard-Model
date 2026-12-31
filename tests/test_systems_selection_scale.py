"""Fixed-population pressure and scale checks on the inferred stationary parent."""
from dataclasses import replace
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import circulation_moving as moving, circulation_streams as streams
from bhsm.systems import selection_scale as scale


def saved(key):
    p = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(key+".json")
    return json.loads(p.read_bytes())


@pytest.fixture(scope="module")
def branch():
    old = saved("circulation")
    a = moving.Linked(saved("electron"), old["results"]["moving"]["first_above_95"])
    state = streams.response(a, a.lam/3)
    return a, scale.background(a, old, state), state


def test_energy_and_pressure_use_saved_population(branch):
    a, bg, (f, _, target, flux, _) = branch
    c = 1.5/bg.gamma
    np.testing.assert_allclose(bg.energy, f["energy"]+c-target["energy"], atol=1.e-10, rtol=0.)
    for i, key in enumerate(("pressure", "p11", "p22")):
        np.testing.assert_allclose(bg.pressures[i], f[key]+c/3-target[key], atol=1.e-10, rtol=0.)
    np.testing.assert_allclose(bg.energy-bg.pressures.sum(axis=0), a.mu*bg.s*bg.m,
                               atol=2.e-12, rtol=0.)
    assert max(flux.errors.values()) < 1.e-8
    assert max(abs(6*(bg.s-bg.lap)-4*bg.ell*bg.s**3-bg.gamma*a.mu*bg.m)) < 1.e-13


def test_constraint_kernel_and_initial_shear_change(branch):
    a, bg, _ = branch
    s, ds, lap = bg.s, bg.ds, bg.lap
    k = 4*a.y*(1-a.y)
    w, dw, lw = s*s, 2*s*ds, 2*(s*lap+k*ds**2)
    denergy = 6*s*w-2*w*lap-2*s*lw+2*k*ds*dw-4*bg.ell*s**3*w
    assert max(abs(denergy-bg.gamma*a.mu*bg.m*w)) < 1.e-13
    dphase = -4*(w*ds+s*dw)
    assert max(abs(dphase)) > 6.e-11
    np.testing.assert_allclose(dphase, -12*s*s*ds, atol=1.e-25, rtol=0.)


@pytest.mark.parametrize("alpha", [-.001, 1.e-5, .001])
def test_curvature_and_expansion_constraint_directly(branch, alpha):
    a, bg, _ = branch
    s, ds, lap, h, _, shear = scale.constrained(a, bg, alpha)
    # R_3 = u^(-5) (6u - 8 Delta u) for u^4 times the reference metric.
    u = np.sqrt(s)
    du2 = 4*a.y*(1-a.y)*ds**2
    scalar = (6*u-8*(lap/(2*u)-du2/(4*u**3)))/u**5
    thickness = (bg.energy+a.mu*bg.m*(s-bg.s))/s**4
    np.testing.assert_allclose(scalar/2+3*h*h, bg.ell+bg.gamma*thickness,
                               atol=1.e-13, rtol=0.)
    np.testing.assert_allclose(shear, -4*(s*ds-bg.s*bg.ds), atol=1.e-25, rtol=0.)
    assert abs(h/alpha-np.sqrt(2)) < .003
    assert abs(a.w@s-1-alpha) < 1.e-12


def test_radiation_limit_has_two_exact_branches(branch):
    a, bg, _ = branch
    ones, zeros = np.ones_like(a.y), np.zeros_like(a.y)
    exact = replace(bg, s=ones, ds=zeros, lap=zeros, m=zeros, ell=1.5)
    for alpha in (-.002, .002):
        s, ds, lap, h, _, shear = scale.constrained(a, exact, alpha)
        assert abs(h-(1-(1+alpha)**(-2))/np.sqrt(2)) < 1.e-14
        assert max(abs(shear)) < 1.e-15


def test_volume_acceleration_from_unintegrated_raychaudhuri(branch):
    a, bg, _ = branch
    s = bg.s
    # Fixed lapse S, spatial metric perturbation delta h=2S h.
    lap_change = -2*bg.lap/s-4*a.y*(1-a.y)*(bg.ds/s)**2
    matter_change = a.mu*bg.m/s**2-4*(bg.energy+bg.pressures.sum(axis=0))/s**3
    acceleration = a.w@(s**3*(lap_change-s*bg.gamma*matter_change/2))
    linear = scale.projected_force(a, bg)
    assert abs(acceleration/(3*(a.w@s**3))-linear["linear_initial_force_per_volume"]) < 1.e-12
    assert linear["metric_coefficient_envelope"] > linear["largest_sampled_metric_coefficient"]
    assert linear["simultaneous_ratio_needed_for_turn"] > 4.e6


def test_mean_threshold_and_opposite_launches(branch):
    a, bg, state = branch
    data = scale.audit(saved("circulation"), a, state)
    x = 1+data["linear"]["conformal_expansion_threshold_excess"]
    assert abs(2*bg.ell*x**3/3-x-bg.gamma*a.mu/3) < 2.e-14
    before = data["initial_mean_normal_pressure"]
    for row in data["launches"]:
        sign = np.sign(row["displacement"])
        assert sign*(before-row["mean_normal_pressure"]) > 0
        assert all(sign*t > 0 for t in row["local_geodesic_acceleration_range"])
        if sign > 0:
            assert row["conformal_mean_acceleration_lower"] > 0
