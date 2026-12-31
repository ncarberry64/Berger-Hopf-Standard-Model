"""Finite-time response when the pair and Maxwell field evolve during a moving release."""
from math import hypot

import numpy as np
from scipy.integrate import solve_ivp

from .gap_metric import require
from .lepton_pressure import K, mode
from .parent_energy_cycle import AREA, empty_radius, number
from .parent_energy_supply import supply_rates


def launch(r, momentum, mass, d):
    """Same initial parent. Select the positive mode at preparation only."""
    if mass is None:
        return np.array([r, momentum, r]+[0.]*10)
    initial = mode(mass*r, d)
    z = initial["z"]
    return np.array([r, momentum, r, initial["scalar"]/2, 0., z, -d*z, 0., 0., 0., 0., 0., 0.])


def rhs(_, state, mass, d):
    """Physical time for the wall, conformal variables for the electromagnetic mode."""
    r, p, c, x, y, z, a, v = state[:8]
    k = K+a
    rest = AREA*r*r
    wall = hypot(rest, p)
    speed = p/wall
    dc, out = supply_rates(r, c, 1.)
    field = (a*a+v*v/4)/d
    load = 2*k*z+field
    force = (c+load)/(r*r)-rest-2*rest*rest/(r*wall)
    return (speed, force, dc, -2*k*y/r, 2*(k*x/r-mass*z), 2*mass*y,
            v/r, -4*(a+d*z)/r, out, dc/r, -load*speed/r**2, 2*z*v/r**2,
            -field*speed/r**2)


def run(initial, mass, d, tol, times):
    """Check internal work and total energy before making any reference subtraction."""
    m = 0. if mass is None else mass
    def crossing(t, state, m, d):
        r, _, _, x, _, z, a = state[:7]
        return (K+a)*z+m*r*x
    crossing.direction, crossing.terminal = -1, True
    sol = solve_ivp(rhs, (0., times[-1]), initial, args=(m, d), method="DOP853",
                    rtol=tol, atol=.01*tol, t_eval=times, max_step=.08,
                    events=crossing if mass is not None else None)
    require(sol.success, "coupled moving release")
    r, p, c, x, y, z, a, v, out, transfer, work, electric, field_work = sol.y
    field = (a*a+v*v/4)/(d*r)
    pair = 2*m*x+2*(K+a)*z/r+field
    wall = np.hypot(AREA*r*r, p)
    stored = wall+AREA*r**3/3+c/r-np.log(c)+pair
    live = stored+out
    norm = x*x+y*y+z*z
    require(max(abs(norm-float(mass is not None))) < 1.e-7 and
            max(abs(live-live[0])) < 3.e-7 and max(abs(pair-pair[0]-work)) < 2.e-7
            and max(abs(field-field[0]+electric-field_work)) < 1.e-7
            and max(abs(transfer-np.log(c/c[0])+out)) < 2.e-7,
            "moving field conservation")
    if mass is None:
        negative = np.zeros_like(r)
    else:
        overlap = (m*r*x+(K+a)*z)/np.hypot(m*r, K+a)
        negative = (1-overlap)/2
    end = float(sol.t_events[0][0]) if sol.status == 1 else float(times[-1])
    return dict(end=end, stored=stored, radius=r, velocity=p/wall, outgoing=out, pair=pair,
                negative=negative, variation=z, potential=a, matter_from_field=electric)


def audit(muon, d, supply):
    """A finite-duration check of adiabaticity. Only the common Maxwell direction is free."""
    f = muon["family"]
    masses = dict(empty=None, e=float(f["e_tau"]), mu=float(f["mu_tau"]), tau=1.)
    times = np.linspace(0., 270., 4321)
    r = empty_radius(True)
    p = AREA*r*r/20
    require([number(r), number(p), number(r)] == supply["moving"]["shared_initial_R_P_C"],
            "matched nonlinear launch")
    cases, paths = {}, {}
    for family, mass in masses.items():
        y = launch(r, p, mass, d)
        low, trial = (run(y, mass, d, t, times) for t in (2.e-11, 2.e-12))
        require(len(trial["radius"]) == len(low["radius"]), "same observation span")
        require(max(np.max(abs(trial[k]-low[k])) for k in trial) < 2.e-6, "time refinement")
        paths[family] = trial
        stop = len(trial["stored"])
        gap = trial["stored"]-paths["empty"]["stored"][:stop]
        out = trial["outgoing"]-paths["empty"]["outgoing"][:stop]
        require(max(abs(gap+out-gap[0])) < 5.e-7, "matched moving exchange")
        cases[family] = dict(last_sample=float(times[stop-1]),
                             zero_matter_energy_time=round(trial["end"], 5) if stop < len(times) else None,
                             initial_excess=number(gap[0]), last_sample_excess=number(gap[-1]),
                             extra_outgoing=number(out[-1]),
                             largest_sampled_negative=number(max(trial["negative"])),
                             max_sampled_speed=number(max(abs(trial["velocity"]))),
                             last_pair_energy=number(trial["pair"][-1]),
                             last_field_work_on_matter=number(trial["matter_from_field"][-1]))
    require(all(len(paths[k]["stored"]) == len(times) for k in ("e", "mu")), "comparable clocks")
    e, mu = (paths[k]["stored"]-paths["empty"]["stored"] for k in ("e", "mu"))
    require(min(e) > 0 and min(mu) > 0, "positive finite-time excess")
    ratio = mu/e
    trace = [dict(time=float(times[i]), e=number(e[i]), mu=number(mu[i]),
                  difference=number(mu[i]-e[i])) for i in range(0, len(times), 24)]
    return dict(status="conditional finite-time coupled release", cases=cases, trace=trace,
                samples=len(times), end=float(times[-1]),
                sampled_ratio_range=[number(min(ratio)), number(max(ratio))],
                absolute_energy_closure_below=5.e-7, refinement_below=2.e-6,
                assumptions=["same moving initial surface in all four preparations",
                             "specified real mass and only the electromagnetic connection",
                             "no independent weak difference field or scalar evolution",
                             "common dilation and passive supply in tau units"],
                pole_mass_derived=False, empirical_reference=None, relative_error=None,
                physical_prediction=False)
