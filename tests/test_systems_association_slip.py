"""Check the optical generator independently of Fourier integration and modal products."""
import numpy as np
import pytest
from scipy.special import roots_legendre

from scripts import bhsm_moving_association as driver
from bhsm.systems import association_slip as sl, association_timing as clocks


def direct(run, u, theta, t, step):
    """Perturb the radial canonical covector at fixed tangential components."""
    length = np.sqrt(1+2*u*step+step**2)
    z, dz, x, y = sl.orbit((u+step)/length, theta, t)
    s = abs(z)**2
    v = np.stack(((z.conj()*dz).real/np.sqrt(s*(1-s)), x/np.sqrt(s), y/np.sqrt(1-s)), axis=-1)
    h, q, b = sl.kin.geometry(run.response, run.w, z, False)
    return length*(h-.5*np.einsum("...ij,...i,...j->...", q, v, v)-(b*v).sum(axis=-1))


@pytest.mark.parametrize("index", [1, 2])
def test_half_and_full_generator_against_raw_tensors_and_covector_difference(index):
    run = driver.mode.linear(driver.inputs(), index, 16)
    poly = sl.geometry(run)
    u, w = roots_legendre(49)
    theta = np.arange(98)*np.pi/49
    gen = sl.integrate(poly, run.z, u[:, None], theta[None, :], 50)
    dy = sl._gradient(u, w, gen)
    t, weights = roots_legendre(164)
    for i, j in ((8, 41), (24, 9), (35, 73)):
        a, b = u[i], theta[j]
        for count in (1, 2):
            end = count*np.pi
            times = (t+1)*end/2
            h = direct(run, a, b, times, 0.)
            check = sl.vertex(poly, *sl.orbit(a, b, times))
            np.testing.assert_allclose(h, check, rtol=1.e-7, atol=2.e-12)

            def quadrature(step):
                value = direct(run, a, b, times, step)
                return end/2*(weights@(np.exp(-1j*run.z*times)*value))

            step = 2.e-5
            delta = (quadrature(step)-quadrature(-step))/(2*step)
            target = dy[i, j]*(1 if count == 1 else 1-np.exp(-1j*np.pi*run.z))
            np.testing.assert_allclose(delta, target, rtol=3.e-6, atol=2.e-11)


def test_free_uniform_sky_and_static_tilt():
    # At a grazing minimum, y > 1/2 + a sqrt(2) Re(z1) alternates the sign
    # of the displacement, with half-slip coefficient one, zero full slip.
    u, w = roots_legendre(43)
    v = (1+u)*np.pi/4
    integral = 2*np.pi/4*(w@(np.sin(v)*np.cos(v)))
    assert np.isclose(integral/(.5*np.pi), 2/np.pi)
    phase = np.arange(90001)*2*np.pi/90001
    assert abs(np.mean(abs(np.cos(phase)))-2/np.pi) < 1.e-9


def test_many_passages_keep_the_worst_clearance():
    z = -3.000126355+.000162292j
    angles = np.exp(2j*np.pi*np.arange(32768)/32768)
    for n in (1, 2, 4, 20):
        r = -np.exp(-1j*np.pi*z)
        s = np.r_[0j, np.cumsum(r**np.arange(n))]
        out = clocks.returns(z, n)
        loss = -np.min((s[:-1, None]*angles).real, axis=0).mean()
        assert abs(loss*np.pi-out["residence"]) < 2.e-7
        assert abs(abs(s[-1])-out["endpoint"]) < 1.e-10
    assert clocks.returns(1.+0j, 20)["residence"] == 19.


def test_clock_fit_removes_only_the_radial_velocity_and_mean():
    u, w = roots_legendre(9)
    x = np.stack((u, u*u, u**3), axis=1).astype(complex)
    obj = clocks.bounds(x, w, np.column_stack([np.ones_like(u), u]))
    np.testing.assert_allclose(obj["separate"], [0., 4/9, 4/25], atol=1.e-12)
    assert abs(obj["relative"][0]) < 1.e-14
