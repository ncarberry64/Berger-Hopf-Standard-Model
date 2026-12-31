"""Angular bounds, moving-slice tradeoffs and the incomplete positive control."""
import json

import numpy as np
from scipy.special import roots_legendre

from bhsm.systems import joint_allowance as joint
from scripts import bhsm_joint_allowance as driver


def result():
    return json.loads(driver.OUTPUT.read_bytes())["results"]


def test_majorants_for_aligned_and_oblique_rotation():
    data = result()
    w = data["rotation_test"]
    u, weights = roots_legendre(48)
    angle = 2*np.pi*np.arange(71)/71
    x = np.sqrt(1-u*u)[:, None]*np.cos(angle)
    g = (w["c"]*(1-.016*u+.033*u*u))[:, None]
    for mu in np.linspace(-1, 1, 19):
        k = mu*u[:, None]+np.sqrt(1-mu*mu)*x
        for base, offset in ((g, w["eta"]), (1., w["exterior"])):
            witness = base+offset-w["t"]*k
            assert witness.min() > .98
            assert weights@((witness**-3).mean(axis=1))/2 < 1.
    E = data["energy"]
    e, m, p = data["pair_moments"]
    for row in data["runs"].values():
        N = row["endpoint_inventory"][0]
        limit = joint.rotation_limit(w, E, e, m, p, N)
        assert 9 < limit < 9.37
        np.testing.assert_allclose(limit, row["mean_rotation_over_length_upper"], atol=1.e-5)
        extra = row["extra_energy_at_reference_rotation"]
        np.testing.assert_allclose(joint.rotation_limit(w, E+extra, e, m, p, N), 10., atol=1.e-5)


def test_volume_share_window_and_common_scale():
    data = result()
    E, D = data["energy"], data["old_cost"]
    e = data["pair_moments"][0]
    for row in data["runs"].values():
        N = row["endpoint_inventory"][0]
        V = row["volume"]
        assert V["min_share"] < data["control"]["share"] < V["max_share"] < data["pair_share"]
        for F in (V["min_share"], V["max_share"]):
            for scale in (.4, 1., 3.2):
                cap = ((e-D)/scale)**.75*(F*scale**3)**.25
                outside = ((E-e)/scale)**.75*((1-F)*scale**3)**.25
                np.testing.assert_allclose(N, cap+outside, atol=2.e-9, rtol=0.)


def test_control_moments_and_loss_of_total_rotation():
    data = result()
    e, m, p = data["pair_moments"]
    ctrl = data["control"]
    F = ctrl["share"]
    u, w = roots_legendre(75)
    sky = 1+ctrl["linear"]*u+ctrl["quadratic"]*(3*u*u-1)/2
    powers = np.stack([1+0*u, u, u*u])
    assert min(sky) > .85
    np.testing.assert_allclose((powers@(w*sky))*e/2, [e, m, p], rtol=1.e-10)
    rotation = m*(w@np.sqrt(1-F*(1+u)/4))/2
    np.testing.assert_allclose(rotation, ctrl["rotation"], rtol=1.e-10)
    assert rotation < 5.46 < data["rotation"]
    for d, N in zip(ctrl["exterior_cubic"], ctrl["inventories"]):
        outer = 1+d*(5*u**3-3*u)/2
        np.testing.assert_allclose(powers@(w*outer)/2, [1., 0., 1/3], atol=1.e-13)
        value = F*(w@(sky*e/F)**.75)/2+(1-F)*(w@(outer*(data["energy"]-e)/(1-F))**.75)/2
        np.testing.assert_allclose(value, N, atol=2.e-9, rtol=0.)
    for row in data["runs"].values():
        low, high = row["endpoint_inventory"]
        assert ctrl["inventories"][1] < low < high < ctrl["inventories"][0]


def test_quadratic_against_independent_sky_integral():
    e, m1, m2, p11, p22, cross = 20., .42, -.2, 6.3, 6.93, .09
    bins = np.array([[e, m1, m2, p11, p22, cross, .025]])
    m = np.array([m1, m2, 0.])
    P = np.array([[p11, cross, 0.], [cross, p22, 0.], [0., 0., e-p11-p22]])
    u, w = roots_legendre(41)
    angle = 2*np.pi*np.arange(99)/99
    v = np.stack([np.broadcast_to(u[:, None], (41, 99)), np.sqrt(1-u*u)[:, None]*np.cos(angle),
                  np.sqrt(1-u*u)[:, None]*np.sin(angle)], axis=2)
    for current_only in (True, False):
        l = .75*m/e
        q = np.zeros_like(P) if current_only else 15/8*(P/e-np.eye(3)/3)
        test = 1-v@l-((v@q)*v).sum(axis=2)
        c = (w@((test**-3).mean(axis=1))/2)**(1/3)
        D = e-c*(e-l@m-np.trace(P@q))
        row = joint.stress_witness(bins, current_only)
        np.testing.assert_allclose(row["cost"], D, atol=2.e-13, rtol=0.)


def test_disjoint_refinement_and_counterchecks():
    data = result()
    assert data["bin_change"] < 1.e-10
    for region in ("narrow", "wider"):
        rows = data[region]
        assert [r["bins_per_cap"] for r in rows] == [1, 2, 4, 8, 16, 32, 64]
        assert abs(rows[-1]["cost"]-rows[-2]["cost"]) < 1.2e-5
        for run in data["runs"].values():
            lo, hi = run["endpoint_allowance"]
            assert data["old_cost"] < lo <= hi < data["joint_cost"]
            assert rows[-1]["currents_cost"] < lo < hi < rows[1]["cost"]
            projected = run[region]["projection_fraction_at_reference_bin_energies"]
            assert 0 < projected < 1.
            np.testing.assert_allclose(projected*rows[-1]["projected"]-rows[-1]["energy_penalty"],
                                       hi, atol=2.e-11, rtol=0.)
