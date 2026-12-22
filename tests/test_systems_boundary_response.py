"""Validate projective transfer against small independent forward propagations."""
from fractions import Fraction as Q
import json
from pathlib import Path

import pytest

from bhsm.interface.ae4_current_c2_factorized_hs_calderon import factorized_product_dirac_hs_weyl_jet
from bhsm.systems.boundary_response import Boundary, Jet


def direct(chirality, load, z):
    # Three arbitrary unequal segments, nonconstant signed source. No long replay.
    args = {} if load is None else dict(
        terminal_load=float(load.x), terminal_load_first=float(load.u),
        terminal_load_second=float(load.uu))
    out = factorized_product_dirac_hs_weyl_jet(
        log_radii=[0., 0.2, -0.1, 0.12], proper_durations=[0.13, 0.08, 0.21],
        dirac_eigenvalue_at_unit_radius=1.5, chirality=chirality,
        source_profile=[-0.5, 0.75, 0.1], spectral_parameter=z, decimal_precision=70,
        **args)
    return Jet(*(out[x+"_decimal"] for x in ("Weyl_birth_value", "D_H_Weyl_birth", "D2_H_Weyl_birth")))


def close(a, b):
    return all(abs(getattr(a, name)-getattr(b, name)) < Q("1e-50")
               for name in ("x", "u", "uu"))


@pytest.mark.parametrize("sign,z", [(1,-1), (-1,-3), (1,-7)])
def test_mobius_recovery_and_opposite_chirality(sign,z):
    response = Boundary.reconstruct(direct(sign,Jet(0),z), direct(sign,Jet(3),z),
                                    3, direct(-sign,Jet(0),z), -z)
    assert close(response.D, direct(sign,None,z))
    target = Jet("5/4", "-3/4", "7/8")
    truth = direct(sign, target, z)
    assert close(response.forward(target), truth)
    assert close(response.backward(truth), target)
    slope, mixed, curvature = response.load_derivatives(target.x)
    assert slope > 0 and curvature < 0
    first = direct(sign,Jet(target.x,1),z)
    second = direct(sign,Jet(target.x,-1),z)
    base = direct(sign,Jet(target.x),z)
    assert abs(first.u-base.u-slope) < Q("1e-50")
    assert abs((first.uu-second.uu)/4-mixed) < Q("1e-50")
    assert abs((first.uu+second.uu)/2-base.uu-curvature) < Q("1e-50")


def test_shared_terminal_condition_is_falsifiable():
    channels = [Boundary.reconstruct(direct(i, Jet(0), -2), direct(i, Jet(1), -2),
                                     1, direct(-i, Jet(0), -2), 2) for i in (-1,1)]
    a,b = channels
    x = a.forward(Jet(2,1,-1))
    y = b.forward(a.backward(x))
    changed = b.forward(Jet(2,1,1))
    assert changed.x == y.x and changed.u == y.u
    assert changed.uu - y.uu == 2*b.load_derivatives(2)[0]


def test_singular_chart_and_invalid_domain_rejected():
    with pytest.raises(ValueError):
        Boundary.reconstruct(Jet(1),Jet(3),2,Jet(1),1)
    with pytest.raises(ValueError):
        Boundary.reconstruct(Jet(1),Jet(3),2,Jet(1),-2)
    model = Boundary.reconstruct(Jet(1), Jet(2), 1, Jet(1), 3)
    for invalid in (Jet(0), model.D, Jet(4)):
        with pytest.raises(ValueError):
            model.backward(invalid)
    with pytest.raises(ValueError):
        model.forward(Jet(-1))
    with pytest.raises(ValueError):
        Jet(0.1)


def test_archived_derivatives_and_load_interval():
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root/"artifacts/systems/shared_response.json").read_bytes())
    report = data["results"]["boundary"]
    assert Q(report["max_unused_derivative_relative_discrepancy"]) < Q("1e-37")
    assert Q(report["max_relative_discrepancy_by_derivative_order"][2]) < Q("3e-17")
    for channel in report["channels"].values():
        lo, hi = map(Q, channel["slope_range_on_recorded_map"])
        assert 1-Q("1.2e-19") < lo < hi < 1+Q("1.2e-19")
