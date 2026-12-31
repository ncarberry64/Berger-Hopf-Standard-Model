"""Pressure requirements, moving shape variation and frozen charge on the stored cuts."""
import json
from pathlib import Path

import numpy as np
import pytest
from numpy.polynomial.legendre import legint, legval

from bhsm.systems import identity_pressure as ip
from bhsm.systems import sustain_history as sh


@pytest.fixture(scope="module")
def saved():
    path = Path(__file__).resolve().parents[1]/sh.FOLDER/"sustained_motion_history.json"
    archives = {1174: sh.load("parent_patterns_history"), 1430: json.loads(path.read_bytes())}
    electron = sh.load("electron")
    return electron, archives, ip.audit(electron, archives)


def test_charged_stress_is_smooth_and_changes_sign(saved):
    _, _, report = saved
    assert not report["physical_prediction"] and not report["environmental_traction_derived"]
    assert report["smooth_bulk_rr_jump"] == 0
    for turn, sign in (("1174", 1), ("1430", -1)):
        rows = report["endpoints"][turn]
        assert set(rows) == {"e", *sh.ARMS}
        for row in rows.values():
            assert row["odd_stress_weight"] < 1.e-10 and row["profile_check"] < 1.e-9
            low, center, high = row["cuts"]
            assert center["sum_rr"]*sign > .3
            assert center["frozen_charge_quadratic"] < 0
            assert max(np.abs(center["collar_contrast"])) < 1.e-11
            d = np.array(low["collar_contrast"])
            np.testing.assert_allclose(d, -np.array(high["collar_contrast"]), atol=1.e-10)
            assert .09 < d[-1]/d[-2] < .11


def test_charge_in_exactly_volume_preserving_graphs(saved):
    electron, archives, report = saved
    wave = np.cos(2*np.pi*np.arange(128)/128)
    for turn, archive in archives.items():
        c = archive["trials"]["e"]
        layer = ip.model(electron, c["model"]["mu"]).layer
        rho = layer.sources(np.array(c["state"])[:layer.size])[0]
        k = layer.r.scalar
        q = np.zeros(k[-1]+1)
        q[k] = rho*np.sqrt(2*k+1)
        primitive = legint(q)/2
        for row in report["endpoints"][str(turn)]["e"]["cuts"]:
            # Average the actual enclosed charge over angles before differencing.
            t = 2*row["y"]-1
            def change(h):
                return (legval(t, primitive)-legval(t+2*h*wave, primitive).mean())/h**2
            measured = (4*change(.0005)-change(.001))/3
            assert measured == pytest.approx(row["frozen_charge_quadratic"], abs=1.e-7)
            assert measured < 0


@pytest.mark.parametrize("a", ip.CUTS)
def test_static_geometry(a):
    row = ip.thresholds(a)
    phase = 2*np.pi*np.arange(128)/128
    for i in range(2):
        h = .0001
        y = a+h*np.cos(phase)
        slope2 = (h*np.sin(phase))**2/(4*y*(1-y))
        area = np.sqrt(y*(1-y)*(1+slope2/(y if i == 0 else 1-y)))
        assert y.mean() == pytest.approx(a)
        measured = (area.mean()/np.sqrt(a*(1-a))-1)/h**2
        assert measured == pytest.approx(row["fixed_volume_area_quadratic"][i], abs=1.e-7)
        assert measured < 0
    assert ip.shape_terms(a, 1, -1)[1] == 0
    assert min(ip.shape_terms(a, *k)[1] for k in ((0, 2), (2, 0))) > 0
    # Differentiate the curvature and pressure work at the radial threshold.
    p = row["distinct_null_pressure_L_over_sigma_for_size"]
    x = np.arccos(np.sqrt(a))
    def force(z):
        return p*(np.sin(x)/np.sin(z))**(8/3)-1/np.tan(z)+np.tan(z)
    assert abs((force(x+1.e-5)-force(x-1.e-5))/2.e-5) < 1.e-7


def test_moving_equation_from_exact_crest_traction():
    # At a cosine crest the angular gradients vanish, but the Hessian remains.
    rng = np.random.default_rng(197)
    for m, n in ((1, 0), (0, 1), (1, 1), (2, 3)):
        for _ in range(12):
            x = rng.uniform(.2, 1.3)
            v = rng.uniform(-.7, .7)
            scale = rng.uniform(.5, 1.5)
            acc, rate, u, du, ddu = rng.normal(size=5)
            def load(r, speed, acceleration):
                g = 1/np.sqrt(1-speed**2)
                return g**3*acceleration+g*(1/np.tan(r)-np.tan(r)+3*rate*speed/scale)
            def residual(eps):
                r, speed = x+eps*u, v+eps*du
                a = np.cos(r)**2
                k = m*m/a+n*n/(1-a)
                value = load(r, speed, acc+eps*ddu)-load(x, v, acc)
                return scale**3*np.cos(r)*np.sin(r)*(value+eps*u*k/np.sqrt(1-speed**2))
            def terms(t):
                a = np.cos(x+v*t+acc*t**2/2)**2
                return ip.shape_terms(a, m, n, v+acc*t, scale+rate*t)
            mass, stiffness = terms(0.)
            derivative = (terms(1.e-6)[0]-terms(-1.e-6)[0])/2.e-6
            actual = residual(1.e-20j).imag/1.e-20
            expected = mass*ddu+derivative*du+stiffness*u
            assert actual == pytest.approx(expected, rel=1.e-8, abs=1.e-8)
            if m+n == 1:
                assert mass > 0 > stiffness
                a = np.cos(x)**2
                moving_slope = -stiffness/(scale**3*np.sqrt(a*(1-a)))
                limit = ip.thresholds(a)["restoring_slope_L2_over_sigma"][1 if m else 2]
                assert moving_slope*np.sqrt(1-v*v) == pytest.approx(limit, rel=1.e-8)
    for y, v in ((0., 0.), (1., 0.), (.5, -1.), (.5, 1.)):
        with pytest.raises(ValueError):
            ip.shape_terms(y, 0, 1, v)
