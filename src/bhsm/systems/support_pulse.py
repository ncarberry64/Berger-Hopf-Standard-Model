"""Cycle accounting for Norman's two gravity-topology steps. No pulse law is fitted."""
from math import isfinite

from .gap_metric import require


def count_steps(states):
    """Repeated observations of the same topology do not constitute a step."""
    require(len(states) > 0 and all(x in (0, 1) for x in states), "binary contact")
    changes = [b-a for a, b in zip(states, states[1:]) if a != b]
    return dict(departures=changes.count(-1), returns=changes.count(1), steps=len(changes),
                net_presence=states[-1]-states[0])


def cycle(segments, required):
    """Measure from one arrival to the next. Each segment gives (presence, parent duration, supply rate).

    This control assumes a return at the right endpoint. For an attempted pulse,
    use carried_support.observe to check for a return from explicit evidence.
    Required support must come from a separate holding test.
    """
    require(len(segments) > 0 and segments[0][0] == 1, "start after a return")
    counts = count_steps([x[0] for x in segments]+[1])
    require(counts["steps"] == 2, "exactly one departure and one return")
    require(all(isfinite(dt) and dt > 0 and isfinite(rate) and rate >= 0
                for _, dt, rate in segments), "external clock and nonnegative supply")
    available = sum(dt*rate for _, dt, rate in segments)
    require(isfinite(available) and available > 0 and isfinite(required) and required >= 0,
            "support amounts")
    direct = sum(dt*rate for present, dt, rate in segments if present)
    duration = sum(dt for _, dt, _ in segments)
    return dict(**counts, period=duration, available=available, required=required,
                minimum_share=required/available, direct_share=direct/available,
                time_share=sum(dt for b, dt, _ in segments if b)/duration,
                passes_direct_budget_only=direct >= required)


def clock_check(row):
    """How little positive duration could reproduce the two old moments of the lapse?"""
    mean, square = row["elapsed_fraction"], row["area_fraction"]
    require(0 < mean**2 <= square < mean < 1, "nonbinary lapse")
    return dict(half_interval=row["half_interval"], floor=row["minimum_length"],
                positive_fraction_lower=mean**2/square, extremal_height=square/mean,
                binary_identity_defect=mean-square)


def audit(previous):
    """Use old integrals without rerunning the collision. Controls are dimensionless."""
    rows = previous["limiting_windows"]+previous["regular_controls"]
    # Keep the same cycle total, required amount and time share. Exchange the supply phases.
    a = cycle([(1, 1, 5), (0, 1, 1)], 2)
    b = cycle([(1, 1, 1), (0, 1, 5)], 2)
    require(a["minimum_share"] == b["minimum_share"] and a["time_share"] == b["time_share"]
            and a["passes_direct_budget_only"] and not b["passes_direct_budget_only"],
            "timing control")
    return dict(clock_comparisons=[clock_check(r) for r in rows],
                illustrative_supply_controls=[a, b], isolated_pinch_is_return_cycle=False)
