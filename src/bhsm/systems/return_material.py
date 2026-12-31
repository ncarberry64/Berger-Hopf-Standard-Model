"""Width work of the same charged rotation in two projected depth profiles.

See docs/return_material.md. Fixed reset metric and fixed reference clock.
The pressure test at individual depths is independent of the width balance.
"""
from fractions import Fraction as Q
from functools import lru_cache

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import roots_legendre

from . import mixed_induction as mi
from .gap_metric import require

RF = (343/5)**(1/6)
V = np.pi**4*RF**7/2
ZETA = 512*(43264-3675*np.pi**2)/(11025*np.pi**5)
CLOCK = RF/(2*ZETA)
E0 = 256/(45*np.pi**2)
N = 32*np.pi**2


@lru_cache(None)
def _grid(order):
    t, w = roots_legendre(order)
    x = (1+t)*np.pi/4
    return np.sin(x), np.cos(x), w*np.pi/4


def densities(width, profile, order=64):
    """Push the material, tied probability and Maxwell weights together."""
    require(profile in (0, 2) and width.real < np.log(2)/2, "regular material branch")
    s, c, dx = _grid(order)
    d = np.exp(-width)
    h = c*c+d*d*s*s
    z = np.sqrt(2*d*d-1+(1-d*d)**2*s*s)
    cos2f = s*z/h
    fx = -(1-2*c*c*(1-d*d)/h)/(2*z)
    fw = c*d*d*s/(h*z)
    # Evaluate 1-F via the distance of the old label to the pole.
    rho = np.arctan(c/(d*s))
    tail = (2*rho-np.sin(2*rho))/np.pi
    lam = tail*(2-tail)
    tau = 4/np.pi*c*c*d/h**2
    prob = tau*15/8*lam**2
    X = (4*fx**2+3*((1+cos2f)/(1+s)+(1+s)/(h*h*(1+cos2f))))/RF**2
    U, K = X/2+X**4/8, 1+X**3
    I = V*(dx@(c**3*lam*K))
    D = K-3*X**2/(4*I**2)
    b, db = c**profile, -profile*s*c**(profile-1)
    electric = c*b*b
    magnetic = b*b/c+c*db*db/4
    return dx, s, c, lam, tau, prob, U, K, I, D, fw, b, db, electric, magnetic


def coefficients(width, profile, order=64):
    """Join potential, width inertia, spatial and current weights, field weights."""
    dx, s, c, lam, _, prob, U, _, I, D, fw, b, _, el, mag = densities(width, profile, order)
    volume = V*dx*c**3*lam
    return np.array([CLOCK*(volume@U+1/(8*I)), volume@(D*fw**2)/CLOCK,
                     dx@(prob/c)/ZETA, dx@(prob*b/c)/ZETA,
                     dx@(lam*el)/E0, dx@(lam*mag)/(E0*ZETA**2)])


def slope(width, profile, order=64):
    return coefficients(width+1.e-19j, profile, order).imag/1.e-19


def orbit(mu, coeff):
    """Extremal projector difference, common rotating field, zero momentum."""
    _, _, u, g, e, b = coeff
    d = (mi.K*u)**2+mu**2
    r, omega = .04, 2*np.sqrt(b/e)
    for _ in range(20):
        f = np.sqrt((mi.K*u*g*r)**2+omega**2*d/4)
        level = np.sqrt(d+(g*r)**2+omega**2/4+2*f)
        r = np.sqrt((1+d/f)/(2*N*e*level))
        omega = np.sqrt((4*b+2*g*g*(1+(mi.K*u)**2/f)/(N*level))/e)
    a = np.array([r, 0., 0.])
    p = np.array([0., r*omega*e, 0.])
    h = mu*mi.M+u*mi.K*mi.T+g*r*mi.Q[0]-omega*mi.S[2]/2
    _, basis = np.linalg.eigh(h)
    q = (basis*[-1., 0., 0., 1.])@basis.conj().T
    force = e*omega**2*a-4*b*a-g*mi.expect(q, mi.Q)/N
    total = mi.expect(q, mi.S)/2+N*np.cross(a, p)
    require(max(np.linalg.norm(force), np.linalg.norm(total)) < 1.e-12, "rotating balance")
    return q, a, p, omega


def loads(q, a, p, coeff):
    """Energy derivatives with respect to u,g,e,b at fixed canonical data."""
    return np.array([mi.K*mi.expect(q, mi.T), mi.expect(q, mi.Q)@a,
                     -N*(p@p)/(2*coeff[4]**2), 2*N*(a@a)])


def balance(width, profile, mu, order=64):
    coeff = coefficients(width, profile, order)
    grad = slope(width, profile, order)
    q, a, p, _ = orbit(mu, coeff)
    return grad[0]+loads(q, a, p, coeff)@grad[2:]


def branch(profile, mu, order=64):
    """Stationary in the single projected width. No inference at other depths."""
    w = brentq(balance, .04, .07, args=(profile, mu, order), xtol=1.e-14)
    value = coefficients(w, profile, order)
    q, a, p, omega = orbit(mu, value)
    return w, q, a, p, omega


def pole_load(width, profile, q, a, p, order=64):
    """Leading material energy-gradient coefficient: rho*log(1/rho) or rho."""
    coeff = coefficients(width, profile, order)
    L = loads(q, a, p, coeff)
    d = np.exp(-width)
    if profile == 0:
        return 32*L[3]/(np.pi*d*E0*ZETA**2)
    dx, s, c, lam, _, _, U, K, I, _, _, b, db, el, mag = densities(width, profile, order)
    F = np.sqrt(1-lam)
    # Functional derivative w.r.t. F, before applying the normalized-label adjoint.
    h = -2*F*(CLOCK*V*c**3*(U-K/(8*I**2))+L[2]*el/E0+L[3]*mag/(E0*ZETA**2))
    h -= (15/8*lam**2/ZETA)*((L[0]+L[1]*b)*s/c**2+L[1]*db/c)
    return -16*(dx@(F*h))/(np.pi*d)


def axis_excess(width, profile, q, a, p, order=64):
    """Angular pressure difference in the rotating plane, integrated over depth."""
    dx, s, c, lam, *other = densities(width, profile, order)
    db = other[-3]
    radial = dx@(lam*c*db**2/4)/(E0*ZETA**2)
    coeff = coefficients(width, profile, order)
    L = loads(q, a, p, coeff)
    return -coeff[3]*L[1]/2-coeff[4]*L[2]+(coeff[5]-2*radial)*L[3]


def _series(w, profile, order, h):
    """Cubic expansion of the projected coefficients about a stationary width."""
    c = coefficients(w, profile, order)
    d = slope(w, profile, order)
    dm, dp = slope(w-h, profile, order), slope(w+h, profile, order)
    return c, d, (dp-dm)/(4*h), (dp+dm-2*d)/(6*h*h)


def _pack(q, a, p, x, v, work):
    return np.concatenate((np.ascontiguousarray(q).view(float).ravel(), a, p, [x, v, work]))


def _unpack(y):
    return (np.ascontiguousarray(y[:32]).view(complex).reshape(4, 4), y[32:35], y[35:38],
            y[38], y[39], y[40])


def _value(a, digits=8):
    return round(float(a), digits)


def disturb(profile, mu, eps, mobile=True, order=64, h=2.e-5, tol=2.e-10):
    """Width responds on the live branch. Replay fixes only the width."""
    w, q0, a0, p0, om = branch(profile, mu, order)
    base, grad, half, sixth = _series(w, profile, order, h)
    pre = loads(q0, a0, p0, base)
    k = 1+eps
    load0 = loads(q0, k*a0, p0/k, base)
    initial_force = -(load0-pre)@grad[2:]
    excess = (base[3]*(load0[1]-pre[1])-base[4]*(load0[2]-pre[2])
              +base[5]*(load0[3]-pre[3]))
    init = _pack(q0, k*a0, p0/k, 0., 0., 0.)

    def rhs(_, y):
        q, a, p, x, v, _ = _unpack(y)
        c = base+x*(grad+x*(half+x*sixth))
        dc = grad+x*(2*half+3*x*sixth)
        _, m, u, g, e, b = c
        H = mu*mi.M+u*mi.K*mi.T+g*np.einsum("i,ijk->jk", a, mi.Q)-om*mi.S[2]/2
        dp = -4*b*a-g*mi.expect(q, mi.Q)/N-om*mi.TURN@p
        force = -loads(q, a, p, c)@dc[2:]
        acc = (force-dc[0]-dc[1]*v*v/2)/m if mobile else 0.
        return _pack(-1j*(H@q-q@H), p/e-om*mi.TURN@a, dp, v, acc, force*v)

    t = np.linspace(0., 12*np.pi/om, 769)
    atol = np.array([tol/100]*38+[tol*1e-6]*3)
    sol = solve_ivp(rhs, (0., t[-1]), init, method="DOP853", t_eval=t, atol=atol, rtol=tol)
    require(sol.success and sol.t.size == len(t), "material response")
    samples = []
    for data in sol.y.T:
        q, a, p, x, v, work = _unpack(data)
        c = base+x*(grad+x*(half+x*sixth))
        _, m, u, g, e, b = c
        L = loads(q, a, p, c)
        active = mu*mi.expect(q, mi.M)+u*L[0]+g*L[1]-e*L[2]+b*L[3]
        stored = m*v*v/2+x*x*(half[0]+x*sixth[0])
        momentum = np.linalg.norm(mi.expect(q, mi.S)/2+N*np.cross(a, p))
        samples.append([x, v, work, stored, active, momentum, np.linalg.norm(a)/a0[0],
                        np.linalg.norm(p)*base[4]/(p0[1]*e), np.linalg.norm(mi.expect(q, mi.Q))])
    x, v, work, stored, active, momentum, ar, er, current = np.array(samples).T
    require(max(abs(work-stored-grad[0]*x)) < 1.e-11 and max(abs(active-active[0]+work)) < 1.e-9
            and max(momentum) < 1.e-9, "pressure work and momentum")
    require(max(abs(x)) < 1.e-5 and max(abs(v)) < .00005, "small width excursion")
    require(min(ar) > .98 and min(er) > .98 and min(current) > .068, "sampled twist")
    pole = pole_load(w, profile, q0, k*a0, p0/k, order)-pole_load(w, profile, q0, a0, p0, order)
    return dict(launch_extra_width_force=_value(initial_force), launch_energy_excess=_value(excess, 10),
                launch_extra_pole_coefficient=_value(pole, 6), peak_sampled_width_shift=_value(max(abs(x)), 11),
                peak_sampled_width_speed=_value(max(abs(v)), 10),
                work_interval=[_value(min(work), 11), _value(max(work), 11)], final_work=_value(work[-1], 11),
                peak_sampled_excitation_fraction=_value(max(stored)/excess),
                final_excitation_fraction=_value(stored[-1]/excess),
                final_relative_amplitude_error=_value(ar[-1]-1, 9),
                sampled_field_ratios_above=".98", sampled_current_magnitude_above=".068")


def study(profile, mu):
    w, q, a, p, om = branch(profile, mu)
    c, d, half, _ = _series(w, profile, 64, 2.e-5)
    require(abs(balance(w, profile, mu)) < 1.e-8 and half[0] > 0, "projected balance")
    runs = {}
    for label, eps in (("out", .01), ("in", -.01)):
        live = disturb(profile, mu, eps)
        frozen = disturb(profile, mu, eps, mobile=False)
        require(eps*live["launch_extra_width_force"] < 0
                and eps*live["launch_extra_pole_coefficient"] > 0, "pressure response")
        require(0 < live["peak_sampled_excitation_fraction"] < .00065
                and abs(live["final_relative_amplitude_error"]) > .0099, "incomplete return")
        live["fixed_width_final_relative_amplitude_error"] = frozen["final_relative_amplitude_error"]
        runs[label] = live
    return dict(
        log_width=_value(w, 10), identity_width_gradient=_value(balance(0., profile, mu), 5),
        bare_material_gradient=_value(d[0]), width_mass=_value(c[1], 6),
        bare_width_frequency=_value(np.sqrt(2*half[0]/c[1])), double_rotation=_value(2*om),
        field_amplitude=_value(a[0]), electric_coefficient=_value(c[4]),
        magnetic_coefficient=_value(c[5]), axis_excess=_value(axis_excess(w, profile, q, a, p)),
        material_gradient_leading_order="rho log(1/rho)" if profile == 0 else "rho",
        material_gradient_leading_coefficient=_value(pole_load(w, profile, q, a, p), 5),
        runs=runs, smooth_material_equation_satisfied=False, complete_recovery=False)


def pole_increment_bound():
    """Regular single-profile comparison, either sign, at fixed launch material."""
    lo = Q("3.14")
    z = lambda t: 512*(43264-3675*t**2)/(11025*t**5)
    # Sharper rational endpoints for the reference clock.
    require(z(Q("3.14160")) > Q("1.06") and z(Q("3.14159")) < Q("1.062"), "ruler bounds")
    mag = 4*32*lo**2*Q("1.99")/(Q("1.062")**2*(256/(45*lo**2)))
    matter = 2*Q("1.062")*(15/(2*lo*Q("1.06")))**2*Q(4, 3)**3*17
    require(mag > 3850 and matter < 435, "increment survives the matter cancellation")
    return 3415


def audit(mixed):
    prior = mixed["results"]["induction"]
    mu = float(prior["mR"])
    require(float(prior["stiffness"]) == 16 and 0 < mu < .001 and prior["periods"] == 6
            and not prior["localized"], "same prepared sector")
    require(1.16986 < coefficients(0., 0)[5] < 1.16987, "projected magnetic weight")
    return dict(scope="fixed reset join with moving material and one retained field profile",
                mR=prior["mR"], stiffness=prior["stiffness"], reset_fiber=_value(RF),
                fixed_clock=_value(CLOCK), identity_material_width_mass=_value(coefficients(0., 0)[1], 6),
                identity_material_width_gradient=_value(slope(0., 0)[0], 6),
                constant=study(0, mu), smooth=study(2, mu), periods=6, samples=769,
                regular_profile_increment_over_epsilon_r2_Y_above=pole_increment_bound(),
                angular_localization_proved=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
