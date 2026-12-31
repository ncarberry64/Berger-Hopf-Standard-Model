"""Independent projections, normalized carrier variations and tip asymptotics."""
import json
from math import pi
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import redistribution_tip as study


@pytest.mark.parametrize("effective", [False, True])
@pytest.mark.parametrize("relax", [False, True])
def test_actual_nonround_moments_and_axial_energy_difference(effective, relax):
    y, w = roots_legendre(100)
    rho, w = pi*(1+y)/4, w*pi/4
    r = np.sin(rho)
    n, a, c = 1+.7*r*r, r*np.exp(-.2*r*r), r*np.exp(.4*r*r)
    F = 1-(2*rho-np.sin(2*rho))/pi
    P = w*r*r*(1-F*F)**2
    P /= P.sum()
    L, X, Y, Z = [P@v for v in (n, n*c/a**2, n/c, n/a)]
    assert Z < np.sqrt(X*Y)-.001
    mu, s, W = .0004459, 4.e-5, 869930.623
    state = study.launch(mu, s, W)
    p = (1+s)/2
    x1, x2 = (k/np.hypot(k, mu) for k in (1.5, 2.5))

    def independent(h):
        A, C = L/np.sqrt((X+h)*(Y+h)), L/(Y+h)
        k1 = 1/C+C/(2*A*A)
        k2 = (2/A if effective else 2*(Z+h)/L)+C/(2*A*A)
        particle = 4*(p*x1*k1+(1-p)*x2*k2+mu*state["z"])
        # Fixed divergence. The gradient solution has equal lowered factors.
        d = 3*C**2/(2*C**2+A**2) if relax else 1.
        electric = state["longitudinal"]*(2*A*A*d**2+C*C*(3-2*d)**2)/3
        return L*(particle+(electric+state["scalar_kinetic"])/(A*A*C))

    row = study.launch_response(mu, s, W, L, X, Y, Z, effective=effective, relax=relax)
    h = 3.e-5
    assert independent(0.) == pytest.approx(row["energy"], rel=1e-14)
    assert (independent(h)-independent(-h))/(2*h) == pytest.approx(row["derivative"], rel=1e-9)
    assert row["derivative"] > 8.00212
    with pytest.raises(ValueError):
        study.launch_response(mu, s, W, L, X, Y, np.sqrt(X*Y)+.01)


@pytest.mark.parametrize("ratio", [0, 1, 2])
def test_nonround_dressed_operator_and_label_derivative(ratio):
    # G has a tunable one-sided relative slope through a function of 1-F only.
    # Use direct differentiation, varying radial length, lapse and angular shear.
    with mp.workdps(55):
        B0, n0, v = mp.mpf("1.3"), mp.mpf("1.7"), mp.mpf(".4")
        t = 1/(mp.pi/4+v*3*mp.pi/16)
        k0, chi = mp.mpf("1.6"), mp.mpf(".07")
        C = n0*8/B0
        alpha = ratio*C/(56*k0*chi)
        r = alpha/(t/3)**(mp.mpf(1)/3)

        def tail(y):
            i2 = y/2-mp.sin(2*y)/4
            i4 = 3*y/8-mp.sin(2*y)/4+mp.sin(4*y)/32
            return t*(i2+v*i4)

        def g(y):
            u = tail(y)
            return u**2*(2-u)**2*(1+r*mp.cbrt(u))**2

        def G(y):
            return mp.sqrt(g(y)*mp.sin(y)**2*t*(1+v*mp.sin(y)**2))

        def U(y):
            s = mp.sin(y)
            n = n0*(1+.3*s**2)
            a, c = B0*s*mp.exp(-.1*s*s), B0*s*mp.exp(.2*s*s)
            flux = lambda z: k0*(1+.2*mp.sin(z)**2)*mp.diff(G, z)
            V = -mp.diff(flux, y)/G(y)+2*mp.cos(y)
            return n*(2*c/a**2+3/c+3/a)+chi*V

        def q(y):
            return -g(y)*mp.diff(U, y)

        y = mp.mpf("1.e-14")
        P8 = 4*t**3/9  # overall normalization drops out of the local ratio
        expected = study.label_tip(.5, t, P8, C, normal=k0*chi, alpha=alpha)
        got = (q(y)/y**3-expected["q3"])/y
        assert abs(got-expected["q4"]) < mp.mpf("1.e-10")
        assert abs(expected["sixth"]) < 1.e-20 if ratio == 1 else abs(expected["sixth"]) > .1


@pytest.mark.parametrize("extra_cos", [False, True])
def test_direct_and_nonlocal_variations_of_smooth_material_weights(extra_cos):
    with mp.workdps(60):
        y = mp.mpf("1.e-9")
        B0, n0 = mp.mpf("1.7"), mp.mpf("1.3")
        t = 4/mp.pi
        def F(r):
            return 1-(2*r-mp.sin(2*r))/mp.pi
        def raw(r):
            w = mp.sin(r/2)**2
            return B0*w*(1-w if extra_cos else 1)*(1-F(r)**2)**2
        norm = mp.quad(raw, [0, mp.pi/2])
        def U(r):
            # Explicit subtraction of the normalized mean is order seven here.
            return n0*(1+.2*mp.sin(r)**2)/(B0*mp.sin(r))
        mean = mp.quad(lambda r: raw(r)*U(r)/norm, [0, mp.pi/2])
        def q(r):
            return 4*F(r)*B0*mp.sin(r/2)**2*(mp.cos(r/2)**2 if extra_cos else 1
                     )*(1-F(r)**2)*(U(r)-mean)/norm
        local = 2*(mp.cot(y/2)-(mp.tan(y/2) if extra_cos else 0))*raw(y)*(U(y)-mean)/norm
        adjoint = -4*mp.cot(y)*t*mp.sin(y)**2*mp.quad(q, [0, y])
        P8 = B0*(2*t/3)**2/(4*norm)
        parts = study.carrier_split(.5, P8, n0/B0)
        for term, key in [(local, "direct"), (adjoint, "adjoint")]:
            assert float(term/y**6) == pytest.approx(float(parts[key]), rel=1e-7)
        total = study.label_tip(.5, t, P8, n0/B0)["sixth"]
        assert float((local+adjoint)/y**6) == pytest.approx(float(total), rel=1e-7)


def test_moving_join_direct_euler_derivative_has_no_sixth_power():
    # Independent local jets with moving noncollapsing orbit, shift and lapse.
    # Vary f and its two derivatives separately, keeping the label fixed.
    with mp.workdps(50):
        def parts(r, u):
            f = (.6+u)*r+r**3/5
            fr, ft = .6+u+3*r*r/5, r
            a = 2+u+r*r
            c, B = (1+u)*r*(1+r*r/3), (1+u)*(1+r*r/4)
            n, shift = 1+u+r*r/2, (1-u)*r
            tail = (1+u)*r**3+(1-u)*r**5
            volume = n*B*a**3*c**3*tail*(2-tail)

            def density(angle, radial, velocity):
                X = ((radial/B)**2+3*(mp.cos(angle)/a)**2+3*(mp.sin(angle)/c)**2
                     -((velocity-shift*radial)/n)**2)
                return volume*(X/2+X**4/8-(1+X**3)/(8*(10+u)**2))

            return [mp.diff(density, (f, fr, ft), orders)
                    for orders in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]

        def spatial(r):
            return parts(r, 0)[0]-mp.diff(lambda y: parts(y, 0)[1], r)

        def temporal(r):
            return mp.diff(lambda u: parts(r, u)[2], 0)

        r = mp.mpf("1.e-17")
        leading = spatial(r)/r**5
        assert abs(leading) > 1
        assert abs((leading-spatial(r/2)/(r/2)**5)/r) < mp.mpf("1.e-10")
        assert abs(temporal(r)/r**7) > 1
        assert abs(temporal(r)/temporal(r/2)-2**7) < mp.mpf("1.e-23")


def test_checkpoint_and_limits():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems"
    result = study.audit(*(json.loads((path/(key+".json")).read_bytes()) for key in
                           ("cycle", "recovery", "restoration", "induction",
                            "parent_response", "finite_surface")))
    assert result["source"]["round_equal_weights"]["derivative"] == "8.002258267"
    assert not result["smooth_geometry_alone_sufficient"]
    assert not result["modified_label_derived"]
    assert not result["independent_normal_state_excluded"]
    assert not result["physical_prediction"]
