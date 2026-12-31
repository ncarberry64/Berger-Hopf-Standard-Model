"""Local spacetime between parts of the geometry. No depletion of the parent is assumed."""
from math import asin, isfinite, pi, sin, sqrt

from scipy.integrate import quad

from .gap_metric import require


def retention(length, strokes):
    """Continuous residence in a translating interval under uniform relative flow.

    Each stroke lists duration, velocity of the gap and velocity of the passing
    material. The ambient supply may fill space vacated by a departing label.
    """
    require(isfinite(length) and length > 0 and len(strokes) > 0, "positive test gap")
    displacement = low = high = 0.
    for dt, gap, flow in strokes:
        require(dt > 0 and all(isfinite(x) for x in (dt, gap, flow)), "finite motion")
        displacement += dt*(flow-gap)
        low, high = min(low, displacement), max(high, displacement)
    return dict(final_relative_displacement=displacement, excursion=high-low,
                continuously_retained_fraction=max(0., 1-(high-low)/length))


def directed_flow(row):
    """Separate the two signs of the previously solved flow at a fixed central gap."""
    a, b, c = row["a"], row["b"], row["C"]
    require(0 < a < b < 1, "separated obstacles")
    k = pi/2
    A, B = sin(k*a)**2, sin(k*b)**2
    zero = asin(sqrt(max(0., min(c/A, 1.))))/k

    def density(t):
        s = A*sin(k*t)**2
        return 2*(c-s)/sqrt((1-s)*(B-s))

    forward = quad(density, 0, zero, epsabs=1.e-13)[0]
    backward = -quad(density, zero, 1, epsabs=1.e-13)[0]
    require(abs(forward-backward-row["through"]) < 1.e-12, "saved signed gap flux")
    return dict(forward=round(forward, 12), backward=round(max(0., backward), 12),
                signed=round(row["through"], 12),
                bypass_signed=round(row["around"], 12))


def audit(spikes):
    """The two controls are independent. Neither flux nor occupancy measures alpha."""
    require(not spikes["joint"]["physical_route_map_derived"], "test geometry only")
    passive = directed_flow(spikes["flow"]["by_gap"]["quarter"])
    balanced = directed_flow(spikes["period"]["cases"]["balanced_net_gap"])
    require(balanced["forward"] > 0 and balanced["backward"] > 0, "counterflow")
    # Unit length, unit durations. Both gap and fluid finish where they started.
    comparisons = {}
    for slip in (0., .25, 1.):
        comparisons[str(slip)] = retention(1., [(1., 2., 2.-slip), (1., -2., -2.+slip)])
    return dict(passive=passive, balanced=balanced, translating_gap=comparisons,
                surrounding_flow_removed=False, physical_stripping_threshold_selected=False)
