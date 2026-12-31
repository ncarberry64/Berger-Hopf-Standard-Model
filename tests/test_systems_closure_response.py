"""Independent mode propagation and thermodynamic derivatives of the common coefficient."""
from fractions import Fraction as Q
from math import pi

import numpy as np
import pytest
from scipy.integrate import quad, solve_ivp

from bhsm.systems import closure_response as study

LAM, K = 1/(32*pi**2), 2/(15*pi**2)
W = 869930.623
GRAM = np.diag([.75, 2/3])


def test_area_and_sufficient_range():
    peak, ramp = 10000, 1.e-5
    edge = quad(lambda t: 1/study.example(t)[0], 0., ramp, epsabs=1e-15)[0]
    area = 2*edge+(1-2*ramp)/peak
    assert 1 <= area*peak < study.PRODUCT_MAX
    assert area < study.I_MAX
    assert study.example(0.) == study.example(1.) == (1., 0.)
    assert study.bounds()["gap"] > Q("2.5e-6")
    with pytest.raises(ValueError):
        study.bounds(Q(1, 500))
    with pytest.raises(ValueError):
        study.bounds(product=Q(2))
    with pytest.raises(ValueError):
        study.radial_work(Q(0))


def test_polarization_flux_and_work_at_fixed_canonical_data():
    # Coordinates are gradient and curl -3. D and H are physical excitation fields.
    z, rate = 2.6, -.8
    D, B = np.array([.17, -.33]), np.array([0., .43])
    j = np.array([.7, -.5])
    curl = np.diag([0., -3.])
    E = D/z
    Dp, Bp = z*curl@B-LAM*j, -curl@E
    Ep = Dp/z-rate*E
    jpol = ((Dp-Ep)+(1-z)*curl@B)/LAM
    np.testing.assert_allclose(Ep, curl@B-LAM*(j+jpol))
    rho_pol_prime = -3*(Ep-Dp)[0]/LAM
    assert rho_pol_prime-3*jpol[0] == pytest.approx(0., abs=1e-12)
    def energy(x, d, b):
        return (d@GRAM@d/x+x*(b@GRAM@b))/(2*LAM)
    T, U = energy(z, D, B*0), energy(z, D*0, B)
    # The bilinear energy is analytic on this line, so extract the
    # directional derivative without subtracting large neighboring energies.
    step = 1.e-20
    h = 1j*step
    change = energy(z*np.exp(h*rate), D+h*Dp, B+h*Bp).imag/step
    assert change == pytest.approx(-j@GRAM@E-rate*(T-U), abs=1.e-11)


def driven_pulse():
    # Test one photon and neutral response to an independent conserved first
    # harmonic current. Keep the modulus fixed here only to check the linear part.
    x = 1.
    def rhs(t, y):
        z, _ = study.example(t)
        r = 1+np.sin(pi*t)**2/128
        h = pi*np.sin(2*pi*t)/(128*r)
        m2 = K*W*r*r/4
        A, D, N, U = y[:8].reshape(4, 2)
        p = y[8]
        j = -4*np.sin(t)*np.array([1/3, 1.])
        wave = np.array([0., 9*z])
        a_p, d_p = -D/z, wave*A-LAM*j
        n_p, u_p = -U/z-np.array([p, 0.]), (wave+m2)*N-K*j/8
        return np.r_[a_p, d_p, n_p, u_p, 3*N[0]-2*h*p]
    y = np.zeros(9)
    y[2], y[6] = -4*LAM/3, -K/6
    for a, b in [(0., 1e-5), (1e-5, 1-1e-5), (1-1e-5, 1.)]:
        sol = solve_ivp(rhs, (a, b), y, t_eval=np.linspace(a, b, 181),
                        rtol=1.e-11, atol=1.e-15, method="DOP853")
        assert sol.success
        yield from zip(sol.t, sol.y.T)
        y = sol.y[:, -1]


def test_pulse_gauss_constraints_and_return_of_bound_charge():
    largest = 0.
    for t, y in driven_pulse():
        A, D, N, U = y[:8].reshape(4, 2)
        z, _ = study.example(t)
        r = 1+np.sin(pi*t)**2/128
        assert -3*D[0] == pytest.approx(4*LAM*np.cos(t), abs=2.e-12)
        assert -3*U[0]+K*W*r*r*y[8]/4 == pytest.approx(K*np.cos(t)/2, abs=2.e-12)
        assert 2.26*np.sqrt(A@GRAM@A) < 3.1e-6
        assert 2.26*(np.sqrt(N@GRAM@N)+abs(y[8])/2)+4/W < 7.4e-6
        dipole_pol = (.75/LAM)*D[0]*(1-1/z)
        largest = max(largest, abs(dipole_pol))
    assert largest > .99 and dipole_pol == 0.
    assert -.75*D[0]/LAM == pytest.approx(np.cos(1.), abs=1e-10)
