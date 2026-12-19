"""Conditional recovery and transfer of the spherical R1 exterior response.

Angles and forces enter as enclosed-mass proxies, never as raw image pixels or
speeds. All enclosures refer to the ideal equations in docs/metric_response.md.
"""
from fractions import Fraction as F
from functools import lru_cache
from math import comb

from .phase_bounds import Ball, box, check, pi_enclosure, val


def _radii(values, count):
    radii = tuple(map(val, values))
    check(len(radii) == count and radii[0] > 0
          and all(a < b for a, b in zip(radii, radii[1:])), "ordered positive radii")
    return radii


def _unit_ratio(a, b):
    check(a.lo > 0 and b.lo > 0, "unresolved sign, rank loss or nonpositive gain")
    return Ball(a.lo/(a.lo+b.hi), a.hi/(a.hi+b.lo))


def motion_ratio(samples):
    """Remove the unknown offset and positive gain at three increasing radii."""
    a, b, c = map(box, samples)
    return _unit_ratio(c-b, b-a)


def optical_ratio(radii, samples):
    """Remove gain, enclosed-mass offset and uniform optical sheet."""
    x = [r*r for r in _radii(radii, 4)]
    y = tuple(map(box, samples))
    check(len(y) == 4, "four optical samples required")
    slopes = [(y[i+1]-y[i]) / (x[i+1]-x[i]) for i in range(3)]
    return _unit_ratio(slopes[1]-slopes[2], slopes[0]-slopes[1])


def force_factor(u):
    """Regular exterior shape at u=(screening radius / radius)^3."""
    u = box(u)
    check(u.lo >= 0, "nonnegative force argument required")
    return 2 / (1 + (1+u).sqrt())


def scale_bounds(radii, samples, bracket):
    """Invert the increasing motion ratio, enclosing p = screening radius cubed.

    The caller supplies an outer bracket. Independent endpoint searches remain
    conservative when the observed ratio or a trial prediction has width.
    """
    radii = _radii(radii, 3)
    observed = motion_ratio(samples)
    lo, hi = map(val, bracket)
    check(0 < lo < hi, "positive increasing scale bracket required")

    def prediction(p):
        return motion_ratio(force_factor(p/r**3) for r in radii)

    check(prediction(lo).hi < observed.lo and prediction(hi).lo > observed.hi,
          "motion ratio outside or unresolved within supplied bracket")
    left = right = lo
    left_end = right_end = hi
    for _ in range(52):
        x = (left+left_end)/2
        if prediction(x).hi < observed.lo:
            left = x
        else:
            left_end = x
        y = (right+right_end)/2
        if prediction(y).lo > observed.hi:
            right_end = y
        else:
            right = y
    return Ball(left, right_end)


@lru_cache(maxsize=1)
def _ray_coefficients():
    """Catalan series times the exact cosine moment recurrence."""
    moments = [pi_enclosure()/2, box(1)]
    for j in range(2, 3*66+2):
        moments.append(moments[j-2]*F(j-1, j))
    return tuple((moments[3*n+1]*F(comb(2*n, n), n+1)).coarse(48)
                 for n in range(67))


def projected_factor(u):
    """Full ideal ray integral, rigorously enclosed on 0 <= u <= 1/2."""
    u = box(u)
    check(0 <= u.lo <= u.hi <= F(1, 2), "exterior ray series domain exceeded")

    def partial(t, end):
        result = box(0)
        for coefficient in reversed(_ray_coefficients()[:end+1]):
            result = (coefficient - result*(t/4)).coarse(48)
        return result

    return Ball(partial(u.hi, 65).lo, partial(u.lo, 66).hi)


def forecast(radii, motion, bracket):
    """Predict the optical ratio using only the three inner motion samples."""
    radii = _radii(radii, 4)
    p = scale_bounds(radii[:3], motion, bracket)
    predicted = optical_ratio(radii, [projected_factor(p/r**3) for r in radii])
    return p, predicted


def fourth_optical(radii, first_three, ratio):
    """Recover the fourth readout after eliminating the three optical nuisances."""
    h, i, j, k = [r*r for r in _radii(radii, 4)]
    a, b, c = map(box, first_three)
    ratio = box(ratio)
    check(0 < ratio.lo <= ratio.hi < 1, "ratio must lie strictly inside (0,1)")
    slope = (c-b)/(j-i)
    change = (b-a)/(i-h) - slope
    check(change.lo > 0, "optical curvature unresolved or wrong sign")
    return c + (k-j)*(slope - ratio/(1-ratio)*change)


def mass_fraction(radius, n):
    """Unit-support positive density proportional to 1-r^(2n), normalized to mass one."""
    r = val(radius)
    check(r >= 0 and type(n) is int and n > 0, "invalid compact profile")
    r = min(F(1), r)
    return r**3 * (2*n+3-3*r**(2*n))/(2*n)


def _disjoint(a, b):
    return a.hi < b.lo or b.hi < a.lo


def audit(baseline):
    """Reuse just the tagged exterior geometry for a synthetic inverse test."""
    prior = baseline["gravity"]
    ctrl = prior["control"]
    check(prior["physical_prediction"] is False and
          ctrl["length_unit"] == "R1 screening radius" and val(ctrl["support_max"]) == 1,
          "requires the normalized conditional exterior geometry")
    radii = _radii([*ctrl["inner"], *ctrl["outer"]], 4)
    check(radii[0] > 1, "strictly exterior radii required")
    # Synthetic readouts. The transfer routine receives neither the hidden
    # gains and shifts nor the generating p=1 in the archived length unit.
    motion = [7 + 3*force_factor(1/r**3) for r in radii[:3]]
    bracket = (F(1, 2), F(3, 2))
    p, predicted = forecast(radii, motion, bracket)

    def optical_control(scale_cube):
        return [11 + 5*projected_factor(scale_cube/r**3) + 2*r*r for r in radii]

    matched, changed = optical_control(F(1)), optical_control(bracket[1])
    same = optical_ratio(radii, matched)
    different = optical_ratio(radii, changed)
    check(p.lo <= 1 <= p.hi and p.hi-p.lo < F("1e-14"), "screening recovery")
    check(not _disjoint(predicted, same) and _disjoint(predicted, different),
          "failed optical transfer controls")
    # Perturb every individual readout by an independent bounded amount.
    error = Ball("-1e-6", "1e-6")
    noisy_p, noisy_ratio = forecast(radii, [x+error for x in motion], bracket)
    correct = fourth_optical(radii, [x+error for x in matched[:3]], noisy_ratio)
    wrong = fourth_optical(radii, [x+error for x in changed[:3]], noisy_ratio)
    check(not _disjoint(correct, matched[3]+error) and _disjoint(wrong, changed[3]+error),
          "bounded readout check")
    profiles = [mass_fraction(F(1, 2), n) for n in (1, 2)]
    check(profiles[0] != profiles[1] and
          all(mass_fraction(r, n) == 1 for r in radii for n in (1, 2)), "profile control")
    return {
        "status": "conditional_spherical_exterior_recovery",
        "physical_prediction": False,
        "source": "artifacts/systems/baseline.json#results/gravity/control",
        "reference": "docs/metric_response.md",
        "radii": list(map(str, radii)),
        "synthetic_scale_cube": "1",
        "search_bracket": list(map(str, bracket)),
        "motion_ratio": motion_ratio(motion).decimal(14),
        "recovered_scale_cube": p.decimal(15),
        "relative_error_upper": str(max(1-p.lo, p.hi-1)),
        "predicted_optical_ratio": predicted.decimal(13),
        "same_scale_control": same.decimal(13),
        "other_optical_scale_cube": str(bracket[1]),
        "other_optical_ratio": different.decimal(13),
        "other_scale_excluded": True,
        "bounded_control": {
            "absolute_error_per_readout": "1e-6",
            "recovered_scale_cube": noisy_p.decimal(8),
            "changed_series_fourth_required": wrong.decimal(8),
            "changed_series_fourth_supplied": (changed[3]+error).decimal(8),
        },
        "indistinguishable_exteriors_half_radius_fractions": list(map(str, profiles)),
        "unidentified": ["interior profile", "absolute amplitudes with free offsets and gains",
                         "physical length without distance calibration"],
        "empirical_reference": None,
    }
