"""Independent residual, adjoint and power checks for the odd axial comparisons."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import axial_material as am, return_contact as rc


@pytest.fixture(scope="module")
def prepared():
    def record(name):
        p = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
        return json.loads(p.read_text(encoding="utf8"))

    depth, parent, mixed, path, coupled = map(record, (
        "depth_response", "parent_return", "mixed_flow", "slice_path", "coupled"))
    energy = parent["results"]["contact"]["pulses"]["out"]["impulse_energy"]
    r = np.exp(float(path["log_radius"][1]))
    caps = rc.coefficients(float(mixed["results"]["induction"]["mR"]), r,
                           float(coupled["results"]["local"]["v0"]), 32)
    projected = parent["results"]["contact"]["projected_neutral"][2]
    alpha = am.orthogonal(caps, projected)
    result = am.audit(depth, parent, mixed, path, coupled)
    return r, energy, caps, projected, alpha, result


@pytest.mark.parametrize("corrected", [False, True])
def test_odd_source_at_two_sides_and_both_poles(prepared, corrected):
    _, energy, _, _, alpha, _ = prepared

    def drive(x):
        return am.corrected_target(x, energy, alpha) if corrected else am.target(x, energy)

    def radial_flux(x):
        return np.cos(x)*am.labels(x)[1]*drive(x)[3]

    x = np.array([-.99, -.68, -.15, .22, .42, 1.1])
    nu, a, b, _, source = drive(x)
    np.testing.assert_allclose(drive(-x)[-1], -source, atol=1.e-13)
    sep = 1.e-5
    slope = (radial_flux(x+sep)-radial_flux(x-sep))/(2*sep)
    natural = slope/(np.cos(x)*am.labels(x)[1])-4*b/np.cos(x)**2
    np.testing.assert_allclose(-nu*nu*a*b, source+a*natural/am.ZETA**2, atol=2.e-10)
    poles = np.array([-np.pi/2, 0., np.pi/2])
    assert np.max(abs(drive(poles)[-1])) < 1.e-20


def test_paired_power_material_force_and_orientation(prepared):
    r, energy, _, _, alpha, result = prepared
    x, dx = am.grid(144)
    nu, a, b, slope, source = am.corrected_target(x, energy, alpha, 224)
    f, lam = am.labels(x)
    c, s = np.cos(x), np.sin(x)
    p = c*lam
    for phase in [.0, .617, 1.23, 2.51]:
        orient = np.array([np.cos(phase), np.sin(phase)])
        derivative = np.array([-np.sin(phase), np.cos(phase)])
        velocity = a*nu*b[:, None]*derivative
        magnetic2 = (a/am.ZETA)**2*(slope**2+4*(b/c)**2)
        power = (source[:, None]*orient*velocity).sum(axis=1)
        assert np.max(abs(power)) < 1.e-16
        speed2 = (velocity**2).sum(axis=1)
        assert abs(.5*(dx@(p*(magnetic2+speed2)))-energy) < 1.e-15
        assert abs(dx@(f*f*c*(magnetic2-speed2))) < 1.e-15
    # Vary the width at fixed canonical field momentum, without a tail integral.
    def frozen(w):
        y = np.arctan(np.exp(-w)*s/c)
        label = (2*y+np.sin(2*y))/np.pi
        pyro = c*(1-label**2)
        return .5*(dx@(pyro*magnetic2+p**2/pyro*speed2))

    step = 1.e-19
    work = -frozen(1j*step).imag/step
    saved = result["two_sided_target"]
    assert abs(saved["width_force"]-work) < 1.e-13
    assert 0 < saved["relative_width_curvature"] < saved["relative_local_curvature"]
    m = am.inertia(x, r)
    np.testing.assert_allclose(dx@(m*(s*c)**2), saved["width_mass"], rtol=1.e-9)


def test_median_independent_second_moment(prepared):
    _, energy, caps, projected, alpha, result = prepared
    x = caps.x
    f, lam = am.labels(x)
    c = np.cos(x)
    u, ux = am.axial_reference(caps, projected)
    assert abs(caps.h@(caps.basis@(caps.weight*u))-projected) < 1.e-13
    for corrected in [False, True]:
        _, a, b, bx, _ = (am.corrected_target(x, energy, alpha)
                           if corrected else am.target(x, energy))
        moments = []
        for sign in (-1, 1):
            extra = (ux+sign*a*bx)**2-ux**2+4*((u+sign*a*b)**2-u*u)/c**2
            moments.append(caps.weight@(sign*f*extra/lam)/am.ZETA**2)
        # Even background times the reversing position. No odd speed at this phase.
        missed = -sum(moments)/2
        if corrected:
            assert abs(missed) < 1.e-18
        else:
            assert 6.e-7 < missed < 7.e-7
            assert abs(missed-result["symmetric_target"]["difference_cross_coefficient"]) < 1.e-15


@pytest.mark.parametrize("width", [0., .051, .20, .34])
def test_moving_width_multiplier(prepared, width):
    r, _, _, _, _, result = prepared
    x, dx = am.grid(96)
    s, c = np.sin(x), np.cos(x)
    d = np.exp(-width)

    def pair(w, x):
        a = np.exp(-w)
        h = np.cos(x)**2+a*a*np.sin(x)**2
        y = np.arctan(a*np.tan(x))
        f, lam = am.labels(y)
        tau = 4/np.pi*np.cos(x)**2*a/h**2
        return np.exp(w)*f*f/lam, np.cos(x)*tau*f/lam

    h = 1.e-5
    _, j = pair(width, x)
    interior = (x > .01) & (x < 1.55)
    jp = (pair(width, x+h)[1]-pair(width, x-h)[1])/(2*h)
    assert np.all(jp[interior] > (3/(8*np.sqrt(2))*c*j)[interior])
    q = c*c+d*d*s*s
    y = np.arctan(d*s/c)
    f, lam = am.labels(y)
    derivative = c*lam*(pair(width+h, x)[0]-pair(width-h, x)[0])/(2*h)
    np.testing.assert_allclose(derivative[interior],
                               (c*(f*f-2*s*j)/d)[interior], atol=1.e-6)
    # Compare the actual bare inertia on the admissible broadened family.
    z = np.sqrt(2*d*d-1+(1-d*d)**2*s*s)
    f2 = s*z/q
    fx = -(1-2*c*c*(1-d*d)/q)/(2*z)
    fw = c*d*d*s/(q*z)
    join = 2*am.ZETA*r
    X = (4*fx**2+3*((1+f2)/(1+s)+(1+s)/(q*q*(1+f2))))/join**2
    volume = dx*np.pi**4*join**7/2*c**3*lam
    I = volume@(1+X**3)
    mass = volume@((1+X**3-3*X**2/(4*I*I))*fw**2)/r
    assert mass > result["width"]["minimum_inertia"]


def test_exact_floor_integrals_and_budget(prepared):
    _, _, _, _, _, result = prepared
    def weight(x):
        return np.cos(x)**3*(1-((2*x+np.sin(2*x))/np.pi)**2)

    q = quad(weight, 0., np.pi/2)[0]
    u = quad(lambda x: weight(x)*np.sin(2*x)**2/4, 0., np.pi/2)[0]
    assert abs(q-22528/(4725*np.pi**2)) < 1.e-13
    assert abs(u-15675392/(38201625*np.pi**2)) < 1.e-13
    assert result["width"]["necessary_frequency"] > 149
    target = result["two_sided_target"]
    assert 0.0089 < target["necessary_drive_norm"] < target["drive_norm"]
    assert not result["physical_prediction"] and not result["restoration_established"]
