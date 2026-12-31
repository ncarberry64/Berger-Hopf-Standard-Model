"""Material width in the Lorentzian join and the singular Euler coefficients."""
import json
from math import log, pi
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import roots_legendre

from bhsm.systems import cycle_material as study


def test_actual_pushforward_and_galerkin_tangent():
    for eps in (-.63, 0., .21, .341):
        w = lambda x: np.sin(2*study.material_angle(x, eps))**2
        integral = quad(w, 0, pi/2)[0]
        for x in (.05, .41, 1.02, 1.55):
            X = np.arctan(np.exp(-eps)*np.tan(x))
            expected = (2*X+np.sin(2*X))/pi
            assert quad(w, 0, x)[0]/integral == pytest.approx(expected, abs=2.e-12)
            slope = (study.material_angle(x, 1.e-5)-study.material_angle(x, -1.e-5))/2.e-5
            assert slope == pytest.approx(np.sin(4*(pi/4-x/2))/2, rel=2.e-8)
    with pytest.raises(ValueError):
        study.material_angle(.3, .5*log(2))


@pytest.mark.parametrize("R,kappa", [(1., .12), (2.3, 3.)])
def test_width_force_from_unreduced_material_and_hopf(R, kappa):
    y, w = roots_legendre(100)
    x, w = (1+y)*pi/4, w*pi/4
    a, b = np.cos(x), np.sin(x)
    chi = pi/4-x/2
    def energy(eps):
        def scaled(y):
            return np.sin(2*(pi/4-y/2+eps*np.sin(y)*np.cos(y)))**2
        F = np.array([quad(scaled, 0, v)[0] for v in x])/quad(scaled, 0, pi/2)[0]
        f = chi+eps*a*b
        df = 1-2*eps*np.cos(2*x)
        X = (df**2+3*(np.cos(f)/np.cos(chi))**2+3*(np.sin(f)/np.sin(chi))**2)/R**2
        v = pi**4*R**7/2*w*a**3*(1-F**2)
        return v@(kappa*X/2+X**4/8)+1/(8*(v@(kappa+X**3)))
    h = 2.e-5
    slope = (energy(-2*h)-8*energy(-h)+8*energy(h)-energy(2*h))/(12*h)
    assert slope == pytest.approx(study.join(R, kappa)["width_gradient"], rel=2.e-9)


def test_velocity_variation_including_odd_hopf_term():
    with mp.workdps(40):
        def action(rate):
            def pieces(x):
                c, s = mp.cos(x), mp.sin(x)
                F = (2*x+2*s*c)/mp.pi
                v = mp.pi**4/2*c**3*(1-F**2)
                X = 7-(rate*c*s)**2
                return v, X
            def reg(x):
                v, X = pieces(x)
                return -v*(X/2+X**4/8)
            def hopf(x):
                v, X = pieces(x)
                return v*(1+X**3)
            return mp.quad(reg, [0, mp.pi/2])-1/(8*mp.quad(hopf, [0, mp.pi/2]))
        delta = mp.mpf("1.e-9")
        derivative = 2*(action(delta)-action(0))/delta**2
        assert float(derivative) == pytest.approx(study.join(1., 1.)["width_inertia"], rel=2.e-14)


def test_euler_tip_after_global_moment_cancellation():
    # Direct integration of the angular and normal derivatives in pole distance.
    pressure = 8.1
    A, _, J, _ = study.moments(pi*pi)
    normal = -pressure*A/J
    result = study.residual(1., 1., pressure, normal, increment=True)
    assert abs(result["linear"]) < 1e-14
    with mp.workdps(45):
        rho = mp.mpf("1.e-8")
        zeta = 512*(43264-3675*mp.pi**2)/(11025*mp.pi**5)
        def q(y):
            s, c = mp.cos(y), mp.sin(y)
            F = 1-(2*y-2*s*c)/mp.pi
            L = 1-F*F
            D = 32*c**4/mp.pi**2-32*F*c*s/mp.pi
            Dx = -128*c**3*s/mp.pi**2-32*(4*c**3*s/mp.pi+F*(c*c-s*s))/mp.pi
            return 15*(pressure*L**2*s/(zeta*c**2)+normal*(L*Dx+8*F*c*c*D/mp.pi))/8
        h = -16*mp.cos(rho)*mp.sin(rho)/mp.pi*mp.quad(q, [0, rho])
        fifth = 1280*normal/mp.pi**3
        assert float(fifth) == pytest.approx(result["fifth_after_moment_removal"])
        assert float((h/rho**5-fifth)/rho) == pytest.approx(result["sixth"], rel=2.e-6)


def test_checkpoint_and_limits():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems"
    record = study.audit(*(json.loads((path/(name+".json")).read_bytes())
                           for name in ("recovery", "restoration", "induction", "parent_response", "finite_surface")))
    assert float(record["increment_width_acceleration_times_V0_D_over_trace_if_tip_regular"]) < 0
    assert float(record["extra_gradient_sixth_required_per_trace_at_identity"]) > 1.29
    assert not record["pointwise_return_solved"]
    assert not record["different_material_transport_excluded"]
    assert not record["physical_prediction"]
