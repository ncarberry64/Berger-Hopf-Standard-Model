"""Signed (electric charge, one Killing momentum, energy) in matched units."""
from fractions import Fraction as Q

from . import slice_current, slice_stress
from .phase_bounds import check, val

ZERO = (Q(0),)*3


def _row(row):
    check(isinstance(row, (tuple, list)) and len(row) == 3, "need charge, rotation and energy")
    return tuple(map(val, row))


def _scale(x, row):
    return tuple(val(x)*n for n in _row(row))


def total(*rows):
    return tuple(map(sum, zip(ZERO, *map(_row, rows))))


def crossing(normal, density, speed):
    """Outward transfer per proper area and slice time, including boundary motion."""
    speed = val(speed)
    check(abs(speed) < 1, "timelike enclosure wall required")
    return total(normal, _scale(-speed, density))


def residual(inside, support, outside, to_wall, from_wall, work=ZERO):
    """Balance matched increments over one interval with both faces oriented outward.

    work is three net energies supplied to inside, wall and exterior respectively,
    excluding internal transfers. Numeric zero energy residual is a separate test
    from the two projected constraints on the complete closed slice.
    """
    sectors = (inside, support, outside)
    transfers = (to_wall, total(from_wall, _scale(-1, to_wall)), _scale(-1, from_wall))
    rows = [total(change, transfer, (0, 0, -w))
            for change, transfer, w in zip(sectors, transfers, _row(work))]
    closed = total(*sectors, (0, 0, -sum(_row(work))))
    check(total(*rows) == closed, "internal flux did not telescope")
    return dict(zip(("inside", "support", "outside", "closed"), [*rows, closed]))


def require_balance(*args, **kwargs):
    rows = residual(*args, **kwargs)
    for name, row in rows.items():
        check(row == ZERO, f"{name} leaves unmatched (Q, L, E) = {row}")
    return rows


def field(radius, electric, magnetic):
    """Orthogonal homogeneous transverse initial data, volume-normalized amplitudes."""
    r, a, b = map(val, (radius, electric, magnetic))
    check(r > 0, "positive radius required")
    energy = (a*a+b*b)/2
    return Q(0), r*a*b, energy


def split(m, p, positive_leg, electric, magnetic):
    """Infer the same-spin hole fraction, then the energy still required.

    The two hole orientations are a diagonal mixture at the same signed level.
    No independent countercharge, orbital gain or field multiplier is fitted.
    """
    p = val(p)
    check(p > 0, "positive n=0 harmonic required")
    r = Q(3, 2)/p
    x, y, z = _row(positive_leg)
    check(x*x+y*y+z*z == 1 and y == 0 and z > 0 and p*x == val(m)*z,
          "supply the positive instantaneous projector")

    def leg(sign):
        args = m, p, _scale(sign, (x, y, z)), 0, 0, ZERO
        t = slice_stress.stress(*args)
        return slice_current.current(*args)["charge"], r*t["flux"], t["energy"]

    carrier = leg(1)
    q, angular, energy = leg(-1)
    wave = field(r, electric, magnetic)
    w = (1+(carrier[1]+wave[1])/angular)/2
    check(0 <= w <= 1, "field momentum outside the available hole range")
    hole = (-q, (1-2*w)*angular, -energy)
    net = total(carrier, hole, wave)
    check(net[:2] == ZERO[:2], "incompatible compact charge or rotation")
    return {"carrier": carrier, "reference_hole": hole, "electromagnetic": wave,
            "required_reservoir_change_at_zero_work": _scale(-1, net)}


def _strings(rows):
    return {k: list(map(str, row)) for k, row in rows.items()}


def audit():
    leg = (Q(4, 5), 0, Q(3, 5))
    parts = split(4, 3, leg, 1, -1)
    check(total(*parts.values()) == ZERO, "reservoir accounting")
    # Independent local integral control. No localization of the global harmonics.
    inside = (-1, 1, 5)
    wall = (Q(1, 4), Q(-1, 4), 1)
    outside = total((Q(3, 4), Q(-1, 4), 4), (0, Q(-1, 2), 1), (0, 0, -11))
    density = (Q(-1, 2), Q(1, 2), 2)
    first = crossing((Q(3, 4), Q(-3, 4), -4), density, Q(1, 2))
    second = crossing((Q(1, 2), Q(-1, 2), -5), density, Q(1, 2))
    rows = require_balance(inside, wall, outside, first, second)
    missing = residual(inside, wall, outside, first, first)
    check(missing["closed"] == ZERO and missing["support"] != ZERO, "lost wall storage test")
    doubled = total(*parts.values(), parts["reference_hole"])
    check(all(doubled), "lost duplicate debit test")
    return {
        "status": "conditional matched budget, dimensionless controls",
        "order": ["charge", "Killing_momentum", "energy"],
        "common_positive_harmonic": _strings(parts),
        "moving_wall": _strings({"inside_change": inside, "support_change": wall,
                                  "outside_change": outside, "to_wall": first, "from_wall": second}),
        "residuals": _strings(rows),
        "failed_controls": _strings({"duplicate_hole": doubled, "equal_transfers": missing["support"]}),
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
        "physical_partition": None, "event_traction": None,
    }
