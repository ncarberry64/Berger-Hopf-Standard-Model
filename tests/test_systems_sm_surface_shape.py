"""Separate checks of Maxwell traction, curvature, volume and the neutral direction."""
from fractions import Fraction
from math import cos, exp, pi, sin, sqrt

import numpy as np
from scipy.integrate import quad

from bhsm.systems import sm_surface_shape as shape


def test_flat_mode_spectrum():
    for b in (-.35, 0., .5, 1.25):
        for n in range(1, 8):
            assert abs(shape.stiffness(0., b, n)-(n-1)*(n-2-2*b)) < 1.e-12
    assert shape.stiffness(0., 0., 2) == shape.stiffness(0., 0., 1) == 0.
    assert shape.stiffness(0., .1, 0) > 0 > shape.stiffness(0., .1, 2)


def test_uniform_displacement_at_fixed_charge():
    for x in (.01, .5, 1., 1.2):
        h, c = sin(x), cos(x)
        for b in (0., 1.):
            def outward(y):
                return (2*c+b)*(h/sin(y))**4-b-2*h*cos(y)/sin(y)
            step = x*1.e-5
            slope = -h*(outward(x+step)-outward(x-step))/(2*step)
            assert abs(slope-shape.stiffness(x, b, 0)) < 2.e-8


def test_harmonic_response_and_curvature_limit():
    for x in (.005, .1, 1., pi/2):
        for n in (1, 2):
            assert abs(shape.integrated(x, n)-shape.response(x, n)) < 1.e-9
        assert shape.response(x, 1) > 0
        assert abs(shape.stiffness(x, shape.pressure_cap(x), 2)) < 1.e-12
    x = .001
    assert abs(shape.pressure_cap(x)/x**5-4/(3*pi)) < 1.e-6


def test_quadrupole_is_first_after_translation():
    for x in (.2, 1., 1.4):
        caps = [(n-1)*(n+2)/(2*shape.integrated(x, n))-2*cos(x) for n in range(2, 9)]
        assert all(np.diff(caps) > 0)
        assert abs(caps[0]-shape.pressure_cap(x)) < 1.e-9
        assert shape.stiffness(x, caps[0]/2, 1) < 0 < shape.stiffness(x, caps[0]/2, 2)
    assert shape.stiffness(.2, 0., 0) > 0 > shape.stiffness(1.2, shape.pressure_cap(1.2), 0)


def test_exact_cubic_descent_and_independent_energy_integrals():
    assert [row[2] for row in shape.series()] == [3, 0, 0, Fraction(-4, 35), Fraction(3, 35)]
    for u in (-.02, -.01, .01, .02):
        a, c = exp(-u/2), exp(u)
        assert abs(a*a*c-1) < 1.e-14
        area, field = shape.spheroid(u)
        # Confocal potential integrated directly over the full exterior.
        value = quad(lambda t: .5/((t+a*a)*sqrt(t+c*c)), 0., np.inf)[0]
        assert abs(value-field) < 1.e-10
        change = area+2*field-3
        assert change*u < 0
        assert abs(change/u**3 - (-4+3*u)/35) < .1*u*u


def test_scope_and_reproducibility():
    data = shape.audit()
    assert not data["physical_prediction"] and not data["electron_boundary_condition_derived"]
    assert data["empirical_reference"] is None and data["relative_error"] is None
    assert data == shape.audit()
