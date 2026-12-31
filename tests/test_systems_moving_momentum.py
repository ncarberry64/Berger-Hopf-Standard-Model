"""Independent controls for the co-evolving two-axis canonical ray moment."""
import json
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import deformation_basis as db, moving_momentum as mm


@pytest.fixture(scope="module")
def inputs():
    root = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    names = ("coupled_response", "electron", "circulation", "joint_equilibrium",
             "timing", "deformation", "evolving_flow")
    return {k: json.loads((root/(k+".json")).read_bytes()) for k in names}


@pytest.fixture(scope="module")
def result(inputs):
    return mm.audit(inputs)


def test_shift_probe_on_each_orbit():
    y = np.linspace(0., 1., 21)
    v = np.random.default_rng(717).normal(size=(len(y), 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    x, z = np.sqrt(y)*v[:, 1], np.sqrt(1-y)*v[:, 2]
    shifts = db.basis((0, 0), 5).evaluate(y)[1][:, :4]
    projected = -np.einsum("ki,nij,nj->kn", mm.PROBES, shifts, v)
    np.testing.assert_allclose(projected, [x, z, ((1-y)*z-y*x)/2], atol=2.e-15)


def test_chain_against_saved_pressure_and_physical_rows(inputs, result):
    # The old population and shift profiles were projected on scalar
    # functions 1, sqrt(3)(2y-1), independently of the transverse probes.
    p = inputs["timing"]["results"]["pressure"]
    f = np.array(p["profiles"][0])@[1., 1j]
    x, y = [f[p["rows"].index("shift_"+k)] for k in ("phi", "psi")]
    m = (x[0]-y[0]+(x[1]+y[1])/np.sqrt(3))/4
    expected = [f[p["rows"].index("population"), 0], -x[0], -y[0], m]
    for item in result["scan"]:
        np.testing.assert_allclose(item["driven"], expected, atol=2.e-8, rtol=0.)
        np.testing.assert_allclose(item["induced"][:3], 0., atol=2.e-10)
        assert 2.50 < item["induced"][3] < 2.51
        assert item["inventory"][1] > 8.3
        assert abs(item["inventory_change"]) < 1.e-8
    gradients = result["gradients"].sum(axis=(0, 1))
    fine = result["scan"][-1]
    np.testing.assert_allclose(gradients+fine["total"][1:], 0., atol=3.e-8)
    assert abs(gradients[2]+fine["driven"][3]) > 2.5  # Omitting retarded response fails.


def test_launch_margins_and_control(result):
    fine = result["scan"][-1]
    e0, _, _, m0 = fine["base"]
    e2, _, _, m2 = fine["total"]
    budget = result["launch_test"]
    assert m2 < 0. and e2 < 0.
    assert -1.72 < budget["slope"] < -1.71
    t, C = budget["t"], budget["C"]
    controls = mm.budgets(e0, 0., 0., 0.)
    for name, case in budget["launches"].items():
        assert case["quadratic_margin_at_001"] < case["resting_margin_upper"] < 0.
        assert controls["launches"][name]["resting_margin_upper"] > 0.
        bound = case["normalized_inventory_floor"]**4*e0**3
        # Recheck the cubed Holder condition without taking a fractional power.
        for a in (0., .005, .01):
            assert C*((e0+e2*a*a)-2*t*(m0+m2*a*a))**3 < bound
