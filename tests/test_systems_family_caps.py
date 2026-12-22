"""Independent field, rotating frame and unsplit Hessian checks for both heavy rows."""
import json
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems import coupled, electron_stability, family_caps


@pytest.fixture(scope="module")
def caps():
    folder = Path(__file__).resolve().parents[1]/"artifacts/systems"
    records = [json.loads((folder/(name+".json")).read_bytes())
               for name in ("electron", "bubble", "coupled")]
    with mp.workdps(54):
        result = family_caps.audit(*records)
        # Independent archived Gauss quadrature, instead of the new endpoint moments.
        yield records, result, electron_stability.matrices(16)


def test_source_and_field_forms(caps):
    records, result, original = caps
    ratio = mp.mpf(records[0]["results"]["electron"]["zeta"])
    K, M, f = family_caps.matrices(16, ratio)
    for test, archived in zip((K, M, f), original, strict=True):
        assert mp.norm(test-archived) < mp.mpf("1e-15")
    lam = lambda x: 1-((2*x+mp.sin(2*x))/mp.pi)**2
    n = mp.quad(lambda x: lam(x)**3*mp.cos(x), [0, mp.pi/2])
    ell = mp.quad(lambda x: lam(x)*mp.cos(x)**5, [0, mp.pi/2])
    expected = 1048576*(17552925952-1758511755*mp.pi**2)/(573597399375*mp.pi**6)
    assert abs(n-expected) < mp.mpf("1e-50")
    assert mp.almosteq(ell, 692224/(165375*mp.pi**2))
    actual = mp.quad(lambda x: lam(x)**mp.mpf("1.5")*mp.cos(x)**mp.mpf("3.5"),
                     [0, mp.pi/2])
    lower = ell**3/(35*mp.pi/256)
    loss = mp.mpf(result["continuum_bounds"]["projection_sine_squared_ceiling"])
    assert actual**2 > lower > (1-loss)*n*5*mp.pi/32


@pytest.mark.parametrize("family, index", [("tau", 0), ("mu", 1)])
def test_cartesian_rotation_pressure_and_unsplit_pencil(caps, family, index):
    records, result, (K, M, f) = caps
    saved = records[0]["results"]["electron"]
    family_input = records[0]["results"]["families"]["slots"][index]
    local = records[2]["results"]["local"]
    r = mp.mpf(local["branches"]["empty"]["initial"]["A"])
    R = r*mp.mpf(saved["zeta"])
    v = mp.mpf(local["v0"])
    mass = v*mp.mpf(family_input["kernel_Y_12_significant_digits"])/mp.sqrt(2)
    p = coupled.Parameters(r, 0, v, (mass,), (6, 10), 8)
    row = result["separate_families"][family]
    state = {k: mp.mpf(x) for k, x in row["stationary"].items()}
    x, z, a = state["x"], state["z"], 1+state["scalar_shift"]
    w, b = state["projected_weak"], state["projected_hypercharge"]
    u = (a, 0, 0, -z/a, x, 0, z)
    item = coupled.matter(r, r, w, b, u, p)
    target = (0, a, z/a, 0, 0, x, 0)
    assert max(abs(i-state["rotation_rate"]*j)
               for i, j in zip(item["du"], target, strict=True)) < mp.mpf("1e-13")
    assert abs(item["twice_total_T3"])+abs(item["axial_momentum"]) < mp.mpf("1e-40")
    assert abs(item["electric_current"]-state["electric_current"]) < mp.mpf("1e-14")
    trace = 2*item["Pt"]+item["Pl"]
    assert abs(trace-state["pressure_trace"]) < mp.mpf("1e-13")
    coeff = (8*mp.pi**2, 40*mp.pi**2/3)
    ref = saved["radial_comparison"][-1]
    gamma = sum(d*d/c for d, c in zip(item["sources"], coeff, strict=True))
    total = mp.mpf(saved["moment_per_trace"])*trace+gamma*(
        mp.mpf(ref["material_per_gamma"])+mp.mpf(ref["field_per_gamma"]))
    assert abs(total+state["required_other_moment"]) < mp.mpf("1e-13")

    # Differentiate the unrotated weak and hypercharge axes. Eliminate only
    # their radial shapes, keeping two independent measurements at the source.
    def energy(z, a, w, b):
        u = (a, 0, 0, -z/a, mp.sqrt(1-z*z), 0, z)
        return coupled.matter(r, r, w, b, u, p)["matter"]

    def gradient(*args):
        eye = mp.eye(4)
        return mp.matrix([mp.diff(energy, args, tuple(int(d) for d in eye[i, :]))
                          for i in range(4)])

    hessian = mp.jacobian(gradient, (z, a, w, b))
    A = 2*mass*a*x
    W = 2*mp.pi**2*r**3*v**2
    for key in ("propagating_gauge", "instantaneous_gauge"):
        lam = mp.mpf(row[key]["squared_conformal_frequency"])
        ref_lam = lam if key == "propagating_gauge" else 0
        gain = mp.fdot(f, mp.lu_solve(K-ref_lam*M, f))
        assert abs(gain-mp.mpf(row[key]["radial_gain"])) < mp.mpf("1e-13")
        pencil = hessian+mp.diag([lam/(A*R**2), -lam*W/R**2, coeff[0]/gain, coeff[1]/gain])
        response = mp.lu_solve(pencil[1:, 1:], -pencil[1:, 0])
        residual = A*R**2*(pencil[0, 0]+mp.fdot(pencil[0, 1:], response))
        assert abs(residual) < mp.mpf("1e-10")


def test_archive_reuse_signs_and_limits(caps):
    (electron, bubble, _), result, _ = caps
    rows = result["separate_families"]
    assert rows["e"]["propagating_gauge"] == bubble["results"]["internal"]["propagating_gauge"]
    old = electron["results"]["electron"]["static_relative_equilibrium"]
    assert rows["e"]["stationary"]["scalar_shift"] == old["scalar_shift"]
    assert [mp.sign(mp.mpf(rows[f]["stationary"]["scalar_shift"]))
            for f in ("e", "mu", "tau")] == [1, -1, -1]
    for row in rows.values():
        assert mp.mpf(row["propagating_gauge"]["shift"]) < 0 < mp.mpf(row["instantaneous_gauge"]["shift"])
        assert mp.mpf(row["stationary"]["required_other_moment"]) < 0
    assert result["bounded_reduced_linear_evolution"]
    assert not any(result[k] for k in ("simultaneous_occupations_included",
                                       "nonlinear_stability_established", "shape_dynamics_included",
                                       "pole_obstruction_removed", "physical_prediction"))


def test_inconsistent_archive_is_rejected(caps):
    (electron, bubble, coupled_record), _, _ = caps
    changed = json.loads(json.dumps(electron))
    changed["results"]["electron"]["radial_comparison"][-1]["gain"] = "0.37"
    with pytest.raises(ValueError, match="archived radial gain"):
        family_caps.audit(changed, bubble, coupled_record)
    changed["results"]["families"]["slots"].reverse()
    with pytest.raises(ValueError, match="cap archive"):
        family_caps.audit(changed, bubble, coupled_record)
