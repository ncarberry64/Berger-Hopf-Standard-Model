"""Differentiate the physical field profile independently of the saved basis routine."""
import json
from pathlib import Path

import numpy as np
from scipy.special import eval_jacobi, roots_legendre

from bhsm.systems.field_reconnection import read

ROOT = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


def test_transverse_section_and_center_emf():
    j = np.arange(27)
    p = (-.5)**j/(j+1)**2
    dp = np.exp(-.3*j)*np.cos(j)
    result = read(p, dp)
    # d [y P_j^(0,1)(2y-1)]/dy = (j+1) P_j^(1,0)(2y-1).
    def grad(y):
        return (j+1)*np.sqrt(2*j+2)*eval_jacobi(j, 1, 0, 2*np.asarray(y)[..., None]-1)
    u, w = roots_legendre(18)
    voltage = -4*np.pi*(w@(grad((u+1)/4)@dp))/4
    np.testing.assert_allclose(result["voltage"], voltage, atol=1.e-11)
    # Flow in the regular z2 disk for one positive turn in phi.
    def trace(t, radius):
        a = p+t*dp
        rate = (grad(1-radius**2)@a)/(grad(radius**2)@a)
        return 2*np.cos(2*np.pi*rate)
    np.testing.assert_allclose(result["trace"], trace(0., 1.e-7), atol=1.e-10)
    h = 1.e-6
    direct = (trace(h, 1.e-7)-trace(-h, 1.e-7))/(2*h)
    np.testing.assert_allclose(result["trace_rate"], direct, rtol=1.e-6, atol=1.e-8)


def test_changing_flux_can_preserve_all_lines():
    p = np.array([1., .12, -.03])
    result = read(p, -p)
    assert abs(result["voltage"]) > 1.
    assert abs(result["trace_rate"]) < 1.e-12


def test_five_saved_states():
    raw = json.loads((ROOT/"field_reconnection.json").read_bytes())
    assert raw["additional_trips"] == 0 and not raw["results"]["grounding_verified"]
    cases = raw["results"]["cases"]
    assert len(cases) == 5
    for case in cases.values():
        d = case["full"]
        assert -353. < d["trace_rate"] < -352.
        assert -.024718 < d["voltage"] < -.024717
        assert abs(d["voltage"]-case["canonical_only"]["voltage"]) > 1.e-5
        assert all(r["trace_rate"] < 0 for r in case["truncated"])
        assert abs(case["truncated"][-1]["trace_rate"]-d["trace_rate"]) < .02
