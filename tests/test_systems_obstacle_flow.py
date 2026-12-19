"""Independent checks of the obstruction, throughflow and freely handed part."""
from fractions import Fraction as Q
import json

import pytest
import sympy as sp

from bhsm.systems import obstacle_flow as flow


def test_piecewise_potential_and_annular_diversion():
    r, a, theta = sp.symbols("r a theta", positive=True)
    k, excess, inner = sp.symbols("k excess inner", positive=True)
    outer_potential = (r+excess*a**3/r**2)*sp.cos(theta)
    inner_potential = inner*r*sp.cos(theta)

    def components(potential, coeff):
        radial = coeff*potential.diff(r)
        polar = coeff*potential.diff(theta)/r
        divergence = (r*r*radial).diff(r)/r**2+(sp.sin(theta)*polar).diff(theta)/(r*sp.sin(theta))
        assert sp.simplify(divergence) == 0
        return radial, polar

    jr, jt = components(outer_potential, 1)
    ir, _ = components(inner_potential, k)
    match = sp.solve([(outer_potential-inner_potential).subs(r, a), (jr-ir).subs(r, a)],
                     (excess, inner), dict=True)[0]
    cap = sp.integrate(2*sp.pi*a**2*ir.subs(r, a)*sp.sin(theta), (theta, 0, sp.pi/2))
    bypass = sp.integrate(2*sp.pi*r*(-jt.subs(theta, sp.pi/2)-1), (r, a, sp.oo))
    scale = sp.pi*a**2
    assert sp.simplify((cap+bypass).subs(match)-scale) == 0
    for contrast in (0, Q(1, 4), Q(1, 2), 1):
        formula = flow.inclusion(contrast)
        assert match[inner].subs(k, contrast) == formula["inner_gradient"]
        assert match[excess].subs(k, contrast) == formula["dipole"]
        assert sp.simplify(cap/scale).subs(match).subs(k, contrast) == formula["through"]
        assert sp.simplify(bypass/scale).subs(match).subs(k, contrast) == formula["diverted"]


def test_closed_current_for_arbitrary_rounded_return_and_azimuth():
    r, theta, phi = sp.symbols("r theta phi", positive=True)
    N, D, s, envelope = [sp.Function(name)(r) for name in ("N", "D", "s", "envelope")]
    stream = envelope*sp.sin(theta)**2/2
    normal = stream.diff(theta)/(N*s**2*sp.sin(theta))
    polar = -stream.diff(r)/(N*D*s*sp.sin(theta))
    handed = sp.Function("handed")(r, theta)
    weight = N*D*s**2*sp.sin(theta)
    current = [normal/D, polar/s, handed]
    div = sum((weight*j).diff(x) for j, x in zip(current, (r, theta, phi)))
    assert sp.simplify(div) == 0
    outgoing = sp.integrate(2*sp.pi*N*s*s*sp.sin(theta)*normal, (theta, 0, sp.pi/2))
    assert sp.simplify(outgoing-sp.pi*envelope) == 0
    assert sp.simplify(outgoing.diff(r)+(2*sp.pi*N*D*s*polar).subs(theta, sp.pi/2)) == 0


def test_local_azimuthal_difference_has_zero_normal_flux_and_finite_moment():
    x, y, z = xyz = sp.symbols("x y z", real=True)
    h = sp.symbols("h", real=True)
    r, b, theta = sp.symbols("r b theta", positive=True)
    current = h*sp.Matrix([-y, x, 0])/(1+(x*x+y*y+z*z)/b**2)**4
    assert current.dot(sp.Matrix(xyz)).expand() == 0
    assert sp.simplify(current.jacobian(xyz).trace()) == 0
    jphi = current[1].subs({x: r*sp.sin(theta), y: 0, z: r*sp.cos(theta)}).trigsimp()
    circulation = (2*sp.pi*b*jphi).subs({r: b, theta: sp.pi/2})
    density = r*sp.sin(theta)*jphi/2
    polar = sp.integrate(2*sp.pi*r*r*sp.sin(theta)*density, (theta, 0, sp.pi))
    moment = sp.integrate(polar, (r, 0, sp.oo))
    for sign in (-1, 0, 1):
        controls = flow.azimuthal(sign, 3, 2, 5)
        assert (circulation/sp.pi).subs({h: sign, b: 3}) == controls["flat_circulation_at_b_equator_over_pi"]
        assert (moment/sp.pi**2).subs({h: sign, b: 3}) == controls["flat_charge_current_moment_over_pi_squared"]


def test_closed_angular_return_and_distinct_charge_reading():
    x = sp.symbols("x", real=True)
    s = sp.sin(x)
    R, Z, h = 2, 5, -1
    row = flow.azimuthal(h, 1, R, Z)
    j = h*sp.cos(x)
    rotation = 8*sp.pi*R**5*s**4*j/3
    assert sp.integrate(rotation, (x, 0, sp.pi)) == 0
    assert sp.integrate(rotation, (x, 0, sp.pi/2))/sp.pi == row["compact_momentum_north_over_pi"]
    a = row["compact_charge_current_potential_coefficient"]*s**2*sp.cos(x)
    assert sp.trigsimp(Z*(-a.diff(x, 2)+2*a/s**2)-R**4*s**2*j) == 0


def test_reversible_loading_and_control_scope():
    forward = flow.fluxes("1/4", 3, 2)
    assert forward == {"reference": 18, "north": 6, "south": -6, "bypass": 12}
    assert flow.fluxes("1/4", 3, -2) == {k: -v for k, v in forward.items()}
    report = json.loads(json.dumps(flow.audit(), allow_nan=False))
    controls = report["unit_controls_at_k_quarter"]
    assert controls[0]["flux_per_pi"] == controls[1]["flux_per_pi"] == controls[2]["flux_per_pi"]
    assert not report["intrinsic_spin_derived"] and not report["literal_fluid_law_selected"]
    with pytest.raises(ValueError):
        flow.inclusion("-1")
