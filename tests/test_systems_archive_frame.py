"""Coordinate choice is reversible. Frequency and field errors remain detectable."""
from types import SimpleNamespace

import numpy as np
import pytest

from bhsm.systems import archive_frame as af
from scripts.bhsm_capture_frame import pivots


def test_signed_pivots_recover_basis_and_reject_reordering():
    q = np.array([[.8, -.6], [.6, .8]])
    saved = pivots(q)
    flipped = q*[-1., 1.]
    af.orient(flipped, saved)
    np.testing.assert_array_equal(flipped, q)
    with pytest.raises(ValueError, match="pivots"):
        af.orient(q[:, ::-1].copy(), saved)


def test_frame_is_scoped_even_after_exception():
    q = np.eye(2)
    with pytest.raises(ValueError, match="sector size"):
        with af.archive_frame(16):
            af.primary(q, 0)
    af.primary(q, 0)
    np.testing.assert_array_equal(q, np.eye(2))


def test_restore_rebuilds_local_path_and_checks_both_solutions():
    d = SimpleNamespace(n=1, c=1, s=2, g=np.eye(3), rates=np.array([0.]),
                        h=np.array([[1., 0., 0.], [0., 0., 1.], [0., 1., 0.]]))
    physical, w = np.ones(2), np.ones(3)
    np.testing.assert_array_equal(af.restore(d, w, 1., physical, 1.), w)
    with pytest.raises(ValueError, match="eigenfrequencies"):
        af.restore(d, w, 1.+2.e-13, physical, 1.)
    with pytest.raises(ValueError, match="mode residual"):
        af.restore(d, -w, 1., physical, 1.)
    d.h[0, 0] += 1.e-6
    with pytest.raises(ValueError, match="eigenfrequencies"):
        af.restore(d, w, 1., physical, 1.)


def test_sensitivity_budget_requires_independent_shift_and_absolute_cap():
    # With a charged diagonal scale of 512 and unit sensitivity the raw
    # budget is 1024 eps. A 700 eps shift is above the 1e-13 floor.
    eps = np.spacing(1.)
    d = SimpleNamespace(n=2, c=2, s=3, g=np.eye(4), rates=np.zeros(1),
                        h=np.diag([1.+700*eps, 512., 0., 2.]))
    w = np.array([1., 0., 0., 0.])
    np.testing.assert_array_equal(af.restore(d, w, 1.+700*eps, w[:3], 1.), w)
    d.h[0, 0] = 1.
    with pytest.raises(ValueError, match="eigenfrequencies"):
        af.restore(d, w, 1.+700*eps, w[:3], 1.)
    d.h[0, 0] = 1.+1500*eps
    with pytest.raises(ValueError, match="eigenfrequencies"):
        af.restore(d, w, 1.+1500*eps, w[:3], 1.)
