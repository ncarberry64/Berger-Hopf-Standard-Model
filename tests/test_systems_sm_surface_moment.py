"""Independent Maxwell and two-state checks. All dimensional values here are controls."""
import json
from math import pi

import numpy as np
from numpy.testing import assert_allclose

from bhsm.systems import sm_surface_moment as sm


def test_exterior_quadrature_and_canonical_identity():
    q, mu, radius, z = -.8, -.17, .63, 1.7
    x, w = np.polynomial.legendre.leggauss(12)
    r = 2*radius/(1+x[:, None])
    cosine = x[None, :]
    sine = np.sqrt(1-cosine**2)
    volume = 2*pi*np.outer(w, w)*r**4/(2*radius)
    er = q/(4*pi*z*r**2)
    br = 2*mu*cosine/(4*pi*z*r**3)
    bt = mu*sine/(4*pi*z*r**3)
    ext = sm.exterior(q, mu, radius, z)
    assert_allclose(ext["electric"], np.sum(volume*z*er**2/2), rtol=1.e-13)
    assert_allclose(ext["magnetic"], np.sum(volume*z*(bt**2+br**2)/2), rtol=1.e-13)
    angular = np.sum(volume*r*sine*z*er*bt)
    assert_allclose(ext["angular"], angular, rtol=1.e-13)
    assert_allclose(angular, 2*q*(mu/(4*pi*z*radius))/3, rtol=1.e-13)


def test_reversal_and_scaling():
    x = sm.exterior(1., .5, 2.)
    assert sm.exterior(-1., -.5, 2.) == x
    assert sm.exterior(-1., .5, 2.)["angular"] == -x["angular"]
    y = sm.exterior(1., .5/7, 2./7)
    for k in ("electric", "magnetic"):
        assert_allclose(y[k], 7*x[k])
    assert_allclose(x["angular"], y["angular"])


def test_two_sided_force_and_tension():
    q, mu, radius, z = -.83, -.17, .7, 2.
    c = np.linspace(-1., 1., 61)
    s = np.sqrt(1-c*c)
    p2 = (3*c*c-1)/2
    b = mu/(4*pi*z*radius**3)
    current = 3*z*b*s
    density = q/(4*pi*radius**2)
    normal = density**2/(2*z)-current*(b*s-2*b*s)/2
    tangent = current*2*b*c
    data = sm.sheet(q, mu, radius, z)
    assert_allclose(normal, data["electric"]+data["magnetic"]+data["normal_quadrupole"]*p2)
    assert_allclose(tangent, data["tangent_sin_cos"]*s*c)
    assert_allclose(tangent, 3*data["tension_quadrupole"]*s*c/radius)
    assert_allclose(2*data["tension_quadrupole"]/radius-data["normal_quadrupole"],
                    data["further_normal_quadrupole"])
    assert_allclose(data["magnetic_total"],
                    sm.exterior(q, mu, radius, z)["magnetic"]+(2*b)**2*z*2*pi*radius**3/3)


def test_fixed_flux_and_driven_controls():
    q, mu, radius = 1., .2, .73
    start = sm.sheet(q, mu, radius)
    pe, pb = start["electric"], start["magnetic"]
    p0 = .15*pe
    tension = (pe+pb-p0)*radius/2
    for slope in (0., 1., 1.7):
        def data(r):
            x = sm.sheet(q, mu*(r/radius)**slope, r)
            return np.array([x["electric"]+x["magnetic"]-p0-2*tension/r, x["magnetic_total"]])

        out = sm.radial(pe, pb, p0, slope)
        step = 1.e-6*radius
        df, du = (data(radius+step)-data(radius-step))/(2*step)
        assert_allclose(-radius*df, out["stiffness_radius"], rtol=1.e-9)
        assert_allclose(du/(4*pi*radius**2)+pb, out["magnetic_drive_per_volume"], atol=1.e-11)


def test_classical_current_limits_and_quantum_control():
    audit = sm.audit()
    w = audit["comparison"]
    assert w["required_mR_for_all_exterior_spin"] < .005 < w["compact_minimum_mR"]
    assert w["sheet_spin_fraction_upper"] < w["compact_spin_fraction_upper"] < .00487
    mu = sm.G_ABS/4
    r = w["sheet_minimum_mR"]
    sheet = sm.sheet(1., mu, r)
    assert_allclose(sheet["magnetic"]/sheet["electric"], w["sheet_magnetic_over_electric_upper"])
    assert_allclose(3*mu/r, 1.)
    spin = audit["spin"]
    assert_allclose(spin["second_moment"], np.eye(3))
    assert_allclose(spin["product_of_means"], np.diag([0., 0., 1.]))
    assert not audit["radius_selected"] and not audit["physical_prediction"]
    assert json.dumps(audit, sort_keys=True, allow_nan=False) == json.dumps(sm.audit(), sort_keys=True)
