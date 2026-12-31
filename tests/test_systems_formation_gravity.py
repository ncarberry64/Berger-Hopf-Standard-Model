"""Checks of the degree-three gravitational release using spacetime and orbit data."""
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.special import roots_legendre

from bhsm.systems import formation_gravity as fg


def test_wave_shape_and_normalization():
    x, w = roots_legendre(8)
    y = (x+1)/2
    phi, psi = np.arange(12)*np.pi/6, np.arange(12)*np.pi/6
    z1 = np.sqrt(y[:, None, None])*np.exp(1j*phi[None, :, None])
    z2 = np.sqrt(1-y[:, None, None])*np.exp(1j*psi[None, None, :])
    points = np.stack(np.broadcast_arrays(z1.real, z1.imag, z2.real, z2.imag), axis=-1)
    for name, tensor in fg.tensors().items():
        h = np.einsum("...i,...j,...k,ijk->...", points, points, points, tensor)
        np.testing.assert_allclose(w@np.mean(h*h, axis=(1, 2))/2, 1/8)
        if name == "reference":
            np.testing.assert_allclose(h, np.broadcast_to((3*y[:, None, None]-2)*z1.real, h.shape),
                                       atol=1.e-14)
        if name == "hopf":
            direct = (z1**3+z2**3+np.sqrt(3)*z1*z2*(z1+z2)).real/2
            np.testing.assert_allclose(h, direct, atol=1.e-14)
        if name == "twin":
            np.testing.assert_allclose(h, (z1**3+z2**3).real/np.sqrt(2), atol=1.e-14)


def test_orbit_frequencies_and_invisible_input():
    x, basis = fg.frame(.38, .4, .82)
    v, weights = fg.sky()
    vel = v@basis
    times = np.arange(16)*np.pi/8
    circles = x*np.cos(times[:, None, None])+vel*np.sin(times[:, None, None])
    for tensor in fg.tensors().values():
        q = np.einsum("...i,...j,...k,ijk->...", circles, circles, circles, tensor)
        c = np.fft.rfft(q, axis=0)/len(times)
        np.testing.assert_allclose(c[[0, 2, 4, 5, 6, 7, 8]], 0., atol=1.e-14)
        direct = np.array([2*c[1].real, 2*c[3].real, -2*c[1].imag, -6*c[3].imag]).T
        table = fg.harmonics(x, vel, tensor)
        np.testing.assert_allclose(table, direct, atol=3.e-15)
        f = direct@np.array([0., 0., -30., 10/3])
        np.testing.assert_allclose(f, -5*(direct[:, 2]+direct[:, 3])-25*q[4], atol=3.e-14)
        assert np.max(abs(f)) > 1
        momenta = np.column_stack((np.ones(len(v)), v))
        np.testing.assert_allclose(momenta.T@((weights*f)[:, None]*momenta), 0., atol=1.e-13)


def test_two_modes_and_free_response():
    h, u, c = fg.release(0.)
    np.testing.assert_allclose(h, [0., 1., 0.], atol=1.e-14)
    np.testing.assert_allclose(u, 0., atol=1.e-14)
    np.testing.assert_allclose(c, [0., 0., -30., 10/3], atol=1.e-14)
    g = fg.generator()
    np.testing.assert_allclose(np.poly(g), [1., 0., 44/5, 0., 27/5], atol=1.e-13)
    q = fg.metric_form()
    np.testing.assert_allclose(g.T@q+q@g, 0., atol=1.e-13)
    assert np.min(np.linalg.eigvalsh(q-np.diag([7., 7., 7., 63.]))) > 0
    for t in (.19, .8, np.pi, 2*np.pi, 37., 212.):
        h, u, state = fg.release(t)
        np.testing.assert_allclose(state, expm(t*g)@c, atol=1.e-10)
        np.testing.assert_allclose([u[0], h[0]], [(state[0]+state[1])/60,
                                               -(3*state[0]+state[1])/60], atol=1.e-13)


def test_direct_characteristic_integral():
    x, basis = fg.frame(.75, 1., .65)
    v = basis[1]*.6+basis[2]*.8
    t = 1.93
    for tensor in fg.tensors().values():
        def ray(tau):
            s = tau-t
            return x*np.cos(s)+v*np.sin(s), v*np.cos(s)-x*np.sin(s)

        def derivative(tau):
            pos, vel = ray(tau)
            return 3*vel@(tensor@pos)@pos

        _, first = ray(0.)
        f0 = -5*derivative(0.)-25*first@(tensor@first)@first
        sol = solve_ivp(lambda tau, _: [-6*fg.release(tau)[0][0]*derivative(tau)],
                        (0., t), [f0], method="DOP853", atol=1.e-13, rtol=1.e-12)
        assert sol.success
        measured = fg.harmonics(x, v, tensor)@fg.release(t)[2]
        np.testing.assert_allclose(measured, sol.y[0, -1], atol=1.e-10, rtol=0.)


def exact_metric_and_connection(coords, tensor, eps):
    """Finite-amplitude comparison metric in t,x,phi,psi, with exact first derivatives."""
    t, x, phi, psi = coords
    b, c = np.sin(x), np.cos(x)
    pos, frame = fg.frame(c*c, phi, psi)
    h, u, _ = fg.release(t)
    profile = pos@(tensor@pos)@pos
    gradient = (3*frame@(tensor@pos)@pos)*np.array([1., c, b])
    scale = np.exp(eps*u[0]*profile)
    lapse = 1+eps*h[0]*profile
    diagonal = scale**2*np.array([-lapse**2, 1., c*c, b*b])
    log = np.tile(2*eps*np.r_[u[1]*profile, u[0]*gradient][:, None], (1, 4))
    log[:, 0] += 2*eps*np.r_[h[1]*profile, h[0]*gradient]/lapse
    log[1, 2] -= 2*b/c
    log[1, 3] += 2*c/b
    dg = np.array([np.diag(row*diagonal) for row in log])
    conn = (dg.transpose(2, 0, 1)+dg.transpose(2, 1, 0)-dg)/(2*diagonal[:, None, None])
    return diagonal, conn


def direct_einstein(coords, tensor):
    """Discretize Christoffel derivatives and take the complex-step amplitude variation."""
    eps = 1.e-23j
    metric, conn = exact_metric_and_connection(coords, tensor, eps)
    step = .0004
    diffs = []
    for dx in step*np.eye(4):
        values = [exact_metric_and_connection(coords+k*dx, tensor, eps)[1] for k in (-2, -1, 1, 2)]
        a, b, c, d = values
        diffs.append((a-d+8*(c-b))/(12*step))
    term = np.array(diffs).transpose(1, 2, 0, 3)+np.einsum("arc,cbs->abrs", conn, conn)
    riemann = term-term.swapaxes(-1, -2)
    ricci = riemann.trace(axis1=0, axis2=2)
    scalar = np.diag(ricci)@(1/metric)
    einstein = ricci+np.diag(metric)*(1.5-.5*scalar)
    scale = np.sqrt(metric*np.array([-1., 1., 1., 1.]))
    measured = (einstein/np.outer(scale, scale)).imag/eps.imag
    tidal = (-riemann[0, 1:, 0, 1:]/np.outer(scale[1:], scale[1:])).imag/eps.imag
    return measured, tidal


def test_spacetime_curvature_matches_direct_sky_integral():
    v, w = fg.sky()
    # Covariant time index changes the sign of the positive energy flux.
    cov = np.column_stack((-np.ones(len(v)), v))
    for tensor in fg.tensors().values():
        for t, x, phi, psi in [(1., .57, .8, .19), (1.37, 1.15, .47, .85), (2.85, .36, .6, .5)]:
            measured, tidal = direct_einstein(np.array([t, x, phi, psi]), tensor)
            pos, frame = fg.frame(np.cos(x)**2, phi, psi)
            mode, _, hess = fg.geometry(pos, frame, tensor)
            h, u, state = fg.release(t)
            sky = fg.harmonics(pos, v@frame, tensor)@state-6*u[0]*mode
            source = cov.T@((w*sky)[:, None]*cov)
            np.testing.assert_allclose(measured, source, atol=2.e-9, rtol=0.)
            def tf(a):
                return a-a.trace()*np.eye(3)/3
            weyl = tf(tidal+.5*measured[1:, 1:])
            np.testing.assert_allclose(weyl, .5*h[0]*hess, atol=2.e-9, rtol=0.)


def test_scope_and_checkpoint():
    base = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    def load(name):
        return json.loads((base/(name+".json")).read_bytes())
    row = fg.audit(load("electron"), load("forward_pressure"), load("particle_identity_history"))
    assert max(row["checks"].values()) < 1.e-11
    assert not any(row[key] for key in ("electron_formation_derived", "physical_prediction",
                                        "initial_angular_distribution_selected"))
    assert 0 < row["modes"][0]["frequency"] < 1
    assert 1 < row["modes"][1]["frequency"] < 3
    assert row["modes"][1]["clock_change"] < 0 < row["modes"][0]["clock_change"]
