"""Independent retarded tests, including continuity of the volume-weighted rate."""
from fractions import Fraction as Q
import json
from pathlib import Path

import mpmath as mp
import pytest

from bhsm.systems.radial_bounds import audit, bounds


def _inside(interval, value):
    low, high = map(mp.mpf, interval)
    assert low <= value <= high


@pytest.mark.parametrize("mass", ["0.0001", "3", "1200"])
def test_stepped_source_with_moving_preparation(mass):
    u = ["0", "0.17", "0.68", "1"]
    x = ["-0.01", "-0.009", "-0.005", "-0.004"]
    r = ["-0.001", "-0.0008", "0.003", "0.006"]
    report = bounds(".001", u, x, r)
    with mp.workdps(65):
        m, g, length = mp.mpf(mass), mp.mpf(".1"), mp.mpf(".001")
        curvature = (mp.mpf(".9")/length)**2
        width = [mp.mpf(b)-mp.mpf(a) for a, b in zip(u, u[1:])]

        def trial(eps):
            radii = [mp.exp(mp.mpf(t)+eps*mp.mpf(s)) for t, s in zip(x, r)]
            p = mp.mpf("1.5")/radii[0]
            e = mp.sqrt(m*m+p*p)
            state = mp.matrix([m/e, 0, p/e, 0, 0])
            for a, b, du in zip(radii, radii[1:], width):
                radius = mp.sqrt(a*b)
                p, v = mp.mpf("1.5")/radius, 2*mp.pi**2*radius**3
                flow = mp.matrix([[0, -2*p, 0, 0, 0], [2*p, 0, -2*m, 0, 0],
                                  [0, 2*m, 0, 0, 0], [0, 0, 0, 0, 1/v],
                                  [-2*g, 0, 0, -v*curvature, 0]])
                state = mp.expm(flow*(length*du))*state
            return state[3], state[4]/(2*mp.pi**2*radii[-1]**3), g*m/e/(2*mp.pi**2*radii[0]**3)

        h, rate, d = trial(0)
        step = mp.mpf("1e-19")
        mixed = (trial(step)[0]-trial(-step)[0])/(2*step)
        _inside(report["h_over_D_L_squared"], h/(d*length**2))
        _inside(report["h_rate_over_2_D_L"], rate/(2*d*length))
        _inside(report["mixed_over_D_L_squared"], mixed/(d*length**2))


def test_zero_curvature_constant_background():
    report = bounds(1, [0, 1], [0, 0], [0, 0], phase_cap=0)
    for key in ("h_over_D_L_squared", "h_rate_over_2_D_L"):
        assert list(map(Q, report[key])) == [-1, -1]
    assert report["mixed_sign"] == 0


def test_saved_mixed_signs_and_radius_controls():
    path = Path(__file__).resolve().parents[1]/"artifacts/systems/slice_path.json"
    data = json.loads(path.read_bytes())
    report = audit(data)
    for name, sign in (("hidden", 1), ("visible", -1)):
        row = report["directions"][name]
        assert row["mixed_sign"] == sign
        test = row["radial_insertion_only_on_test_leg"]
        assert test["positive_z_change_and_negative_energy_change"]
        assert Q(test["delta_z_over_m_beta_g_test_D_L_fourth_divided_by_three"][0]) > Q("0.71")
        assert Q(row["h_over_D_L_squared"][1]) < -Q("0.916")
        assert Q(row["h_rate_over_2_D_L"][1]) < -Q("0.833")
        assert all(sign*Q(end) > 0 for end in row["mixed_over_D_L_squared"])
    data["hidden"] = [str(-Q(a)) for a in data["hidden"]]
    assert audit(data)["directions"]["hidden"]["mixed_sign"] == -1


def test_independent_constant_symbol_return():
    # At M_H=0 the radial insertion scales as -t^2. The constant baseline
    # rotates its Y forcing around the initial positive axis at frequency 2E.
    report = bounds(".0001", [0, 1], [0, 0], [1, 1], phase_cap=0)
    test = report["radial_insertion_only_on_test_leg"]
    with mp.workdps(45):
        phase = mp.mpf(".0001")*mp.sqrt(1500**2+mp.mpf("1.5")**2)
        ratio = 6/phase*mp.quad(lambda s: mp.sin(2*phase*(1-s))*s*s, [0, 1])
        _inside(test["delta_z_over_m_beta_g_test_D_L_fourth_divided_by_three"], ratio)


def test_guard_short_phase_and_increasing_radius():
    with pytest.raises(ValueError):
        bounds(1, [0, 1], [0, 0], [1, 1], phase_cap="1.1")
    with pytest.raises(ValueError):
        bounds(1, [0, 1], [1, 0], [1, 1])
    with pytest.raises(ValueError):
        bounds(1, [0, 1], [0, "0.5"], [1, 1])
