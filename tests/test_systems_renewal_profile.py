"""Independent checks of the traveling pattern, angular law and material reaction."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import cumulative_simpson
from scipy.interpolate import CubicSpline

from bhsm.systems import axial_response as ar, renewal_profile as pr, renewal_launch as rl
from bhsm.systems import renewal_stress as rs, return_contact as rc, mixed_induction as mi


@pytest.fixture(scope="module")
def formed():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    inputs = [json.loads((folder/(k+".json")).read_bytes())
              for k in ("parent_return", "mixed_flow", "slice_path", "coupled")]
    c, r, *_ = ar.inputs(*inputs)
    return pr.form(c, r)


def test_tip_domain():
    k = pr.K
    assert k*(k+pr.A) == pytest.approx(4.)
    assert 3*pr.A-1 == pytest.approx(pr.A+1+2*k)
    assert .5 < k/2 < 1
    assert 5*k-4 > -1 > 2-3*k


def test_label_has_correct_integral(formed):
    sol = formed
    m = sol.material
    c = sol.contact.caps
    x = c.x
    xi = np.r_[0., x]
    tau = np.r_[CubicSpline(x, m.density)(0.), m.density]
    # Integrate F' independently, away from the fractional-power tip.
    label = cumulative_simpson(tau, x=xi, initial=0.)[1:]
    assert max(abs(label[:-16]-m.F[:-16])) < 2.e-7
    np.testing.assert_allclose(m.P, 15/8*m.density*m.lam**2)
    assert sol.dx@m.P == pytest.approx(1.)
    assert (sol.dx*m.P)@(1/np.cos(x)) == pytest.approx(sol.contact.ratio)


def test_mean_pressure_and_rotation(formed):
    p = formed.contact
    c = p.caps
    q, y, v, z, w, *_ = rc.unpack(p.pose)
    angular = mi.expect(q, mi.S)/2+np.cross(y, v).sum(0)+np.cross(z, w).sum(0)
    assert np.linalg.norm(angular) < 1.e-9
    _, d, ell = rs.pressure(p)
    assert np.max(abs(ell)) < 1.e-10
    s = np.cos(c.x)
    t = np.sin(c.x)
    # New independent weak test s^4.
    source = d@rs.AXIS
    curvature = 16*np.pi**2*p.r*(np.exp(8*p.strain)-np.exp(2*p.strain))
    err = c.weight@(s**4*(source+curvature)-48*np.pi**2*p.r*formed.shear_slope*s**5*t)
    assert abs(err) < 1.e-7 and abs(c.weight@source) > 3
    assert abs(c.weight@(d[:, 0]-d[:, 1])) > .1


def test_parallel_kick_time_order():
    # One transverse plane. The radial velocity kick is parallel to the initial
    # field. Its phase gradient has no first derivative at launch.
    o, g, gp, u, up = 2.06, .07, -.3, 1.2, -.4
    def moment(t):
        a = 1+(g+1j*o)*t-.5*o**2*t*t
        return ((a*u).conjugate()*(a*up+gp*u*t)).imag
    dt = .001
    assert abs(moment(dt)-moment(-dt)) < 1.e-13
    assert (moment(dt)+moment(-dt))/dt**2 == pytest.approx(-2*o*gp*u*u)


def test_parallel_flow_reversal(formed):
    a = pr.impulse(formed, .00040389329)
    b = pr.impulse(formed, .00040389329, -1)
    assert min(a[0]) < -.43 and max(a[1]) > 0
    assert a[2] == b[2] < -1.e-5
    for i in (0, 1, 4, 5):
        np.testing.assert_allclose(a[i], -b[i], atol=1.e-14)
    J = -mi.expect(rc.unpack(formed.contact.pose)[0], mi.S)[2]/2
    # Integrated by parts against sin(x)^2, independent of the tail primitive.
    x, p, dx = formed.contact.caps.x, formed.material.P, formed.dx
    rhs = dx@(np.sin(x)**2*(a[4]-p*(dx@a[4]))+np.sin(2*x)*a[5])
    assert dx@(np.sin(2*x)*a[0]*p*J) == pytest.approx(rhs, abs=1.e-9)


@pytest.mark.parametrize("power", [2, 16, 64])
def test_adjustment_and_pressure_work(formed, power):
    """Vary normalized material directly at fixed canonical momentum."""
    E = .00040389329
    x, f2, hf, eps, price, scale2, moment = rl.response(formed, E, power)
    assert abs(moment) < 1.e-13 and 0 < price < E and scale2 > 0.
    assert min(f2[(x>.36) & (x<.43)]) < 0
    m, dx = formed.material, formed.dx
    _, _, _, _, _, _, magnetic, electric, src = rl.corrected(formed, E, eps, power)
    median = CubicSpline(x, m.density)(0.)
    f = np.arcsin(np.sqrt(m.density/median))/2
    bump = np.exp(-((x-np.pi/8)/.04)**2)*np.sin(2*x)
    op = pr.tails(x, len(x)//2, power=pr.K)

    def difference(step):
        tau = np.sin(2*(f+step*bump))**2
        tau /= dx@tau
        tail = op@tau
        lam = tail*(2-tail)
        wave = np.cos(x)*(lam*magnetic+m.lam**2/lam*electric)/2
        return dx@(wave-15/8*lam*lam*tau*src)

    step = 1.e-5
    finite = (difference(step)-difference(-step))/(2*step)
    assert finite < 0
    assert finite == pytest.approx(dx@(hf*bump), rel=3.e-5, abs=2.e-12)


def test_material_direction_from_wave_flux(formed):
    """Differentiate the actual rotating fields and moments, before reducing the flux."""
    sol = formed
    pat, m, dx = sol.contact, sol.material, sol.dx
    x, f2, _, eps, *_ = rl.response(sol, .00040389329)
    c = pat.caps
    q, y, v, z, w, *_ = rc.unpack(pat.pose)
    h, _, _ = pat.samples()
    s = np.cos(x)
    k = 1+eps*s*s
    kp = -eps*np.sin(2*x)
    u, ux = c.basis.T@y, c.slope.T@y
    J = -mi.expect(q, mi.S)[2]/2
    beta = m.P/(s*pat.ratio**2*np.sqrt(pat.r))
    strength = (dx*beta*(k-1))@(u/h)/np.sqrt(rs.CAPS[0])
    perturb = np.einsum("i,ijk->jk", strength, mi.Q)
    dq = -1j*(perturb@q-q@perturb)
    rotation = -1j*pat.omega*(mi.S[2]@q-q@mi.S[2])/2

    def angular_rate(t):
        A = k[:, None]*u+t*pat.omega*(u@mi.TURN.T)/k[:, None]
        grad = (kp[:, None]*u+k[:, None]*ux
                +t*pat.omega*((ux*k[:, None]-u*kp[:, None])@mi.TURN.T)/k[:, None]**2)
        flow = m.lam*s*np.cross(A, grad)[:, 2]/(h[:, 0]*pat.ratio)**2
        state = q+t*(dq+rotation)
        D = c.basis.T@(z+t*pat.omega*z@mi.TURN.T)
        torque = beta/h[:, 0]*(
            np.cross(A, -mi.expect(state, mi.Q))[:, 2]/np.sqrt(rs.CAPS[0])
            +np.cross(D, mi.expect(state, rc.NEUTRAL))[:, 2]/np.sqrt(rs.CAPS[1]))
        return flow, torque

    flow, torque = angular_rate(1.)
    # Degree at most two, so the odd part at +1 and -1 is the derivative.
    other, source = angular_rate(-1.)
    transport, load = (flow-other)/2, (torque-source)/2
    correction = load-m.P*(dx@load)
    integral = CubicSpline(np.r_[0., x], np.r_[CubicSpline(x, correction)(0.), correction]).antiderivative()
    Ftt = (transport+integral(x))/(J*15/8*m.lam**2)
    tau = CubicSpline(x, m.density)
    patch = CubicSpline(np.r_[0., x], np.r_[0., Ftt])
    cut = np.pi/8
    predicted = (patch(cut, 1)/tau(cut)-patch(0., 1)/tau(0.))*np.sqrt(tau(cut)/(tau(0.)-tau(cut)))/4
    assert predicted == pytest.approx(CubicSpline(x, f2)(cut), rel=1.e-4)
