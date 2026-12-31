"""Energy on a moving proper charge contour and an independent curvature check."""
import numpy as np
import pytest

from bhsm.systems import contact_balance as cb
from bhsm.systems import electron_observer, electron_profile, electron_relative, timing_feedback
from scripts.bhsm_deformation import inputs


def test_saved_moving_balance():
    raw = inputs()
    resp, _, z, vector, _ = timing_feedback.resume(raw)
    w = resp.d.scale*vector/np.linalg.norm(vector[:resp.d.n])
    stationary = resp.p.mode.a, resp.state
    profile = electron_profile.audit(raw, stationary)
    observer = electron_observer.audit(stationary, profile)
    report = cb.measure(resp, z, w, profile, observer)
    old = electron_relative.measure(resp, z, w, profile, observer)
    rotated = cb.measure(resp, z, w*np.exp(.94j), profile, observer)
    for frame in ("energy", "normal"):
        data = report[frame]
        # Invert the earlier charge-at-fixed-energy comparison.
        m = profile["markers"]["flow"]
        ey = (m["optical_density_y"]-4*m["optical_density"]*m["scale_y"]/m["scale"])/m["scale"]**4
        expected = abs(ey/report["proper_charge_y"])*old[frame]
        np.testing.assert_allclose(data["passing"], expected, atol=1.e-11, rtol=0.)
        for k, v in data.items():
            np.testing.assert_allclose(v, rotated[frame][k], atol=1.e-11, rtol=0.)
        assert data["closure_error"] < 1.e-7
        assert data["total_over_passing"] > 1
    energy = report["energy"]
    np.testing.assert_allclose([energy[k] for k in ("passing", "pair_field", "curvature_total")],
                               [17.15614615, .82051893, 17.75762161], rtol=1.e-7)
    np.testing.assert_allclose(energy["pair_over_passing"], [.034529765, .033091875], rtol=1.e-6)
    assert report["extra_charged_rows_change"] < 1.e-7
    assert report["frame_relabel_error"] < 1.e-11
    with pytest.raises(ValueError, match="unit charged"):
        cb.measure(resp, z, w*2, profile, observer)


def test_level_relabel():
    changes = np.array([1.2j, .7-.2j, .7+1j])
    slopes = np.array([2., -.5, 1.5])
    dq, qy, dy = .2j, .8, -.4+.7j
    a = cb._follow(dq, changes, qy, slopes)
    b = cb._follow(dq+qy*dy, changes+slopes*dy, qy, slopes)
    np.testing.assert_allclose(a, b, atol=1.e-14)
    with pytest.raises(ValueError, match="regular"):
        cb._follow(dq, changes, 0., slopes)


def _ricci_scalar(metric, point):
    """Direct coordinate Christoffel calculation, independent of the conformal split."""
    def grad(fun, x):
        step = .0004
        return np.array([(fun(x-2*h)-8*fun(x-h)+8*fun(x+h)-fun(x+2*h))/(12*step)
                         for h in step*np.eye(3)])

    def connection(x):
        g = grad(metric, x)
        return .5*np.einsum("kl,ijl->kij", np.linalg.inv(metric(x)),
                            g+g.swapaxes(0, 1)-g.transpose(1, 2, 0))

    c, d = connection(point), grad(connection, point)
    ricci = (np.einsum("kkij->ij", d)-np.einsum("jkik->ij", d)
             +np.einsum("kkl,lij->ij", c, c)-np.einsum("kjl,lki->ij", c, c))
    return np.sum(ricci*np.linalg.inv(metric(point)))


def test_curvature_against_coordinate_ricci_tensor():
    # Synthetic nonconstant scale, transverse shear, and nonzero dipole.
    y, gamma, step = .61, .42, 1.e-15
    coeff = np.array([.12j, .1, .09-.1j, -.2])
    def shear(t):
        return np.einsum("i,ijk->jk", coeff, cb.coupled_geometry.basis(np.array([t]), 2)[0])

    def metric(point):
        t, phi, _ = point
        wave = np.exp(1j*phi)
        scales = np.sqrt([1/(4*t*(1-t)), t, 1-t])
        s = 1+t*t+1j*step*np.real(wave*np.sqrt(t))
        strain = np.eye(3)+1j*step*np.real(wave*shear(t))
        return s*s*np.outer(scales, scales)*strain

    value = cb._curvature(y, 1+y*y, 2*y, 2., gamma, np.sqrt(y), .5/np.sqrt(y),
                          -3*np.sqrt(y), shear(y))
    for phi in (0., np.pi/2):
        direct = _ricci_scalar(metric, np.array([y, phi, 0.])).imag/(step*2*gamma)
        np.testing.assert_allclose(direct, np.real(value*np.exp(1j*phi)), atol=1.e-7, rtol=0.)
