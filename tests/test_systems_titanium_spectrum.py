"""Independent replay of angular and radial screens on the three labeled Ti dimers."""
from fractions import Fraction as Q
import numpy as np
import pytest
from scipy.optimize import brentq

from bhsm.systems import titanium_spectrum as ti
from bhsm.systems.knot_spacing import overlap


def kernel(site, p, x):
    direction = np.array([np.sqrt(p/2), np.sqrt(p/2), np.sqrt(1-p)])
    delta = 2*np.sqrt(x/13)*np.array([*site, 0])
    return overlap(delta, direction, direction)


@pytest.mark.parametrize("p", [.03, .5, .88, 1.0])
def test_bare_transfer_against_full_vector_integrals(p):
    a, b = (2, -3), (3, 2)
    x = brentq(lambda x: 60*kernel(a, p, x)+48*kernel(b, p, x), .1, 3)
    scale = 48/kernel(a, p, x)
    assert scale < 0
    for site in [a, b, (0, 3), (3, -1), (3, 3)]:
        assert ti.bare(*site, p) == pytest.approx(scale*kernel(site, p, x))
    assert ti.bare(0, 3, p) < 0


def test_enclosure_for_real_solutions_with_unrestricted_scales():
    # Exhibit actual fits to all three labels and compare a fourth, using
    # direct vector contractions and a linear solve independent of the enclosure.
    cert = ti.dipole_certificate(20, 600)
    assert cert["bounded_boxes"] > 0 and cert["excluded_boxes"] > 0
    for p in [.5, .7, .85, 1.]:
        def row(site, x):
            delta = np.array(site, dtype=float)
            length = np.linalg.norm(delta)
            cos = np.sum(delta)*np.sqrt(p/2)/length
            return np.array([kernel(site, p, x), (np.sqrt(13)/length)**3*(1-3*cos**2)])
        def objective(x):
            a = np.array([np.append(row(site, x), y) for site, y in ti.LABELS.items()])
            return np.linalg.det(a)
        x = brentq(objective, .9, 1.1, xtol=1e-14)
        scale = np.linalg.lstsq([row(site, x) for site in ti.LABELS],
                                list(ti.LABELS.values()), rcond=None)[0]
        for site, val in ti.LABELS.items():
            assert row(site, x)@scale == pytest.approx(val, abs=.00001)
        assert row((3, -1), x)@scale > cert["tested_lower_MHz"] > ti.MID_READ[1]


def test_nonidentification_from_angular_contrast():
    def contrast(k, L):
        return (overlap((np.sqrt(k)*ti.CELL/L, 0, 0), (1, 0, 0), (1, 0, 0))
                - overlap((np.sqrt(k)*ti.CELL/L, 0, 0), (0, 1, 0), (0, 1, 0)))
    w = ti.contrast_width()
    assert contrast(10, w)/contrast(13, w) == pytest.approx((13/10)**1.5)
    assert abs(contrast(18, w)/contrast(13, w)-(13/18)**1.5) > .01


def test_separate_calibration_and_plot_screens():
    assert ti.calibrated() == (Q(105, 2), -117)
    assert ti.geometry(3, -1) == (10, Q(1, 5))
    assert ti.geometry(3, 1) == (10, Q(4, 5))
    for p in [.8, .9, 1]:
        for site, measurement in ti.LABELS.items():
            assert ti.transfer(*site, p) == pytest.approx(measurement)
    assert ti.MID_READ[0] < ti.transfer(3, -1) < ti.MID_READ[1]
    assert ti.transfer(3, 1) > 215
    with pytest.raises(ValueError):
        ti.exchange_model(.7)
    with pytest.raises(ValueError):
        ti.dipole_certificate(0, 1200)
