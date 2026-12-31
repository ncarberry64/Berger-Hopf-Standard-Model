"""Checks on charge, proper lengths and the motion of their evaluation surface."""
import json
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
from scipy.linalg import expm
from scipy.special import roots_legendre

from bhsm.systems import coupled_response as cp
from bhsm.systems import deformation_fields as df, deformation_marker as mark, deformation_matter as dm


def test_zero_and_proper_length_against_finite_surfaces():
    # An analytic non-axisymmetric surface with a sheared metric.
    n = 9
    phi, psi = np.meshgrid(*(2*[2*np.pi*np.arange(n)/n]), indexing="ij")
    u = .08*np.sin(phi)-.1*np.cos(psi)
    w = .06*np.cos(psi+phi)
    rho, scale = np.zeros((2, 4, 4, n, n))
    shear = np.zeros((4, 4, n, n, 3, 3))
    rho[0, 1], rho[0, 3] = 1., .15
    rho[1, 0], rho[1, 1] = u, .35*u
    rho[2, 0], rho[3, 0] = w, u*w
    scale[0, 0], scale[0, 2] = 1., .1
    scale[1, 0], scale[1, 1], scale[2, 0] = -.2*u, u, .5*w
    m = np.array([[.5, .2, .4], [.2, -.35, .4], [.4, .4, -.15]])
    k = np.array([[.6, -.1, .25], [-.1, -.3, .6], [.25, .6, -.3]])
    shear[1, 0] = u[..., None, None]*m
    shear[1, 1] = u[..., None, None]*k
    shear[2, 0] = w[..., None, None]*k
    zero = mark._zero(rho)
    for axis in (0, 1):
        numbers = mark._length(zero, scale, shear, axis)
        p, q = 2, 1
        angle, other = phi[p, q], psi[p, q]
        a, b = u[p, q], w[p, q]
        da = .08*np.cos(angle) if axis else .1*np.sin(other)
        db = -.06*np.sin(angle+other)
        def finite(t):
            d = 0.
            for _ in range(6):
                d = -(.15*d**3+t*a*(1+.35*d)+t*t*b+t**3*a*b)
            dr = -(t*da*(1+.35*d)+t*t*db+t**3*(a*db+b*da))/(1+.45*d*d+.35*t*a)
            tangent = np.zeros(3, complex)
            tangent[0] = dr/np.sqrt(1-4*d*d)
            tangent[2-axis] = np.sqrt(.5+(1 if axis else -1)*d)
            metric = expm(t*a*(m+d*k)+t*t*b*k)
            s = 1.+.1*d*d+t*a*(d-.2)+t*t*b/2
            return d, s*np.sqrt(2*tangent@metric@tangent)
        samples = .1*np.exp(2j*np.pi*np.arange(16)/16)
        actual = np.array([finite(t) for t in samples])
        for i in range(3):
            derivative = (samples**(-1-i))@actual/len(samples)
            np.testing.assert_allclose(derivative, [zero[i][p, q], numbers[i][p, q]],
                                       atol=1.e-11, rtol=0.)


def test_polar_weights_and_positive_integral():
    y, w = roots_legendre(72)
    bg = NS(y=(y+1)/2, w=w/2)
    grid = bg.y
    weights, half = mark._weights(bg, 32)
    for i in (0, 1):
        for j in (0, 1):
            f = (2*grid)**(i/2)*(2-2*grid)**(j/2)
            # For i=j=1, sqrt(1-4 delta^2)=1-2 delta^2+...
            expect = [1, i-j, -.5*(i+j)-i*j, .5*(i-j)]
            np.testing.assert_allclose(weights[i, j]@f, expect, atol=1.e-9, rtol=0.)
    assert abs(half@(grid**5)-(1-2.**-6)/6) < 1.e-12


def test_first_circumference_and_cubic_fundamental():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def read(key):
        return json.loads((path/(key+".json")).read_bytes())
    a, state = cp.fp.ec.build(read("electron"), read("circulation"))
    row = read("coupled_response")["results"]["scan"][-1]
    response = cp.Response(a, state, row["orders"])
    z, v = cp.restore_leading(response, row)
    unit = v/v[np.argmax(abs(v[:response.d.n]))]
    bg = df.background(response)
    first = df.first_fields(bg, response, df.fundamental(bg, response, z), unit)
    dm.start(bg, response, first, unit)
    run = NS(bg=bg, fields=first, z=z)
    second = {}
    for key in df.EVEN:
        empty = [NS(rows=0*t.rows) for t in bg.ket]
        blank = NS(u=0*bg.S, q=0*first[df.A].q, ket=empty, bra=empty)
        second[key] = NS(field=blank, mirror=blank)
    one = mark.marker(run, second, None)
    three = mark.marker(run, second, first[df.A])
    gradient = read("joint_equilibrium")["results"]["marker"]["charge_y_derivative"]
    expected = response.observable(gradient).sum(axis=0)@unit
    assert abs(complex(*one["circle"][0])-expected) < 1.e-10
    third_increment = complex(*three["circle"][2])-complex(*one["circle"][2])
    assert abs(third_increment-expected) < 1.e-10
    assert abs(three["reference_charge"][0]-.968721992) < 1.e-9
    assert three["moving_cut"][0] > .14
    assert max(three["checks"].values()) < 1.e-8
