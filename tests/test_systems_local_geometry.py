"""Angular and route controls use the accessible spacetime side only."""
import json

import numpy as np
import pytest

from bhsm.systems.record_replay import assert_replay
from scripts import bhsm_local_geometry as study


def test_saved_endpoints_and_directional_totals():
    data = study.audit()
    # The source reconstruction checks bulk energy to 1e-11. Keep the
    # projection within 2e-12 relative and shares within the quadrature check.
    def angular_error(keys, value):
        if keys[0] == "angular":
            if keys[-1] in ("normal_bulk", "flux_term"):
                return 2e-12*abs(value)
            if keys[-1] in ("plus_share", "minus_share"):
                return 1e-13

    raw = (json.dumps(data, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
    assert_replay(study.OUTPUT,
                  "4b20b3f3355902ad085a61644065a6b4a20f6ac7e36ab7f8e88008349dcb0843",
                  raw, study.encode(), angular_error)
    assert not data["physical_prediction"] and not data["formal_promotion"]
    assert set(data["angular"]) == {"12", "13", "14"}
    # On a unit three-sphere x1²+x2² is uniform on [0,1]. Integrate the
    # harmonics and their tangent gradients directly on each half.
    nodes, weights = np.polynomial.legendre.leggauss(8)
    p = .75+.25*nodes
    for order in data["angular"].values():
        for row in order.values():
            total = row["normal_bulk"]
            v = row["flux_term"]
            for norm, tag in ((2*p, "plus"), (2*(1-p), "minus")):
                energy = v*norm+(total-v)*(4-norm)/3
                assert .25*weights@energy/total == pytest.approx(row[tag+"_share"], abs=1.e-13)
            assert row["plus_share"]+row["minus_share"] == pytest.approx(1)
            assert row["plus_share"] < .43 < row["equal_mixture_share"] < .57 < row["minus_share"]


@pytest.mark.parametrize("fraction", [0., .5, 1.])
def test_route_conservation_and_slip(fraction):
    nodes, weights = np.polynomial.legendre.leggauss(6)
    for s in (0., .25, .5-1.e-9, .5+1.e-9, .75, 1.):
        width = .5+abs(s-.5)
        # Incoming and opposite streams separately. Both have zero sum together.
        lower = study.passage(s, .25*(1+nodes), fraction)[1]
        upper = study.passage(s, .25*(3+nodes), fraction)[1]
        assert abs(weights@(lower+upper)) < 1.e-13
        assert .25*width*weights@lower == pytest.approx(1-(1-fraction)*s*s)
        for u in (0., 1.):
            psi, js, jy = study.passage(s, u, fraction)
            assert psi == 0
            assert jy == pytest.approx(np.sign(s-.5)*(u-.5)*js)
    # At the left entrance the speed is identical for every route control.
    assert study.passage(0., .25, fraction) == (.75, 2., .5)
    with pytest.raises(ValueError, match="one-sided"):
        study.passage(.5, .25, fraction)


@pytest.mark.parametrize("s", [.25, .75])
def test_interior_divergence_at_fixed_physical_position(s):
    def flux(x, y):
        u = .5+y/(.5+abs(x-.5))
        return study.passage(x, u, .5)[1:]
    h, y = 1.e-5, -.13
    dx = (flux(s+h, y)[0]-flux(s-h, y)[0])/(2*h)
    dy = (flux(s, y+h)[1]-flux(s, y-h)[1])/(2*h)
    assert abs(dx+dy) < 1.e-8


def test_scope_and_inputs(tmp_path):
    bad = tmp_path/study.RECORD
    bad.parent.mkdir(parents=True)
    bad.write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed projection"):
        study.audit(tmp_path)
    with pytest.raises(ValueError, match="partition"):
        study.split(1., 1.01)
