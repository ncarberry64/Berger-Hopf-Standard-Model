"""Compare exact interval estimates with independent two-spinor exponentials."""
import json
from fractions import Fraction as Q
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems.slice_bounds import audit, bounds


def _between(pair, y):
    lo, hi = map(mp.mpf, pair)
    assert lo <= y <= hi


@pytest.mark.parametrize("ratio", ["1e-5", "1", "100", "1000"])
def test_moving_state_and_fixed_leg_insertion(ratio):
    times = ["0.1", "0.2", "0.61", "0.88"]
    logs = ["-.011", "-.009", ".003", ".006"]
    change = ["-.03", ".05", "-.01", ".06"]
    duration = ".0002"
    report = bounds(duration, times, logs, change)
    with mp.workdps(75):
        u, x, r = (list(map(mp.mpf, a)) for a in (times, logs, change))
        p0 = mp.mpf("1.5")*mp.exp(-x[0])
        m = mp.mpf(ratio)*p0
        e0 = mp.sqrt(m*m+p0*p0)
        a, b = m/e0, p0/e0

        def positive(p):
            theta = mp.atan(m/p)/2
            return mp.matrix([mp.cos(theta), mp.sin(theta)])

        def trial(h):
            radii = [mp.exp(t+h*d) for t, d in zip(x, r)]
            p = [mp.mpf("1.5")/radius for radius in radii]
            evolution = mp.eye(2)
            for j in range(len(p)-1):
                mid = mp.sqrt(p[j]*p[j+1])
                symbol = mp.matrix([[mid, m], [m, -mid]])
                dt = mp.mpf(duration)*(u[j+1]-u[j])
                evolution = mp.expm(-mp.j*dt*symbol)*evolution
            fixed = evolution*positive(p0)
            moving = evolution*positive(p[0])
            z = abs(moving[0])**2-abs(moving[1])**2
            sx = 2*mp.re(moving[0].conjugate()*moving[1])
            fresh = p[-1]/mp.sqrt(m*m+p[-1]*p[-1])
            return fixed, (z, fresh, m*sx+p[-1]*z, p[-1]*z, z/radii[-1]**3)

        h = mp.mpf("1e-22")
        base, _ = trial(0)
        plus, out_p = trial(h)
        minus, out_m = trial(-h)
        k = mp.re(mp.j*(base.H*(plus-minus))[0]/(2*h))
        dz, new, de, ds, density = [(l-r)/(2*h) for l, r in zip(out_p, out_m)]
        cap = "100" if mp.mpf(ratio) <= 100 else "1000"
        row = report["mass_over_initial_momentum_max"][cap]
        _between(report["K_over_initial_beta"], k/b)
        fixed_z = lambda q: abs(q[0])**2-abs(q[1])**2
        _between(row["fixed_input_delta_z_over_4m_alpha"],
                 (fixed_z(plus)-fixed_z(minus))/(8*h*m*a))
        _between(report["fresh_delta_z_over_beta_alpha_squared"], new/(b*a*a))
        _between(row["carried_delta_z_over_beta_alpha_squared"], dz/(b*a*a))
        _between(row["delta_energy_over_initial_p_beta"], de/(p0*b))
        _between(row["delta_pz_over_initial_p_beta"], ds/(p0*b))
        _between(row["delta_z_per_volume_times_final_volume_over_initial_beta"],
                 density*mp.exp(3*x[-1])/b)


def test_printed_slice_bounds_and_domain():
    data = Path(__file__).resolve().parents[1]/"artifacts/systems/slice_path.json"
    path = json.loads(data.read_bytes())
    report = audit(path)
    assert report["interior_nodes_inclusive"] == [1, 369]
    for key, sign in (("hidden", -1), ("visible", 1)):
        result = report["directions"][key]
        assert result["K_sign_for_all_positive_masses"] == result["fresh_sign"] == sign
        case = result["mass_over_initial_momentum_max"]["1000"]
        assert case["fixed_input_sign"] == sign
        assert case["carried_sign"] == 1
        assert case["opposite_to_fresh"] == (key == "hidden")
        assert Q(case["fractional_drift_upper"]) < Q("0.25")
        for metric in ("delta_energy_over_initial_p_beta", "delta_pz_over_initial_p_beta",
                       "delta_z_per_volume_times_final_volume_over_initial_beta"):
            assert all(sign*Q(end) > 0 for end in case[metric])
    path["log_radius"][0] = path["log_radius"][-1] = "unused"
    assert audit(path) == report
    path["u"].pop()
    with pytest.raises(ValueError):
        audit(path)


def test_signs_allow_different_monotone_interpolations():
    path = json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems/slice_path.json").read_bytes())
    report = audit(path)
    envelope = report["interpolation_test"]["directions"]
    for key, sign in (("hidden", -1), ("visible", 1)):
        entry = envelope[key]
        assert entry["K_sign_for_all_positive_masses"] == sign
        case = entry["mass_over_initial_momentum_max"]["1000"]
        assert case["fixed_input_sign"] == sign
        assert case["carried_sign"] == 1 and case["opposite_to_fresh"] == (key == "hidden")
        for field in ("delta_energy_over_initial_p_beta", "delta_pz_over_initial_p_beta",
                      "delta_z_per_volume_times_final_volume_over_initial_beta"):
            assert all(sign*Q(t) > 0 for t in case[field])
        # Radius moves early, tangent moves late. Refine each interval at its center.
        refined = {}
        for name, weight in (("u", Q(1, 2)), ("log_radius", Q(4, 5)), (key, Q(1, 7))):
            values = list(map(Q, path[name][1:-1]))
            samples = []
            for a, b in zip(values, values[1:]):
                samples.extend((a, a+weight*(b-a)))
            refined[name] = samples + [values[-1]]
        trial = bounds(path["duration"], refined["u"], refined["log_radius"], refined[key])
        for field in ("integral_delta_p", "integral_remaining_time_delta_p"):
            lo, hi = map(Q, entry[field])
            assert all(lo <= Q(x) <= hi for x in trial[field])


def test_failed_sign_and_zero_input_remain_unresolved():
    flat = bounds(1, [0, 1], [0, 0], [0, 0])
    assert flat["K_sign_for_all_positive_masses"] == flat["fresh_sign"] == 0
    assert flat["mass_over_initial_momentum_max"]["100"]["fractional_drift_upper"] is None
    long = bounds(1, [0, 1], [0, 0], [1, -1])
    case = long["mass_over_initial_momentum_max"]["100"]
    assert case["carried_sign"] == 0 and not case["opposite_to_fresh"]


def test_reject_unsupported_domains():
    for u, x in (([0, 0], [0, 1]), ([0, 1], [1, 0]), ([0, 1], [0, 2])):
        with pytest.raises(ValueError):
            bounds(1, u, x, [1, 1])
    with pytest.raises(ValueError):
        bounds(1, [0, 1], [0, 0], [1, 1], caps=[0])
