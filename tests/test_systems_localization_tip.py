"""Angular electrostatic pressure, independent variations and endpoint powers."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import roots_legendre

from bhsm.systems import axial_response as ar, localization_tip as lt, renewal_profile as pr


@pytest.fixture(scope="module")
def cap():
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def read(name):
        return json.loads((root/(name+".json")).read_bytes())

    old, r, *_ = ar.inputs(*[read(k) for k in ("parent_return", "mixed_flow", "slice_path", "coupled")])
    return read("differential"), pr.form(old, r, n=40, order=288, shapes=28)


@pytest.mark.parametrize("n,k", [(1, 1), (2, 0), (4, 2)])
def test_fixed_and_carried_source_variations(n, k):
    # Re-solve a single harmonic in a finite even trial space for each perturbed label.
    t, w = roots_legendre(200)
    x, dx = (1+t)*np.pi/4, w*np.pi/4
    s, F = np.cos(x), np.sin(x)
    dF, dtau = F*s**4, s**3*(1-5*F**2)
    q = .03*s**2
    eigen = (n*(n+2)-k*k)*np.exp(2*q)+k*k*np.exp(-4*q)
    idx = 2*np.arange(12)
    e = np.cos(np.outer(x, idx))
    de = -idx*np.sin(np.outer(x, idx))
    N, zeta = 11., 1.25

    def solve(step, tied):
        lam = 1-(F+step*dF)**2
        density = lam**2*(s+step*dtau) if tied else s**5
        stiffness = (de.T*(dx*lam*s**3))@de+(e.T*(dx*lam*s*eigen))@e
        load = e.T@(dx*density*15/8)
        phi = np.linalg.solve(stiffness, load/N)
        return load@phi/(2*zeta), phi

    _, phi = solve(0., True)
    square = (de@phi)**2+eigen*(e@phi/s)**2
    fixed, extra = lt.reaction(F, s, square, de@phi, N, zeta)
    for tied in (False, True):
        step = 1.e-5
        slope = (solve(step, tied)[0]-solve(-step, tied)[0])/(2*step)
        expected = dx@(dF*(fixed+extra if tied else fixed))
        assert slope == pytest.approx(expected, rel=3.e-8, abs=1.e-12)


def test_endpoint_powers(cap):
    saved, sol = cap
    result = lt.audit(saved, sol)
    p = result["powers"]
    u = (np.sqrt(33)-1)/8
    a = 2*u+1
    for n in (1, 2, 7, 100):
        beta = lt.indicial(n, a)
        assert beta*(beta+a+2) == pytest.approx(n*(n+2))
        assert beta >= p["regular_dipole"]-1.e-9
    assert p["required_field"] == pytest.approx(
        saved["results"]["material"]["electric_comparison"]["field_power"])
    assert p["required_potential"] < 0. < p["regular_dipole"] < p["forced_potential"]
    assert 0. < p["required_primitive"] < 2. < min(
        p["dipole_fixed_primitive"], p["dipole_extra_tied_primitive"])
    assert a+2-p["multiplier"] > 0.
    assert p["source_weight"] == pytest.approx(2*(3*a-1)+2-(a+3)-p["multiplier"])
    assert p["source_weight"] > 3*a-2
    assert not result["electric_pressure_sufficient"]


def test_conditional_moment_bound(cap):
    saved, sol = cap
    result = lt.audit(saved, sol)
    bound = result["moment"]
    # Independent angular quadrature in t=cos(theta), with normalized Haar density.
    def moment(edge, power):
        return quad(lambda t: 2*np.sqrt(1-t*t)*(t-edge)**power/np.pi,
                    edge, 1., epsabs=1.e-14, epsrel=1.e-12)[0]

    norm2 = sum(moment(edge, 8)/moment(edge, 4)**2 for edge in (0., .5))
    assert np.sqrt(norm2) == pytest.approx(bound["angular_l2"], abs=1.e-9)
    assert bound["scaled_dual_upper_estimate"] <= 3.76
    assert not bound["continuum_envelopes_certified"]
    assert bound["combined_abs_upper"] < .585 < result["saved_moment"]
    assert not result["stationary_solution_demonstrated"]
    assert not result["physical_prediction"]
