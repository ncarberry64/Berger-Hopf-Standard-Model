"""Optical stress evaluated by direct variation and by canonical moment changes."""
import numpy as np
import pytest

from scripts import bhsm_moving_association as driver
from bhsm.systems import association_mode, replacement_optical as rep, timing_kinetic as kin


def raw_force(run, order, count):
    """Vary lapse, shift and shear separately on an independent midpoint grid."""
    grid = kin.Orbits(run.response, order, count)
    velocity, lapse, metric, shift = kin.first_order(grid, run.w)
    h, q, b = lapse[kin.A], metric[kin.A], shift[kin.A]
    u = kin.mv(q, velocity)
    qvv = kin.dot(u, velocity)
    load = grid.direct(grid.jet(h-b-.5*qvv, kin.A), kin.A)
    intensity = grid.invert(load, kin.A, run.z)
    energy = intensity-.5*grid.i0*qvv
    strain = -.5*(intensity+grid.i0*(h+.5*qvv))*qvv.conj()+.5*grid.i0*kin.dot(u, u.conj())
    return -2*grid.average(h.conj()*energy-b.conj()*intensity+strain)


@pytest.mark.parametrize("index", [0, 1])
def test_optical_work_and_material_tags(index):
    run = association_mode.linear(driver.inputs(), index, 16)
    parts = rep.measure(run, 28, 44)
    whole = parts["whole"]
    independent = raw_force(run, 28, 44)
    expected = complex(whole["in_phase"], whole["quadrature"])
    assert abs(expected-independent) < 1.e-10
    assert abs((1j*run.z.conjugate()*independent).real-whole["power"]) < 1.e-10
    assert max(parts["checks"].values()) < 1.e-12
    for key, value in parts["crossing"].items():
        assert abs(value-parts["disk"][key]-parts["edge"][key]) < 1.e-12
    if index == 0:
        assert parts["disk"]["power"] < 0 < parts["crossing"]["power"]
    else:
        assert whole["power"] < 0 and parts["crossing"]["power"] < 0


def test_prestress_is_required_even_with_fixed_intensity():
    # No angular transport. A quadratic Hamiltonian shift U does work -2 sigma U.
    group = rep._group(-1.+.25j, (0., 0.), .5)
    assert group["in_phase"] == -1. and group["quadrature"] == 0.
    assert group["power"] == -.25 and group["storage"] == .5
