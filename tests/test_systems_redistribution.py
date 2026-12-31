"""Cross the cap-to-angular map and keep the material and field domains distinct."""
from pathlib import Path
import json
import sys

import numpy as np
import pytest
from scipy.special import roots_legendre

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"scripts"))
import bhsm_redistribution as study


def test_pinned_records(tmp_path):
    items, digests = study.inputs(ROOT)
    assert len(items) == len(digests) == 6
    (tmp_path/study.BASE).mkdir(parents=True)
    for path in digests:
        raw = (ROOT/path).read_bytes().replace(b"\r\n", b"\n")
        (tmp_path/path).write_bytes(raw.replace(b"\n", b"\r\n"))
    assert study.inputs(tmp_path)[1] == digests
    with (tmp_path/study.BASE/"recovery.json").open("ab") as stream:
        stream.write(b" ")
    with pytest.raises(ValueError, match="changed input recovery"):
        study.inputs(tmp_path)


def test_projection_and_scopes():
    items, hashes = study.inputs(ROOT)
    report = json.loads((ROOT/study.OUTPUT).read_bytes())
    assert report["checkpoint"].startswith("7b63deca") and report["inputs_sha256_lf"] == hashes
    assert report["reference_action"] == items[0]["reference_action"]
    assert not any(report[x] for x in ("formal_promotion", "physical_prediction", "parent_solved",
                                      "full_recovery_with_preserved_winding", "physical_electron_derived"))
    r = report["results"]
    assert study.projection(items[0], r["geometry"], r["contraction"]) == r["joint_projection"]
    assert not r["joint_projection"]["preserves_winding_for_full_period"]
    assert r["inverse_current"]["relative_degree_throughout_inverse_test"] == -1
    assert not r["inverse_current"]["extra_current_supplied_by_parent"]
    with pytest.raises(ValueError):
        study.projection(items[0], r["geometry"], r["neutral"])
    with pytest.raises(ValueError):
        study.projection(items[0], r["geometry"], dict(r["contraction"],
                                                      log_radius_total_variation_at_most="1.12"))


@pytest.mark.parametrize("phase", [-.25, 0., .25])
def test_unaligned_strokes_in_angular_projection(phase):
    # Direct quadrature in the destination coordinate, including inverse Jacobian.
    z, w = roots_legendre(100)
    y = np.pi*(z+1)/4
    c, s = np.cos(y), np.sin(y)
    t = np.linspace(0., 1., 1001)
    def pulse(skew):
        return np.sin(np.pi*t+skew*np.sin(np.pi*t))**2
    a, q = -.2*pulse(phase), -.55*pulse(-phase)
    d = np.exp(-a[:, None])
    x = np.arctan2(s*d, c)
    F = (2*x+np.sin(2*x))/np.pi
    P = 15/(2*np.pi)*np.cos(x)**2*(1-F**2)**2*d/(c*c+d*d*s*s)
    assert np.max(np.abs(P@w*np.pi/4-1)) < 1e-12
    zeta = (P*np.exp(-q[:, None]*c*c)/c)@w*np.pi/4
    parent = 1-pulse(0.)/128
    ratio = parent*zeta[0]/zeta
    assert ratio[0] == pytest.approx(ratio[-1], abs=1e-13)
    assert .57 < ratio.min() < .746 and ratio.max() < 1.033
    assert abs(np.diff(np.log(ratio))).sum() < 1.175
