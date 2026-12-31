"""Test one recorded excursion of a seed together with its associated support."""
from .gap_metric import require
from .support_pulse import count_steps


def enclosed_at(present, envelope):
    """Select only what is present within the geometry's envelope at this event.

    Both sets refer to the same accessible spacetime side at the same instant.
    The envelope is an input. Sample labels are illustrative, not physical units.
    """
    if present is None or envelope is None:
        return None
    return frozenset(present).intersection(envelope)


def observe(seed, records, stripped_at=None):
    """Each row lists seeds on the gravity side and what this seed envelops now.

    Use enclosed_at for an observed envelope and local contents. An empty
    observation differs from missing data (None). No arrival is assumed.
    A stripping observation must be supplied independently.
    """
    require(len(records) >= 2, "need a departure")
    presence = [int(seed in on_gravity) for on_gravity, _ in records]
    steps = count_steps(presence)
    require(presence[0] == 1 and steps["departures"] == 1, "one attempted pulse")
    departure = presence.index(0)
    returned = bool(steps["returns"])
    end = presence.index(1, departure) if returned else len(records)-1
    require(end == len(records)-1, "stop at first return")
    tags = [None if local is None else frozenset(local) for _, local in records]
    counts = [None if local is None else len(local) for local in tags]
    if stripped_at is not None:
        require(type(stripped_at) is int and 0 < stripped_at <= end
                and tags[stripped_at-1] and tags[stripped_at] == frozenset(),
                "explicit stripping must remove the enveloped portion")
    # Retain the earlier common-label statistic solely as a history check.
    path = tags[departure-1:]
    shared = None if None in path else len(frozenset.intersection(*path))
    if stripped_at is not None:
        finding = "return_conflicts_with_stripping" if returned else "stripped_no_return_observed"
    elif not returned:
        finding = "awaiting_evidence"
    elif tags[end] is None:
        finding = "return_enclosure_unknown"
    elif not tags[end]:
        finding = "return_with_empty_envelope"
    else:
        finding = "return_with_enclosed_spacetime"
    return dict(**steps, finding=finding, stripping_witnessed=stripped_at is not None,
                enclosed_counts=counts, enclosed_at_departure=counts[departure],
                enclosed_at_return=counts[end] if returned else None,
                common_label_count=shared, return_observed=returned,
                two_steps_observed=steps["steps"] == 2)


def overlap_bounds(total, amounts):
    """Sharp bounds for a common subset of observed cohorts with known sizes."""
    require(total > 0 and len(amounts) > 0 and all(0 <= d <= total for d in amounts),
            "same finite pool")
    return [max(0, sum(amounts)-(len(amounts)-1)*total), min(amounts)]


def audit(pulse, hybrid):
    """Counterexamples for observation and accounting. No branch is simulated."""
    controls = pulse["results"]["illustrative_supply_controls"]
    total, minimum = controls[0]["available"], controls[0]["required"]
    require(total == 6 and minimum == 2 and not pulse["physical_cycle_derived"],
            "old accounting units only")
    require(hybrid["full_reconstruction_operator"]["single_valued"]
            and hybrid["constant_reset_witness"]["all_reset_differences_zero"]
            and "fixed_incidence" in hybrid["Aether_event_quotient"]["selected_event_class"],
            "conditional fixed-incidence reconstruction")
    # Keep the surrounding supply fixed. Only the envelopment changes.
    def local(envelope):
        return enclosed_at("abcdef", envelope)

    original, replacement = local("abc"), local("def")
    start = [("A", original), ("", original)]
    observations = {
        "intact": observe("A", start+[("", original), ("A", original)]),
        "unresolved": observe("A", start),
        "untracked": observe("A", start+[("", None), ("A", original)]),
        "stripped": observe("A", start+[("", ""), ("", "")], stripped_at=2),
        "other_arrival": observe("A", start+[("", ""), ("B", "")], stripped_at=2),
        "replacement": observe("A", start+[("", replacement), ("A", replacement)]),
        "empty_then_refilled": observe("A", start+[("", ""), ("A", original)]),
        "partial": observe("A", start+[("", "abd"), ("A", "abd")]),
    }
    intact, changed = observations["intact"], observations["replacement"]
    require(observations["stripped"]["steps"] == 1 and
            intact["enclosed_at_return"] == changed["enclosed_at_return"] == 3 and
            intact["common_label_count"] == 3 and changed["common_label_count"] == 0 and
            intact["finding"] == changed["finding"], "instantaneous enclosure")
    return dict(examples=observations, old_control_pool=total, old_control_minimum=minimum,
                same_size_bounds=overlap_bounds(total, [3, 3]),
                five_each_bounds=overlap_bounds(total, [5, 5]),
                fixed_incidence_reset_distinguishes_two_outcomes_in_same_class=False)
