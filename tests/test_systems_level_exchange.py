"""Independent checks of the measured interference, energy accounting and steady reduction."""
import numpy as np
import pytest

from bhsm.systems import cycle_drag, cycle_source, exchange_levels as el, exchange_price as xp
from bhsm.systems import exchange_steady as steady, exchange_shear
from bhsm.systems.organize_flow import environment
from scripts import bhsm_level_exchange as driver


@pytest.fixture(scope="module")
def model():
    electron = driver.saved.load(driver.ROOT, driver.saved.ELECTRON)
    layer = environment(electron, 5, 7, 10)
    return el.Levels(layer), exchange_shear.coefficients(electron)


@pytest.fixture(scope="module")
def history():
    return driver.load_history()


@pytest.mark.parametrize("n", el.FREQUENCIES)
def test_combined_cost(model, n):
    levels, weights = model
    factor = xp.factor(levels.layer, weights, n)
    transfer = cycle_drag.transfer(levels.layer, n=n)
    rng = np.random.default_rng(n)
    src = rng.normal(size=9)+1j*rng.normal(size=9)
    gap = transfer["gap"]@transfer["field"]@src[:7]
    price = .75*np.vdot(gap, levels.layer.loop.q@gap).real
    if n in (2, 4):
        ratio = np.sqrt(14)/105/(44/5-n*n)
        price += weights[n//2-1]*abs(src[8]+ratio*src[7])**2
    assert abs(price-np.linalg.norm(factor@src)**2) < 1.e-13
    assert np.linalg.matrix_rank(factor[:, :7]) == 8-n//2
    allowed = cycle_source.harmonic(levels.layer.skin, n).source
    assert np.linalg.norm(factor[:, :7]@allowed) < 1.e-11


def test_products_are_positive_fourier_coefficients(model):
    levels, weights = model
    rng = np.random.default_rng(77)
    x = rng.normal(size=levels.size)+1j*rng.normal(size=levels.size)
    t = np.linspace(0., 2*np.pi, 193)
    c = np.exp(-1j*np.outer(t, levels.e))*x/np.linalg.norm(x)
    source = np.column_stack(levels.sources(c))
    for n in el.FREQUENCIES:
        a = xp.Price(levels, weights, n)
        raw = cycle_drag.harmonic(source, n)
        assert np.max(abs(a.matrix@levels.moment(c[0], n)-a.factor@raw)) < 1.e-12


def test_witness_for_arbitrary_product_phases():
    rng = np.random.default_rng(72)
    for d in range(1, 9):
        a = rng.normal(size=(d, 20))
        a[:, 3] *= 50
        pivot, floor, projection = xp.witness(a)
        assert pivot == 3 and 0 <= floor <= projection
        z = np.exp(2j*np.pi*rng.random((20, 100)))
        assert np.min(np.linalg.norm(a@z, axis=0)) >= floor-1.e-12
    assert xp.witness(np.ones((3, 2)))[1] == 0
    assert xp.witness(np.zeros((3, 2)))[1] == 0


def test_integrated_transfer(model, history):
    levels, _ = model
    report = xp.population(levels, history)
    work = np.array([r["energy_by_channel"] for r in history["periods"]])
    assert abs(sum(report["channel_work"].values())-report["energy_change"]) < 2.e-6
    assert max(abs(work.sum(axis=0)-list(report["channel_work"].values()))) < 1.e-7
    assert report["residual"] < 4.e-8
    assert abs(sum(report["into_each"])) < 1.e-8
    assert report["strongest"][0]["levels"] == [6.5, 8.5]


def test_no_phase_only_exit(model, history):
    levels, weights = model
    prices = [xp.Price(levels, weights, n) for n in el.FREQUENCIES]
    for row in history["periods"]:
        data = [p.measure(row) for p in prices]
        assert sum(a["floor"] for a in data) > .26*sum(a["energy"] for a in data)
        for j in range(3):
            assert data[j]["dominant"] == [8.5+2*j, 6.5]
        assert abs(row["ground"]-row["occupations"][3]) < 1.e-8
        assert row["ground"] > .645 and row["contact"]+row["shear"] > 0
    assert history["late_refinement"]["resonant"] < 2.e-9


def test_steady_candidates_and_budget(history):
    e = driver.saved.load(driver.ROOT, driver.saved.ELECTRON)
    a = steady.audit(e, history)
    assert a["limits"]["minority"] < .000442 < .054 < a["negative_required"]
    assert a["control"]["contraction"] < .412
    assert a["control"]["self_map"] < .071
    assert len(set(branch["level"] for branch in a["branches"])) == 42
    for row in a["branches"]:
        assert (row["live"] > a["budget"]) == (row["level"] > 0)
        assert row["residual"] < 1.e-10 and row["fixed_point_defect"] < 1.e-10
        assert row["contrast"] > .025 and row["angular"] > 8


def test_separate_ledgers_and_scope(history):
    report = driver.audit()
    assert not report["physical_prediction"] and not report["formal_promotion"]
    a = report["results"]["price"]
    assert a["charge"]["contrast"]["minimum_estimate"] > .55
    assert a["summary"]["checks"]["angular"] < 6.e-14
    assert a["summary"]["relative_mean_residual"] < .00012
    assert not a["sustained_cycle_observed"] and not a["infinite_charge_retention_proved"]
    assert a["all"]["min_floor"] > .00113
    assert 0 < a["all"]["replay_above"] < len(history["periods"])
    first = driver.saved.load(driver.ROOT, driver.saved.ORIGIN)["late"]["periods"][-1]
    actual = first["live"]-history["periods"][-1]["live"]
    assert abs(actual-a["all"]["actual"]) < 1.e-7
    assert abs(a["all"]["actual"]-a["all"]["repeated"]) > 1.e-4


def test_apparent_pair_exits_depend_on_resolution():
    e = driver.saved.load(driver.ROOT, driver.saved.ELECTRON)
    terms = xp.angular_resolution(e, .849135794)["terms"]
    for k, count in ((7, 2), (8, 1), (9, 0)):
        assert sum(t["energy"] == 0 for t in terms if t["degree"] == k) == count
    assert min(t["distance"] for t in terms if t["degree"] == 9) > 7.e-6
    # Compare distances to a second projection via the active source rows.
    levels = el.Levels(environment(e, 5, 9, 10))
    for term in terms[-3:]:
        n = term["frequency"]
        source = cycle_source.harmonic(levels.layer.skin, n).source
        raw = levels.spin[:, levels.first, levels.first-(n-12)//2]
        k = source.shape[1]
        remainder = raw-source@np.linalg.solve(source[:k], raw[:k])
        assert np.linalg.norm(remainder) > 1.e-6
