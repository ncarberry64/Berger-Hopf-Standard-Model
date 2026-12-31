"""Intrinsic geometry and signed-density marker in the fixed optical slicing."""
import json
from pathlib import Path

import numpy as np

from bhsm.systems import deformation_size as size, deformation_solve as solve
from bhsm.systems.timing_feedback import resume


def test_conformal_curvature_and_pure_angle_change():
    key = (1, 0)
    # A pure coordinate pullback of the flat torus cannot produce curvature.
    vec = np.array([.7-.1j, -.4j])
    p = 1j*np.outer(vec, key)
    a = p+p.T
    chart = size._conformal(key, a)
    np.testing.assert_allclose(chart[0], vec, atol=1.e-14)
    curv, _ = size._curvature((2, 0), p.T@p, [(key, a, a, chart, chart)])
    assert abs(curv) < 1.e-14
    # For exp(e f) times the flat metric, K = -e exp(-e f) Delta(f)/2.
    a = np.eye(2)
    chart = size._conformal(key, a)
    curv, _ = size._curvature((2, 0), a/2, [(key, a, a, chart, chart)])
    assert abs(curv+.5) < 1.e-14


def test_volume_and_moving_charge_zero():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    saved = {name: json.loads((path/(name+".json")).read_bytes()) for name in
             ("electron", "circulation", "coupled_response", "joint_equilibrium", "timing")}
    r, _, z, column, _ = resume(saved)
    run = solve.start(r, column, z, (36, 48))
    sol = solve.all_fields(run, saved["timing"]["results"]["pressure"], 8, 16)
    result = size.audit(run, sol)
    slope = saved["joint_equilibrium"]["results"]["marker"]["charge_y_derivative"]
    assert abs(result["density_slope"]-slope) < 1.e-10
    assert max(result["checks"].values()) < 1.e-10
    assert -1.e-5 < result["volume"] < 0.
    assert -.095 < result["relative_area"] < -.086
    _, a, b, c, d = result["curvature_magnitudes"]
    assert abs(a-b) < 1.e-7 and min(a, b) > max(c, d) > .03
