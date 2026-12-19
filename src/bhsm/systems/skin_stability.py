"""Regular-cap stability audit, with the v15.40 material constraint imposed.

Read the rounded v15.46 trace and v15.47 scan, without running the cap
reconstruction. The interval certificate concerns the continuum one-scale
equation conditional on those inputs, not the accuracy of the original BVP.
"""
from fractions import Fraction as Q

from .phase_bounds import Ball, box, check, pi_enclosure


def power(v, n):
    out = box(1)
    for _ in range(n):
        out = out*v
    return out


def moments():
    """Cap mean and variance of Lambda, and the local FR density coefficient."""
    pi = pi_enclosure()
    pi2 = (pi*pi).coarse(34)
    mean = (11264/(1575*pi2)).coarse(32)
    second = -4*mean + 7223902208/(21223125*pi2*pi2)
    vol = pi2*pi2/6
    fr = 25/(7**7*power(mean*vol, 2))
    return mean, (second-mean*mean).coarse(32), fr.coarse(32)


def density(y, b):
    """At y=(R_*/R)^2 the eta and FR terms have a common carrier."""
    return 4*y+5*power(y, 4)+b*power(y, 7)/(1+5*power(y, 3))


def slope(y, b):
    c = power(y, 3)
    return 4+20*c+b*c*c*(7+20*c)/power(1+5*c, 2)


def mismatch(y, b):
    """Carrier coefficient after projecting away the initial local shear profile."""
    return density(y, b)-density(box(1), b)*power(y, 7)


def trace_interval(cap, scan):
    data = cap["reconstructed_child_cap_Cauchy_data"]
    old = scan["self_similar_reduction"]
    check((cap["version"], scan["version"]) == ("v15.46", "v15.47") and
          data["FR_charge"] == 0.5 and data["contracting_orientation_selected"] and
          data["trace_rate"] == old["initial_trace_rate"] < 0 and
          data["radius"] == old["initial_radius"] and
          not old["self_similar_periodic_orbit_exists"] and
          not cap["FULL_BHSM_COMPLETE"] and not scan["FULL_BHSM_COMPLETE"],
          "changed cap reconstruction")
    # Both archived producers store rounded decimal strings to eight places.
    v, eps = -Q(str(data["trace_rate"])), Q(1, 2*10**8)
    h = Ball(v-eps, v+eps)
    check(abs(v*v-Q(str(old["initial_G"]))) < 2*eps, "initial constraint summary")
    return h


def certificate(h):
    """Prove signs with rational intervals and monotonicity, independent of a scan."""
    a, variance, b = moments()
    t = Ball("1.70997594667669698935310887254", "1.70997594667669698935310887255")
    check(t.lo**3 < 5 < t.hi**3 and 0 < a.lo < a.hi < 1 and variance.lo > 0,
          "normalizations")
    d = (168*h*h/t+9-a*density(box(1), b)).coarse(26)

    def g(y):
        return 15-24*y+a*density(y, b)+d*power(y, 7)

    def dg(y):
        return -24+a*slope(y, b)+7*d*power(y, 6)

    def critical(y):
        # 7g-y g', exactly independent of d.
        return 105-6*(24-4*a)*y+15*a*power(y, 4)+15*a*b*power(y, 10)/power(1+5*power(y, 3), 2)

    # Convexity of g for d>=0 makes any stationary point the global minimum.
    ym = Ball(".856061699", ".856061707")
    check(d.lo > 0 and dg(box(ym.lo)).hi < 0 < dg(box(ym.hi)).lo, "minimum bracket")
    floor = t*g(ym)/168
    yc = Ball(".88105589517566", ".88105589517568")
    check(critical(box(yc.lo)).lo > 0 > critical(box(yc.hi)).hi, "tangency bracket")
    threshold = (24*yc-15-a*density(yc, b))/power(yc, 7)
    reduction = 1-threshold/d
    check(0 < threshold.lo < threshold.hi < d.lo and reduction.lo > Q("0.216")
          and floor.lo > Q("0.0035658"), "positive barrier")
    # Write the actual local RHS in units t/8. Its mean-free part is
    # (Lambda-a)*mismatch(y,b), independent of a change of the uniform trace.
    rate = t*h*(39+5*b/12)/4
    rms = variance.sqrt()*rate
    check(rate.lo > Q("2.30673") and rms.lo > Q(".61356"), "local response")
    return {
        "carrier_mean": a, "carrier_variance": variance, "FR_coefficient": b,
        "abs_trace_rate": h, "squared_shear_coefficient": d, "minimum_y": ym,
        "minimum_radius": (7/(t*ym)).sqrt(), "minimum_H_squared": floor,
        "tangency_y": yc, "critical_shear_coefficient": threshold,
        "relative_decrease_to_tangency": reduction,
        "initial_pole_to_interface_rate_magnitude": rate,
        "initial_RMS_rate_lower_bound": rms,
        "formal_collapse_time_upper_bound": 1/(4*h),
    }


def audit(cap, scan):
    h = trace_interval(cap, scan)
    result = certificate(h)
    old = scan["self_similar_reduction"]
    for key, name in (("minimum_radius", "minimum_radius"), ("minimum_H_squared", "minimum_G")):
        x, old_value = result[key], Q(str(old[name]))
        check(x.lo-Q("1e-7") < old_value < x.hi+Q("1e-7"), "archived comparison")
    return {
        "scope": "v15.46 regular child cap, continuum v15.47 averaged equation and local contrast",
        "intervals_conditioned_on": "archived trace rate within half a unit of its last digit",
        "y": "(R_star/R)^2 for cap radius only",
        "bounds": {k: v.decimal(12) for k, v in result.items()},
        "pointwise_test": "fixed TT shape with squared amplitude proportional to y^7",
        "pointwise_compatible_y": ["1"],
        "bounded_nonconstant_cycle_for_any_nonnegative_shear": False,
        "independent_sigma_well_applies": False,
        "adaptive_surface_stability_decided": False,
        "physical_particle_radius_selected": False,
        "physical_prediction": False,
    }
