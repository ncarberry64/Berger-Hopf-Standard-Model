"""Check joint pressure, finite curl and mass comparisons on independent perturbations."""
from math import exp, hypot, pi

import pytest
from scipy.integrate import quad

from bhsm.systems import lepton_dilation as moving
from bhsm.systems import lepton_pressure as law
from scripts import bhsm_lepton_environment as driver


def data(name):
    import json
    path = driver.ROOT/"artifacts"/"systems"/(name+".json")
    return json.loads(path.read_bytes())


@pytest.mark.parametrize("d", [0., 1/(64*pi*pi), .45, 1.4])
def test_field_responds_in_both_derivatives(d):
    for x in (.005, .6, 3., 20.):
        w = law.mode(x, d)
        z = w["z"]
        assert z == pytest.approx((1.5-d*z)/hypot(1.5-d*z, x))
        assert w["scalar"]**2+4*z**2 == pytest.approx(4.)
        assert w["energy"]-x*w["scalar"] == pytest.approx(w["load"])
        h = 3.e-5
        lo, hi = (law.mode(x*exp(t), d) for t in (-h, h))
        assert (hi["energy"]-lo["energy"])/(2*h) == pytest.approx(x*w["scalar"], abs=2.e-8)
        assert (lo["load"]-hi["load"])/(2*h) == pytest.approx(w["h"], abs=1.e-9)


@pytest.mark.parametrize("d", [0., 1/(64*pi*pi), .8])
@pytest.mark.parametrize("outside,supply", [(0., 0.), (3., 4.)])
def test_readjusted_pressure_and_subtractions(d, outside, supply):
    def at(m):
        return law.solve(m, d, tension=.25, outside=outside, supply=supply)
    base = at(0.)["work"]
    for m in (.1, 1., 55.):
        state = at(m)
        r = state["r"]
        eps = 1.e-5
        lo, hi = (at(m*exp(t)) for t in (-eps, eps))
        assert -.25 < state["log_R_log_m"] < 0
        assert (hi["r"]-lo["r"])/(2*eps*r) == pytest.approx(state["log_R_log_m"], abs=1.e-8)
        assert (hi["work"]-lo["work"])/(2*eps*m) == pytest.approx(state["scalar"], abs=1.e-7)
        assert m*state["scalar"] < state["work"]
        assert m*state["scalar"] > state["work"]-base
        assert hi["inside"] > lo["inside"] > hi["inside"]*exp(-2*eps)
        assert lo["curl_pair"] > hi["curl_pair"] > lo["curl_pair"]*exp(-2*eps)
        integrated = quad(lambda t: at(t)["scalar"], 0., m)[0]
        assert integrated == pytest.approx(state["work"]-base, abs=1.e-9)
        assert integrated == pytest.approx(law.excess(state, at(0.), d, .25, outside), rel=1.e-10)


def test_occupied_subtraction_even_at_small_mass():
    d = 1/(64*pi*pi)
    r0 = law.solve(0., d)
    m = 1.e-10
    assert law.excess(law.solve(m, d), r0, d)/m**2 == pytest.approx(r0["r"]/(law.K-d))


def test_massless_reference_necessary_condition_and_rejection():
    d = 1/(64*pi*pi)
    state = law.solve(0., d)
    # Numerical check at a large mass, independent of any reference pole data.
    def f(m):
        return (law.solve(m, d)["work"]-state["work"])/(2*m)
    e, mu, tau = 3., 90., 450.
    check = law.occupied_reference_bound(mu/e, f(mu)/f(e), d)
    assert f(tau)/f(mu) <= check["upper_tau_mu_lift"]
    muon = data("operation_muon_family_pauli_20261215")
    match = law.compare(muon, data("knot_response"), d)
    assert match["occupied_reference"]["upper_tau_mu_lift"] < 1.0041 < 1.0102 < match["lift_tau_mu"]
    assert match["conditional_C_e_over_load_floor"] > 8.83e6
    assert not match["comparison_used_for_selection"]


def test_reduced_model_rejects_wrong_branch():
    for args in ((1., 1.5), (-1., 0.)):
        with pytest.raises(ValueError):
            law.mode(*args)
    with pytest.raises(ValueError):
        law.solve(1., 0., beta=-1)


def test_stationary_dilation_by_energy_only():
    """No use of the force or moment to difference the reduced work."""
    e = data("electron")
    m = .06007447093261
    result = moving.branch(e, m, 12, False)
    def work(field):
        r, values = moving.equilibrium(e, m, 12, field, False)
        return (values["energy"]+1)/r+4*pi*r*r*(1+r/3)
    step = .006
    w0, plus, minus = work(0.), work(step), work(-step)
    assert (minus-plus)/(2*step) == pytest.approx(result["moment"], abs=5.e-8)
    assert (2*w0-plus-minus)/step**2 == pytest.approx(result["d_moment_d_B_moving"], abs=1.e-8)
    assert result["radial_functional_at_400"] == pytest.approx(1.)


def test_common_renewal_separates_the_two_readouts():
    e = data("electron")
    f = data("operation_muon_family_pauli_20261215")["family"]
    rows = [moving.branch(e, float(f[k]), 12, True) for k in ("e_tau", "mu_tau")]
    a, b = rows
    for row in rows:
        assert row["spectral_abscissa"] < 0
        assert row["radial_functional_at_400"] < .003
        assert row["force_derivative"] < row["force_ceiling"] < row["sign_threshold"]
        assert row["d_moment_d_B_fixed"] < 0 < row["d_moment_d_B_moving"]
    assert b["d_current_d_B_moving"]/a["d_current_d_B_moving"] > 4.e4
    assert .999 < b["d_moment_d_B_moving"]/a["d_moment_d_B_moving"] < 1


def test_replay_and_claim_boundaries(tmp_path):
    result = driver.audit()
    assert driver.encode(result) == (driver.ROOT/driver.OUTPUT).read_bytes().replace(b"\r\n", b"\n")
    assert not any(result[k] for k in ("physical_prediction", "encapsulation_proved",
        "physical_muon_lifetime", "physical_anomaly", "FULL_BHSM_COMPLETE"))
    for section in result["results"].values():
        assert section["physical_prediction"] is False
    test_file = tmp_path/"artifacts"/"systems"/"electron.json"
    test_file.parent.mkdir(parents=True)
    test_file.write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed input"):
        driver.audit(tmp_path)
