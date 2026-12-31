"""Matched action cycles for the moving interface and the screened pair."""
from math import pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import roots_legendre

from .gap_metric import require
from .lepton_pressure import K, mode

AREA = 4*pi  # archived unit tension and pressure in tau units


def number(x):
    return float(f"{x:.10g}")


def levels(mass, r, d):
    """Dimensionless pair energy, pressure work and mass derivative. None removes both legs."""
    require(0 <= d < .01, "weak screening control")
    if mass is None:
        return (0.*r,)*3
    require(mass >= 0, "nonnegative mass")
    x = mass*r
    z = 1.
    for _ in range(7):
        u = K-d*z
        z = u/np.hypot(x, u)
    u = K-d*z
    energy = np.hypot(x, u)
    require(np.max(abs(z-u/energy)) < 2.e-15, "stationary connection")
    return 2*energy+d*z*z, (K+u)*z, 2*x/energy


def empty_radius(renew):
    """Positive root for the same unoccupied skin and retained neutral supply."""
    return brentq(lambda r: AREA*r**(2 if renew else 3)*(2+r)-1, 0., 1.)


def matter(r, mass, d):
    """Static part of the Hamiltonian other than the surface rest energy."""
    return AREA*r**3/3+(1+levels(mass, r, d)[0])/r


def shell(q, momentum, amount, mass, d):
    """Hamiltonian velocity and force, including the relativistic area derivative."""
    rest = AREA*q*q
    wall = np.hypot(rest, momentum)
    energy, load, _ = levels(mass, q, d)
    force = (amount+load)/q**2-2*rest**2/(q*wall)-rest
    return momentum/wall, force, wall+rest*q/3+(amount+energy)/q


def orbit(energy, mass, d, center, grid):
    """Integrate action and period between the two true turning surfaces."""
    def gap(r):
        return energy-AREA*r*r-matter(r, mass, d)
    require(gap(center) > 0, "energy above minimum")
    left = brentq(gap, .5/energy, center, xtol=1.e-15)
    right = brentq(gap, center, np.sqrt(energy/AREA), xtol=1.e-15)
    x, w = grid
    # R=center_of_interval+halfwidth*sin(theta) removes both endpoint singularities.
    half = (right-left)/2
    r = left+half*(1+np.sin(pi*x/2))
    wr = half*pi/2*w*np.cos(pi*x/2)
    wall = energy-matter(r, mass, d)
    m0 = AREA*r*r
    momentum = np.sqrt((wall-m0)*(wall+m0))
    dt = wr*wall/momentum
    period = 2*sum(dt)
    action = wr@momentum/pi
    deriv = 2*dt@levels(mass, r, d)[2]/period
    return dict(energy=energy, action=action, left=left, right=right,
                period=period, mass_derivative=deriv)


def at_action(target, mass, d, center, order=80):
    """Match the radial action, allowing each branch its own energy and period."""
    require(target > 0 and center > 0, "positive action and minimum")
    low = AREA*center**2+matter(center, mass, d)
    grid = roots_legendre(order)

    def diff(energy):
        if energy == low:
            return -target
        return orbit(energy, mass, d, center, grid)["action"]-target
    high = low+1
    while diff(high) < 0:
        high = low+2*(high-low)
    energy = brentq(diff, low, high, xtol=1.e-14)
    row = orbit(energy, mass, d, center, grid)
    require(abs(row["action"]-target) < 1.e-11, "common action")
    return row


def check_motion(row, mass, d):
    """Independent time integration using the original scalar connection solver."""
    def ode(_, state):
        r, p = state[:2]
        carried = mode(mass*r, d) if mass is not None else None
        load = 0. if carried is None else carried["load"]
        rest = AREA*r*r
        wall = np.hypot(rest, p)
        speed = p/wall
        return speed, (1+load)/r**2-rest-2*rest**2/(r*wall), p*speed, (
            0. if carried is None else carried["scalar"])
    period = row["period"]
    res = solve_ivp(ode, (0., period), [row["left"], 0., 0., 0.],
                    method="DOP853", rtol=2.e-12, atol=2.e-13,
                    t_eval=np.linspace(0., period, 257))
    require(res.success, "radial evolution")
    r, p, action, scalar = res.y
    v, _, energy = shell(r, p, 1., mass, d)
    require(abs(r[-1]-r[0]) < 2.e-9 and abs(r[128]-row["right"]) < 2.e-9
            and max(abs(energy-row["energy"])) < 1.e-8 and abs(p[-1]) < 2.e-6
            and abs(action[-1]/(2*pi)-row["action"]) < 1.e-8
            and abs(scalar[-1]/period-row["mass_derivative"]) < 1.e-8
            and max(abs(v)) < 1, "orbital closure, action and averaged derivative")
    return float(max(abs(v)))


def audit(saved, muon, d):
    """Finite-amplitude examples. No historical trajectory is evolved."""
    rows = saved["results"]["pressure"]["fixed"]["rows"]
    masses = dict(empty=None, e=float(muon["family"]["e_tau"]),
                  mu=float(muon["family"]["mu_tau"]), tau=1.)
    cases = []
    for target in (1/4096, 1/16, .5, 2.):
        case = {}
        for name, m in masses.items():
            center = rows[name]["r"] if name != "empty" else empty_radius(False)
            coarse, fine = (at_action(target, m, d, center, n) for n in (48, 80))
            require(abs(fine["energy"]-coarse["energy"]) < 1.e-10 and
                    abs(fine["period"]-coarse["period"]) < 1.e-7, "action refinement")
            fine["max_sampled_speed"] = check_motion(fine, m, d)
            if name != "empty":
                fine["excess"] = fine["energy"]-case["empty"]["energy"]
                fine["above_two_rest_legs"] = fine["excess"]-2*m
            case[name] = fine
        gaps = [case[k]["above_two_rest_legs"] for k in ("e", "mu", "tau")]
        require(gaps[0] > gaps[1] > gaps[2] > 0, "moving gap order")
        cases.append(dict(action=target, ratio_mu_e=number(case["mu"]["excess"]/case["e"]["excess"]),
                          branches={k: {i: number(v) for i, v in z.items()} for k, z in case.items()}))
    return dict(status="conditional matched action, one regular moving surface",
                assumptions=["uniform dilation and instantaneous screened response",
                             "one compensated pair or no occupation, same exterior pressure and tension",
                             "fixed C=1 and unit controls in tau units, equal radial action"],
                cases=cases, empirical_reference=None, relative_error=None,
                physical_prediction=False)
