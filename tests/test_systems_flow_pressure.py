"""Independent direct-depth checks of the signed inverse pressure control."""
from copy import deepcopy
import json
from pathlib import Path

import mpmath as mp
import numpy as np
import pytest

from bhsm.systems import flow_pressure as fp


@pytest.fixture(scope="module")
def records():
    root = Path(__file__).resolve().parents[1]/"artifacts/systems"
    return [json.loads((root/f"{name}.json").read_bytes()) for name in ("knot_response", "electron")]


@pytest.fixture(scope="module")
def study(records):
    return fp.audit(*records)


def test_angular_current_magnitudes_against_archived_electric_readout(study, records):
    # Independent operator norms and electric-current records, no latitude inputs.
    z, I = np.diag([1., -1.]), np.eye(2)
    op = [z@(z-I)/4, -z@(3*I+z)/4]
    weak, hyper, electric = [np.linalg.norm(m, ord=2) for m in (*op, sum(op))]
    state = records[0]["results"]
    for name, row in study["rows"].items():
        n = 3 if name == "joint" else 1
        base = (state["joint_caps"]["static"] if n == 3 else
                state["separate_caps"]["separate_families"][name]["stationary"])
        current = abs(float(base["electric_current"]))
        common = 2*n*electric/current
        scales = np.array([weak, hyper])*(2*n)+current/8
        norm = np.sum(scales**2/(4*np.pi**2*np.array([2., 10/3])))
        assert norm == pytest.approx(float(row["independent_channels_squared_load_ceiling"]))
        assert common == pytest.approx(float(row["electric_only_peak_factor_ceiling"]))
        assert common < float(row["necessary_peak_factor_above"])
        floor = float(study["material_factor"])*float(base["pressure_trace"])-.4*norm
        assert floor == pytest.approx(float(row["charged_inventory_moment_floor"]))
        assert floor > .37


def test_endpoint_recurrence_without_polynomial_expansion():
    with mp.workdps(40):
        integral = fp.moments(mp)
        for a, n, m in ((0, 40, 11), (1, 13, 2), (2, 0, 1), (2, 2048, 11), (3, 301, 8)):
            def kernel(x):
                return ((x+mp.sin(x)*mp.cos(x))/2)**a*mp.sin(x)**n*mp.cos(x)**m
            direct = mp.quad(kernel, [0, mp.pi/4, mp.pi/2])
            assert abs(direct/integral(a, n, m)-1) < mp.mpf("1e-28")


def direct_basis(x, n, cutoff):
    """Use the unexpanded fields and their two ordinary derivatives."""
    c, s = np.cos(x), np.sin(x)
    if cutoff:
        f = 1-s**n
        df = -n*c*s**(n-1)
        ddf = n*s**n-n*(n-1)*c*c*s**(n-2)
        return np.array([f**3, 3*df*f**2, 6*f*df**2+3*f*f*ddf])
    v = c**6*s**n
    slope = n*c/s-6*s/c
    return np.array([v, slope*v, (slope*slope-6/c**2-n/s**2)*v])


@pytest.mark.parametrize("count", [224, 320])
def test_direct_pressure_without_recurrence_or_integration_by_parts(study, count):
    nodes, weights = np.polynomial.legendre.leggauss(count)
    x, w = (nodes+1)*np.pi/4, weights*np.pi/4
    c, s = np.cos(x), np.sin(x)
    F = (2*x+np.sin(2*x))/np.pi
    lam, tau = 1-F**2, 4*c*c/np.pi
    p, dp = lam*c, -2*F*tau*c-lam*s
    V = 4/c**2
    k = F/tau
    beta = lam**2*c/(w@(lam**2*c))
    factor = w@(beta*k*s/c)
    assert abs(factor-float(study["material_factor"])) < 1e-12
    gain = float(study["archived_gain"])
    functions = [direct_basis(x, i, True) for i in (16, 32, 2)]
    functions += [direct_basis(x, i, False) for i in (1024, 2048)]
    for row in study["rows"].values():
        coeff = list(map(float, row["regular_field_coefficients"]))
        v, dv, ddv = sum(a*b for a, b in zip(coeff, functions, strict=True))
        j = -p*ddv-dp*dv+p*V*v
        assert np.min(j) < 0 < np.max(j)
        assert abs(w@j-1) < 1e-10
        assert abs(w@(k*j*s/c)-factor) < 1e-7
        assert abs(w@(v*j)-gain) < 1e-10
        assert abs(w@(p*(dv**2+V*v**2))-gain) < 1e-10
        field = w@(F**2*c*(dv**2+V*v**2))
        matter_shift = -w@(k*j*(dv+s/c*(v-gain)))
        assert field > 0 and matter_shift < -field
        assert abs(matter_shift+field-float(row["target_moment_per_source_norm"])) < 1e-7
        material = factor*float(row["pressure_trace"])
        gamma = float(row["source_norm"])
        assert abs(material+gamma*(field+matter_shift)) < 1e-8
        assert abs(material-.40*gamma-float(row["unit_transmission_moment_floor"])) < 1e-10


def test_saved_source_material_identity_and_parity():
    nodes, weights = np.polynomial.legendre.leggauss(144)
    x, w = (nodes+1)*np.pi/4, weights*np.pi/4
    c, s = np.cos(x), np.sin(x)
    F, tau = (2*x+np.sin(2*x))/np.pi, 4*c*c/np.pi
    beta = (1-F**2)**2*c
    beta /= w@beta
    k = F/tau
    old = 4*F**2/(1-F**2)
    # Replacing the signed observation by the original probability restores
    # the covariance term of the archived material calculation.
    v = c**6
    new = w@(beta*k*(-6*c**5*s+(v-w@(beta*v))*s/c))
    assert abs(new-w@(beta*old*(v-w@(beta*v)))) < 1e-12
    # A purely odd field can remove one linear coefficient but doubles the other.
    a = 1.0
    for b in (-a, 0.0, a):
        assert max(abs(a+b), abs(a-b)) >= a


def test_inverse_is_a_control_only(study):
    assert study["arbitrary_signed_static_inverse_exists"]
    assert all(float(r["necessary_peak_factor_above"]) > 5
               and float(r["unit_transmission_moment_floor"]) > 0
               and float(r["sampled_min_multiplier"]) < -1e7
               and float(r["sampled_max_multiplier"]) > 1e8 for r in study["rows"].values())
    assert not any(study[key] for key in ("physical_prediction", "transmission_selected_by_action",
                                           "full_pressure_closure", "parent_geometry_solved",
                                           "odd_return_alone_removes_even_linear_tip",
                                           "unit_transmission_sufficient_on_saved_probability"))


def test_saved_controls_fail_closed(records):
    prior, electron = deepcopy(records)
    prior["results"]["separate_caps"]["shared_static_gain"] = ".39"
    with pytest.raises(ValueError, match="cap controls"):
        fp.audit(prior, electron)
