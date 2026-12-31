"""Check material normalization, width work and both local solvability failures."""
from math import atan2, cos, exp, pi, sin, sqrt

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import mixed_induction as mi
from bhsm.systems import return_material as rm

MU = .000445936596847630147


def test_join_identity_and_common_clock():
    # Closed forms from the two-sided inertia and material variation.
    x = 7/rm.RF**2
    k, u = 1+x**3, x/2+x**4/8
    i = rm.V*22528/(4725*pi**2)*k
    d = k-3*x*x/(4*i*i)
    expected_mass = rm.V*d*15675392/(38201625*pi*pi)
    expected_gradient = 2048/(2205*pi**2)*rm.V*(2*u-k/(4*i*i)-4*d/rm.RF**2)
    value = rm.coefficients(0., 0)
    slope = rm.slope(0., 0)
    assert value[1]*rm.CLOCK == pytest.approx(expected_mass, rel=3.e-14)
    assert slope[0]/rm.CLOCK == pytest.approx(expected_gradient, rel=3.e-14)
    assert rm.RF == 2*rm.ZETA*rm.CLOCK
    np.testing.assert_allclose(value[2:5], 1., atol=3.e-14, rtol=0.)
    assert 1.16986 < value[5] < 1.16987
    assert slope[4] == pytest.approx(18/35, rel=2.e-14)


@pytest.mark.parametrize("profile", (0, 2))
def test_projected_rest_and_disturbance_at_fixed_canonical_data(profile):
    w, q, a, p, om = rm.branch(profile, MU)
    c = rm.coefficients(w, profile)
    grad = rm.slope(w, profile)
    r = np.linalg.norm(a)
    j = -mi.expect(q, mi.Q)
    np.testing.assert_allclose((4*c[5]-om**2*c[4])*a, c[3]*j/rm.N, atol=5.e-15)
    assert abs(mi.expect(q, mi.S[2])/2+rm.N*c[4]*om*r*r) < 1.e-13
    assert abs(rm.balance(w, profile, MU)) < 1.e-8
    assert abs(grad[0]) > .4 and rm.axis_excess(w, profile, q, a, p) > 1.8

    def energy(delta, scale):
        _, _, u, g, e, b = rm.coefficients(w+delta, profile)
        h = MU*mi.M+mi.K*u*mi.T+g*scale*r*mi.Q[0]
        return np.trace(q@h).real+rm.N*((p@p)/(scale**2*e)+4*b*(scale*r)**2)/2

    for scale in (.99, 1., 1.01):
        h = 2.e-5
        diff = (energy(h, scale)-energy(-h, scale))/(2*h)
        force = -rm.loads(q, scale*a, p/scale, c)@grad[2:]
        assert abs(diff+force) < 1.e-9
        if scale != 1:
            assert (force-grad[0])*(scale-1) < 0
            assert energy(0, scale) > energy(0, 1.)


@pytest.mark.parametrize("profile", (0, 2))
def test_normalized_label_adjoint_of_the_increment(profile):
    """Compute the near-pole material gradient independently at nonzero distance."""
    w, q, a, p, _ = rm.branch(profile, MU)
    d = exp(-w)
    c = rm.coefficients(w, profile)
    scale = .99
    field = rm.N*(p@p)*(1/scale**2-1)/(2*c[4])
    magnetic = rm.N*(a@a)*2*(scale**2-1)
    current = mi.expect(q, mi.Q)@a*(scale-1)
    predicted = (rm.pole_load(w, profile, q, a*scale, p/scale)
                 -rm.pole_load(w, profile, q, a, p))

    def adjoint(r):
        # z measures distance to the pole. Include F-normalization before integrating.
        def integrand(z, near):
            angle = atan2(sin(z), d*cos(z))
            tail = (2*angle-sin(2*angle))/pi
            f = 1-tail
            electric = sin(z)**(2*profile+1)
            mag = sin(z)**(2*profile-1)*(1+(profile*cos(z)/2)**2)
            deriv = 2*f*(field*electric/c[4]-magnetic*mag/rm.ZETA**2)/rm.E0
            deriv -= (15/8*(1-f*f)**2*current/rm.ZETA
                      *(1-profile)*sin(z)**(profile-2)*cos(z))
            return deriv*(tail if near else -f)

        val = quad(integrand, 0., r, args=(True,))[0]+quad(
            integrand, r, pi/2, args=(False,), epsabs=1.e-12)[0]
        den = sin(r)**2+d*d*cos(r)**2
        sine = sin(r)/den
        tau = 4/pi*d*sin(r)**2/den**2
        return 4*tau*sqrt(1-sine*sine)/sine*val/r

    if profile == 2:
        assert adjoint(1.e-5) == pytest.approx(predicted, rel=1.e-7)
    else:
        # Eliminate the bounded term by a difference at two log distances.
        assert (adjoint(1.e-5)-adjoint(1.e-4))/np.log(10) == pytest.approx(predicted, rel=1.e-6)


@pytest.mark.parametrize(("profile", "eps"), ((0, .01), (2, -.01)))
def test_live_width_and_frozen_width_at_refined_resolution(profile, eps):
    a = rm.disturb(profile, MU, eps)
    b = rm.disturb(profile, MU, eps, order=96, h=1.e-5, tol=2.e-11)
    fixed = rm.disturb(profile, MU, eps, mobile=False)
    for key in ("final_relative_amplitude_error", "final_work", "peak_sampled_excitation_fraction",
                "peak_sampled_width_shift", "launch_extra_width_force"):
        assert abs(a[key]-b[key]) < 2.e-8
    assert a["work_interval"][0] < 0 < a["work_interval"][1]
    assert .00025 < a["peak_sampled_excitation_fraction"] < .00065
    assert 0 < a["final_excitation_fraction"] < a["peak_sampled_excitation_fraction"]
    assert fixed["final_work"] == 0
    final = abs(a["final_relative_amplitude_error"])
    assert .0099 < final
    # The smooth depth trial reverses the sign relative to the replay.
    delta = final-abs(fixed["final_relative_amplitude_error"])
    assert delta < -8.e-7 if profile == 0 else delta > 3.e-7


def test_material_domain():
    with pytest.raises(ValueError):
        rm.coefficients(.35, 0)
    with pytest.raises(ValueError):
        rm.coefficients(0., 1)


def test_regular_profile_increment_bound_both_signs():
    bound = rm.pole_increment_bound()
    w, q, a, p, _ = rm.branch(2, MU)
    assert 0 < w < .5*np.log(4/3)
    dx, _, _, lam, *fields = rm.densities(w, 2)
    Y = dx@((1-lam)*fields[-1])
    base = rm.pole_load(w, 2, q, a, p)
    for eps in (.01, -.01, -.003):
        k = 1+eps
        change = rm.pole_load(w, 2, q, k*a, p/k)-base
        assert change*pi*exp(-w)/(16*eps) > bound*(a@a)*Y > 0
