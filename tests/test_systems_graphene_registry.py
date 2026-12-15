"""Independent quadrature, stack displacement and sample separation."""
import json
from math import pi, sin, sqrt
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import graphene_registry as gr

SOURCE = Path(__file__).resolve().parents[1]/"artifacts/systems/graphene_measurements.json"
DATA = json.loads(SOURCE.read_bytes())


def test_source_identity_before_parse(tmp_path):
    (tmp_path/"Fig4.xlsx").write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed input workbook"):
        gr.extract(tmp_path)


def test_measurement_contrasts():
    r = gr.audit(DATA)
    assert r["atom_rows"] == 20541 and r["selected"] == 8282
    for key, ref in [("Fig4", 4.76454), ("S12", 6.28251), ("S13", .52889)]:
        d = r["contrasts"][key]
        assert float(d["AA_minus_AB_pm"]) == pytest.approx(ref, abs=5e-6)
        assert abs(float(d["deduplicated_pm"])-ref) < .07
        assert float(d["upper_pm"])-float(d["lower_pm"]) == pytest.approx(ref, abs=5e-6)
    assert float(r["contrasts"]["S12"]["midplane_pm"]) > 3
    assert float(r["contrasts"]["Fig4"]["midplane_pm"]) < -2
    assert not r["spacetime_compression_measured"]


def test_elastic_inverse_withheld_class_and_geometry():
    r = gr.audit(DATA)
    for result in r["elastic_screen"].values():
        length = float(result["effective_bending_length_nm"])
        def response(a):
            q = 8*pi*sin(a*pi/360)/(sqrt(3)*gr.A_NM)
            return 1/(1+(length*q)**4)
        ratio = response(2.8)/response(1)
        assert ratio == pytest.approx(float(result["ratio"]))
        assert ratio < float(result["tension_only_ratio_floor"])
        check = result["independent_shape_test_SP_minus_AB_pm"]
        assert float(check["calculated"]) < 0 < float(check["reference"])
    assert gr.period_nm(1) == gr.period_nm(-1)
    with pytest.raises(ValueError):
        gr.period_nm(0)
    m = r["magnetic_cell"]
    assert float(m["nominal_filling"]) == pytest.approx(3.068)
    assert float(m["area_inferred_period_nm"]) == pytest.approx(
        gr.period_nm(float(m["ideal_twist_deg_from_area"])))
    assert float(m["equivalent_cell_loop_nA"][0])*1e-9*130e-18 == pytest.approx(
        2*gr.BOHR, abs=1e-31)


@pytest.mark.parametrize("order", [3, 4])
def test_two_interfaces_and_bilinear_ratio(order):
    aa, ab, sp = [float(DATA["scans"]["Fig4"]["classes"][k]["gap_pm"])
                  for k in ("AA", "AB", "SP")]
    params = gr.interpolate(aa, ab, sp, order)
    results = gr.slide(aa, ab, sp)["two_shell_models"][str(order)]
    # Direct-space mean and product, including an arbitrary global translation.
    def sample(delta):
        return np.array([gr.height((i/36+.017-delta[0], j/36+.105-delta[1]), params, order)
                         for i in range(36) for j in range(36)])
    first = sample((0, 0))
    moments = []
    for shift in [(0, 0), gr.AB, gr.SP]:
        second = sample(shift)
        assert np.sort(first) == pytest.approx(np.sort(second))
        cov = ((first-params[0])*(second-params[0])).mean()
        assert cov == pytest.approx(gr.covariance(shift, params, order))
        moments.append((first**2+3*second-7*(first-params[0])*(second-params[0])).mean())
        # For two local series conductances, the alignment loss is a square.
        g, h = np.exp((first-355)/5), np.exp((second-355)/5)
        assert (g/2-g*h/(g+h)).mean() == pytest.approx(((g-h)**2/(4*(g+h))).mean())
    ratio = (moments[2]-moments[0])/(moments[1]-moments[0])
    assert ratio == pytest.approx(float(results["SP_over_AB_moment_change_for_bilinear_response"]))
    assert (ratio > 1) == (order == 3)
