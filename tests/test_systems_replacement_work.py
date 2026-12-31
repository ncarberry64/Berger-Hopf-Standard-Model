"""Physical signs, independent power identities, work interference and phase freedom."""
import json
import numpy as np
from scipy.linalg import eigvalsh

from bhsm.systems import replacement_work as work, replacement_shear
from scripts import bhsm_replacement_work as driver, bhsm_replacement_mean as mean
from scripts import bhsm_replacement_window as window


def read(module=driver):
    return json.loads((driver.ROOT/module.OUTPUT).read_bytes())


def test_frozen_inputs_and_scope():
    assert len(driver.inputs()) == 17
    for report in (read(), read(mean)):
        assert report["checkpoint"] == driver.BASE
        assert report["inputs_sha256_lf"] == driver.INPUTS
        assert report["turns"] == 1432 and report["additional_trips"] == 0
        assert not any(report[k] for k in ("physical_prediction", "full_nonlinear_solution",
                       "formation_selected", "physical_seed_identified", "stability_proved",
                       "encapsulation_proved", "FULL_BHSM_COMPLETE", "formal_promotion"))


def test_sector_power_energy_and_signs():
    for row in read()["results"]["resolutions"]:
        for mode in row["modes"]:
            bulk = mode["bulk"]
            assert max(bulk["checks"].values()) < 1.e-9
            assert max(mode["checks"].values()) < 1.e-8
            assert max(mode["region"]["checks"].values()) < 1.e-8
            assert max(bulk["checks"][k] for k in ("gravity_work", "optical_work",
                       "maxwell_work", "charged_work", "power")) < 1.e-12
            p = bulk["per_cycle"]
            assert p["required"] > 0 and bulk["projections"]["spatial"]["required"]["power"] > 0
            assert (p["optical"] < 0) == (mode["index"] == 1)
            assert (p["charged"] > 0) == (mode["index"] == 1)
            assert abs(p["required"]-sum(p[k] for k in ("optical", "charged", "maxwell"))) < 1.e-12
            expected = np.expm1(4*np.pi*mode["growth"])*bulk["energy"]["geometry"]
            assert abs(p["required"]-expected) < 1.e-12
            assert abs(sum(bulk["energy"].values())) < 1.e-9
            assert bulk["gravity"]["scale_kinetic"] < 0 < bulk["gravity"]["tensor_kinetic"]
            current = bulk["electromagnetic_to_charged"]
            em_change = -current-bulk["projections"]["all"]["maxwell"]["power"]
            assert abs(em_change-2*mode["growth"]*bulk["energy"]["maxwell"]) < 1.e-13


def test_stationary_stress_on_the_driven_mean():
    rows = read(mean)["results"]
    assert {(m["n"],m["index"]) for m in rows} == {(n,i) for n in (16,20) for i in (0,1)}
    for m in rows:
        assert m["passed"] and m["checks"]["stationary"] < 1.e-9
        p = m["background_power"]
        assert abs(p["optical"]-p["resident"]-p["crossing"]) < 1.e-12
        assert abs(p["required"]-p["optical"]-p["charged"]-p["maxwell"]) < 1.e-12
        assert abs(p["required"]) < 1.e-12


def test_direct_shear_sums_over_tags():
    raw = driver.inputs()
    for i in (1, 2, 0):
        run = driver.mode.linear(raw, i, 16)
        f = replacement_shear.measure(run, 32, 48)
        expected = work.assess(work.fields(run))["projections"]["shear"]["optical"]
        assert f["crossing"]["power"] < 0 < f["resident"]["power"]
        for key in expected:
            assert abs(f["whole"][key]-expected[key]) < 1.e-9
            assert abs(f["resident"][key]+f["crossing"][key]-f["whole"][key]) < 1.e-12


def test_indefinite_work_and_positive_shape_changes():
    for row in read()["results"]["resolutions"]:
        mix = row["mixtures"]
        assert max(mix["checks"].values()) < 1.e-10
        assert mix["metric_spectrum"][0] < 0 < mix["metric_spectrum"][-1]
        assert mix["intervals"][1]["scaled_bounds"][0] < 0
        assert mix["intervals"][1]["scaled_bounds"][-1] > 0
        z = np.array([complex(m["frequency"],m["growth"]) for m in row["modes"]])
        t, w = np.polynomial.legendre.leggauss(96)
        a = np.array([.17+.3j, .1j, -.4+.9j])
        v = a*np.exp(-1j*np.outer(np.pi*(1+t),z))
        net = window.complex_matrix(mix["net"])
        quadrature = np.pi*w@np.einsum("ni,ij,nj->n",v.conj(),net,v)
        e = window.complex_matrix(mix["energy"])
        b = a*np.exp(-2j*np.pi*z)
        assert abs(quadrature-(np.vdot(b,e@b)-np.vdot(a,e@a))) < 1.e-12
        for key in ("shear", "charge"):
            bounds = row["shapes"][key]["intervals"][0]
            assert bounds["averaged"][0] > .0019
            assert (bounds["endpoint"][0] > 0) == (key == "shear")


def test_timing_bound_and_integral():
    assert work.interval(np.array([0j]), 2.4)[0] == 2.4
    for row in read()["results"]["resolutions"]:
        z = np.asarray([complex(m["frequency"],m["growth"]) for m in row["modes"]])
        lam = 1j*(z.conj()[:,None]-z[None,:])
        for key in ("charge", "shear"):
            threshold = window.window_bound(row, key)["optical_length"]
            assert 0 < threshold < 81
            h = window.complex_matrix(row["shapes"][key]["gram"])
            for length in (threshold, 81., 179.125):
                rate = lam*h*(-np.expm1(-lam*length)/(lam*length))**2
                assert eigvalsh(rate)[0] > 0


def test_preserve_cutoff_error():
    coarse, fine = read()["results"]["resolutions"][-2:]
    assert fine["modes"][1]["region"]["local_constraint_gap"] > .005
    assert fine["modes"][0]["region"]["local_constraint_gap"] < 2.e-9
    for a, b in zip(coarse["modes"],fine["modes"]):
        assert abs(a["bulk"]["per_cycle"]["required"]/b["bulk"]["per_cycle"]["required"]-1) < 1.e-5
