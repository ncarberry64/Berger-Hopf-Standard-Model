"""Independent response, projection, history and identification checks."""
import json
from math import sqrt

import numpy as np
import pytest

from scripts import bhsm_encapsulation_response as run

flight, mass, stationary = run.flight, run.mass, run.stationary


@pytest.fixture(scope="module")
def inputs():
    return run.inputs()


@pytest.fixture(scope="module")
def archive():
    return json.loads((run.ROOT/run.OUTPUT).read_bytes())["results"]


def test_tangent_against_new_mass_solves(inputs):
    """The complete tangent includes Maxwell feedback, stress and the moving face."""
    electron, _, _, xs = inputs

    def snapshot(x):
        r = stationary.steady.model(electron, x)
        c, level = stationary.steady.solve(r)
        u, d = flight.rows(r.layer, c)
        src, a, b, strain = stationary.steady.inputs(r, c)
        pressure = r.stress.evaluate(c, strain)[0]
        return (level, 4*np.vdot(u, d).real, pressure, strain, src[2])

    x = xs["mu"]
    h = 1.e-4
    row = stationary.branch(electron, x, 7, 10)
    lo, hi = snapshot(x-h), snapshot(x+h)
    keys = ("frequency_slope", "curvature", "pressure_slope_norm",
            "strain_slope_norm", "angular_slope_norm")
    for name, a, b in zip(keys, lo, hi, strict=True):
        assert np.linalg.norm((b-a)/(2*h)) == pytest.approx(row[name], rel=3.e-6, abs=2.e-10)


def test_only_mixing_by_the_common_field_breaks_row_alignment():
    x = .3
    eye = np.eye(3)
    h = np.array([[6.5, .3, 0.], [.3, 8.5, .1], [0., .1, -7.5]])
    for strength in (0., .01):
        v = .2*eye + strength*np.fliplr(eye)
        op = np.block([[v+h, x*eye], [x*eye, v-h]])
        eigenvalues, modes = np.linalg.eigh(op)
        i = 3
        row = stationary.alignment(op, eigenvalues[i], modes[:, i], x)
        assert row["alignment"] >= row["alignment_floor"]-1.e-12
        if strength:
            assert row["alignment"] < .9999999
        else:
            assert row["mismatch"] < 1.e-12
    with pytest.raises(ValueError, match="row exchange"):
        stationary.split(op, x*1.01)


def test_schur_frequency_derivative_and_norm():
    # Off-axis noncommuting fields with a positive isolated retained eigenvalue.
    x = .8
    h = np.array([[6., .24], [.24, 9.]])
    v = np.array([[.04, .12], [.12, .3]])
    op = np.block([[v+h, x*np.eye(2)], [x*np.eye(2), v-h]])
    e, c = np.linalg.eigh(op)
    row = stationary.reduced(op, e[2], c[:, 2])

    def inverse(w):
        full = np.linalg.inv(w*np.eye(4)-op)
        return np.linalg.inv(full[::2, ::2])

    h = .001
    a, b = inverse(e[2]-h), inverse(e[2]+h)
    k = (b-a)/(2*h)
    assert max(np.linalg.eigvalsh(k))-1 == pytest.approx(row["kinetic_change"], abs=3.e-9)
    assert c[::2, 2]@k@c[::2, 2] == pytest.approx(1., abs=3.e-9)
    assert row["normalized"] != pytest.approx(row["unnormalized"])


def test_common_history_and_preparation_work(inputs, archive):
    electron, _, _, xs = inputs
    start = run.load("equilibrium_history")["cases"]["fine"]["restart"]
    for label, x in xs.items():
        layer = run.model(electron, x).layer
        trial = flight.prepare(layer, start, xs["e"])
        assert trial["trace"] is start["trace"] and trial["state"] is start["state"]
        assert start["model"]["mu"] == xs["e"] and trial["model"]["mu"] == x
        u, d = flight.rows(layer, np.array(start["state"]))
        jump = archive["flights"][label]["preparation_work"]
        assert jump == pytest.approx(4*(x-xs["e"])*np.vdot(u, d).real, abs=2.e-14)
    with pytest.raises(ValueError):
        flight.prepare(layer, start, 2*xs["e"])


def test_trajectory_exchange_has_opposite_sign_between_rows():
    u = np.array([1, 2j])/sqrt(10)
    d = np.array([1j, 2])/sqrt(10)
    x = .4
    def prob(t):
        return np.linalg.norm(np.cos(t*x)*u-1j*np.sin(t*x)*d)**2
    _, _, z = flight.summary(u, d)
    slope = (prob(.00001)-prob(-.00001))/.00002
    assert slope == pytest.approx(2*x*z.imag)
    assert 2*x*flight.summary(d, u)[-1].imag == pytest.approx(-slope)


def test_saved_restarter_inventory_and_energy(inputs, archive):
    electron, _, _, xs = inputs
    h = json.loads((run.ROOT/run.HISTORY).read_bytes())
    assert h["original_case"] == "e" and h["inputs_sha256_lf"] == run.INPUTS
    assert set(h["trials"]) == set(xs)
    for key, trial in h["trials"].items():
        assert trial["turns"] == 1154 and trial["model"]["cells"] == 384
        layer = run.model(electron, xs[key]).layer
        assert np.asarray(trial["trace"]).shape[0] == 385
        pt = flight.point(layer, trial)
        assert 0 < pt["alignment"] <= 1
        result = archive["flights"][key]
        assert result["checks"]["budget"] < 1.e-8
        assert result["checks"]["angular"] < 1.e-9
        assert all(r["mixing"] > 0 and r["minimum_contrast"] > .6 for r in result["flights"])
    checks = archive["checks"]
    assert checks["max_stationary_change"] < 1.e-8
    assert checks["matched_vs_fine"]["alignment"] < 2.e-6


def test_separate_internal_directions_and_archived_results(inputs, archive):
    _, op, eta, xs = inputs
    assert mass.geometry(run.load("baseline")["results"]["family"]["modes"]) == {
        "up": [0, -60, -80], "charged_lepton": [0, 0, 0], "down": [0, -24, 0]}
    c = mass.audit(op["family"], op["post_comparison"], eta, archive["stationary"],
                   archive["flights"])
    for label, diagonal in [("tree", 202.07291134), ("historical", 207.57029407)]:
        assert not c[label]["all_stationary_floors_compatible"]
        for key in ("normalized", "alignment"):
            r = c[label]["responses"][key]
            assert r["ratios"][2] == pytest.approx(diagonal, abs=1.e-7)
            assert abs(r["relative_mu_e_change"]) < 1.e-9
        assert all(any(abs(v) > .001 for v in row["relative_error"][:2])
                   for row in c[label]["responses"].values())
    assert c["q_squared_required"] < eta < c["j_squared_required"]
    assert c["tree"]["mismatch_lower_to_match"][0] > .26


def test_positive_channel_bound_and_universal_vertex_shape(inputs, archive):
    _, op, _, _ = inputs
    gram = run.load(run.POLE)
    result = mass.scalar_channels(op["family"], archive["stationary"], gram,
                                  op["post_comparison"])
    e, m = [float(op["family"][k]) for k in ("e_tau", "mu_tau")]
    v = np.array([[1., e], [1., m], [1., 1.]])
    k = np.zeros((2, 2))
    for weights in (np.ones(3), [archive["stationary"][i]["curvature"] for i in ("e", "mu", "tau")]):
        g = v.T@np.diag(weights)@v
        k += np.linalg.inv(g+np.diag([.03, .01]))
    assert -k[0, 1]/k[1, 1] < result["equal_trace_center"]
    assert v[0]@k@v[0] < v[2]@k@v[2]
    b = result["tree_center_required_at_least_one_leg"]
    assert b > .504 and result["returned_center"] < result["equal_trace_center"] < .354
    assert ((b-e)/(1-b))**2 == pytest.approx(e/float(op["post_comparison"]["e_tau"]))
    assert result["equal_light_weights_tau_weight_floor"] > 1.91
