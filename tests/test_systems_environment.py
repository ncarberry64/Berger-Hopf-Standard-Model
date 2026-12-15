from fractions import Fraction as Q
from itertools import product
import json

import pytest
import sympy as sp

from bhsm.systems.environment import _crosscheck, eps, field, jet, phi, readout, u
from scripts import bhsm_environment as study


@pytest.fixture(scope="module")
def results():
    report = study.audit(study.ROOT)
    assert study.encode(report) == (study.ROOT / study.OUTPUT).read_text(encoding="utf-8")
    assert not report["physical_prediction"] and not report["common_physical_state_selected"]
    return report["results"]


def test_checkpoint_integrity(tmp_path):
    for name in study.PINNED:
        dest = tmp_path/name
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_bytes((study.ROOT/name).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert study.audit(tmp_path)["checkpoint"].startswith("32c760d1")
    with (tmp_path/study.SOURCE).open("ab") as f:
        f.write(b" ")
    with pytest.raises(ValueError, match="checkpoint"):
        study.audit(tmp_path)


def test_constrained_elimination_with_moving_parent_and_coordinates():
    x, y, multiplier, z = sp.symbols("x y multiplier z")
    # Moving equality. Exact extremum x = (2*(eps+phi*u)+field)/(3+eps).
    target = eps+phi*u
    action = (5 + field + u + x*x*(1+eps)/2 + y*y - field*x
              + multiplier*(x+y-target))
    branch = jet(action, [x, y, multiplier])
    x_exact = (2*target+field)/(3+eps)
    exact = action.subs({x: x_exact, y: target-x_exact, multiplier: 0})
    scale = sp.Symbol("scale")
    keys = (eps, field, u, phi)
    direct = exact.subs({s: scale*s for s in keys}).series(scale, 0, 4).removeO().subs(scale, 1)
    assert sp.cancel(branch-direct) == 0
    # A nonsingular change mixing the source and a hidden variable.
    assert jet(action.subs(x, 2*z+eps*z+field), [z, y, multiplier]) == branch
    parent = jet(2 + z*z/2 - z*(eps+field+u*phi), [z])
    assert readout(branch-parent)["at_origin"]["rest"] == 3
    assert (readout(branch-parent)["environment_change"]["moment"]
            != readout(branch-2)["environment_change"]["moment"])


def test_reduced_controls_and_independent_pole(results):
    cases = results["joint"]["stationary_controls"]
    closed = cases["closed"]
    altered = cases["independent_contacts"]
    pole = results["pole_inertia"]["exact_control"]["isotropic_shell"]
    assert closed["environment_change"]["inertia"] == pole["inertia_change"][0][0]
    assert closed["environment_change"]["moment"] == pole["moment_change"]
    assert closed["field_and_environment_change"] == dict.fromkeys(("rest", "weight", "inertia"), "1")
    assert set(closed["closure_residuals_on_changes"].values()) == {"0"}
    assert all(Q(x) for x in altered["closure_residuals_on_changes"].values())
    assert altered["at_origin"] == closed["at_origin"]
    assert altered["environment_change"] == {
        "rest": "1", "inertia": "-1", "weight": "5", "moment": "2"}


def test_joint_work_support_and_magnetic_coefficients(results):
    joint = results["joint"]
    assert joint["common_reversal_shifts_for_complete_control"] == {
        "linear_in_field": "-1/8", "quadratic_in_field": "-1/64"}
    closed = joint["stationary_controls"]["closed"]
    for key in ("linear_in_field", "quadratic_in_field"):
        assert closed[key] == dict.fromkeys(("rest", "weight", "inertia"), "-1")
        for source in ("inertia", "weight"):
            mismatch = {**closed, key: {**closed[key], source: "-2"}}
            with pytest.raises(ValueError, match="inconsistent"):
                _crosscheck(mismatch, results["magnetic_binding"])


def test_reciprocal_and_lapse_independent_check():
    # Direct series of a non-unit kinetic coefficient, with mixed magnetic response.
    mass = 3 + 4*eps - field + 7*eps*field
    t = sp.Symbol("t")
    shell = (1+phi)*(mass+u/mass)
    expr = shell.subs({s: t*s for s in (eps, field, u, phi)})
    data = readout(expr.series(t, 0, 4).removeO().subs(t, 1))
    assert data["environment_change"] == {"rest": 4, "moment": -7, "inertia": 4, "weight": 4}
    assert data["field_and_environment_change"] == dict.fromkeys(("rest", "weight", "inertia"), 7)
    assert not any(data["closure_residuals_on_changes"].values())


def test_singular_or_nonstationary_controls():
    x = sp.Symbol("x")
    for form in [1+x**3, 1+x+x**2, x**2+0.5*field]:
        with pytest.raises(ValueError):
            jet(form, [x])
    with pytest.raises(ValueError):
        jet(1+u, [field])
    for form in [1-u, 1+u**2, -2+u]:
        with pytest.raises(ValueError):
            readout(form)


def test_all_weight_box_vertices_and_masking(results):
    saved = json.loads((study.ROOT/study.SOURCE).read_bytes())["results"]
    bounds = saved["lepton"]["log_ratio_weight_bounds"]
    result = results["joint"]["closed_transfer"]
    bound = Q(result["inverse_infinity_norm_upper"])
    assert 1 < bound < Q("1.09")
    for vertex in product(*bounds.values()):
        w = dict(zip(bounds, map(Q, vertex)))
        cols = []
        for k in range(2):
            t, v = (saved["mass_magnetic"][name][k] for name in ("d_t", "d_u"))
            # Arbitrary common shift. Reconstruct all three coefficient changes directly.
            h = {"mu": 11, "e": 11-t, "tau": 11-v}
            c = {i: sum(w[i+"_over_"+j]*(h[i]-h[j]) for j in h if i != j) for i in h}
            cols.append([c["mu"]-c[j] for j in ("e", "tau")])
            for i in range(2):
                lo, hi = map(Q, result["relative_C2_per_geometry"][i][k])
                assert lo <= cols[-1][i] <= hi
            # A free extra transverse term hides the contrast while h is unchanged.
            corrected = {i: c[i]+(c["tau"]-c[i]) for i in h}
            assert len(set(corrected.values())) == 1 and len(set(h.values())) > 1
        (a, c), (b, d) = cols
        det = a*d-b*c
        low, high = map(Q, result["determinant_geometry_to_relative_C2"])
        assert 0 < low <= det <= high
        for i, row in enumerate(((d, -b), (-c, a))):
            assert sum(abs(r) for r in row)/det <= bound
            for j, entry in enumerate(row):
                lo, hi = map(Q, result["geometry_per_relative_C2"][i][j])
                assert lo <= entry/det <= hi
