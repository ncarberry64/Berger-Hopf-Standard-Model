"""Independent frame, angular support and signed current checks."""
import json
from fractions import Fraction as Q
from pathlib import Path

import numpy as np
import pytest

from bhsm.systems import spike_knot as knot
from bhsm.systems.redistribution_current import components

RECORD = Path(__file__).resolve().parents[1]/"artifacts/systems/redistribution.json"


def test_reuse_one_family_and_reject_wider_errors():
    data = json.loads(RECORD.read_bytes())
    result = knot.audit(data)
    assert result["twist_per_v_squared_below"] == "-7"
    assert not result["physical_transfer_derived"] and not result["physical_prediction"]
    assert not result["winding_alone_implies_this_target"]
    data["results"]["inverse_current"]["all_legs_analytic_error_below"] = "0.00021"
    with pytest.raises(ValueError, match="leg error"):
        knot.audit(data)
    r, c = knot.error_bounds(Q("0.00020"))
    assert r < Q(".00402") and c < Q(".455")
    n = np.arange(1, 2001)
    assert np.max(n/1.01**n) < 37


def frame(w):
    """Rows of the tangent frame from left Pauli multiplication."""
    basis = np.eye(3)
    return np.column_stack((-w[1:], w[0]*basis-np.cross(basis, w[1:])))


def velocity(w):
    return np.array([w[2], -w[1], w[0]])


def test_pullback_and_local_twist():
    rng = np.random.default_rng(136)
    for w in rng.normal(size=(60, 4)):
        w /= np.linalg.norm(w)
        e = frame(w)
        v = velocity(w)
        parts = np.array(knot.two_routes(w))@e.T
        np.testing.assert_allclose(parts.sum(axis=0), v, atol=3.e-14)
        g = -e[:, 3]
        curl = sum(np.cross(axis, velocity(dw)) for axis, dw in zip(np.eye(3), e))-2*v
        np.testing.assert_allclose(curl, -3*(v-g/3), atol=1.e-14)
        assert v@curl <= -2*(v@v)+1.e-14
        # Pullbacks of the two potentials define the twist via the Jacobian.
        u, x, y, z = w
        a, b = u*u+z*z, x*x+y*y
        da, db = e@np.array([2*u, 0, 0, 2*z]), e@np.array([0, 2*x, 2*y, 0])
        dk = -2*(e[:, 0]*b+u*db)
        grad1 = (a*e[:, 3]-z*da)/a**2
        grad2 = e@np.array([-z/a, -y/b, x/b, u/a])
        assert (-2*u*b*da-a*dk)@np.cross(grad1, grad2) == pytest.approx(v@curl, abs=1.e-12)
    with pytest.raises(ValueError, match="patch"):
        knot.two_routes((0., 0., 0., 1.))


@pytest.mark.parametrize("n,polarization", [(12, 0.), (12, .5), (13, -.5), (18, .23)])
def test_total_current_cancels_but_free_projection_remains(n, polarization):
    mu = .000449
    w = np.hypot(2.5, mu)-np.hypot(1.5, mu)
    tilt = np.arctan2([1.5, 2.5], mu)
    d = np.sqrt(1-(mu/30)**2)*np.cos((tilt[1]-tilt[0])/2)
    # Trapezoid integrates the periodic modes, and resolves the free beat.
    t = np.linspace(0, 1, 4097)
    total = np.array([components(float(x), n, polarization, d)[4] for x in t])
    assert np.max(abs(total[-1])) < 1.e-10
    trapezoid = np.ones_like(t)/(len(t)-1)
    trapezoid[[0, -1]] *= .5
    assert np.max(abs(trapezoid@total)) < 1.e-11
    needed = (total[:, 1]+4*d*w*np.sin(w*t))*2/3
    error = np.sqrt(2/3)*.00402
    assert needed[-1]-error > 2.24 and trapezoid@needed-error > 1.22


def test_covered_volume_and_worst_sign():
    radius = 1/8
    x = np.linspace(0., radius, 1001)
    # Right Riemann sum for the excluded volume.
    assert 4/np.pi*radius*np.mean(x[1:]**2/np.sqrt(1-x[1:]**2)) < .001
    p = np.linspace(radius, 1., 151)
    error = (4*p+.00402)*.455+16*p*.00402
    assert np.all(-32*.841469**2*p*p+error < -7*p*p)
