"""Compare the two Ward identities to independent metric and field variations."""
import json
from pathlib import Path

import mpmath as mp
import pytest
import sympy as sp

from bhsm.systems.normal_balance import audit, gauge_balance, launch, moments, profiles, saved_launch


ARTIFACTS = Path(__file__).resolve().parents[1]/"artifacts"/"systems"


def test_local_gauge_laws_from_the_proper_clock_hamiltonian():
    t, x = sp.symbols("t x")
    R, A, C, K, U, P, G = sp.symbols("R A C K U P G")
    z = K*A**2/C
    ell = 4*R**2*C**2/A**4
    energy = (P**2/z+z*(G**2+ell*U**2))/(2*R)
    # A manufactured solution with variable metric, coefficient, and source.
    r, a, c, k = 2+3*t, 2+t+x, 3-4*t-3*x, 5+7*t+11*x
    u = 3+2*t-x+3*t**2+x**2-3*t*x
    v, g = r*u.diff(t), u.diff(x)
    momentum = k*a**2*v/c
    values = {R:r, A:a, C:c, K:k, U:u, P:momentum, G:g}
    field_energy = energy.subs(values)
    # Canonical variations at fixed momentum, including both transverse axes.
    px, pt, pl = [(-q*energy.diff(q)).subs(values) for q in (R, A, C)]
    pt /= 2
    load = energy.diff(G).subs(values).diff(x)-energy.diff(U).subs(values)-momentum.diff(t)
    normal_momentum = -momentum*g
    time = (field_energy.diff(t)+(normal_momentum/r**2).diff(x)
            +px*r.diff(t)/r+2*pt*a.diff(t)/a+pl*c.diff(t)/c)
    normal = normal_momentum.diff(t)+px.diff(x)-2*pt*a.diff(x)/a-pl*c.diff(x)/c

    def at(q):
        return str(q.subs({t:0, x:0}))

    result = gauge_balance(at(r), at(z.subs(values)), at(ell.subs(values)),
                           [at(q) for q in (u, v, g, v.diff(x), g.diff(x))], at(load),
                           [at(q.diff(t)/q) for q in (r, a, c, k)],
                           [at(q.diff(x)/q) for q in (a, c, k)])
    expected = {"energy": field_energy, "P_t": pt, "P_l": pl, "P_x": px,
                "normal_momentum": normal_momentum, "time_divergence": time,
                "normal_divergence": normal, "received_power": -load*u.diff(t),
                "received_force": load*g,
                "coefficient_force": -energy.diff(K).subs(values)*k.diff(x),
                "coefficient_power": energy.diff(K).subs(values)*k.diff(t)}
    for key, value in expected.items():
        assert result[key] == sp.Rational(at(value)) != 0
    assert result["P_x"]+2*result["P_t"]+result["P_l"] == sp.Rational(at(momentum*v/r))


def test_null_front_has_no_profile_force():
    row = gauge_balance(2, 3, 4, (0, 1, -1, 0, 0), 0,
                        (2, 3, 4, 5), ("-2/5", "1/2", "-3/4"))
    assert row["lagrangian"] == row["coefficient_force"] == row["coefficient_power"] == 0
    assert row["energy"] == row["P_x"] == 2*row["energy_flux"] > 0


@pytest.mark.parametrize("key", ["P", "Q"])
def test_support_and_projection_integrals(key):
    with mp.workdps(45):
        k = 2/(mp.pi-2)
        end = mp.pi/2

        def weight(x):
            return k*(1-mp.sin(x)) if key == "P" else k*mp.cos(x)/(1+mp.sin(x))

        for x in (mp.mpf("0.125"), end/2, end-mp.mpf("1e-6")):
            data = profiles(x)
            assert abs(data[key]-weight(x)) < mp.mpf("1e-42")
            assert abs(data[key+"_tan"]-weight(x)*mp.tan(x)) < mp.mpf("1e-37")
            normal_x = mp.diff(lambda y: profiles(y)["I_"+key], x)
            assert abs(normal_x+data[key+"_tan"]) < mp.mpf("1e-39")
        assert profiles(end)["I_"+key] == profiles(end)[key] == 0
        coeff = moments()
        for name, factor in ((key, lambda x: 1), ("shape_"+key, lambda x: mp.cos(x)**2),
                             ("I_"+key, lambda x: x*mp.tan(x))):
            direct = mp.quad(lambda x: factor(x)*weight(x), [0, end])
            assert abs(coeff[name]-direct) < mp.mpf("1e-40")
        assert coeff["shape_"+key] < coeff[key]


def test_saved_launch_splits_scalar_and_dirac_without_evolving_the_state():
    initial = json.loads((ARTIFACTS/"coupled.json").read_text())["results"]["parent"]["responding"]["initial"]
    family = json.loads((ARTIFACTS/"baseline.json").read_text())["results"]["family"]["kernel"]
    tau_y = family["inputs"]["Y"][0]
    with mp.workdps(40):
        result = saved_launch(initial)
        r, h = map(mp.mpf, (initial["A"], initial["h"]))
        v0 = mp.sqrt(2)*mp.mpf("1.5")/(r*mp.mpf(tau_y))
        kinetic = mp.mpf(initial["state_3"])**2/(4*mp.pi**2*r**3*v0**2)
        assert abs(kinetic-mp.mpf(result["kinetic"])) < mp.mpf("1e-21")
        for key in ("P", "Q"):
            case = result[key]
            assert mp.mpf(case["integrated_normal_pressure"]) > 0
            rate = mp.mpf(case["additional_normal_work_rate"])
            assert abs(rate+h*mp.mpf(case["integrated_normal_pressure"])) < mp.mpf("1e-16")
        assert result["P"]["angular_trace"] == result["P"]["intrinsic_trace"]
        assert mp.mpf(result["Q"]["angular_trace"]) > mp.mpf(result["Q"]["intrinsic_trace"])
        assert abs(mp.mpf(result["Q"]["work_change_from_intrinsic"])+
                   mp.mpf("6.0121024455050861")) < mp.mpf("1e-15")
        with pytest.raises(ValueError):
            saved_launch({**initial, "state_3": "0"})


def test_zero_expansion_removes_the_extra_work_only():
    row = launch(1, 0, 0, "Q")
    assert row["integrated_normal_pressure"] > 0 and row["work_change_from_intrinsic"] == 0
    with pytest.raises(ValueError):
        profiles(-1)
    with pytest.raises(ValueError):
        launch(1, 0, 1, "other")


def test_control_is_deterministic_without_a_physical_lift_claim():
    data = audit()
    with mp.workdps(25):
        assert json.loads(json.dumps(data, allow_nan=False)) == audit()
    assert not any(data[k] for k in ("unsupported_scalar_lift_balanced",
                                     "static_normal_pressure_preserves_intrinsic_work",
                                     "physical_source_selected", "full_parent_solved"))
