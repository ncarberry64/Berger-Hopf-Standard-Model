"""Independent checks of the stationary tagged optical control."""
import numpy as np
import pytest

from bhsm.systems import association_rest as ar, encapsulation_contact
from scripts import bhsm_reciprocal_flow as driver


@pytest.fixture(scope="module")
def result():
    raw = driver.inputs()
    a, state = encapsulation_contact.build(raw["electron"], raw["circulation"])
    record = ar.audit(a, state)
    assert not record["physical_prediction"] and not record["seed_gap_identified"]
    assert not record["moving_response_included"]
    assert max(record["checks"].values()) < 1.e-9
    return record


def test_closed_orbit_first_exit_against_phase_sampling():
    # Evaluate the original z_1 solution at endpoints and any intervening minimum.
    phase = np.pi*(np.arange(12000)+.38)/12000
    for p, q in ((.8, .9), (.8, -.9), (.2, -.63), (.35, .8), (-.1, .55), (0., .25)):
        a = np.sqrt((1+p)*(1+q))/2
        b = np.sqrt((1-p)*(1-q))/2

        def inside(u):
            return abs(a*np.exp(1j*u)+b*np.exp(-1j*u))**2 > .5

        for t in (0., .8, np.pi/2, 2., np.pi, 4., 2*np.pi):
            stay, end = ar.phase_fractions(p, q, t)
            both = inside(phase) & inside(phase+t)
            reaches_min = ((np.pi/2-phase) % np.pi) <= t
            kept = both & ~(reaches_min & (abs(a-b)**2 <= .5))
            assert stay == pytest.approx(kept.mean(), abs=2/len(phase))
            assert end == pytest.approx(both.mean(), abs=2/len(phase))
    with pytest.raises(ValueError, match="forward"):
        ar.phase_fractions(0., 0., -.25)
    with pytest.raises(ValueError, match="square"):
        ar.phase_fractions(0., 1.2, 2.)


def test_analytic_uniform_and_first_exit_flux(result):
    for case in result["cases"].values():
        measure = case["measure"]
        assert measure["endpoint_half_pi"] == pytest.approx(1-2/np.pi, abs=1.e-12)
        assert measure["resident"] == pytest.approx(1-np.pi/4, abs=1.e-12)
        assert measure["initial_exit_rate"] == pytest.approx(.5, abs=1.e-12)
        for key in ("energy", "inventory", "measure"):
            row = case[key]
            assert row["resident"] == row["continuous_pi"] == row["continuous_two_pi"]
            assert row["endpoint_pi"] == row["endpoint_two_pi"] == 1.
            assert row["resident"] < row["continuous_half_pi"] < row["endpoint_half_pi"] < 1.
            assert row["resident"]+row["crossed"] == pytest.approx(1.)
        e = case["energy"]
        assert e["initial_exit_rate"]*e["initial"] == pytest.approx(case["one_way_power"], abs=1.e-10)
        assert e["resident"] == pytest.approx(.20796619469, abs=1.e-10)
        assert case["radial_pressure"]["resident_fraction"] == pytest.approx(.05643326324, abs=1.e-10)


def test_hidden_angular_partition(result):
    saved, other = [result["cases"][k] for k in ("saved", "matched")]
    assert saved["energy"] == pytest.approx(other["energy"], abs=1.e-11)
    assert saved["inventory"]["initial"] == pytest.approx(other["inventory"]["initial"], abs=1.e-11)
    assert other["inventory"]["resident"]-saved["inventory"]["resident"] > 2.e-5
    x, y = saved["moment"], other["moment"]
    assert x["total"] == pytest.approx(4.64211486088, abs=1.e-10)
    assert x["crossing"] < 0 < y["crossing"]
    assert x["resident"]-y["resident"] == pytest.approx(11*np.pi*result["correction"]/2048, abs=1.e-11)
