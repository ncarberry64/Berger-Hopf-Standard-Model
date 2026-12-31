"""Check the conditional local representation and flux by independent endpoint sums."""
import json
from pathlib import Path

import numpy as np
import pytest
from bhsm.systems import differential_link as link

from bhsm.systems import axial_response as ar, renewal_profile as pr
from bhsm.systems import return_contact as rc, mixed_induction as mi


@pytest.fixture(scope="module")
def reference():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    parent, mixed, path, coupled = [json.loads((folder/(k+".json")).read_bytes())
                                    for k in ("parent_return", "mixed_flow", "slice_path", "coupled")]
    c, r, *_ = ar.inputs(parent, mixed, path, coupled)
    return pr.form(c, r)


def test_both_endpoints_and_either_endpoint(reference):
    data = link.sectors(reference)
    q = rc.unpack(reference.contact.pose)[0]
    _, vec = np.linalg.eigh(q)
    kernel = np.outer(vec[:, -1], vec[:, 0].conj())
    angle = .31
    # The internal charge rotates by a common phase on each included leg.
    for i, j, key in [(0, 0, "outside"), (1, 1, "inside"), (1, 0, "arrival"), (0, 1, "departure")]:
        row = data[key]
        phases = [np.exp(-1j*angle*n) for n in (i, j)]
        np.testing.assert_allclose(phases[0]*kernel*phases[1].conjugate(),
                                   np.exp(1j*angle*row["charge"])*kernel)
        rotated = np.diag(np.exp(-1j*np.pi*i*np.diag(mi.S[2])))@kernel
        rotated = rotated@np.diag(np.exp(1j*np.pi*j*np.diag(mi.S[2])))
        np.testing.assert_allclose(rotated, row["rotation_2pi"]*kernel, atol=1.e-14)
        assert (row["spin_squared_mean"] == .75) == (i != j)


def test_odd_block_carries_both_signs(reference):
    inside = link.readout(reference)
    x = reference.contact.caps.x
    weights = reference.dx*reference.material.P
    left = weights[x < np.pi/8].sum()
    right = weights[x > np.pi/8].sum()
    assert left+right == pytest.approx(1.)
    assert left*right == pytest.approx(inside["straddling_each_way"], abs=.004)
    assert .026 < inside["across_collar_each_way"] < .027


def test_monopole_flux_cost_from_endpoint_pairs(reference):
    sol = reference
    x = sol.contact.caps.x
    zeta = sol.contact.ratio
    weights = sol.dx*sol.material.P
    resistance = sol.dx/(2*rc.radial.CAP*sol.contact.r*zeta**2*sol.material.lam*np.cos(x)**3)
    # At a depth cut the difference of endpoint indicators is the unit flux.
    # Direct ordered endpoint sum using a half weight at the node of the cut.
    i = np.arange(len(x))
    work = 0.
    for k, price in enumerate(resistance):
        mask = (i <= k).astype(float)
        mask[k] = .5
        # Independent endpoint choices. Split the quadrature cell instead of
        # squaring a half indicator.
        w = np.outer(weights*mask, weights*(1-mask))
        work += price*(w+w.T).sum()
    assert work == pytest.approx(link.readout(sol)["conditional_minimum_radial_energy"], rel=.002)
