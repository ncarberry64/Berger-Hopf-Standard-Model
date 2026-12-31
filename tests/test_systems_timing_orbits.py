"""Independent action coordinates, metric variation and signed timing checks."""
import json
from pathlib import Path

import numpy as np
from scipy.linalg import expm
from scipy.special import roots_legendre

from bhsm.systems import coupled_geometry, coupled_rays, coupled_response, timing_orbits as to


def orbit(tau, a1, a2, p, r):
    """Complex positions and optical tangent of a reference great circle."""
    u, v = np.exp(1j*np.array([a1, a2]))
    a = u*np.sqrt((1+p)*(1+r))/2
    b = u*np.sqrt((1-p)*(1-r))/2
    c = v*np.sqrt((1+p)*(1-r))/2
    d = v*np.sqrt((1-p)*(1+r))/2
    plus = np.exp(1j*tau)*np.array([a, c])
    minus = np.exp(-1j*tau)*np.array([b, -d])
    return plus+minus, 1j*(plus-minus)


def test_reference_canonical_form():
    tau, a1, a2, p, r = .27, .84, -.93, -.13, .71
    args = np.array([tau, a1, a2, p, r])
    position, covector = orbit(*args)
    assert abs(np.linalg.norm(position)-1) < 1.e-14
    assert abs(np.linalg.norm(covector)-1) < 1.e-14
    expected = [1, (p+r)/2, (p-r)/2, 0, 0]
    for e, want in zip(np.eye(5), expected, strict=True):
        forward = orbit(*(args+1.e-5*e))[0]
        back = orbit(*(args-1.e-5*e))[0]
        assert abs(np.vdot(covector, (forward-back)/2.e-5).real-want) < 1.e-10


def test_metric_quadratic_mean_and_harmonics():
    h = np.array([.17, -.21j, .14+.12j])
    q = np.array([.18j, -.16+.23j, -.09j, .18])
    p, r = .04, -.61
    k, values, direct = to.harmonics(np.array([p]), np.array([r]), h, q, np.array([]))
    eps, quadratic = 2.e-4, []
    for tau in .13+np.arange(20)*np.pi/10:
        (z, _), (dz, _) = orbit(tau, 0, 0, p, r)
        lat = abs(z)**2
        x, y = (p+r)/2, (p-r)/2
        v = np.array([(z.conjugate()*dz).real/np.sqrt(lat*(1-lat)),
                      x/np.sqrt(lat), y/np.sqrt(1-lat)])
        form = coupled_geometry.basis(np.array([lat]), 2)[0]
        strain = np.einsum("aij,a->ij", form, q)*z/abs(z)
        clock = coupled_rays.vertices(np.array([z]), np.array([dz]), np.array([x]),
                                       np.array([y]), 2, 0)[0, :3]@h
        actual = np.exp(1j*k*tau)@values[:, 0]
        assert abs(clock-.5*v@strain@v-actual) < 1.e-12
        for phase in (1, 1j):
            a = 2*(phase*clock).real
            b = 2*(phase*strain).real
            full = [(1+s*a)*np.sqrt(v@expm(-s*b)@v) for s in (eps, -eps)]
            quadratic.append((sum(full)-2)/(2*eps**2))
    assert abs(direct[0]-np.mean(quadratic)) < 2.e-8


def test_derivatives_on_the_orbit_square():
    nodes, weights = roots_legendre(12)
    p, r = (v.ravel() for v in np.meshgrid(nodes, nodes, indexing="ij"))
    d = to.derivative(nodes, weights)
    for axis in (0, 1):
        def evaluate(x, y):
            return to.harmonics(x, (-1)**axis*y, np.array([.1, .5j, -.1]), np.array([.2j, .1]),
                                np.array([.06, .2j]))
        k, signal, _ = evaluate(p, r)
        grad = to.gradients(d, p, r, k, signal, axis)
        i, step = [52, 66, 89], 2.e-6
        for j in (0, 1):
            dp, dr = step*np.eye(2)[j]
            plus = evaluate(p[i]+dp, r[i]+dr)[1]
            minus = evaluate(p[i]-dp, r[i]-dr)[1]
            np.testing.assert_allclose((plus-minus)/(2*step), grad[j][:, i], atol=2.e-10, rtol=0.)


def test_optical_shifts_and_torque():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def load(name):
        return json.loads((folder/(name+".json")).read_bytes())

    row = load("coupled_response")["results"]["scan"][-1]
    a, state = coupled_response.fp.ec.build(load("electron"), load("circulation"))
    response = coupled_response.Response(a, state, row["orders"])
    result = to.audit(row, response)
    assert max(result["checks"].values()) < 1.e-10
    assert result["torque"][0] > 0 > result["torque"][1]
    assert result["curvature"][0].sum() < 0 < result["transport"][0].sum()
    assert result["rate_shift"][0] > 0 > result["rate_shift"][1]
    assert result["projection_rate_shift"][0] > 0 > result["projection_rate_shift"][1]
    assert 0 < result["circuit_spread"][0] < result["instantaneous_spread"][0]
    assert not result["collective_shift_derived"] and not result["nonlinear_geometry_solved"]
