"""Moving optical tube balances for the instantaneous stored Maxwell field."""
import numpy as np
from scipy.special import roots_legendre

from .circulation_moving import basis
from .gap_metric import require
from .identity_flux import at, observe
from .parent_stationary_energy import model
from .pattern_closure import instantaneous
from .sustain_history import ARMS


def cross(a, b):
    # Frames ordered outward, phi, psi. Positive volume uses increasing y.
    return -np.cross(a, b)


def dot(a, b):
    return (a*b).sum(axis=1)


def snapshot(parent, state, obs, i):
    layer = parent.layer
    r = layer.r
    column = state[:layer.size]
    p, v = r.unpack(column)[2:]
    dp, dv = r.unpack(instantaneous(parent, state, column)[1])[2:]
    current = layer.sources(column)[1]
    return dict(p=p, v=v, dp=dp, dv=dv, curl2=r.omega2*p, current=current, coupling=r.a.lam,
                **{k: obs[k][i] for k in ("rho", "q", "j", "field")})


def fields(y, state):
    """Return orthonormal components with canonical and Faraday electric fields distinct."""
    lam = state["coupling"]
    z = 1-y
    c, b = np.sqrt(y), np.sqrt(z)
    area = 2*c*b
    p = state["p"]
    py, dy = basis(y, 1, 0, len(p))
    pz, dz = basis(z, 1, 0, len(p))

    def tangent(coeff, radial=0.):
        return np.column_stack((0*y+radial, c*(py@coeff), b*(pz@coeff)))

    def curl(coeff):
        return 2*np.column_stack((0*y, c*((pz+z[:, None]*dz)@coeff),
                                   b*((py+y[:, None]*dy)@coeff)))

    radial_rate = lam*at(state["j"], y)/area
    displacement = tangent(-state["v"], lam*at(state["q"], y)/area)
    d_rate = tangent(-state["dv"], radial_rate)
    correction = tangent(state["v"]-state["dp"])
    j_eff = (tangent(state["curl2"])-d_rate)/lam
    # Angular source before the shift and material forces. Radial source by continuity.
    j_ref = tangent(state["current"], -radial_rate/lam)
    return (displacement, d_rate, curl(p), curl(state["dp"]), correction,
            curl(state["v"]-state["dp"]), j_eff, j_ref, at(state["rho"], y))


def balance(state, a, speed, order=192):
    """One optical time derivative. All fluxes include the moving boundary area."""
    nodes, weights = roots_legendre(order)
    limit = np.arccos(np.sqrt(a))
    x = np.r_[limit*(1+nodes)/2, limit]
    c, b = np.cos(x), np.sin(x)
    y = c*c
    area = 2*c*b
    w = weights*limit/2*area[:-1]
    measure = np.column_stack((np.ones_like(x), c, b))

    def total(values):
        return w@values[:-1]

    lam = state["coupling"]
    d, dd, mag, dm, delta, curl_delta, j, ref, rho = fields(y, state)
    electric = d+delta
    norm2 = dot(mag, mag)
    require(min(norm2) > 0., "parallel split at resolved nonzero field")
    parallel = mag*(dot(electric, mag)/norm2)[:, None]
    energy = (dot(d, d)+norm2)/(2*lam)
    du = (dot(d, dd)+dot(mag, dm))/lam
    s = cross(d, mag)/lam
    ds = (cross(dd, mag)+cross(d, dm))/lam
    flux = cross(electric, mag)/lam
    outward = area[-1]*flux[-1, 0]
    sweep = area[-1]*speed*energy[-1]
    work = total(dot(j, electric))
    parallel_work = total(dot(j, parallel))
    extra = -total(dot(dd, delta))/lam
    energy_rate = total(du)+sweep
    error = energy_rate+outward-sweep+work-extra
    # Independent Poynting identity with canonical energy flux.
    canonical = area[-1]*s[-1, 0]
    faraday = total(dot(mag, curl_delta))/lam
    second_error = energy_rate+canonical-sweep+total(dot(j, d))+faraday

    normal = -(d[:, :1]*d+mag[:, :1]*mag)/lam
    normal[:, 0] += energy
    diagonal = energy[:, None]-(d*d+mag*mag)/lam
    curve = total(-b/c*diagonal[:, 1]+c/b*diagonal[:, 2])
    reaction = total(measure*(rho[:, None]*d+cross(j, mag)))
    correction = total(measure*cross(d, curl_delta))/lam
    parallel_force = total(measure*rho[:, None]*parallel)
    electric_correction = total(measure*rho[:, None]*delta)
    momentum_rate = total(measure*ds)+area[-1]*speed*measure[-1]*s[-1]
    outward_momentum = area[-1]*measure[-1]*(normal[-1]-speed*s[-1])
    residual = momentum_rate+outward_momentum+reaction+correction
    residual[0] -= curve
    err = max(abs(error), abs(second_error), max(abs(residual)),
              abs(total(energy)-at(state["field"], a)))
    return dict(y=a, speed=speed, energy=total(energy), magnetic_energy=total(norm2)/(2*lam),
                magnetic_rate=(total(dot(mag, dm))+area[-1]*speed*norm2[-1]/2)/lam,
                rate=energy_rate, fixed_out=outward, swept_in=sweep, net_out=outward-sweep,
                canonical_out=canonical, faraday_term=faraday, canonical_work=total(dot(j, d)),
                work=work, parallel_work=parallel_work, other_work=work-parallel_work,
                reference_work=total(dot(ref, electric)),
                reference_parallel=total(dot(ref, parallel)),
                nonreference_work=total(dot(j-ref, electric)), rate_correction=extra,
                momentum=total(measure*s).tolist(), momentum_rate=momentum_rate.tolist(),
                momentum_out=outward_momentum.tolist(), force=reaction.tolist(),
                parallel_force=parallel_force.tolist(), electric_correction=electric_correction.tolist(),
                other_force=(reaction+electric_correction-parallel_force).tolist(),
                force_correction=correction.tolist(), radial_geometry=curve,
                normal_stress=normal[-1, 0],
                wall_stress=(normal[-1, 0]-2*speed*s[-1, 0]+speed**2*energy[-1])/(1-speed**2),
                balance_error=err)


def audit(electron, history, prior):
    rows = {"e": history["trials"]["e"], **history["comparisons"]}
    saved = prior["results"]["transfer"]["field"]
    require(history["turns"] == 1431 and set(rows) == set(saved) == set(ARMS) | {"e"},
            "matched cuts at 1431")
    parent = model(electron, rows["e"]["model"]["mu"])
    states = np.array([r["state"] for r in rows.values()])
    obs = observe(parent, states)
    cases = {}
    largest = refinement = 0.
    for i, key in enumerate(rows):
        state = snapshot(parent, states[i], obs, i)
        cuts = saved[key]["occupations"]+saved[key]["stationary"]
        values = []
        for cut in cuts:
            a = cut["y"]
            coarse, row = [balance(state, a, cut["speed"], n) for n in (96, 192)]
            refinement = max(refinement, abs(row["parallel_work"]-coarse["parallel_work"]),
                             abs(row["reference_parallel"]-coarse["reference_parallel"]))
            energy = (1-a)*sum(cut["energy_density"])
            rate = energy*(cut["total_density_rate"]+cut["volume_rate"])
            largest = max(largest, row["balance_error"], abs(row["magnetic_energy"]-energy),
                          abs(row["magnetic_rate"]-rate))
            values.append(row)
        cases[key] = dict(occupations=values[:3], stationary=values[3:])
    require(largest < 1.e-9 and refinement < 1.e-8, "local balances and parallel work")
    return dict(status="optical field transfer through smooth cuts at trip 1431",
                momentum_order=["outward", "phi", "psi"], cases=cases,
                balance_error=largest, parallel_refinement=refinement,
                separate_wall_force=False, grounding_verified=False, physical_prediction=False)
