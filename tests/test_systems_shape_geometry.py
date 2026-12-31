"""Independent checks of the P1 projection and the separate cap example."""
from math import cosh, exp, log

import numpy as np
import pytest

from bhsm.interface import aether_diagonal_sp1_m4_attachment_v15_50 as quotient
from bhsm.interface import p1_lorentzian_background_constraint as lorentz
from bhsm.interface import twistor_berger_action_normalization as p1
from bhsm.systems import shape_geometry as shape


@pytest.mark.parametrize("base,r", [(1.7, .63), (.87, 1.48), (2., 2.)])
def test_fixed_volume_variation_and_required_pressure(base, r):
    def value(b):
        return p1.p1_scalar_curvature(*shape.lengths(base, r, b))

    for b in (-.62, -.01, 0., .37, 1.5):
        scales = shape.lengths(base, r, b)
        assert scales[1]**2*scales[2] == pytest.approx(r**3)
        d = 1.e-4
        slope = (value(b-2*d)-8*value(b-d)+8*value(b+d)-value(b+2*d))/(12*d)
        force = shape.restoring(base, r, b)
        assert slope == pytest.approx(-4*force/3, abs=2.e-9, rel=2.e-10)
        assert (b == 0 and force == 0) or b*force > 0
        stress = lorentz.required_static_stress(*scales, 2.3, 1.6)
        assert (stress["p2"]-stress["p1"])/1.6 == pytest.approx(force, abs=1.e-12)
    delta = 1.e-6
    linear = (shape.restoring(base, r, delta)-shape.restoring(base, r, -delta))/(2*delta)
    assert linear == pytest.approx(shape.stiffness(base, r), rel=1.e-9)


def test_kinetic_cross_terms_and_acceleration_in_arbitrary_motion():
    jac = np.array([[1., 0., 0.], [0., 1., 1/3], [0., 1., -2/3]])
    metric = jac.T@p1.dewit_log_metric()@jac
    np.testing.assert_allclose(metric, [[-12, -12, 0], [-12, -6, 0], [0, 0, 2/3]], atol=1.e-14)
    for b, db in ((0., 0.), (0., .3), (.8, 0.), (-.48, .12)):
        rates = jac@np.array([.11, -.05, db])
        scales = shape.lengths(1.6, 1.2, b)
        # Test the algebra on general data, without assuming a vacuum solution.
        z = tuple(map(log, scales))+tuple(rates)
        acceleration = lorentz.vacuum_rhs(z, 2.4, 1.1)
        expected = -lorentz.expansion_scalar(*rates)*db-shape.restoring(1.6, 1.2, b)
        assert acceleration[4]-acceleration[5] == pytest.approx(expected, abs=1.e-12)


def test_no_shared_shape_follows_from_fixed_fiber_length():
    states = shape.audit()["attachment"]["cap_states"]
    assert states[0]["fiber_radius"] == pytest.approx(states[1]["fiber_radius"])
    assert states[1]["spatial_radius"] < states[0]["spatial_radius"]
    for x in (-.8, 0., .15, 1.1):
        a = 2/(1+exp(2*x))**.5
        row = quotient.diagonal_quotient_geometry(a, a*exp(x))
        assert row["fiber_radius"] == pytest.approx(2)
        assert row["M4_spatial_radius"] == pytest.approx(1/cosh(x))
        assert 59/(30*row["M4_spatial_radius"]) == pytest.approx((59/30)*cosh(x))


def test_other_jensen_instability_and_claim_limits():
    result = shape.audit()
    for key, stiffness, other in (("round", 4, 4), ("jensen", 52/5, -4)):
        branch = result["p1"]["branches"][key]
        assert branch["stiffness_times_L4_squared"] == pytest.approx(stiffness)
        assert branch["other_shape_times_L4_squared"] == pytest.approx(other)
    assert not result["physical_prediction"]
    assert not result["pressure_identified_with_spatial_stress"]
    assert not result["historical_shape_selected"]
    lift = result["attachment"]["horizontal_lift"]
    assert lift["A"]**2*lift["C"] == 1 and lift["work"] == "4/5"
    assert lift["fiber_log_rate"] == "0"
    assert not result["attachment"]["lift_is_parent_solution"]
    with pytest.raises(ValueError):
        shape.lengths(0., 1., 0.)
