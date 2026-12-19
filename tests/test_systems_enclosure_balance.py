from fractions import Fraction as Q

import pytest

from bhsm.systems import enclosure_balance as eb

ZERO = eb.ZERO
LEG = (Q(4, 5), 0, Q(3, 5))


def test_signed_hole_orientation_and_field():
    parts = eb.split(4, 3, LEG, 1, -1)
    assert parts["reference_hole"] == (1, Q(-1, 2), 5)
    assert parts["electromagnetic"] == (0, Q(-1, 2), 1)
    assert parts["required_reservoir_change_at_zero_work"] == (0, 0, -11)
    # Use the same deficit on both charged branches only once.
    assert eb.total(*parts.values()) == ZERO
    assert eb.total(*parts.values(), parts["reference_hole"]) != ZERO
    assert eb.split(4, 3, LEG, 0, 0)["reference_hole"] == (1, -1, 5)
    assert eb.split(4, 3, LEG, 2, -2)["reference_hole"] == (1, 1, 5)
    for a, b in ((1, 1), (3, -2)):
        with pytest.raises(ValueError, match="range"):
            eb.split(4, 3, LEG, a, b)
    with pytest.raises(ValueError, match="positive instantaneous"):
        eb.split(4, 3, (0, 0, 1), 1, -1)


def test_field_alone_never_supplies_charge():
    for a, b in ((3, -2), (3, 3), (0, 1)):
        q, angular, energy = eb.field(Q(1, 2), a, b)
        assert q == 0 and abs(angular) <= energy/2
        assert eb.total((-1, 1, 5), (q, angular, energy))[0] == -1
    # Scaling both amplitudes makes stress quadratic.
    assert eb.field(2, -2, 8) == tuple(4*x for x in eb.field(2, -1, 4))


def test_swept_transfer_is_not_a_new_charge():
    density = (1, -2, 4)
    rows = eb.crossing(ZERO, density, Q(1, 2))
    assert rows == (Q(-1, 2), 1, -2)
    balance = eb.require_balance((Q(1, 2), -1, 2), ZERO, rows, rows, rows)
    assert all(r == ZERO for r in balance.values())
    with pytest.raises(ValueError, match="inside"):
        eb.require_balance((Q(1, 2), -1, 2), ZERO, rows, ZERO, ZERO)
    with pytest.raises(ValueError, match="timelike"):
        eb.crossing(ZERO, density, 1)


def test_global_closure_can_miss_wall_storage():
    result = eb.audit()
    assert result["failed_controls"]["equal_transfers"] == ["1/4", "-1/4", "1"]
    args = list(result["moving_wall"].values())
    check = eb.residual(*args[:4], args[3])
    assert check["closed"] == ZERO and check["support"] != ZERO
    with pytest.raises(ValueError, match="support"):
        eb.require_balance(*args[:4], args[3])


def test_energy_work_is_separate_from_generators():
    debit = (0, 0, -7)
    assert eb.require_balance(debit, ZERO, ZERO, ZERO, ZERO, (-7, 0, 0))["closed"] == ZERO
    with pytest.raises(ValueError, match="inside"):
        eb.require_balance(debit, ZERO, ZERO, ZERO, ZERO)
