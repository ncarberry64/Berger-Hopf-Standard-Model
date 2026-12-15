"""Independent symmetry, work, response and source-sharing checks."""
from fractions import Fraction as Q
import json
from pathlib import Path

import mpmath as mp
import pytest
import sympy as sp

from bhsm.systems import shared_higgs as hh

ROOT = Path(__file__).resolve().parents[1]


def test_exact_energy_work_and_charge_identity():
    # Compute the derivative of the full energy and generators symbolically
    # on arbitrary phase space, with p and volume both moving.
    a, b, pa, pb, x, y, z, p, w, m, k, h = sp.symbols("a b pa pb x y z p w m k h")
    s = (a, b, pa, pb, x, y, z)
    ds = hh.rhs(s, (m,), p, w, k)

    def dt(expr):
        return sp.expand(sum(expr.diff(v)*u for v, u in zip(s, ds))
                         + h*(3*w*expr.diff(w)-p*expr.diff(p)))

    energy = ((pa**2+pb**2)/(2*w)+w*k*(a*a+b*b-1)**2/4
              + 2*(m*a*x+m*b*y+p*z))
    assert dt(energy) == sp.expand(-h*(2*p*z+3*((pa**2+pb**2)/(2*w)-w*k*(a*a+b*b-1)**2/4)))
    assert dt(z+a*pb-b*pa) == dt(x*x+y*y+z*z) == 0
    # A fixed real background by itself cannot absorb this torque.
    assert dt(z) == sp.expand(2*m*(a*y-b*x))


def test_common_phase_and_family_exchange():
    masses = (Q(3), Q(5))
    state = (Q(1), Q(0), Q(1), Q(0), Q(3, 5), 0, Q(4, 5), 0, 1, 0)

    def rotated(v):
        a, b, pa, pb, x, y, z, l, j, r = v
        return (-b, a, -pb, pa, -y, x, z, -j, l, r)

    inputs = (masses, Q(3), Q(7), Q(2))
    assert hh.rhs(rotated(state), *inputs) == rotated(hh.rhs(state, *inputs))
    assert hh.observe(rotated(state), *inputs) == hh.observe(state, *inputs)
    permuted = state[:4]+state[7:]+state[4:7]
    assert hh.observe(permuted, masses[::-1], *inputs[1:]) == hh.observe(state, *inputs)
    assert hh.rhs(state, *inputs)[3] == -10


def test_independent_real_derivative_and_scalar_stiffness():
    path = {"u": ["", "0.1", "0.35", "0.85", ""],
            "log_radius": ["", "0", ".001", ".004", ""],
            "hidden": ["", ".003", ".05", "-.07", ""], "duration": ".002"}
    with mp.workdps(60):
        weights = [Q(1, 3), Q(1, 5)]
        h = mp.mpf("1e-15")
        values = [hh.solve(path, "hidden", weights, perturbation=t, subdivisions=8)
                  for t in (h, -h, 0)]
        tangent = hh._tangent(path, "hidden", weights, 8)
        for k in ("energy", "fractional_mass_shift", "scalar_angular_momentum",
                  "electric_current", "integrated_spatial_trace", "geometry_work"):
            assert abs((values[0][k]-values[1][k])/(2*h)-tangent[k][1]) < mp.mpf("1e-28")
        assert abs(values[2]["work_defect"]) < mp.mpf("1e-18")
        assert abs(values[2]["twice_total_T3"]) < mp.mpf("1e-18")
        changed = hh.solve(path, "hidden", weights, quartic=1, subdivisions=8)
        assert changed["fractional_mass_shift"] != values[2]["fractional_mass_shift"]
        assert changed["current_0"] != values[2]["current_0"]
        isolated = hh.solve(path, "hidden", weights[:1], subdivisions=8)
        assert isolated["current_0"] != values[2]["current_0"]
        with pytest.raises(ValueError):
            hh.solve(path, "hidden", weights, quartic=0)


def test_source_transfer_on_the_archive():
    report = json.loads((ROOT/"artifacts/systems/state_response.json").read_bytes())
    r = report["results"]
    y = list(map(Q, json.loads((ROOT/"artifacts/systems/baseline.json").read_bytes())
                 ["results"]["family"]["kernel"]["inputs"]["Y"]))
    for key, sign in (("hidden", 1), ("visible", -1)):
        row = r["shared_background"]["branches"][key]
        assert Q(row["fractional_mass_shift"][0]) < 0
        assert sign*Q(row["fractional_mass_shift"][1]) > 0
        assert sign == r["linear_background"]["directions"][key]["mixed_sign"]
        assert all(row["same_current_response_sign_as_frozen"])
        assert sign*Q(row["electric_current_minus_frozen"][1]) > 0
        for index in (0, 1):
            scaled = [Q(row[f"mass_shift_{i}"][index])/g for i, g in enumerate(y)]
            assert all(abs(s/scaled[0]-1) < Q("1e-11") for s in scaled)
        assert not r["shared_background"]["physical_prediction"]
