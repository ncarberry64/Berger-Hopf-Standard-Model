"""Check the finite width response by varying half-densities directly."""
import json
from pathlib import Path

from flint import arb, ctx
import numpy as np
import pytest
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import roots_legendre

from bhsm.systems import cycle_width as study

X, weights = roots_legendre(96)
X = (1+X)*np.pi/4
weights *= np.pi/4


def direct(a):
    # Work at the destination point y, with a fixed original quadrature grid.
    c, s = np.cos(X), np.sin(X)
    d = np.exp(a)
    y = np.arctan2(d*s, c)
    t, sec = np.tan(y), 1/np.cos(y)
    j = c*c/d+d*s*s
    jp = 2*s*c*(d-1/d)
    jpp = 2*(c*c-s*s)*(d-1/d)
    F = 2*(X+s*c)/np.pi
    L = 1-F*F
    dL = -8*F*c*c/np.pi
    d2L = -32*c**4/np.pi**2+16*F*s*c/np.pi
    k = np.sqrt(15/(2*np.pi))
    b, u, v = k*c*L, k*(c*dL-s*L), k*(c*d2L-2*s*dL-c*L)
    G = np.sqrt(j)*b
    G1 = np.sqrt(j)*(j*u+jp*b/2)
    G2 = np.sqrt(j)*(j*j*v+2*j*jp*u+(jp*jp/4+j*jpp/2)*b)
    # For a bulk material dilation delta F = -F, the infinitesimal shift
    # R=F/F' gives delta G=-(R G'+R'G/2). Use only first-energy variations.
    R = (y*sec**2+t)/2
    R1 = 1+2*t*R
    R2 = 2*(sec**2*R+t*R1)
    delta = -R*G1-R1*G/2
    delta1 = -R*G2-1.5*R1*G1-R2*G/2
    w = weights/j
    assert w@G**2 == pytest.approx(1, abs=2e-13)
    assert abs(w@(G*delta)) < 2e-13
    Z = w@(sec*G*G)
    A = 2*w@(sec*G*delta)/Z
    B = w@(sec*np.sin(y)**2*G*G)/Z
    J = 2*w@(G1*delta1)
    D = 2*w@(G1*(np.sin(y)**2*G1-np.cos(y)**2*G1+np.sin(2*y)*G))
    return np.array([Z, A, B, J, D, -A/J, B-A*D/J])


@pytest.mark.parametrize("a", [-.2, -.09, .0])
def test_direct_derivative_and_slope(a):
    expected = direct(a)
    with ctx.workprec(100):
        record = study.moments(arb(a).exp())
    for key, value in zip(("zeta", "tip", "width", "normal_tip", "normal_width",
                           "ratio", "residual"), expected):
        assert value == pytest.approx(float(record[key]), abs=2e-11)
    step = .00001
    change = (direct(a+step)-direct(a-step))/(2*step)
    assert change[-1] == pytest.approx(float(record["slope"]), abs=3e-9)
    assert change[-2] == pytest.approx(float(record["ratio_rate"]), abs=3e-9)


def test_reversible_energy_turn_independent_of_clock():
    def potential(a):
        return quad(lambda t: direct(t)[-1], 0, a, epsabs=2e-13)[0]
    minimum = brentq(lambda t: direct(t)[-1], -.12, -.05, xtol=1.e-14)
    turn = brentq(potential, -.20, -.12)
    assert np.exp(minimum) == pytest.approx(.92344634849637, abs=1e-11)
    assert -.1825 < turn < -.18 < minimum
    assert -.00029 < potential(minimum) < -.00028
    angular = np.log(direct(turn)[0]/direct(0)[0])
    normal = quad(lambda t: np.prod(direct(t)[4:6]), 0, turn)[0]
    assert normal > .016
    assert abs(normal+angular) < 2e-13


def test_scope_and_precision_restoration():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems"
    records = [json.loads((path/(n+".json")).read_bytes())
               for n in ("recovery", "restoration", "induction", "parent_response", "finite_surface")]
    prior = ctx.prec
    result = study.audit(*records)
    assert ctx.prec == prior
    assert not result["full_cycle_proved"]
    assert not result["energy_law_derived_from_parent"]
    assert not result["fits_original_radius_comparison_with_parent_fixed"]
