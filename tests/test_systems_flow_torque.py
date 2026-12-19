"""Independent angular projections and width derivatives for the shift work."""

from fractions import Fraction as Q
import json
from pathlib import Path

from mpmath import mp
import numpy as np
import pytest

from bhsm.systems import flow_torque as torque


def inputs():
    base = Path(__file__).resolve().parents[1] / "artifacts/systems"
    return tuple(json.loads((base / (key+".json")).read_bytes())
                 for key in ("knot_response", "surface_flow"))


@pytest.fixture(scope="module")
def record():
    return torque.audit(*inputs())


def test_cartesian_shell_at_oblique_tilt():
    # Integrate x cross T and x cross (Z E cross B) directly. The six
    # directions integrate the quadratic angular terms exactly.
    n = np.array([2., -3., 6.])/7
    u = np.vstack((np.eye(3), -np.eye(3)))
    for x in (0.15, 0.9, 1., 2., 4.):
        d = 1+x*x
        texture = ((1-x*x)*n + 2*x*x*(u@n)[:, None]*u + 2*x*np.cross(n, u))/d
        phase = (x*np.cross(n, u)+n)/d
        qa, qb = 3*texture/d, 12*texture/d**2
        matter = 4*np.pi*x*x*np.mean(np.cross(x*u, phase-qa), axis=0)/(2*np.pi**2*d**2)
        field = np.mean(np.cross(x*u, np.cross(u, qb)), axis=0)
        partner = np.mean(np.cross(x*u, qa), axis=0)
        assert np.allclose(matter, n*4*x**4*(x*x-5)/(3*np.pi*d**4), atol=1e-14, rtol=1e-13)
        assert np.allclose(field, -n*8*x*(1-x*x)/d**3, atol=1e-14, rtol=1e-13)
        assert np.allclose(partner, n*4*x*x/d**2, atol=1e-14, rtol=1e-13)


def _radial(m, k, part):
    """Original unexpanded kernels integrated at distinct widths."""
    def cumulative(x):
        return 2*(m.atan(x)-x/(1+x*x))/m.pi

    def kernel(x):
        t, d = k*x, 1+x*x
        shift = cumulative(t)/t**3
        if part == "knot_matter":
            source = 4*x**4*(x*x-5)/(3*m.pi*d**4)
        elif part == "common_Maxwell":
            source = -8*x*(1-x*x)/d**3*(cumulative(x)-cumulative(t))
        else:
            source = 4*x*x/d**2*k*4*t*t/(m.pi*(1+t*t)**2)
        return m.pi*shift*source

    return m.quad(kernel, [0, 1, m.inf])


def test_integrate_and_move_both_fields(record):
    m = mp.clone()
    m.dps = 42
    step = m.mpf("1e-9")
    for part, jet in record["pi_component_jets_at_R_equal_L"].items():
        left, mid, right = [_radial(m, m.exp(i*step), part) for i in (-1, 0, 1)]
        numeric = (mid, (right-left)/(2*step), (left+right-2*mid)/step**2)
        for val, ref in zip(numeric, jet):
            assert abs(val-m.mpf(ref)) < m.mpf("1e-17")


def test_torque_and_force_signs(record):
    assert record == json.loads(json.dumps(record, allow_nan=False))
    fixed, adjusted = record["fixed_partner_mechanical"], record["fixed_partner_canonical"]
    assert fixed["pi_C_log_width_jet"] == ["-1/16", "1/12", "67/240"]
    assert adjusted["pi_C_log_width_jet"] == ["7/48", "1/16", "1/16"]
    assert (fixed["preferred_cosine"], adjusted["preferred_cosine"]) == (1, -1)
    assert fixed["pi_R_radial_force_over_Omega_at_preferred"] == "-1/12"
    assert adjusted["pi_R_radial_force_over_Omega_at_preferred"] == "1/16"
    assert adjusted["pi_R2_radial_curvature_over_Omega_at_preferred"] == "0"
    assert fixed["distinct_tilt_reversals_at_least"] == 2
    assert not record["full_stability_proved"] and not record["alignment_in_time_proved"]
    assert not record["physical_prediction"] and record["common_electric_field_retained"]
    m = mp.clone()
    m.dps = 25
    for k in (m.mpf("0.25"), m.mpf(2)):
        assert _radial(m, k, "knot_matter")+_radial(m, k, "common_Maxwell") > 0


def test_relative_tilt_and_rigid_rotation(record):
    z = np.array([0., 0., 1.])
    n = np.array([0., 0.6, 0.8])
    axis = np.array([1., 0., 0.])
    coeff = float(Q(record["fixed_partner_mechanical"]["pi_C_log_width_jet"][0]))/np.pi
    tau = coeff*np.cross(z, n)
    assert tau @ z == 0 and np.linalg.norm(tau) > 0
    eps = 1e-5
    rates = []
    for s in (-eps, eps):
        rot_n = np.cos(s)*n+np.sin(s)*np.cross(axis, n)
        rot_z = np.cos(s)*z+np.sin(s)*np.cross(axis, z)
        rates.append(coeff*(rot_n @ z))
        assert abs(rot_n @ rot_z - n @ z) < 1e-14
    assert abs((rates[1]-rates[0])/(2*eps)+axis @ tau) < 1e-12


def test_incompatible_assumptions():
    prior, flow = inputs()
    with pytest.raises(ValueError, match="opposite contact deficit"):
        torque.audit(dict(prior, persistent_electric_contact=False), flow)
    flow["results"]["local"]["seed"]["electrostatic_Dirac_state_resolved"] = True
    with pytest.raises(ValueError, match="held local"):
        torque.audit(prior, flow)
