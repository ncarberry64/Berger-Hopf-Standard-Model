"""Independent variations of the moving carrier and the fixed-momentum fields."""
import json

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import roots_legendre

from bhsm.systems import depth_force as df, depth_local as local
from scripts import bhsm_parent_return as previous


@pytest.fixture(scope="module")
def saved():
    parent = json.loads((previous.ROOT/previous.OUTPUT).read_text(encoding="utf-8"))
    return parent, *(previous.load(previous.ROOT, k) for k in previous.INPUTS)


def test_moving_normal_state_cancels_only_with_kinetic_variation():
    # Test the angular multiplication term alone on a unit normal state.
    t, w = roots_legendre(72)
    x, dx = np.pi*(t+1)/4, np.pi*w/4
    c, f, lam = df.labels(x)
    bare = c**4
    time = .25
    u = bare*np.exp(-1j*time/c)
    velocity = -1j*u/c

    def terms(eps):
        # Material variation is moving too. The endpoint labels stay fixed.
        label = f+eps*(1+time)*f*(1-f)
        label_t = eps*f*(1-f)
        g = (1-label**2)*u
        gt = (1-label**2)*velocity-2*label*label_t*u
        norm = np.sqrt(dx@abs(g)**2)
        g = g/norm
        gt = gt/norm
        gt -= g*(dx@(g.conj()*gt).real)
        return np.array([dx@(abs(g)**2/c), (dx@(1j*g.conj()*gt)).real])

    h = -2*f**2*(1+time)/(1+f)
    probability = dx*(lam*bare)**2
    probability /= probability.sum()
    prediction = 2*probability@((h-probability@h)/c)
    assert abs(prediction) > .001
    derivative = (terms(1.e-5)-terms(-1.e-5))/2.e-5
    np.testing.assert_allclose(derivative, prediction, atol=1.e-10)


def test_label_pressure_and_material_gradient_at_the_tip():
    # Unit velocity change cos(x)^2 at zero velocity. The test
    # delta log(material density) = 1-2F induces delta F = F(1-F).
    end = np.pi/2

    def energy(eps):
        def electric(x):
            c, f, lam = df.labels(x)
            displacement = lam*c**3
            return displacement**2/(2*c*(1-(f+eps*f*(1-f))**2))

        return quad(electric, 0., end)[0]

    def hf(x):
        c, f, _ = df.labels(x)
        return f*c**5

    moment = -quad(lambda x: df.labels(x)[1]*hf(x), 0., end)[0]

    def pressure(x):
        return -4*np.cos(x)**2/np.pi*(moment+quad(hf, x, end)[0])

    assert abs(quad(pressure, 0., end)[0]) < 1.e-12
    work = -quad(lambda x: pressure(x)*(1-2*df.labels(x)[1]), 0., end)[0]
    assert (energy(1.e-5)-energy(-1.e-5))/2.e-5 == pytest.approx(work, abs=2.e-10)
    rho = 1.e-5
    gradient = -4*np.tan(end-rho)*pressure(end-rho)
    assert gradient/rho == pytest.approx(16*moment/np.pi, rel=1.e-9)


def test_canonical_moment_with_signed_charge(saved):
    _, mixed, path, _ = saved
    c = local.grid(np.exp(float(path["log_radius"][1])),
                   float(mixed["results"]["induction"]["mR"]), 4, 10, 56)
    psi, y, v, _, occ = local.balance(c)
    psi = local.shift(c, psi, .015)
    charge, _, _ = local.densities(c, local.reconstruct(c, psi), occ)
    displacement = c.primitive@charge
    m = df.moments(c, psi, y, v, occ)
    assert min(m) > 1.e-9
    # Probe the moment by a complex step at the quadrature nodes. The mass
    # matrix varies, while the canonical momentum and Gauss displacement stay fixed.
    momentum = (c.field.T*(c.w*c.weight))@(c.field@v)
    step = 1.e-20
    lam = c.weight+2j*step*(1-c.weight)
    mass = (c.field.T*(c.w*lam))@c.field
    electric = np.sum(momentum*np.linalg.solve(mass, momentum))/2
    radial = (c.w@(displacement**2/(lam*c.s**4)))/(2*c.norm)
    stiffness = ((c.slope.T*(c.w*lam))@c.slope
                 +4*(c.field.T*(c.w*lam/c.s**2))@c.field)
    magnetic = np.sum(y*(stiffness@y))/2
    np.testing.assert_allclose(np.imag([magnetic, electric, radial])/step, m*[1, -1, -1],
                               rtol=1.e-11)


def test_odd_maxwell_control_from_integrated_wave_equation():
    # Integrate the time derivative of the label moment by parts, eliminating v_x.
    def density(x, channel):
        c = np.cos(x)
        f = (2*x+np.sin(2*x))/np.pi
        fp = 4*c*c/np.pi
        lam = 1-f*f
        k = 16/3
        s = k*(x-np.pi/16)
        b = np.sin(s)**4
        bx = 4*k*np.cos(s)*np.sin(s)**3
        bxx = k*k*(12*np.sin(s)**2-16*b)
        v = -np.hypot(bx, 2*b/c)/df.rc.ZETA
        if channel == 0:
            return lam*c*v*v
        log_deriv = 2*fp*(1/f-f/lam)-2*np.tan(x)
        return 2*f*f*c*v*(-2*bxx-log_deriv*bx+8*b/c**2)/df.rc.ZETA**2

    energy, rate = [quad(density, np.pi/16, np.pi/4, args=(i,),
                         epsabs=1.e-11, epsrel=1.e-11)[0] for i in (0, 1)]
    pressure, flux, derivative = df.control(1., 256)
    assert 0 < flux < pressure
    assert derivative == pytest.approx(rate/energy, abs=1.e-10)
    assert derivative < -1.65


def test_saved_launch_material_gradient(saved):
    data = df.audit(*saved)
    packet = data["velocity_impulse"]
    assert packet["gradient_per_pole_distance"] == pytest.approx(-9.571738e-5, rel=1.e-6)
    assert abs(packet["interference"]) < 1.e-13
    assert not data["physical_prediction"] and not data["recovery_established"]
