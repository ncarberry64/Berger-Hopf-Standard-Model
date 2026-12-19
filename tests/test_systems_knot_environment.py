"""Direct 3D cross helicity, translation and length selection controls."""
from math import exp, pi, sqrt

import numpy as np
import pytest
from numpy.polynomial.legendre import leggauss

from bhsm.systems import knot_environment as env


@pytest.mark.parametrize("distance", [0., .5, 1., 2.])
def test_translated_components(distance):
    # Direct cylindrical integration in a compactified spherical chart.
    t, w = leggauss(160)
    r = ((1+t)/(1-t))[:, None]
    V = 2*pi*r*r*(w*2/(1-t)**2)[:, None]*w[None, :]
    z, xy = r*t, r*np.sqrt(1-t*t)
    def connection(h):
        u = z-h
        scale = 1+u*u+xy*xy
        n = np.array([2*xy*u, 2*xy, 1+u*u-xy*xy])/scale
        return 2*n/scale, 8*n/scale**2
    a, b = connection(distance)
    c, d = connection(0.)
    A = 2*a-c/2
    B = 2*b-d/2
    results = env.frozen(distance)
    H = (V*A*B).sum()/(4*pi*pi)
    energy = (V*B*B).sum()/(2*pi*pi)
    mismatch = sqrt((V*(B-1.5*b)**2).sum()/(18*pi*pi))
    assert H == pytest.approx(float(results["frozen_qA_helicity_over_4pi2"]), rel=1.e-8)
    assert energy == pytest.approx(float(results["frozen_field_energy_in_units_pi_squared_Z_over_Lq2"]))
    assert mismatch == pytest.approx(float(results["frozen_relative_field_error"]), abs=1.e-9)


def test_motion_needs_response():
    item = env.attenuation(2., .25)
    assert float(item["frozen_return_over_original"]) == pytest.approx(exp(-1.))
    assert float(item["return_coefficient_multiplier_needed"]) == pytest.approx(exp(1.))
    assert env.scales(1., 1.) == (1., 2.)
    assert env.scales(2., .5) == (.5, 2.)
    with pytest.raises(ValueError):
        env.scales(0., 1.)
