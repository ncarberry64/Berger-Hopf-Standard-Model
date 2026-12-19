"""Synthetic moving-pole contractions and a separate saved-input audit."""

from dataclasses import replace
from fractions import Fraction as Q
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

from bhsm.interface.charged_lepton_pole_observable import ChargedLeptonPoleInput, FAMILY_ROLES
from bhsm.interface.universal_dressed_pole import solve_dressed_pole
from bhsm.systems.lepton_response import PoleProbe, audit, project


def probes():
    out = []
    for j, role in enumerate(FAMILY_ROLES):
        mass = 3-j
        z0 = mass**2 - 0.1j*mass
        k = np.diag([1.0, 0.0])
        pole = solve_dressed_pole(
            lambda z: np.diag([z-z0, 1]), lambda _: k, z0, np.array([1, 0]),
            action_version="synthetic", background_id="example",
            provenance=("analytic control", role), complete_self_energy_ledger=True,
            gate7_closed=True)
        record = ChargedLeptonPoleInput(role, pole, "trial", "same-unit")
        out.append(PoleProbe(
            record, "vacuum", "E", "test", "one-direction", "1",
            np.diag([0., 1.]), k, np.array([[-2*j*mass**2+0.1j, 2], [3, 0]]),
            4*k, k, 4*k, np.array([[5, 6], [7, 8]]), 9*k))
    return out


def read(items):
    return project(items, covariance=np.zeros((3, 3)))


def test_direct_moving_pencil_including_both_legs_and_residue():
    output = read(probes()[::-1])
    assert output["relative"] == pytest.approx([-1, 1])
    # D=U diag((1+4h)(z-z(h)),1) V for triangular shears with
    # U12=2h and V21=3h. Exact left and right rows at the moving pole follow.
    for j, actual in enumerate(output["dispersive_soft_change"]):
        def moment(h):
            m = (3-j)*np.sqrt(1+2*j*h)
            vertex = np.array([[5+9*h, 6], [7, 8]])
            return 2*m*(np.array([1, -2*h]) @ vertex @ [1, -3*h])/(1+4*h)
        step = 1e-6
        assert actual == pytest.approx((moment(step)-moment(-step))/(2*step), abs=2e-7)


def test_common_scale_and_independent_transverse_direction():
    original = probes()
    moved = []
    for p in original:
        # Pure change of mass unit. T has inverse mass units.
        moved.append(replace(p, fixed_symbol_change=-2*p.record.pole.spectral_parameter*p.kinetic,
                             charge_change=0*p.kinetic, kinetic_change=0*p.kinetic,
                             transverse_change=-p.transverse))
    assert read(moved)["relative"] == [0, 0]
    assert read(moved)["dispersive_soft_change"] == [0, 0, 0]
    moved[1] = replace(moved[1], transverse_change=-moved[1].transverse + moved[1].charge)
    assert read(moved)["relative"] == [0, 0]
    assert read(moved)["dispersive_soft_change"] == [0, 4, 0]


@pytest.mark.parametrize("name", ["state", "clock", "variation", "scheme", "scale_multiplier"])
def test_reject_mixed_context(name):
    p = probes()
    p[1] = replace(p[1], **{name: "2"})
    with pytest.raises(ValueError):
        read(p)


def test_residue_and_ward_guards():
    p = probes()
    a = p[0]
    for bad in (replace(a, kinetic=2*a.kinetic), replace(a, charge_change=0*a.kinetic),
                replace(a, symbol=0*a.symbol), replace(a, charge=2*a.charge),
                replace(a, record=replace(a.record, pole=replace(
                    a.record.pole, residue=2*a.record.pole.residue)))):
        with pytest.raises(ValueError):
            read([bad, *p[1:]])


def baseline():
    return json.loads((Path(__file__).parents[1]/"artifacts/systems/baseline.json").read_bytes())["results"]


def test_bubble_against_separate_quadrature_and_reference_firewall():
    data = baseline()
    result = audit(data)
    assert result == audit({"family": data["family"]})
    assert result["physical_F2"] is None and result["relative_rank"] == 2
    assert Q(result["oscillation_gain_lower"]) > Q("0.23")
    assert Q(result["muon_C2_slope_lower_on_8_minus_1"]) > Q("2.54")
    # Independent adaptive quadrature for the muon/electron entry.
    ratios = data["family"]["tree_ratios"]
    ratio = float(ratios["mu_tau"][0])/float(ratios["e_tau"][0])

    def inner(z):
        def integrand(v):
            k = (ratio*z)**2*v*(1-v)
            return 4*(1-z)*v*(1-v)*k/(1-z+k)
        return quad(integrand, 0, 1, epsabs=1e-9)[0]

    value = quad(inner, 0, 1, epsabs=1e-8)[0]
    lo, hi = map(Q, result["log_ratio_weight_bounds"]["mu_over_e"])
    assert lo < value < hi
    saved = data["family"]["kernel"]["outputs"]["scalar_filter_rows"]
    saved["family_diagonal"][1] = "1"
    with pytest.raises(ValueError):
        audit(data)
