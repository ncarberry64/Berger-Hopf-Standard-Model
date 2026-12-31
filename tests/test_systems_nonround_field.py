"""Independent checks of the moving longitudinal cap, shift and wall work."""
import json
from math import pi, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.linalg import eigh

from bhsm.systems import nonround_field as nf
from bhsm.systems import passage_modes as pm


def geometry(grid, t):
    x = grid.chi
    win = np.sin(2*x)**2
    radius = 2.1*np.exp(.15*t)
    c = radius*np.exp(-.06*t*win)
    a = radius*np.exp(.05*t*win)*np.cos(x)
    b = radius*np.exp(-.05*t*win)*np.sin(x)
    fiber = np.sqrt(a*a+b*b)
    orbit = a*b/fiber
    lapse = np.exp(.08*t*np.cos(4*x))
    beta = (.04+.06*t)*np.sin(4*x)
    z = (2*x-.5*np.sin(4*x))/pi
    eta = 1/c**2+3*(np.cos(x)/a)**2+3*(np.sin(x)/b)**2-(beta/lapse)**2
    k = 4*pi**2*fiber**5*(4*z*(1-z))*(1+eta**3)
    wall = radius/(2*np.sqrt(np.cosh(.1*t)))
    return dict(lapse=lapse, shift=beta, radial=c, orbit=orbit, coupling=k,
                wall_lapse=np.exp(-.08*t), mass=(1.2*wall*(1+.05*t))**2,
                wall_radius=wall)


def round_data(grid, r, alpha, m, rate=1.):
    rho = 2*grid.chi
    z = (rho-.5*np.sin(2*rho))/pi
    k = alpha/r*(4*z*(1-z))
    return nf.assemble(grid, rate*r, 0., 2*r, r*np.sin(rho), k, rate*r, m, r)


@pytest.mark.parametrize("order,points,beta", [(6, 64, .01), (12, 96, .5), (16, 96, 4.)])
def test_round_matrices_and_both_frequency_signs(order, points, beta):
    grid = nf.basis(order, points)
    alpha, rate = 3.1, .42
    block = round_data(grid, 1.13, alpha, alpha/beta, rate)
    d, v = pm.radial(order)
    wall = beta*np.outer(v, v)
    np.testing.assert_allclose(grid.trace, v, atol=5.e-10, rtol=0.)
    np.testing.assert_allclose(block.mass*(3*alpha*rate), np.eye(order)+wall, atol=3.e-9)
    np.testing.assert_allclose(block.stiffness*(3*alpha/rate), np.diag(d)+3*wall, atol=1.e-8)
    np.testing.assert_array_equal(block.drift, 0.)
    j = np.kron([[0., 1.], [-1., 0.]], np.eye(order))
    frequencies = np.linalg.eigvals(j@block.H)/rate
    q, _, _ = pm.modes(beta, order, order)
    np.testing.assert_allclose(np.sort(frequencies.imag), np.r_[-q[::-1], q], atol=3.e-9)
    assert max(abs(frequencies.real)) < 1.e-9


def test_pole_residue_and_signed_current_response():
    grid = nf.basis()
    beta = 1.23
    b = round_data(grid, 1.7, 3., 3./beta, .47)
    q, w, _ = pm.modes(beta, 12, 3)
    signs = np.array([1., -1.])
    for frequency, fraction in zip(q, w):
        h = 1.e-5
        residue = h/2*(nf.exchange(b, frequency+h)-nf.exchange(b, frequency-h))
        vertex = (1+signs*frequency)*sqrt(1.5*fraction/frequency)
        np.testing.assert_allclose(residue, np.outer(vertex, vertex), atol=1.e-8, rtol=1.e-8)
        assert residue[0, 1].real < 0
    negative = nf.exchange(b, -3.01)
    positive = nf.exchange(b, 3.01)
    np.testing.assert_allclose(negative, positive[::-1, ::-1].conj(), atol=1.e-12)


def test_pressure_per_action_with_round_kinetic_law():
    grid = nf.basis(12)
    r, alpha, m = 1.21, 7.32, 4.
    b = round_data(grid, r, alpha, m, 1/r)
    y, columns = eigh(b.stiffness, b.mass)
    omega = sqrt(y[0])
    v = columns[:, 0]
    q = sqrt(2/omega)*v
    p = sqrt(2*omega)*(b.mass@v)
    trace, scalar = 0., 0.
    for state in ((q, 0*p), (0*q, p)):
        assert b.energy(*state) == pytest.approx(omega)
        g = b.gradients(*state)
        # Proper coordinate lapse is fixed. Two quadratures average one cycle.
        trace -= .5*(g["radial"]@b.radial+g["orbit"]@b.orbit
                     +5*g["coupling"]@b.coupling+2*m*g["mass"]+r*g["wall_radius"])
        scalar -= m*g["mass"]
    freq, w, _ = pm.modes(alpha/m, 12, 1)
    expected = omega*(1+2*(1-3/freq[0]**2)*w[0])
    assert trace == pytest.approx(expected, abs=2.e-10)
    assert trace+2*scalar == pytest.approx(omega, abs=2.e-10)


def test_shifted_legendre_transform_and_source_conjugates():
    grid = nf.basis(6)
    b = nf.assemble(grid, **geometry(grid, .47))
    rng = np.random.default_rng(73)
    q, v = rng.normal(size=(2, 6))
    j0, jx = .47, -.72
    flux = grid.value@q
    slope = grid.prime@q
    speed = grid.value@v-b.shift*slope
    phi = (j0-grid.trace@q)/b.m
    x = -(jx+grid.trace@v/(sqrt(3)*b.clock))/b.m
    pi_bulk = b.radial*speed/(3*b.coupling*b.orbit*b.lapse)
    p = grid.value.T@(grid.weights*pi_bulk)-grid.trace*x/sqrt(3)
    np.testing.assert_allclose(b.rhs(q, p, j0, jx)[0], v, atol=1.e-10)
    dq, dp = b.rhs(q, p, j0, jx)
    np.testing.assert_allclose(b.wall(q, p, j0, jx), [phi, x], atol=1.e-10)
    full = np.r_[q, p, j0, jx]
    np.testing.assert_allclose(b.matrix@full, np.r_[-dp, dq, b.clock*phi, b.clock*x],
                               atol=1.e-10)
    np.testing.assert_array_equal(b.matrix, b.matrix.T)
    bulk = (pi_bulk*(speed/2+b.shift*slope)
            + b.lapse/(6*b.coupling*b.orbit)*(slope**2/b.radial
                                              +3*b.radial*flux**2/b.orbit**2))
    wall = b.clock*(.5*b.m*(phi**2+x**2)+jx*x)
    assert b.energy(q, p, j0, jx) == pytest.approx(grid.weights@bulk+wall, abs=1.e-11)
    grad = b.gradients(q, p, j0, jx)
    np.testing.assert_allclose(grad["shift"], grid.weights*pi_bulk*slope, atol=1.e-12)
    assert np.linalg.eigvalsh(b.H)[0] > 0.
    # The same coordinate-time rescaling must act on N, beta and N_b.
    assert (grad["lapse"]@b.lapse+grad["shift"]@b.shift+grad["wall_lapse"]*b.wall_lapse
            == pytest.approx(b.energy(q, p, j0, jx), abs=1.e-11))


def test_moving_coefficients_and_current_work():
    grid = nf.basis(6)
    state = np.r_[.7, -.3, np.zeros(4), .03, -.012, np.zeros(4), 0., 0.]

    def read(t, y):
        data = geometry(grid, t)
        b = nf.assemble(grid, **data)
        return b, (y[:6], y[6:12], .7-.2*t, -.2+.1*t*t)

    def rhs(t, y):
        b, args = read(t, y)
        d = geometry(grid, t+1.e-22j)
        geo = sum(np.sum(value*(np.imag(d[name])/1.e-22))
                  for name, value in b.gradients(*args).items())
        phi, x = b.wall(*args)
        source = b.clock*(-.2*phi+.2*t*x)
        return np.concatenate((*b.rhs(*args), [geo, source]))

    start, end = .21, .32
    sol = solve_ivp(rhs, (start, end), state, method="DOP853", atol=1.e-13, rtol=1.e-11)
    assert sol.success
    finish = sol.y[:, -1]
    b0, args0 = read(start, state)
    b1, args1 = read(end, finish)
    assert min(abs(finish[-2:])) > 1.e-5
    assert (b1.energy(*args1)-b0.energy(*args0)
            == pytest.approx(finish[-2:].sum(), abs=2.e-9))


def test_round_audit_and_invalid_data():
    root = Path(__file__).resolve().parents[1]
    weak = json.loads((root/"artifacts/systems/weak.json").read_bytes())
    audit = nf.audit(weak)
    json.dumps(audit, allow_nan=False)
    assert not audit["physical_prediction"]
    assert audit["frequency_signs"] == [-1, 1]
    with pytest.raises(ValueError, match="resolution"):
        nf.basis(20, 32)
    data = geometry(nf.basis(), 0.)
    for name in ("lapse", "radial", "coupling", "orbit", "mass", "wall_radius", "wall_lapse"):
        with pytest.raises(ValueError, match="field coefficients"):
            nf.assemble(nf.basis(), **{**data, name: 0.})
