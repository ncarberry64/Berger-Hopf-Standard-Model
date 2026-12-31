"""Cross-check internal spectral units, Hopf frame projections and sensitivity controls."""
import json
from types import SimpleNamespace

import numpy as np
import pytest

from bhsm.systems import berger_hopf as audit
from scripts.bhsm_berger_hopf import inputs, ROOT, OUTPUT


@pytest.fixture(scope="module")
def record():
    return json.loads((ROOT/OUTPUT).read_bytes())


def test_nine_modes_and_internal_ratio():
    old = inputs()
    mu = float(old["electron"]["results"]["hopf"]["local_static"]["mR"])
    result = audit.internal(old["baseline"]["results"]["family"], mu)
    assert len(result["modes"]) == 9
    for item in result["modes"]:
        k, j = item["mode"]
        raw = (result["shape"]*(k-2*j))**2+2*((2*j+1)*k-2*j*j)
        assert abs(item["cost"]-raw) < 1.e-12
        # Reversing the internal weight alone does not distinguish the two electric signs.
        assert item["cost"] == k*(k+2)+(result["shape"]**2-1)*(k-2*(k-j))**2
    assert 1.27 < result["round_mass"]/result["mass"] < 1.28
    assert mu == result["mass"]


def test_analytic_hopf_tensors_and_fiber_length():
    nodes, weights = np.polynomial.legendre.leggauss(60)
    y = (nodes+1)/2
    h = audit.axes(y)
    t = (3*h[..., None]*h[..., None, :]-np.eye(3))/np.sqrt(6)
    gram = np.einsum("y,syij,tyij->st", weights/2, t, t)
    np.testing.assert_allclose(gram, np.eye(2), atol=2.e-14, rtol=0.)
    basis = audit.harmonics.basis((0, 0), 24)
    actual = basis.evaluate(y)[2][:, abs(basis.tensor_curl) == 3]
    np.testing.assert_allclose(actual, t.swapaxes(0, 1), atol=1.e-14)
    for coeff in (.13, -.2):
        lengths = np.exp(np.linalg.eigvalsh(t)*coeff/2)
        np.testing.assert_allclose(lengths.prod(axis=-1), 1., atol=1.e-14)
        np.testing.assert_allclose(np.log(lengths[..., -1]/lengths[..., 0]), coeff*np.sqrt(3/8))
    for key in ((1, 0), (0, 1), (2, 0), (0, 2)):
        assert min(abs(audit.harmonics.basis(key, 8).tensor_curl)) > 3


def test_contour_probe_selects_a_single_pole():
    # Symmetric indefinite two-mode block with conjugate poles and a distant field row.
    g = np.diag([1., -1., 1.])
    h = np.array([[.7, .2, 0.], [.2, -.7, 0.], [0., 0., 4.]])
    r = SimpleNamespace(d=SimpleNamespace(g=g, h=h, c=2, s=2, rates=np.array([])))
    z, x = audit.moment(r, .7001+.1999j, 0, .01, 16)
    np.testing.assert_allclose(z, .7+.2j, atol=1.e-14, rtol=0.)
    np.testing.assert_allclose(h@x, z*(g@x), atol=1.e-14)


def test_shear_norm_uses_both_real_field_partners(record):
    fine = inputs()["deformation"]["results"]["scan"][-1]
    geometry = record["results"]["geometry"]
    total = sum((1 if row["key"] == [0, 0] else 2)*row["norms"]["q"]**2 for row in fine["sectors"])
    np.testing.assert_allclose(total, geometry["second_squared"], rtol=1.e-11)
    mean = next(row for row in fine["sectors"] if row["key"] == [0, 0])
    np.testing.assert_allclose(np.array(mean["solution"]["wave"]["q"])[:2, 0],
                               geometry["mean"]["amplitude"], rtol=1.e-11)
    fractions = geometry["homogeneous_shares"]
    assert .78 < geometry["outside_fraction"] < .79
    assert abs(geometry["outside_fraction"]+sum(fractions)-1) < 1.e-12
    assert max(fractions) < .114
    assert .90 < geometry["stationary"]["B"]["shares"][0] < .91


def test_controls_preserve_only_unconstrained_equations(record):
    linear = record["results"]["linear"]
    trial = linear["control"]
    assert max(trial["checks"].values()) < 1.e-8
    assert 0 < trial["frequency"][1] and abs(trial["fractional_growth_change"]) < 1.e-6
    space = record["results"]["spatial"]
    original = space["free"]
    assert original["dipole_size"] < 1.e-9
    for control in space["held"]:
        np.testing.assert_allclose(np.add(control["change"], original["rate"]),
                                   control["rate"], atol=2.e-11, rtol=0.)
        assert max(control["checks"].values()) < 1.e-7
        for sign, amplitude, row in zip((1, -1), control["mean"], control["reaction"], strict=True):
            if sign in control["held"]:
                assert abs(amplitude) < 1.e-14 and abs(row[0]) > 1.
            else:
                assert amplitude > .01 and abs(row[0]) < 1.e-8
        assert control["dipole_size"] > original["dipole_size"]*100
        assert .88 < control["boundary_growth_ratio_at_0p010"] < .90
    assert space["refinement"]["max_rate_change"] < 1.e-6
    assert record["turns"] == 1432 and record["additional_trips"] == 0
    assert not any(record[k] for k in ("physical_prediction", "formal_promotion", "FULL_BHSM_COMPLETE"))
    assert not record["results"]["common_shape_derived"]
