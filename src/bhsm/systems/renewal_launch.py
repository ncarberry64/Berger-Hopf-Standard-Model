"""Launch a pressure-compensated incident wave on the coupled stationary pattern."""
import numpy as np
from scipy.special import roots_legendre
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

from . import renewal_profile as pr, renewal_stress as rs
from . import mixed_induction as mi, return_contact as rc
from .gap_metric import require



def corrected(sol, excess, amplitude, power=2):
    """Reciprocal squeeze and a velocity input with the same total energy."""
    pat, m, dx = sol.contact, sol.material, sol.dx
    x, zeta = pat.caps.x, pat.ratio
    p = pat.caps.weight/dx
    s = np.cos(x)
    h = pat.samples()[0]
    q, y, v, _, *_ = rc.unpack(pat.pose)
    base = pat.caps.basis.T@y
    grad = pat.caps.slope.T@y
    speed = pat.caps.basis.T@v
    k = 1+amplitude*s**power
    kp = -amplitude*power*s**(power-1)*np.sin(x)
    # Difference of the positive gradient and magnetic energies, no factor 1/2.
    g2 = (k*k-1)[:, None]
    magnetic = np.sum((g2*(grad**2/h**2+(2*h*base/s[:, None])**2)
                       +(2*(k*kp)[:, None]*base*grad+kp[:, None]**2*base**2)/h**2)
                      /zeta**2, axis=1)
    electric = np.sum((h*speed)**2, axis=1)*(1/k**2-1)
    dc = (s**32/h[:, 0]**2)[:, None]*base
    kick = np.sum((h*dc)**2, axis=1)
    delta_a = (dx*m.P*(k-1)/s)@(base/h)/(zeta**2*np.sqrt(rs.CAPS[0]*pat.r))
    source = (base/h)@(-mi.expect(q, mi.Q))/(s*zeta**2*np.sqrt(rs.CAPS[0]*pat.r))
    interaction = -dx@(m.P*(k-1)*source)
    price = dx@(p*(magnetic+electric))/2+interaction
    kinetic = excess-price
    scale2 = 2*kinetic/(dx@(p*kick))
    electric += scale2*kick
    U = (k-1)*source
    force = 15/8*dx@(m.density*m.lam*(1-5*m.F**2)*U)
    D = dx@(m.F**2*s*(magnetic-electric))+force
    return D, price, scale2, delta_a, k, kp, magnetic, electric, U


def differentiator(x):
    """Legendre collocation derivative and extrapolator to the median."""
    t, w = roots_legendre(len(x))
    bary = (-1.)**np.arange(len(x))*np.sqrt((1-t*t)*w)
    delta = x[:, None]-x
    D = (bary[None, :]/bary[:, None])/(delta+np.eye(len(x)))
    D -= np.diag(D.sum(axis=1))
    return D, (bary/x)/(bary/x).sum()


def response(sol, excess, power=2):
    """Acceleration from angular transport compared to force from the actual impulse."""
    pat, m, dx = sol.contact, sol.material, sol.dx
    x, zeta = pat.caps.x, pat.ratio
    p = pat.caps.weight/dx
    s = np.cos(x)
    h = pat.samples()[0]
    q, y, _, z, *_ = rc.unpack(pat.pose)
    J = -mi.expect(q, mi.S)[2]/2
    A0 = (pat.caps.basis.T@y)[:, 0]
    amplitude = brentq(lambda a: corrected(sol, excess, a, power)[0], 0., 1.e-3, xtol=1.e-15)
    D, price, scale2, da, k, kp, magnetic, electric, U = corrected(sol, excess, amplitude, power)
    perturb = np.einsum("i,ijk->jk", da, mi.Q)
    q1 = -1j*(perturb@q-q@perturb)
    j1 = -mi.expect(q1, mi.Q)[1]
    jn1 = mi.expect(q1, rc.NEUTRAL)[1]
    j = -mi.expect(q, mi.Q)[0]
    torque = (A0*(pat.omega*j*(k-1/k)+k*j1)/np.sqrt(rs.CAPS[0])
              +(pat.caps.basis.T@z)[:, 0]*jn1/np.sqrt(rs.CAPS[1]))
    torque *= m.P/(s*h[:, 0]*zeta**2*np.sqrt(pat.r))
    norm = torque-m.P*(dx@torque)
    tail = pr.tails(x, len(x)//2, power=3*pr.K+2)@norm
    trans = 2*pat.omega*p*A0**2*kp/(k*h[:, 0]**2*zeta**2)
    deriv, left = differentiator(x)
    tau = m.density
    # Differentiate the lower-limit integral analytically. At the middle the
    # phase transport vanishes, but its derivative need not vanish.
    rate = -(deriv@trans-norm+4*m.F*tau/m.lam*(trans+tail))/(J*m.P)
    start = -2*pat.omega*(left@(p*A0**2/h[:, 0]**2))*power*amplitude/((1+amplitude)*zeta**2)
    central_rate = -(start-left@norm)/(J*(left@m.P))
    tan = np.sqrt(tau/(left@tau-tau))
    f2 = tan*(rate-central_rate)/4
    force = -m.F*s*(magnetic-electric)+(15/2)*m.lam*m.F*tau*U
    bracket = pr.tails(x, len(x)//2, power=2*pr.K+1)@force-(15/8)*m.lam**2*U
    hf = 4*tau*bracket/tan
    return x, f2, hf, amplitude, price, scale2, D


def rows(sol, excess, power):
    x, f2, hf, eps, cost, scale2, D = response(sol, excess, power)
    require(0 < cost < excess and scale2 > 0 and abs(D) < 1.e-13,
            "positive remaining energy and cancelled leading pressure")
    cut = np.pi/8
    acceleration, force = CubicSpline(x, np.column_stack([f2, -hf]))(cut)
    require(acceleration < 0 < force, "opposite signs in the interior")
    return dict(envelope_power=power, squeeze=round(float(eps), 13),
                squeeze_cost=float("%.8g" % cost), impulse_scale=round(np.sqrt(scale2), 10),
                leading_pressure_moment_below=1.e-13,
                required_material_acceleration=round(acceleration, 12),
                available_incremental_force=round(force, 12))


def audit(base, fine, support):
    energies = support["results"]["joint"]["disturbance_budgets"]
    trials = []
    for energy in energies:
        profiles = []
        for power in (2, 4, 8, 16, 32, 64):
            trial = rows(fine, energy, power)
            low = rows(base, energy, power)
            require(all(abs(low[k]/trial[k]-1) < 2.e-5 for k in
                        ("squeeze", "required_material_acceleration", "available_incremental_force")),
                    "same interior signs on refinement")
            profiles.append(trial)
        trials.append(dict(energy=energy, profiles=profiles))

    x, f2, hf, *_ = response(fine, max(energies))
    mask = (x >= .08) & (x <= 1.44)
    require(min(-hf[(x > .32) & (x < .47)]) > 0 and
            max(f2[(x > .32) & (x < .47)]) < 0, "opposed on sampled interior interval")
    graph = dict(depth=x[mask].round(8).tolist(),
                 required=f2[mask].round(12).tolist(), available=(-hf[mask]).round(12).tolist())
    return dict(status="conditional inverse launch and material force test",
                assumptions=["positive local material inertia at rest",
                             "increment relative to an unchanged supporting force",
                             "fixed radial geometry and mean strain at launch",
                             "common canonical field rescaled reciprocally before either velocity sign"],
                cut=np.pi/8, trials=trials, larger_energy_power_two=graph,
                leading_pole_force_cancelled=True, interior_direction_matches=False,
                full_recovery_proved=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
