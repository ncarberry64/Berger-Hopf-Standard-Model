"""Close the matched energy of the existing flat moving-surface controls."""
from math import log

import numpy as np
from scipy.integrate import solve_ivp

from .gap_metric import require
from .lepton_pressure import mode
from .parent_energy_cycle import AREA, empty_radius, levels, number, shell


def account(r, c, carried, renewal):
    """Stationary decomposition in common units. The supply zero is at C=1."""
    parts = dict(wall=AREA*r**2, outside=AREA*r**3/3, retained=c/r, pair=carried,
                 supply=-log(c) if renewal else 0.)
    return {**parts, "total": sum(parts.values())}


def endpoints(saved, sector, renewal):
    """Read occupied solutions at 94730436 and solve only the new empty comparison."""
    source = saved["results"][sector]
    r0 = empty_radius(renewal)
    empty = account(r0, r0 if renewal else 1., 0., renewal)
    result = {"empty": dict(radius=r0, **empty)}
    for name in ("e", "mu", "tau"):
        if sector == "pressure":
            row = source["renewed" if renewal else "fixed"]["rows"][name]
            r, c = row["r"], row["C"]
            energy, work, inside = row["energy"]/r, row["load"], row["inside"]
        else:
            row = source["linear_renewal" if renewal else "fixed_amount"]["cases"][name]
            r = row["radius"]
            c = r if renewal else 1.
            energy, work, inside = row["energy"], row["pressure_work"], row["contained"]
        parts = account(r, c, energy, renewal)
        require(abs(AREA*r**3*(2+r)-c-work) < 3.e-7 and
                abs(inside-parts["wall"]-parts["retained"]-energy) < 3.e-7,
                "archived pressure and contents")
        change = parts["total"]-empty["total"]
        require(change > 0 and abs(change-sum(parts[k]-empty[k] for k in parts
                                              if k != "total")) < 1.e-11, "reference split")
        result[name] = dict(radius=r, **parts, excess=change,
                            parent_change_without_pair=change-energy)
    return result


def supply_rates(r, c, rate):
    """The clock is common to both branches. Time is scaled by the local crossing time."""
    require(min(r, c, rate) > 0, "positive boundary, supply and exchange rate")
    change = rate*(r-c)/r
    return change, change*(1/c-1/r)


def evolve(mass, d, initial, duration, *, rate=1., tol=3.e-10):
    """No friction term. A cumulative transfer accounts for the passive supply loss."""
    def ode(_, y):
        r, p, c = y[:3]
        rest = AREA*r*r
        wall = np.hypot(rest, p)
        load = 0. if mass is None else mode(mass*r, d)["load"]
        dc, outgoing = supply_rates(r, c, rate)
        v = p/wall
        return (v, (c+load)/r**2-rest-2*rest**2/(r*wall), dc, outgoing,
                dc/r, -v*load/r**2)
    times = np.r_[np.linspace(0., min(duration, 10.), 251),
                  np.linspace(10., duration, 251)[1:] if duration > 10. else []]
    sol = solve_ivp(ode, (0., duration), [*initial, 0., 0., 0.], method="DOP853",
                    rtol=tol, atol=tol*.03, t_eval=times)
    require(sol.success, "moving exchange")
    r, p, c, out, transfer, pair_work = sol.y
    v, _, inside = shell(r, p, c, mass, d)
    pair = levels(mass, r, d)[0]/r
    total = inside-np.log(c)+out
    err = max(max(abs(total-total[0])), max(abs(pair-pair[0]-pair_work)),
              max(abs(transfer-np.log(c/c[0])+out)))
    require(max(abs(v)) < 1 and min(r) > 0 and min(c) > 0 and
            min(np.diff(out)) > -3.e-8 and err < 5.e-7, "radial and exchange closure")
    return dict(time=times, radius=r, speed=v, amount=c, outgoing=out, error=err,
                total=total, pair=pair, retained_transfer=transfer, pair_work=pair_work)


def release(saved_ends, masses, d):
    """Compare motion from the same empty-parent data with a common small outward momentum."""
    r0 = saved_ends["empty"]["radius"]
    initial = (r0, AREA*r0*r0/20, r0)
    rows = {}
    for name, mass in masses.items():
        trial = evolve(mass, d, initial, 270., tol=3.e-11)
        rest = saved_ends[name]["total"]
        start = trial["total"][0]
        out = trial["outgoing"][-1]
        residual = start-rest-out
        require(abs(residual) < 1.e-7 and abs(trial["radius"][-1]-saved_ends[name]["radius"])
                < 1.e-4, "nonlinear approach to stationary value")
        rows[name] = dict(initial=number(start), at_rest=number(rest),
                          initial_pair=number(trial["pair"][0]), outgoing_by_270=number(out),
                          outgoing_limit=number(start-rest),
                          population_work=number(trial["retained_transfer"][-1]),
                          pair_work=number(trial["pair_work"][-1]),
                          max_sampled_speed=number(max(abs(trial["speed"]))),
                          sampled_radius_range=[number(f(trial["radius"])) for f in (min, max)])
        if mass is None:
            empty_out = start-rest
        else:
            incoming = trial["pair"][0]
            change = saved_ends[name]["excess"]
            extra_out = start-rest-empty_out
            require(abs(incoming-change-extra_out) < 1.e-8, "matched dynamical balance")
            rows[name].update(extra_outgoing=number(extra_out), matched_retained=number(change),
                              fraction_retained=number(change/incoming))
    return dict(branches=rows, duration=270, shared_initial_R_P_C=[number(v) for v in initial],
                endpoint_energy_error_below=1.e-7, absolute_ledger_error_below=5.e-7,
                instantaneous_adjustment_stress_test=True, formation_simulated=False)


def projections(rows):
    """No free intercept. Use one empty value and hold out all mass comparisons."""
    a, b, c = [rows[k]["excess"] for k in ("e", "mu", "tau")]
    require(0 < a < b < c, "ordered excesses")
    return dict(branches={name: {k: number(v) for k, v in row.items()}
                          for name, row in rows.items()},
                ratio_mu_e=number(b/a), spacing=number((b-a)/(c-b)))


def audit(saved, muon, d):
    """Keep the imported stationary values and derive the unoccupied parent and exchange."""
    f = muon["family"]
    masses = dict(empty=None, e=float(f["e_tau"]), mu=float(f["mu_tau"]), tau=1.)
    cases = {}
    for sector in ("pressure", "dilation"):
        fixed, supplied = [endpoints(saved, sector, b) for b in (False, True)]
        cases[sector] = dict(fixed=projections(fixed), supplied=projections(supplied))
        if sector == "pressure":
            moving = release(supplied, masses, d)
    return dict(status="conditional matched surfaces including passive supply",
                assumptions=["empty means removal of both occupations and their induced field",
                             "the same supported surface and distinct neutral population remain",
                             "same unit exterior pressure and tension, one common clock",
                             "C*=R and passive C-only supply storage for renewal",
                             "instantaneous stationary pair during radial motion"],
                cases=cases, moving=moving, empirical_reference=None, relative_error=None,
                actual_parent_supply_derived=False, physical_prediction=False)
