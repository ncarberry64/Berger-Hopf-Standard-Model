"""Inventory and transfer tests for the reciprocally responding optical parent."""
import numpy as np
from numpy.polynomial import Chebyshev
from scipy.integrate import simpson
from scipy.linalg import eigh, null_space

from .radial_induction import Induction
from .gap_metric import require


def angular_bounds(p):
    """Gram bounds for all even radial profiles on the same fitted parent distribution."""
    t = Chebyshev([.5, .5], domain=[0., 1.])
    g = 4*p.flux.even+2*t*p.flux.even.deriv()
    v, r = divmod(g, t)
    correction = 2*sum(abs(r.coef))+.5*sum(abs(v.coef))
    lo, hi = 6/p.gamma-correction, 6/p.gamma+correction
    require(lo > 2688 and hi < 8684, "projected ray inertia")
    alpha = 8684*1.5*p.gamma*22/24**2
    beta = 8684*p.gamma/48
    require(alpha < .526 and beta < .191, "radial residual positivity")
    return dict(g_constant=round(float(r.coef[0]), 8), divided_norm_upper=5994.,
                gram_weight_lower=2688, gram_weight_upper=8684,
                residual_position_factor_lower=.474, residual_velocity_factor_lower=.809)


def response_frequencies(p):
    """Oscillators with the matter source fixed, then the live constrained linearization."""
    outer = np.outer(np.sqrt(p.f), np.sqrt(p.f))/p.D**2
    roots = np.sqrt(eigh(np.diag(p.k2)-p.K*outer, np.eye(2)-p.b*outer, eigvals_only=True))
    z, n = np.r_[p.target, np.zeros(4)], p.r.size
    level = -p.stationary@p.evaluate(z, False)[n:2*n]
    def frame(x):
        f = p.evaluate(x, False)
        f[:n] -= level*x[n:2*n]
        f[n:2*n] += level*x[:n]
        return f
    # Remove the normalization and overall phase directions.
    orth = null_space(np.stack([np.r_[p.stationary, 0*z[n:]],
                                np.r_[0*z[:n], p.stationary, 0*z[2*n:]]]))
    modes = []
    for step in (1.e-5, 2.e-6):
        jac = np.column_stack([(frame(z+step*b)-frame(z-step*b))/(2*step) for b in orth.T])
        w = np.linalg.eigvals(orth.T@jac)
        require(max(abs(frame(z))) < 1.e-10 and max(abs(w.real)) < 1.e-7 and
                np.count_nonzero(w.imag > 0) == len(w)//2, "radial linear modes")
        modes.append(np.sort(w.imag[w.imag > 0]))
    require(max(abs(modes[0]-modes[1])) < 1.e-6, "linear derivative step")
    return dict(order=p.r.a.order, dimensions=orth.shape[1],
                free_parent=roots.round(8).tolist(),
                beat_period_in_cycles=(1/(np.sqrt(p.k2)-roots)).round(6).tolist(),
                live_low=modes[1][:8].round(7).tolist(), real_part_below=1.e-7)


def preparation(p, energy):
    """Use the bare massless reference only to resolve the angular and radial content."""
    a = p.r.a
    x, y, _, _ = p.r.unpack(p.initial(energy)[:-4])
    levels, vectors = np.linalg.eigh(a.free[:a.m, :a.m])
    weights = abs(vectors.T@(x+1j*y)[:a.m])**2
    active = weights > 1.e-14
    work = 2*(levels-6.5)*weights
    require(abs(sum(weights)-1) < 1.e-10 and abs(sum(work)+13-energy) < 1.e-10,
            "free launch inventory")
    return dict(massless_levels=levels[active].round(5).tolist(),
                weights=weights[active].round(10).tolist(),
                negative_temporal_weight=round(float(sum(weights[levels < 0])), 10),
                positive_excess=round(float(sum(work[levels > 6.5])), 9),
                negative_deficit=round(float(-sum(work[levels < 0])), 9))


def summarize(p, energy, direction, cycles=8, tol=8.e-11):
    count = 512
    t = p.history(energy, direction, cycles, count, tol)
    times = t["time"]
    weights = t["amplitude"]**2
    transfer = [simpson(t[k], x=times) for k in ("direct", "internal", "ray_power")]
    check = [weights[-1]-weights[0]-sum(transfer[:2]),
             t["rays"][-1]-t["rays"][0]-transfer[2]]
    require(np.ptp(t["total"]) < 1.e-7 and max(abs(t["norm"]-1)) < 1.e-8 and
            max(abs(np.array(check))) < 1.e-7 and min(t["denominator"]) > 3.e5 and
            max(abs(t["h"]))*np.sqrt(5.) < .01 and max(abs(t["u"]))*np.sqrt(5.) < .01,
            "constraint, work or energy check")
    def span(y):
        return np.array([min(y), max(y)]).round(9).tolist()
    def ends(y):
        return y[::count].round(9).tolist()
    def number(y):
        return round(float(y), 10)
    result = dict(total=number(t["total"][0]), difference_from_target=number(t["total"][0]-p.energy),
                  initial_positions=t["ray_position"][0].round(8).tolist(),
                  initial_velocities=t["ray_speed"][0].round(8).tolist(),
                  initial_scale=number(t["u"][0]), initial_rate=number(t["du"][0]),
                  initial_source=number(t["source"][0]),
                  initial_metric_energy=number(t["scale_energy"][0]),
                  weight_range=span(weights), cycle_weights=ends(weights), cycle_charge=ends(t["charge"]),
                  charge_range=span(t["charge"]), ray_energy_range=span(t["rays"]),
                  cycle_ray_energy=ends(t["rays"]), lapse_range=span(t["h"]), scale_range=span(t["u"]),
                  weight_gain_parent=number(transfer[0]), weight_gain_internal=number(transfer[1]),
                  net_ray_work=number(transfer[2]), maximum_free_overlap=number(max(t["free"])),
                  first_cycle_peak_free=number(max(t["free"][:count+1])))
    if direction == 0:
        result["trace"] = dict(cycles=(times[::8]/(2*np.pi)).round(7).tolist(),
                               weights=weights[::8].round(8).tolist(),
                               ray_energy=t["rays"][::8].round(8).tolist(),
                               charge=t["charge"][::8].round(8).tolist())
    return result, t


def audit(electron, energy, stationary, reference):
    p, fine = Induction(electron), Induction(electron, 16, 48)
    require(abs(p.energy-energy) < 1.e-10 and
            abs(p.r.a.contrast(p.stationary)-stationary) < 1.e-9 and
            max(abs(p.f-fine.f)) < 1.e-4 and abs(p.flux.bath-reference) < .001,
            "same parent and circulating sector")
    frequencies = [response_frequencies(q) for q in (p, fine)]
    require(max(abs(np.diff([x["live_low"] for x in frequencies], axis=0)[0])) < 1.e-6,
            "radial order refinement")
    trials = {}
    for label, direction in (("unchanged", 0), ("least", "least"), ("forward", 1), ("reverse", -1)):
        summary, t = summarize(p, energy, direction)
        trials[label] = summary
        if direction == 0:
            require(summary["difference_from_target"] < -.014 and
                    p.evaluate(p.initial(13.))["total"] < p.energy-.013, "unmatched inventory")
            _, better = summarize(fine, energy, 0, tol=3.e-11)
            keys = ("amplitude", "charge", "free", "rays", "u", "h", "direct")
            require(max(max(abs(t[k]-better[k])) for k in keys) < 1.e-6, "trajectory resolution")
        else:
            require(abs(summary["difference_from_target"]) < 1.e-9, "full energy control")
    return dict(status="nonlinear radial pair with a single constrained scalar mode and linear ray response",
                gamma=round(p.gamma, 14), ray_factors=p.f.round(6).tolist(),
                stationary_energy=round(float(p.energy), 11),
                residual_position_factor=round(float(1-p.alpha), 9),
                residual_velocity_factor=round(float(1-p.beta), 9),
                initial_extra_cost_no_current=round(float(p.energy-p.evaluate(p.initial(13.))["total"]), 9),
                other_radial_profiles=angular_bounds(p), spectrum=frequencies,
                preparation=preparation(p, energy), trials=trials, cycles=8, intervals_per_cycle=512,
                total_variation_below=1.e-7, norm_error_below=1.e-8, work_error_below=1.e-7,
                unchanged_refinement_below=1.e-6, capture_observed=False,
                full_metric_solved=False, physical_prediction=False, empirical_reference=None,
                relative_error=None)
