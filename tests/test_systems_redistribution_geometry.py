"""Independent angular variations and conservation checks for the orbit probes."""
import json
from pathlib import Path

from flint import arb, ctx
import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import cycle_width, redistribution_geometry as geometry


def direct(a, q=0, shear=0, step=0):
    # Work on the destination grid. Differentiate the inverse-length integral
    # by displacing the evaluation point, without using the thrust kernel.
    nodes, weights = roots_legendre(120)
    y, dy = (1+nodes)*np.pi/4, weights*np.pi/4
    d = np.exp(a)
    x = np.arctan(np.tan(y)/d)
    F = 2*(x+np.sin(x)*np.cos(x))/np.pi
    G = np.sqrt(15/(2*np.pi))*np.cos(x)*(1-F*F)
    prob = dy*G**2*(np.cos(x)**2/d+d*np.sin(x)**2)
    b = prob/np.cos(y)
    t = np.cos(y)**2
    c = b@t/(b@(t*t))

    def ruler(z):
        u = np.cos(z)**2
        return prob@(np.exp(-q*u-step*(u-c*u*u))/np.cos(z))

    delta = 1.e-26j
    F_over_tau = (y+np.cos(y)*np.sin(y))/(2*t)
    A = ruler(y+delta*F_over_tau).imag/delta.imag
    W = ruler(y+delta*y).imag/delta.imag
    W -= 2*shear*b@(y*np.cos(y)*np.sin(y))
    with ctx.workprec(96):
        m = cycle_width.moments(arb(d))
        J = float(m["normal_tip"])
    # Differentiate the half-density by complex step before squaring.
    def amplitude(z):
        w = np.arctan(np.tan(z)/d)
        h = 2*(w+np.sin(w)*np.cos(w))/np.pi
        j = np.cos(w)**2/d+d*np.sin(w)**2
        return np.sqrt(15*j/(2*np.pi))*np.cos(w)*(1-h*h)
    N = dy@((amplitude(y+delta).imag/delta.imag)**2)-.25
    return W+2*N*A/J, ruler(y), -A/(J*ruler(y))


@pytest.mark.parametrize("a,q,shear", [(-.2, -.3612975, 0), (0, -.5248978, 0),
                                        (-.08, .5, 0), (-.13, 0, .0261984)])
def test_warp_torque_and_tip_change_together(a, q, shear):
    step = 1.e-5
    with ctx.workprec(100):
        row = geometry.Projection(arb(a))
        gap = row.deficit(arb(q), shear=arb(shear))
        rate = row.deficit(arb(q), shear=arb(shear), rate=True)
    assert float(gap) == pytest.approx(direct(a, q, shear)[0], abs=3.e-12)
    slope = (direct(a+step, q, shear)[0]-direct(a-step, q, shear)[0])/(2*step)
    assert float(rate) == pytest.approx(slope, abs=5.e-9)


@pytest.mark.parametrize("a", [-.2, -.08, 0])
def test_fixed_ruler_hides_angular_dependence(a):
    eps = 1.e-5
    _, z1, x1 = direct(a, step=eps)
    _, z2, x2 = direct(a, step=-eps)
    assert abs(z1-z2) < 1.e-13
    with ctx.workprec(100):
        _, dX = geometry.Projection(arb(a)).fixed_ruler()
    assert float(dX) == pytest.approx((x1-x2)/(2*eps), abs=1.e-10)
    assert float(dX) < -.014


def test_full_ward_signs_from_diagonal_metric_variation():
    # Integrated stress times mixed metric derivative. A nonzero lapse,
    # length, orbit and shear gradient separately enter each variation.
    import sympy as sp
    u, y = sp.symbols("u y")
    L, B, r, S = [sp.Function(k)(u, y) for k in ("L", "B", "r", "S")]
    e, p, pt, pl, M = [sp.Function(k)(u, y) for k in ("e", "p", "pt", "pl", "M")]
    radii = [L, B, r*sp.exp(-S/3), r*sp.exp(-S/3), r*sp.exp(2*S/3)]
    def source(w):
        return L*sum(stress*sp.diff(d*d, w)/(2*d*d)
                     for stress, d in zip([-e, p, pt, pt, pl], radii))
    def spatial(w):
        return (p*sp.diff(B, w)/B+(2*pt+pl)*sp.diff(r, w)/r
                +2*(pl-pt)*sp.diff(S, w)/3)
    # Time component has opposite orientation. Symmetry of T sets the
    # outgoing energy flux L² M/B².
    flux = sp.diff(L**2*M/B**2, y)
    energy = sp.diff(L*e, u)+flux+source(u)
    assert sp.simplify(energy-L*(sp.diff(e, u)+spatial(u))-flux) == 0
    # Add the total y derivative that integrates to zero at the endpoints.
    virial = y*(source(y)-sp.diff(L*p, y))+sp.diff(y*L*p, y)
    assert sp.simplify(virial-L*p-y*(L*spatial(y)-e*sp.diff(L, y))) == 0


def test_saved_scope_and_certificates():
    base = Path(__file__).resolve().parents[1]/"artifacts/systems"
    inputs = [json.loads((base/(name+".json")).read_bytes()) for name in
              ("cycle", "recovery", "restoration", "induction", "parent_response", "finite_surface")]
    before = ctx.prec
    audit = geometry.audit(*inputs)
    assert ctx.prec == before
    assert not audit["physical_prediction"] and not audit["cycle_solved"]
    inputs[0]["results"]["fixed_material"]["log_width_interval"][0] = "-0.3"
    with pytest.raises(ValueError):
        geometry.audit(*inputs)
