"""Independent transport, moving-edge and equal-age checks on two caps."""
from pathlib import Path
from types import SimpleNamespace
import json

import numpy as np
import pytest
from scipy.linalg import expm

from bhsm.systems import tc_six, two_cap_charge as tc

PATH = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


def test_frame_includes_lapse_shift_and_normalized_tangents():
    """Compare the frame series to the unexpanded metric with noncommuting strains."""
    rng = np.random.default_rng(3)
    y = np.array([.14, .67])
    fields, current, density = {}, {}, {}
    for j in range(7):
        p = (1,)*j
        current[p] = rng.normal(size=(2, 3))
        density[p] = rng.normal(size=2)
        if p:
            mat = rng.normal(size=(2, 3, 3))
            fields[p] = SimpleNamespace(q=mat+mat.swapaxes(1, 2), b=rng.normal(size=(2, 3)),
                                        h=rng.normal(size=2))
    tangent, flux = tc._frame(y, fields, density, current)
    t = .003
    def value(series):
        return sum(t**len(p)*v for p, v in series.items())
    q, b, h = [value({p: getattr(f, s) for p, f in fields.items()}) for s in ("q", "b", "h")]
    for j, Y in enumerate(y):
        plus = expm(q[j]/2)
        expected = (plus.T @ value(current)[j])/np.linalg.norm(plus, axis=0)
        flow = ((1+h[j])*np.linalg.solve(plus, value(current)[j])[0]
                - b[j, 0]*value(density)[j])
        np.testing.assert_allclose(value(tangent)[j], expected[1:], rtol=0, atol=4.e-14)
        np.testing.assert_allclose(value(flux)[j], 2*np.sqrt(Y*(1-Y))*flow, rtol=0, atol=4.e-14)


@pytest.mark.parametrize("upper", [True, False])
def test_moving_boundary_mass_and_flux(upper):
    """Integrate a known conserved profile with an independently moving volume cut."""
    u, w = np.polynomial.legendre.leggauss(72)
    y = (u+1)/2
    bg = SimpleNamespace(y=y, w=w/2)
    cut = .84 if upper else .16
    sign = -1 if upper else 1
    zs = np.array([1+.012j, -3+.02j, -1+.03j])
    p, q, r = (-1, 1), (-1, -1, 1, 1), (-1, -1, -1, 1, 1, 1)
    rows = {k: np.zeros((len(y), 5)) for k in (*tc.MEANS, r)}
    rows[()][:, 0] = 1.
    rows[()][:, 1] = rows[p][:, 0] = rows[p][:, 1] = 2*y-1
    rows[()][:, 2] = np.sqrt(y)
    rows[()][:, 3] = np.sqrt(1-y)
    rows[p][:, 4] = 2*zs[0].imag*y*(1-y)
    total = {k: bg.w @ v[:, 0] for k, v in rows.items()}
    jet = tc.project(bg, rows, cut, upper, 28, curvature=True)
    _, ref, parts, _, defect = tc_six.moving(jet, total, zs, upper)
    _, _, old, _, _ = tc.moving({k: v[:3] for k, v in jet.items()}, total, zs, upper)
    for key in old:
        np.testing.assert_allclose(parts[key], old[key], atol=1.e-14)
    # The exact location b solves b + u (b^2-b) = cut.
    d = cut*(1-cut)
    slope = 2*cut-1
    shifts = [d, -slope*d, slope*slope*d-d*d]
    # The integrated signed excess equals sign*(1+u)*(b^2-b) minus its constant.
    charge = [slope*d-d, slope*(shifts[1]+d)+d*d,
              slope*(shifts[2]+shifts[1])+2*d*shifts[1]+d*d]
    np.testing.assert_allclose([parts[k][0] for k in (p, q, r)], shifts, atol=3.e-13)
    np.testing.assert_allclose([parts[k][1] for k in (p, q, r)], sign*np.array(charge), atol=3.e-13)
    assert max(map(abs, defect.values())) < 5.e-14
    x = cut if upper else 1-cut
    assert abs(ref[1]-2/3*(1-x**1.5)) < 1.e-13
    assert abs(jet[()][3, 2]+.25/x**1.5) < 1.e-9


def test_moving_clock_integrates_at_equal_normal_ages():
    """Stationary plus a single exponential with an explicitly invertible clock."""
    p = (-1, 1)
    zs = np.array([1+.02j, -3+.02j, -1+.03j])
    rate = {(): 1.2, p: .3, (-1, -1, 1, 1): 0.}
    parts = {k: np.zeros(3) for k in tc.MEANS if k}
    parts[p] = np.ones(3)
    out = tc.assess(parts, zs, rate, np.array([16., 0., 0.]))["cases"]["16"]
    z = 2*zs[0].imag*2*np.pi/rate[()]
    def avg(k):
        return np.expm1(k*z)/(k*z)
    assert abs(out["2"]["first"][1]-avg(1)) < 1.e-14
    assert abs(out["4"]["first"][1]+rate[p]/rate[()]*(avg(2)-avg(1))) < 1.e-14


def test_retained_signs_and_nonuniform_partner():
    report = json.loads((PATH/"two_cap_charge.json").read_bytes())
    assert not report["physical_prediction"] and not report["stability_proved"]
    for result in report["results"].values():
        assert result["extended_intervals"] == 195
        assert result["total_signed_charge_defect"] < 3.e-14
        assert result["volume_density_lower_nodes"] > .99
        assert result["lapse_deviation_through_four"] < 1.e-9
        for label in ("narrow", "wide"):
            pair = result[label]
            for tag in ("high", "low"):
                row = pair[tag]
                bound = np.add(row["absolute_envelope_2"], row["absolute_envelope_4"])
                assert bound[0] < 1.e-8
                assert max(bound[1:]/abs(np.array(row["stationary"]))) < 1.e-5
                extended = np.array(row["extended_absolute_envelope"])
                assert max(extended[1:]/abs(np.array(row["stationary"]))) < 3.e-6
                assert max(row["projection_optical_difference"]) < 1.e-16
                assert row["continuity_optical_envelope"] < 1.e-8*row["flux_optical_envelope"]
                case = row["cases"]["16"]
                assert 0 < case["4"]["change"][2] < -.05*case["2"]["change"][2]
            for m in pair["loss_tests"].values():
                assert sum(m["low_pure_loss_2_and_4"][1]) < 0
                for region in ("high", "combined"):
                    assert min(t["floor"] for t in m[region].values()) > 0
            for records in pair["extended_losses"].values():
                for record in records.values():
                    assert record["pairs"] == 194 and record["excess_floor"] > 0
                    assert record["nominal_minimum_increase"] > .001
