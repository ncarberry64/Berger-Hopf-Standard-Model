"""Mass-uniform transfer bounds on a printed piecewise constant local symbol."""
from fractions import Fraction as Q

from .phase_bounds import Ball, box, check, exp_negative, val


def _sign(a):
    return 1 if a.lo > 0 else -1 if a.hi < 0 else 0


def _fall(s):
    """Enclose exp(-s) on 0 <= s <= 1 by consecutive alternating Taylor sums."""
    check(0 <= s <= 1, "log radius spread outside the short profile test")
    lo = 1-s+s*s/2-s**3/6
    return Ball(lo, lo+s**4/24)


def _grid(duration, u, x, r, *, monotone_fills):
    duration = val(duration)
    u, x, r = (tuple(map(val, row)) for row in (u, x, r))
    check(len(x) == len(u) == len(r) >= 2, "aligned endpoint samples required")
    check(duration > 0 and 0 <= u[0] < u[-1] <= 1
          and all(b > a for a, b in zip(u, u[1:])), "proper time must increase")
    check(all(b >= a for a, b in zip(x, x[1:])), "increasing radius required")
    spread = x[-1]-x[0]
    fall = _fall(spread)
    p0 = Q(3, 2)*(exp_negative(x[0]) if x[0] >= 0 else 1/exp_negative(-x[0]))
    length = duration*(u[-1]-u[0])
    # Integrals of delta p, |delta p| and (t_f - t) |delta p|, with
    # the common initial momentum restored after summing the rational bounds.
    signed = absolute = weighted = signed_weighted = box(0)
    for j in range(len(u)-1):
        step = duration*(u[j+1]-u[j])
        remaining = duration*(u[-1]-(u[j]+u[j+1])/2)
        if monotone_fills:
            # Allow the radius and its tangent to move independently between the
            # knots. Each must be monotone within this particular interval.
            ratio = Ball(_fall(x[j+1]-x[0]).lo, _fall(x[j]-x[0]).hi)
            dr = Ball(min(r[j:j+2]), max(r[j:j+2]))
            size = max(abs(dr.lo), abs(dr.hi))
        else:
            ratio = _fall((x[j]+x[j+1])/2-x[0])
            dr = (r[j]+r[j+1])/2
            size = abs(dr)
        signed -= step*dr*ratio
        absolute += step*(Ball(0, size) if monotone_fills else size)*ratio
        weighted += remaining*step*size*ratio
        signed_weighted -= remaining*step*dr*ratio
    # Variation of the relative momentum change across initial, midpoint
    # and final values. Taking adjacent averages cannot increase variation.
    variation = sum(abs(b-a) for a, b in zip(r, r[1:]))
    tv_delta_p = variation + max(map(abs, r))*(1-fall.lo)
    return (p0.coarse(), length, spread, fall, r[0], r[-1], tv_delta_p,
            p0*signed, p0*absolute, p0*weighted, p0*signed_weighted)


def bounds(duration, u, log_radius, change, caps=(100, 1000), *, monotone_fills=False):
    """Radius-only first variation, positive n=0 sign, positive initial energy.

    The insertion bound covers all m>0. Carried Z bounds use 0<m/p_i<=cap.
    A zero sign reports an inconclusive enclosure and need not imply a zero.
    """
    (p0, length, spread, fall, ri, rf, tv_delta_p,
     integral, absolute, weighted, signed_weighted) = _grid(
        duration, u, log_radius, change, monotone_fills=monotone_fills)
    check(fall.lo > 0, "positive final momentum required")
    insertion_error = 2*spread*absolute.hi
    insertion = integral + Ball(-insertion_error, insertion_error)
    # delta z for a fresh final positive eigenstate divided by beta_i alpha_i^2.
    fresh = -rf*Ball(fall.lo, 1/fall.lo**2)
    c = 1+2*length*p0.hi*(1-fall.lo)
    rows = {}
    for cap in map(val, caps):
        check(cap > 0, "mass ratio bound must be positive")
        inv_beta = box(1+cap**2).sqrt().hi
        energy = p0.hi*inv_beta
        # Integrate delta y first. Both y_i and delta y_i vanish.
        err = (2*(energy*length)**2*(abs(ri)+2*c*absolute.hi*inv_beta)
               + 4*energy*c*weighted.hi*inv_beta)
        carried = -ri+Ball(-err, err)
        # The carried estimate holds at all earlier steps too. Energy
        # is constant within a segment and changes by z times each jump in p.
        radial = Ball(1-2*spread, 1+2*spread)
        drift = (1-fall.lo)*(abs(ri)+err) + 2*spread*tv_delta_p
        delta_energy = -rf*fall + Ball(-drift, drift)
        delta_z_over_beta = Ball(0, 1)*carried
        delta_pz = fall*(delta_z_over_beta - rf*radial)
        # A homogeneous normalized flux density includes the moving volume.
        density = delta_z_over_beta - 3*rf*radial
        # If the initial spinor is held fixed, only the history insertion
        # survives. Its leading term is the signed first remaining-time moment.
        fixed_error = (energy*length*c + c-1)*weighted.hi
        fixed = signed_weighted + Ball(-fixed_error, fixed_error)
        rows[str(cap)] = {
            "fixed_input_delta_z_over_4m_alpha": fixed.decimal(26),
            "fixed_input_sign": _sign(fixed),
            "carried_delta_z_over_beta_alpha_squared": carried.decimal(20),
            "carried_sign": _sign(carried),
            "opposite_to_fresh": _sign(carried)*_sign(fresh) == -1,
            "delta_energy_over_initial_p_beta": delta_energy.decimal(18),
            "delta_pz_over_initial_p_beta": delta_pz.decimal(18),
            "delta_z_per_volume_times_final_volume_over_initial_beta": density.decimal(18),
            "fractional_drift_upper": box(err/abs(ri)).decimal(16)[1] if ri else None,
        }
    return {
        "integral_delta_p": integral.decimal(24),
        "integral_remaining_time_delta_p": signed_weighted.decimal(26),
        "integral_abs_delta_p": absolute.decimal(24),
        "K_over_initial_beta": insertion.decimal(24),
        "K_sign_for_all_positive_masses": _sign(insertion),
        "fresh_delta_z_over_beta_alpha_squared": fresh.decimal(20),
        "fresh_sign": _sign(fresh),
        "mass_over_initial_momentum_max": rows,
    }


def audit(path):
    """Use only the interior, without a new trajectory or endpoint condition."""
    check(all(len(path[k]) == 371 for k in ("u", "log_radius", "hidden", "visible")),
          "expected a 371-node path")
    u, x = (path[name][1:-1] for name in ("u", "log_radius"))
    return {
        "scope": "conditional frozen mass, fixed duration, radius terms only on printed midpoints",
        "mode": "n=0, positive signed momentum, initially positive energy",
        "interior_nodes_inclusive": [1, 369],
        "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
        "interpolation_test": {
            "assumptions": "both log radius and tangent monotone between each pair of printed knots",
            "directions": {name: bounds(path["duration"], u, x, path[name][1:-1],
                                        caps=(1000,), monotone_fills=True)
                           for name in ("hidden", "visible")},
        },
        "directions": {name: bounds(path["duration"], u, x, path[name][1:-1])
                       for name in ("hidden", "visible")},
    }
