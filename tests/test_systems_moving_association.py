"""Reconcile the stored limits, physical scope and deliberately retained failures."""
import json
import numpy as np

from scripts import bhsm_moving_association as driver, bhsm_association_timing as timing
from scripts import bhsm_association_exchange as exchange


def read(module):
    return json.loads((module.ROOT/module.OUTPUT).read_bytes())


def test_claims_and_ancestry():
    assert len(driver.inputs()) == 14
    for module in (driver, timing, exchange):
        data = read(module)
        assert data["checkpoint"] == driver.BASE
        assert data["inputs_sha256_lf"] == driver.INPUTS
        assert data["turns"] == 1432 and not data["additional_trips"]
        assert not any(data[key] for key in ("physical_prediction", "full_nonlinear_solution",
                       "physical_seed_identified", "encapsulation_proved", "formation_selected",
                       "stability_proved", "formal_promotion", "FULL_BHSM_COMPLETE"))


def test_moving_labels():
    rest = read(driver)["results"]["rest"]
    assert rest["cases"]["saved"]["radial_pressure"]["at_zero_from_residents"] == 0
    rows = read(driver)["results"]["resolutions"]
    for row in rows:
        for m in row["modes"]:
            h = m["fine"]
            assert m["linear_residual"] < 1.e-10
            assert h["continuous_loss_slope"] > 0
            f = h["full"]
            assert np.isclose(f["variance"], h["energy_frame"]["variance"], rtol=1.e-10, atol=0.)
            assert f["mean_square"] > f["variance"] > 0
            assert np.isclose(f["exit_slope"]/h["half"]["exit_slope"], h["returned_slip_ratio"])
            assert np.isclose(f["label_charge_deficit"], f["mean_square"]*h["marker_slope"])
            assert abs(m["coarse"]["continuous_loss_slope"]/h["continuous_loss_slope"]-1) < .02
    for m, prev in zip(rows[-1]["modes"], rows[-2]["modes"]):
        assert abs(m["fine"]["full"]["mean_square"]/prev["fine"]["full"]["mean_square"]-1) < .0001
    assert rows[-1]["modes"][1]["fine"]["full"]["dispersion_fraction"] > .99


def test_mixture_and_timing():
    data = read(driver)["results"]
    a = data["rest"]["cases"]["saved"]["inventory"]["initial"]
    for row in read(timing)["results"]["resolutions"]:
        assert [m["index"] for m in row["modes"]] == [1, 2, 0]
        retimed = row["marker_and_clock"]["relative"][0]
        assert .105 < retimed <= row["marker"]["relative"][0]
        assert .0048 < row["grazing"]["relative"][0] < .005
        assert row["grazing"]["absolute"][0] > .005
        if row["n"] == 28:
            prev = data["resolutions"][-1]
            np.testing.assert_allclose(row["marker"]["pair_relative"], prev["mixture"]["fraction_bounds"])
            target = [m["fine"]["continuous_loss_slope"] for m in prev["modes"]]
            np.testing.assert_allclose(np.array(row["grazing_loss_numerator"][:2])/a, target, rtol=1.e-8)


def test_nonlinear_qualifications():
    for row in read(driver)["results"]["resolutions"][:2]:
        fast, slow = row["modes"]
        assert fast["nonlinear_pass"] and not slow["nonlinear_pass"]
        for m in row["modes"]:
            assert m["graph"]["all_positive"] and m["graph"]["hopf_abs"] == 25
        assert all(r[1] < 0 for r in fast["cubic"]["rates"])
        assert fast["quadratic"]["change_per_return"] < 0
        assert slow["quadratic"]["checks"]["angular"] > 1.e-3
        assert slow["cubic"]["checks"]["dipole"] > .01


def test_action_partition_and_old_solution():
    rows = read(exchange)["results"]["resolutions"]
    assert rows[0]["earlier_comparison"] < 1.e-7
    for r in rows:
        f = r["fine"]
        np.testing.assert_allclose(f["whole"], np.add(f["crossing"], f["resident"]), rtol=1.e-9)
        np.testing.assert_allclose(f["crossing"], np.add(f["instantaneous_disk"], f["transport_at_edge"]))
        assert r["quadrature_change"] < 1.e-6
        if r["index"] == 0:
            assert f["crossing"][0] < f["whole"][0] < 0 < f["resident"][0]
        if r["index"] == 1:
            assert min(f["crossing"][0], f["resident"][0]) > 0


def test_advected_edge_with_linear_intensity(monkeypatch):
    """With V=Z and I=1+b(p+q) the disk-edge term is elementary for k=+/-1."""
    from types import SimpleNamespace as NS
    from bhsm.systems import association_exchange as ex
    b = .25

    def intensity(flux, bath, x, y):
        return 1+2*b*x, 2*b, 0.

    monkeypatch.setattr(ex.sl.kin, "intensity", intensity)
    run = NS(bg=NS(state=[None]*4, gamma=1.5), z=1.+.3j)
    poly = np.zeros((1, 9), dtype=complex)
    poly[0, 0] = 1.
    theta = np.arange(64)*2*np.pi/64
    result, _ = ex.contribution(run, poly, np.cos(theta), np.sin(theta), np.full(64, np.pi/256),
                                16, edge=True)
    k = np.array([1., -1.])
    target = np.pi*b/32*np.array([k, np.ones(2)])@(1/abs(run.z-k)**2)
    np.testing.assert_allclose(result, target, rtol=1.e-12)


def test_integrate_by_parts_before_tagging():
    """The large edge term disappears when differentiation moves to the Hamiltonian."""
    from bhsm.systems import association_exchange as ex
    run = ex.mode.linear(driver.inputs(), 2, 20)
    comparison = ex.weak_disk(run)
    rows = read(exchange)["results"]["resolutions"]
    f = next(r["fine"] for r in rows if r["index"] == 2 and r["n"] == 20)
    assert f["instantaneous_disk"][0] > 0 > f["crossing"][0]
    np.testing.assert_allclose(comparison, f["crossing"], rtol=1.e-10)


def test_third_endpoint_on_the_same_timing_grid():
    data = read(driver)["results"]
    total = 2*data["rest"]["cases"]["saved"]["inventory"]["initial"]
    run = driver.mode.linear(driver.inputs(), 0, 28)
    target = read(timing)["results"]["resolutions"][-1]["grazing_loss_numerator"][-1]
    for order in (73, 105):
        h = driver.slip.measure(run, total, order)
        assert .001445 < h["full"]["exit_slope"] < .001447
    np.testing.assert_allclose(h["continuous_loss_slope"], 2*target/total, rtol=1.e-8)
