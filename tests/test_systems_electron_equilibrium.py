"""Checks of the fixed-cap electron calculation against independent variations."""
from dataclasses import replace
import json
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems import coupled, distributed_fields, electron_equilibrium as eq

ROOT = Path(__file__).resolve().parents[1]/"artifacts/systems"


@pytest.fixture(autouse=True)
def precision():
    with mp.workdps(52):
        yield


@pytest.fixture(scope="module")
def model():
    def load(name):
        return json.loads((ROOT/f"{name}.json").read_bytes())

    with mp.workdps(52):
        p = coupled.parameters(load("slice_path"), load("baseline")["results"]["family"]["kernel"])
        initial = load("coupled")["results"]["parent"]["responding"]["initial"]
        report = eq.audit(p, initial, load("distribution"))
        zeta, rows = eq.grid(60)
        factor = sum(dx*b*(4*f*f/lam-1) for dx, _, _, f, lam, _, b in rows)
        radial = eq.radial(rows, list(range(1, 10)))
        result = eq.equilibrium(p, radial, factor)
        return p, initial, report, zeta, rows, radial, result


def test_even_subspace_agrees_with_distributed_action(model):
    *_, zeta, rows, _, _ = model
    basis = distributed_fields.Basis(4, carried=True, reciprocal=True)
    beta, _, _, _, stiffness, _ = basis.coefficients(mp.mpf(0))[4:]
    coeff = mp.lu_solve(mp.matrix(stiffness), mp.matrix(beta))
    data = eq.radial(rows, [2, 4, 6, 8])
    assert abs(basis.g[0]-zeta) < mp.mpf("1e-36")
    assert mp.norm(mp.matrix(data["coefficients"])-coeff, mp.inf) < mp.mpf("1e-32")
    assert abs(mp.fdot(coeff, beta)-data["gain"]) < mp.mpf("1e-35")
    assert data["linear_tip"] == 0
    for bad in ([], [0], [1, 1], [True]):
        with pytest.raises(ValueError, match="positive distinct"):
            eq.radial(rows, bad)


def test_saved_launch_removes_other_families_and_rebalances_charge(model):
    p, initial, report, *_ = model
    launch = {k: mp.mpf(v) for k, v in report["saved_preparation"].items()}
    r = p.radius
    m = p.masses[-1]
    e = mp.sqrt(m*m+(mp.mpf("1.5")/r)**2)
    z = mp.mpf("1.5")/(r*e)
    single = coupled.matter(r, r, 0, 0, (1, 0, 0, -z, m/e, 0, z), replace(p, masses=(m,)))
    assert abs(single["matter"]-launch["electron_energy"]) < mp.mpf("1e-15")
    assert abs(2*single["Pt"]+single["Pl"]-launch["electron_trace"]) < mp.mpf("1e-15")
    total = sum(launch[f"{name}_alone"] for name in ("tau", "mu", "electron"))
    assert total < launch["all_three_saved"]
    assert abs(total+launch["shared_cross_terms"]-launch["all_three_saved"]) < mp.mpf("1e-15")
    factor = mp.mpf(report["moment_per_trace"])
    with pytest.raises(ValueError, match="unexpected launch"):
        eq.launch(p, dict(initial, state_3=-z), launch["all_three_saved"], factor)


def test_charge_constrained_stationarity_and_saddle(model):
    p, *_, data, result = model
    r, m = p.radius, p.masses[-1]
    W = 2*mp.pi**2*r**3*p.v0**2

    def energy(a, x, w, b, phase, pr):
        z = mp.sqrt(1-x*x)
        # Eliminate the scalar angular momentum by the neutral charge constraint.
        pair = 2*m*a*x*mp.cos(phase)+z*(3+(w+3*b)/2)/r
        scalar = (pr**2+z**2/a**2)/(2*W)+W*p.v0**2*(a*a-1)**2/32
        gradient = W*a*a*(w-b)**2/(8*r*r)
        caps = (8*mp.pi**2*w*w+40*mp.pi**2*b*b/3)/(2*data["gain"])
        return pair+scalar+gradient+caps

    point = (1+result["scalar_shift"], result["electron_x"], result["projected_weak"],
             result["projected_hypercharge"], 0, 0)
    tol = mp.mpf("1e-31")
    assert abs(energy(*point)-result["matter_energy"]-result["cap_field_energy"]) < tol
    for i in range(6):
        derivative = mp.diff(energy, point, tuple(int(j == i) for j in range(6)))
        assert abs(derivative) < tol
    phase = mp.diff(energy, point, (0, 0, 0, 0, 2, 0))
    momentum = mp.diff(energy, point, (0, 0, 0, 0, 0, 2))
    assert phase < 0 < momentum
    assert abs(phase-result["phase_energy_curvature"]) < tol
    assert abs(momentum-result["scalar_momentum_curvature"]) < tol


def test_rotated_state_obeys_unreduced_matter_equations(model):
    p, *_, result = model
    a, x, z = 1+result["scalar_shift"], result["electron_x"], result["electron_z"]
    w, b = result["projected_weak"], result["projected_hypercharge"]
    c, s = mp.cos(mp.pi/5), mp.sin(mp.pi/5)
    state = (a*c, a*s, z*s/a, -z*c/a, x*c, x*s, z)
    tangent = (-a*s, a*c, z*c/a, z*s/a, -x*s, x*c, 0)
    item = coupled.matter(p.radius, p.radius, w, b, state, replace(p, masses=p.masses[-1:]))
    tol = mp.mpf("1e-31")
    assert max(abs(u-result["rotation_rate"]*v)
               for u, v in zip(item["du"], tangent, strict=True)) < tol
    assert abs(item["twice_total_T3"])+abs(item["axial_momentum"]) < tol
    assert abs(item["matter"]-result["matter_energy"]) < tol
    assert abs(2*item["Pt"]+item["Pl"]-result["pressure_trace"]) < tol


def test_moments_from_normalized_variations(model):
    _, _, report, _, rows, data, _ = model
    samples = []
    for dx, c, s, f, *_ in rows:
        v = mp.polyval([*reversed(data["coefficients"]), 0], c, derivative=True)
        samples.append((dx*c, c, f, v[0], (s*v[1])**2+4*(v[0]/c)**2))

    def vary(t):
        # F -> t F extracts the moment at t=1. This is a formal derivative
        # of the integrals, not a new admissible endpoint label.
        norm = reciprocal = projection = field = 0
        for weight, c, f, v, density in samples:
            lam = 1-t*t*f*f
            norm += weight*c*lam**2
            reciprocal += weight*lam**2
            projection += weight*lam**2*v
            field += weight*lam*density/2
        return mp.log(reciprocal/norm), projection/reciprocal, field

    assert abs(mp.diff(lambda t: vary(t)[0], 1)+mp.mpf(report["moment_per_trace"])) < mp.mpf("1e-16")
    assert abs(mp.diff(lambda t: vary(t)[1], 1)-data["material_per_gamma"]) < mp.mpf("1e-31")
    assert abs(mp.diff(lambda t: vary(t)[2], 1)+data["field_per_gamma"]) < mp.mpf("1e-31")


def test_held_zero_needs_an_external_force_and_a_field_moment(model):
    _, _, report, _, rows, *_ = model
    held = {k: mp.mpf(v) for k, v in report["externally_held_zero"].items()}
    t = held["projected_common_connection"]
    assert t == -mp.mpf("1.5") and held["intrinsic_current"] == 0
    assert abs(held["common_holding_force_magnitude"]*abs(t)
               -2*held["least_cap_energy"]) < mp.mpf("1e-12")

    # Independently minimize the field moment (weight F^2) at that reading.
    # The energy-minimizing profile need not minimize this different form.
    n = report["radial_comparison"][-1]["dimension"]
    rhs = mp.matrix(n, 1)
    form = mp.matrix(n)
    for dx, c, s, f, _, _, beta in rows:
        v = mp.matrix([c**j for j in range(1, n+1)])
        dv = mp.matrix([-s*j*c**(j-1) for j in range(1, n+1)])
        rhs += dx*beta*v
        form += dx*f*f*(c*dv*dv.T+4*v*v.T/c)
    compliance = mp.fdot(rhs, mp.lu_solve(form, rhs))
    optimum = 48*mp.pi**2/compliance
    assert held["universal_static_field_lower_bound"] < held["stronger_estimated_field_bound"]
    assert held["stronger_estimated_field_bound"] < optimum < held["field_moment_at_least_energy"]
    assert held["universal_static_field_lower_bound"]+held["material_moment"] > 0


def test_radial_convergence_does_not_resolve_pole_or_gravity(model):
    report = model[2]
    runs = report["radial_comparison"]
    gains = [mp.mpf(row["gain"]) for row in runs]
    # Gains round to the same 17 digits before the defect stops falling.
    assert gains[0] < gains[-1] and all(a <= b for a, b in zip(gains, gains[1:]))
    defects = [mp.mpf(row["gain_defect_estimate"]) for row in runs]
    assert all(a > b > 0 for a, b in zip(defects, defects[1:]))
    assert defects[-1] < mp.mpf("1e-15")
    assert mp.mpf(runs[-1]["linear_tip"]) > 0
    result = report["static_relative_equilibrium"]
    parts = [mp.mpf(result[key]) for key in ("intrinsic_moment", "material_feedback_moment",
                                              "field_moment")]
    assert min(parts) > 0
    assert abs(sum(parts)+mp.mpf(result["required_other_moment"])) < mp.mpf("1e-15")
    assert report["fixed_material_and_round_geometry"]
    assert not any(report[key] for key in ("smooth_cartesian_tip", "constrained_energy_minimum",
                                           "bounded_incremental_pole_stress", "gravity_solved"))
