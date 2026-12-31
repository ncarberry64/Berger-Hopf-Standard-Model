"""New forced axial response and a direct unequal-amplitude control."""
import json

import numpy as np

from bhsm.systems import deformation_fields as df, deformation_marker as marker
from bhsm.systems import deformation_solve as solve, deformation_return as ret
from bhsm.systems import support_axes, timing_feedback, timing_kinetic as kin, timing_pressure
from scripts import bhsm_moving_support as entry


def independent_run(raw, ratio):
    """Resolve the first-axis return separately with a complex second-axis amplitude."""
    response, _, z, col, _ = timing_feedback.resume(raw)
    orders = raw["deformation"]["results"]["scan"][-2]["orders"]
    run = solve.start(response, col, z, orders[2:])
    # Bras refer to the same opposite ket. Scale each ket exactly once.
    for key, factor in ((df.B, ratio), (df.neg(df.B), ratio.conjugate())):
        field = run.fields[key]
        for name in df.FIELDS:
            setattr(field, name, getattr(field, name)*factor)
        for leg in field.ket:
            leg.rows = leg.rows*factor
            leg.radial = leg.radial*factor
        for table in run.flow[1:]:
            table[key] = table[key]*factor
    motion = kin.transport(run.grid, run.flow, z)
    # These are all the angular sums that can enter the cubic first-axis signal.
    keys = list(motion.terms)
    assert set(keys) == {(0, 0), (1, -1), (2, 0), (1, 1)}
    rows = np.stack([timing_pressure.sector(run.grid, run.flow, motion, key)[0] for key in keys])
    source = dict(keys=keys, rows=timing_pressure.NAMES,
                  profiles=np.stack([rows.real, rows.imag], axis=-1))
    saved = raw["timing"]["results"]
    base = ret.fixed(run, saved)
    sol = {key: solve.solve(run, key, source, *orders[:2]) for key in keys}
    direct = kin.project(run.grid, [motion])[0]
    base.optical = direct[:, 1]
    d = response.d
    density = direct[d.r:d.r+d.m, -1]/d.scale[d.r:d.r+d.m]
    out = ret.returned(run, sol, base, saved, direct_brightness=density)
    layers, rho = marker._data(run, sol, out.physical)
    loc = marker._evaluate(run, layers, rho, 84)
    assert max(abs(out.defect), *out.checks.values()) < 1.e-8
    assert all(np.max(abs(s.omitted), initial=0.) < 3.e-8 for s in sol.values())
    return np.array([out.rate, loc["rate"], out.flow]), loc["positive_charge"].real


def test_unequal_complex_second_wave():
    ratio = .6*np.exp(.731j)
    raw = entry.inputs()
    direct, charge = independent_run(raw, ratio)
    saved = json.loads((entry.ROOT/entry.OUTPUT).read_bytes())["results"]["axes"]["scan"][0]
    prediction = (np.asarray(saved["rates"])+abs(ratio)**2*np.asarray(saved["cross"]))@[1., 1j]
    np.testing.assert_allclose(direct, prediction, rtol=0., atol=3.e-7)
    assert abs(charge-(1+abs(ratio)**2)*saved["charge_shift"]) < 1.e-8


def test_saved_release_and_inventory():
    data = json.loads((entry.ROOT/entry.OUTPUT).read_bytes())
    assert data["checkpoint"] == entry.BASE
    assert data["inputs_sha256_lf"] == entry.INPUTS
    assert data["turns"] == 1432 and data["additional_trips"] == 0
    assert all(data[k] is False for k in ("physical_prediction", "stability_proved",
               "formation_selected", "full_nonlinear_solution", "FULL_BHSM_COMPLETE"))
    result = data["results"]
    a = result["axes"]
    assert max(a["checks"].values()) < 1.e-4
    for row in a["scan"]:
        assert max(row["checks"].values()) < 5.e-8
        assert np.min(np.asarray(row["cross"])[:, 1]) > .0018
        assert np.max(np.asarray(row["rates"])[:, 1]) < -1.25
        assert row["ray_changes"][1] > 1 and abs(row["ray_changes"][2]) < 1.e-8
    f = result["formation"]
    assert f["retained_inventory"] < min(f["launch_floors"].values())
    assert .000160 < f["minimum_excess"] < .000161
    m = result["momentum"]["scan"][-1]
    # Coupled motion changes E. Holding the starting energy fixed or using
    # only the linear change of I^(3/4) would reverse the support diagnosis.
    assert -.02*m["total"][3] > 0 > m["total"][0]-.02*m["total"][3]
    assert m["inventory"][1] > 8 and abs(m["inventory_change"]) < 1e-8
    assert result["flux"]["charge_at_001"] < result["flux"]["normal"]["rest_charge"]


def test_window_and_relative_phase_bounds():
    # Time weights, varying energy, independent angular phases and unequal amplitudes.
    from fractions import Fraction as F
    t, L = F(1, 100), F(999985, 1000000)
    C = (1+(1-t*t)**(-2))/2
    floor = 1-F(3, 32)*1800/(6*(1408**2-30**2))
    assert floor > L and C*(1-8*t/1409)**3 < L**4 < C
    r = json.loads((entry.ROOT/entry.OUTPUT).read_bytes())["results"]
    ax = r["axes"]
    row = ax["scan"][-1]
    self_rate = np.array(row["rates"])[:, 1]
    cross = np.array(row["cross"])[:, 1]
    clock = np.arange(27)
    a, b = .01*np.sin(clock)**2, .01*np.cos(.87*clock)**2
    g = support_axes.growth(ax["linear_growth"], self_rate, cross, a[:, None], b[:, None])
    assert np.all(g >= np.array(ax["minimum_growth"])-1.e-15) and np.min(g) > 0
    exchanged = support_axes.growth(ax["linear_growth"], self_rate, cross, b[:, None], a[:, None])
    np.testing.assert_allclose(g-exchanged, (a*a-b*b)[:, None]*(self_rate-cross), atol=1.e-15)
    assert np.all((g-exchanged)*(a*a-b*b)[:, None] <= 0)
    weights = np.arange(1., 28.)
    mean_power = np.average((a*a+b*b)/2, weights=weights)
    for case in r["momentum"]["launch_test"]["launches"].values():
        assert case["resting_margin_upper"]+mean_power*r["momentum"]["launch_test"]["slope"] < 0
