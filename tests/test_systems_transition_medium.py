"""Conditional forward/backward kinetics and saved weak-current controls."""
from fractions import Fraction as Q
from itertools import product
import json
from math import exp
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.systems import transition_medium as medium


def saved():
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems/weak.json").read_text())


def test_reaction_rank_and_conservation():
    ledger = medium.ledger()
    matrix = np.array(list(ledger["changes_per_heavy_loss"].values()))
    assert matrix.shape == (6, 8)
    assert np.linalg.matrix_rank(matrix) == 4
    assert not np.any(matrix[:, :3].sum(axis=1))
    assert not np.any(matrix[:, :3]+matrix[:, 3:6]-np.pad(matrix[:, 6:], ((0, 0), (0, 1))))


@pytest.mark.parametrize("collision", [False, True])
def test_exclusion_and_correlations(collision):
    # Each bit string is a Fock occupation configuration.
    pairs = [medium.factors(*f, collision=collision) for f in product((0, 1), repeat=3)]
    assert pairs.count((1, 0)) == pairs.count((0, 1)) == 1
    assert pairs.count((0, 0)) == 6
    assert medium.factors(Q(1, 2), Q(1, 2), Q(1, 2), collision=collision) == (Q(1, 8),)*2
    # Same one-body marginals in a correlated mixture, both fluxes vanish.
    for f in [(1, 0, 1), (0, 1, 0)]:
        assert medium.factors(*f, collision=collision) == (0, 0)
    with pytest.raises(ValueError):
        medium.factors(Q(8, 7), 0, 0, collision=collision)


def test_common_bath_gain_to_loss_with_chemical_potentials():
    def f(energy, chemical):
        return 1/(1+exp(energy-chemical))
    # Chosen momenta can close for a light mass below 1/4 and a heavy mass of 3.
    for mu_l, mu_n, mu_a in [(0., 0., 0.), (.3, 1., -.25)]:
        decay = medium.factors(f(1, mu_l), f(1, mu_n), f(1, -mu_a))
        collision = medium.factors(f(2, mu_l), f(2, mu_n), f(1, mu_a), collision=True)
        for gain, loss in (decay, collision):
            assert float(gain/loss) == pytest.approx(exp(-3+mu_l+mu_n-mu_a))


def test_unobserved_loss_and_replacement():
    b, a = Q(1, 4), Q(3, 4)
    low, high = medium.survival_bounds(b, a)
    assert (low, high) == (Q(2, 3), Q(3, 4))
    for k in range(9):
        s = (k*low+(8-k)*high)/8
        g1, survive, g2 = medium.pulse_factors(b, a, s)
        assert survive == s and g1*g2*s == Q(1, 2)
        p = np.array([0, 1], dtype=object)
        assert list(1-g2+g2*s*(1-g1+g1*p)) == [b, a]
    assert medium.pulse_factors(0, 1, 1) == (1, 1, 1)
    with pytest.raises(ValueError):
        medium.pulse_factors(b, a, Q(4, 5))
    with pytest.raises(ValueError):
        medium.survival_bounds(1, 1)


@pytest.mark.parametrize("pair", medium.PAIRS)
def test_reverse_collision_from_stored_cross_section(pair):
    weak = saved()
    row = weak["results"]["rates"]["channels"][pair]
    ratios = medium.audit(weak)["loss_ratios_to_spontaneous_channel"][pair]
    r = float(Q(row["r"]))
    sigma_probe = float(row["sigma_times_M_squared"])
    width = float(row["partial_width_over_M"])

    def loss(z):
        u = 1+2*z
        # Detailed balance via outgoing vs incoming momentum factors.
        sigma = sigma_probe*(u-1)**2*2/u
        return z*z/(2*np.pi**2)*sigma*((u-r)/(u-1))**2/width
    for field, low, high in [
        ("lowest_seventh_loss_ratio", 0., (1/7)**(1/3)/2),
        ("highest_seventh_loss_ratio", (6/7)**(1/3)/2, .5),
        ("filled_band_loss_ratio", 0., .5),
    ]:
        integral = quad(loss, low, high)[0]
        a, b = map(float, map(Q, ratios[field]))
        assert a < integral < b
    with pytest.raises(ValueError):
        medium.medium({**row, "sigma_times_M_squared": "0.5"})
