"""Finite moving-surface tests independent of the stored pressure and winding numbers."""
import json
from math import cos, pi, sin, sqrt
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import finite_link as link


I = np.eye(2)
X, Y, Z = np.array([[[0., 1], [1, 0]], [[0., -1j], [1j, 0]], np.diag([1., -1])])
SIG = np.array([X, Y, Z])
C, D = -8/9, 1/18
G = 1/(16*pi*pi)


def frame(x, y, z):
    n = np.array([sin(y)*cos(z), sin(y)*sin(z), cos(y)])
    v = np.array([cos(y)*cos(z), cos(y)*sin(z), -sin(y)])
    w = np.array([-sin(z), cos(z), 0])
    R = np.einsum("ab,bij->aij", [n, v, w], SIG)
    return R, cos(x/2)*I+1j*sin(x/2)*R[0]


def test_direct_spinor_sources_and_shell_balance():
    for x, y, z in [(1.2, .8, .3), (.2, 1.5, -1.), (2.4, 2., 2.7)]:
        frame_sig, plus = frame(x, y, z)
        minus = plus.conj().T
        A, B = link.amplitudes(C, D, x)
        u, w, ref = A*minus[:, 0], B*plus[:, 0], minus[:, 1]
        assert abs(np.vdot(u, ref)) < 1.e-12
        assert np.vdot(u, u)+np.vdot(w, w)-np.vdot(ref, ref) == pytest.approx(C*cos(x))
        current = np.array([2*np.vdot(u, s@w).real for s in frame_sig])
        np.testing.assert_allclose(current, D*np.array([cos(x)*cos(y), -sin(y), 0]), atol=1.e-14)
        w, p, q = link.enclosed(C, x)
        n = lambda t: sum(a*a for a in link.amplitudes(C, D, t))
        assert p == pytest.approx(2/pi*quad(lambda t: n(t)*sin(t)**2, 0, x)[0])
        assert q == pytest.approx(p+w)


def test_moving_charge_continuity_maxwell_and_comoving_map():
    x, y, z = .92, 1.41, .83
    radius = 1.36
    c, s, mu = cos(x), sin(x), cos(y)
    frame_sig, plus = frame(x, y, z)
    rate = 3*D/C
    for eta in [.3, 2., 8.]:
        def rotated(t):
            a, b = cos(rate*t), sin(rate*t)
            return np.array([[a, b], [-b, a]])@np.array([
                [c, -s, 0., 0.], [s*mu, c*mu, -sin(y), 0.]])
        u, v = rotated(eta)
        A, B = link.amplitudes(C, D, np.arccos(u[0]))
        upper = A*plus.conj().T[:, 0]
        lower = B*np.exp(-1j*rate*eta)*plus[:, 0]
        j = np.array([2*np.vdot(upper, a@lower).real for a in frame_sig])
        np.testing.assert_allclose(j, D*v[1:], atol=1.e-14)
        step = 1.e-5
        derivative = (rotated(eta+step)[0]-rotated(eta-step)[0])/(2*step)
        assert C*derivative[0] == pytest.approx(3*D*v[0])
        # -Z d_eta E equals the physical current in conformal units.
        np.testing.assert_allclose(G*C*derivative[1:]/6, G*j/2, atol=1.e-12)
        w = np.diag(np.exp(1j*rate*eta*np.array([1., -1.])))@plus.conj().T@plus.conj().T
        new = frame(np.arccos(u[0]), np.arccos(v[0]/sqrt(1-u[0]**2)), z-rate*eta)[1]
        np.testing.assert_allclose(w, new.conj().T@new.conj().T, atol=1.e-14)
        # Normal boosts leave radial electric tension unchanged.
        speed = rate*v[0]/sqrt(1-u[0]**2)
        energy = G*C*C*(1-u[0]**2)/(72*pi**2*radius**4)
        assert (-energy+speed**2*energy)/(1-speed**2) == pytest.approx(-energy)


def test_winding_form_with_common_electric_rephasing():
    # Derivatives in the moving coordinate basis (time, chi, theta, phi).
    # Compare all components of the gauged three-form before/after rephasing.
    def value(x, phase):
        eta, chi, th, phi = x
        _, plus = frame(chi, th, phi)
        raw = plus.conj().T@plus.conj().T
        h = np.diag(np.exp(1j*(phase@x)*np.array([1., -1.])))
        a = np.array([-G*C*cos(chi)/6, 0., 0., 0.])
        return h.conj().T@raw@h, a+phase

    def three_form(x, phase):
        T, a = value(x, phase)
        step = 1.e-5
        derivatives = []
        for direction in np.eye(4):
            A, b = value(x+step*direction, phase)
            U, v = value(x-step*direction, phase)
            derivatives.append(((A-U)/(2*step), (b-v)/(2*step)))
        dT, da = map(np.array, zip(*derivatives))
        tau = 1j*Z
        th = T.conj().T@(dT+a[:, None, None]*(tau@T-T@tau))
        F = (da-da.T)[:, :, None, None]*(tau+T.conj().T@tau@T)
        out = []
        for i in range(4):
            j, k, l = [r for r in range(4) if r != i]
            terms = (th[j]@(th[k]@th[l]-th[l]@th[k])
                     -th[j]@F[k, l]-th[k]@F[l, j]-th[l]@F[j, k])
            out.append(np.trace(terms).real/(8*pi*pi))
        return np.array(out)

    x = np.array([.7, 2.1, .91, 1.19])
    raw = three_form(x, np.zeros(4))
    transform = three_form(x, np.array([.8, -1.3, .21, 1.24]))
    np.testing.assert_allclose(raw, transform, atol=3.e-10)
    assert raw[0] == pytest.approx(-sin(x[1])**2*sin(x[2])/(2*pi*pi))
    assert abs(raw[1]) < 1.e-11  # exact zero winding across the moving latitude
    assert abs(raw[3]) > 1.e-7   # the electric field changes a tangential component


def test_maxwell_energy_and_pressure_from_field_components():
    data = link.loading(C, D, 1/16)
    for R in [1., 1.9, 3.4]:
        def parts(x, y):
            electric = G*C*sin(x)/(6*R*R)
            magnetic = 0.
            return 8*np.array([electric**2, magnetic**2])  # Z=16
        def mean(x, i):
            return quad(lambda y: parts(x, y)[i]*sin(y)/2, 0, pi)[0]
        for i, field in enumerate(("electric", "magnetic")):
            energy = 4*pi*R**3*quad(lambda x: mean(x, i)*sin(x)**2, 0, pi)[0]
            assert R*energy == pytest.approx(data[field+"_R_energy"])
        radial = R**4*(mean(pi/2, 1)-mean(pi/2, 0))
        assert radial == pytest.approx(data["equatorial_R4_Tnn"])
    assert data["maximum_normal_speed"] == pytest.approx(3/16)
    with pytest.raises(ValueError):
        link.amplitudes(C, 1-abs(C), 0)


def test_transverse_dirac_residual_with_cartesian_spin_connection():
    # Differentiate in the polar frame and project out every motion proportional
    # to the original upper/lower directions, including mass and common phase.
    for d in [D, .02, .11]:
        angle = .71
        def spinor(p):
            R, U = frame(*p)
            c = cos(p[0])*cos(angle)+sin(p[0])*cos(p[1])*sin(angle)
            a, b = link.amplitudes(C, d, np.arccos(c))
            return np.array([a*U.conj().T[:, 0], b*np.exp(-1j*angle)*U[:, 0]])

        for phi in [.1, 1.49, 3.74]:
            p = np.array([pi/2, pi/2, phi])
            spin = spinor(p)
            (r, t, f), plus = frame(*p)
            upper, lower = plus.conj().T[:, 0], plus[:, 0]
            assert abs(np.vdot(upper, lower)) < 1.e-14
            h = 1.e-5
            operator = np.zeros_like(spin)
            for sig, e, connection in zip([r, t, f], np.eye(3), [0*I, .5j*f, -.5j*t]):
                deriv = (spinor(p+h*e)-spinor(p-h*e))/(2*h)
                operator += -1j*(deriv+spin@connection.T)@sig.T
            off = [np.vdot(lower, operator[1]), np.vdot(upper, operator[0])]
            A, B = link.amplitudes(C, d, pi/2)
            np.testing.assert_allclose(off, [1.5*B*np.exp(-1j*angle), -1.5*A], atol=1.e-8)
            assert np.linalg.norm(off) == pytest.approx(1.5)


def test_compact_cap_keeps_degree_at_decreasing_cost():
    last = 4
    for n in [1, 4, 16, 64, 256]:
        end = pi/n
        volume, cost = link.contracted_cap(end)
        direct = quad(lambda x: (n*sin(x))**2+2*sin(n*x)**2, 0, end)[0]*2/pi
        degree = quad(lambda x: -2*n*sin(n*x)**2/pi, 0, end)[0]
        assert degree == pytest.approx(-1.)
        assert cost == pytest.approx(direct) and cost < last
        assert volume >= 1/n**3
        last = cost
    assert link.required_volume(1., 0.) == pytest.approx(2*pi*pi)
    assert link.flux_ceiling(1., 0., 0., 0.) == 0
    with pytest.raises(ValueError):
        link.flux_ceiling(1., -1., 0., 0.)


def test_local_inverse_inequalities():
    rng = np.random.default_rng(139)
    for _ in range(100):
        a = rng.normal(size=(4, 3))
        b, e, k = rng.normal(size=(3, 3))
        k = k/np.linalg.norm(k)
        K = np.linalg.norm(a[1:], ord=2)
        spatial = abs(np.linalg.det(a[1:])+b@a[1:]@k)/(2*pi*pi)
        assert spatial <= 1/link.required_volume(K, np.linalg.norm(b))
        time = abs(np.linalg.det(a[:3])+(b[2]*a[0]+e[0]*a[2]-e[1]*a[1])@k)/(2*pi*pi)
        assert time <= link.flux_ceiling(K, np.linalg.norm(a[0]), abs(b[2]), np.linalg.norm(e[:2]))


def test_saved_inputs_and_limits():
    data = Path(__file__).resolve().parents[1]/"artifacts/systems"
    args = [json.loads((data/(k+".json")).read_bytes()) for k in
            ("flow_support", "knot_response", "electron")]
    row = link.audit(*args)
    assert row["total_winding"] == -1 and row["north_winding"] == "-0.5"
    assert row["local_continuity_in_comparison"] and not row["fixed_pattern_solves_Dirac"]
    assert not row["physical_prediction"] and not row["closed_parent_balance"]
    args[1]["results"]["formation"]["formation"]["charge_cosine_over_q_per_volume"] = "0"
    with pytest.raises(ValueError, match="saved compact"):
        link.audit(*args)
