"""Independent checks of the tangential ADM readout and the relative level."""
import numpy as np
import pytest

from bhsm.systems import coupled_shift, electron_observer, electron_profile
from bhsm.systems import electron_relative as er
from bhsm.systems import timing_feedback
from scripts.bhsm_deformation import inputs


@pytest.fixture(scope="module")
def saved():
    raw = inputs()
    resp, _, z, vector, _ = timing_feedback.resume(raw)
    w = resp.d.scale*vector/np.linalg.norm(vector[:resp.d.n])
    stationary = resp.p.mode.a, resp.state
    profile = electron_profile.audit(raw, stationary)
    return resp, z, w, profile, electron_observer.audit(stationary, profile)


def test_relative_marker(saved):
    resp, z, w, profile, observer = saved
    report = er.measure(*saved)
    np.testing.assert_allclose([report[k] for k in ("normal", "energy", "tilt", "level_shift_energy")],
                               [2.698787748, 2.641423905, .019715291, .131444877], rtol=1.e-7)
    assert max(report[k] for k in ("boost_error", "trace_error", "relabel_error")) < 1.e-12
    rotated = er.measure(resp, z, w*np.exp(1.23j), profile, observer)
    np.testing.assert_allclose(list(report.values()), list(rotated.values()), atol=1.e-12)
    with pytest.raises(ValueError, match="common interior"):
        er.measure(resp, z, w, profile, dict(at_marker=dict(y=.5)))


def test_frame_under_additional_tilt():
    # Use an anisotropic diagonal total pressure and independent background fluxes.
    h = np.array([1.4, 1.8])
    current, flux = np.array([.3, -.08]), np.array([.02, .1])
    p = np.array([.6+.2j, -.03j])
    b = np.array([-.18+.2j, .51j])
    start = er._frame(.1, .4j, p, h, current, flux)
    end = er._frame(.1-b@current, .4j-2*b@flux, p-h*b, h, current, flux)
    np.testing.assert_allclose(start, end, atol=1.e-15)
    np.testing.assert_allclose(start, [.1-current@(p/h), .4j-2*flux@(p/h)])


def test_adm_using_coordinate_divergence():
    # Use a large scale gradient to expose terms small on the saved state.
    y, s, sy, gamma = .64, 1.3, .24, .3
    z, u = 1.1+.14j, .4+.2j
    shifts = np.array([.1, .6j, -.2, -.09, .5j, .2j])
    tensor = np.array([.2, -.1j, .15j, .3])
    def derivative(fun, t):
        d = .0002
        return (fun(t-2*d)-8*fun(t-d)+8*fun(t+d)-fun(t+2*d))/(12*d)

    def scale(t):
        return s+sy*(t-y)

    def frame(t):
        return scale(t)*np.sqrt([1/(4*t*(1-t)), t, 1-t])

    def shear(t):
        return np.einsum("i,ijk->jk", tensor, er.coupled_geometry.basis(np.array([t]), 2)[0])

    def beta(t):
        radial, phi, psi = coupled_shift.harmonics(np.array([t]), 1, len(shifts)//2)
        v = np.array([1j*radial[0]@shifts, phi[0]@shifts, psi[0]@shifts])
        return scale(t)*v/frame(t)

    def mixed(t):
        h = frame(t)
        g = np.diag(h*h)
        b = beta(t)
        db = np.array([derivative(beta, t), 1j*b, np.zeros(3)])
        lie = b[0]*np.diag(derivative(lambda r: frame(r)**2, t))+db@g+g@db.T
        perturb = 2*g*u/scale(t)+np.outer(h, h)*shear(t)
        k = np.linalg.solve(g, lie+1j*z*perturb)/(2*scale(t))
        return np.prod(h)*(k-np.eye(3)*np.trace(k))

    # For an angular Killing field the divergence is a density derivative.
    div = (derivative(mixed, y)[0, 1:]+1j*mixed(y)[1, 1:])/np.prod(frame(y))
    expected = s**4*div/(gamma*frame(y)[1:])
    actual = er._momentum(y, s, sy, gamma, z, u, shear(y), shifts)
    np.testing.assert_allclose(actual, expected, rtol=1.e-7, atol=1.e-8)
