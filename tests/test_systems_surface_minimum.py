"""Independent spectra, rotation generators and sharpness controls."""
from fractions import Fraction as Q
import json
from pathlib import Path

import numpy as np
import pytest
import sympy as sp

from bhsm.interface.aether_nonabelian_coexact_vertex_v16_03 import (
    coexact_curl_basis, spin_matrices, spin_one_matrices,
)
from bhsm.systems import surface_minimum as surface


def test_retained_triplet_and_opposite_shell_have_different_levels():
    root = Path(__file__).resolve().parents[1]
    source = root/"artifacts/action_extension/BHSM_AE3_C2_COEXACT_GAUGE_FORM_SHAPE.json"
    saved = json.loads(source.read_text(encoding="utf-8"))
    form = saved["coexact_gauge_form"]
    result = surface.audit()
    assert json.dumps(result, allow_nan=False, sort_keys=True) == json.dumps(
        surface.audit(), allow_nan=False, sort_keys=True)
    assert form["angular_level"] == result["saved_positive"]["level"] == 0
    assert form["curl_eigenvalues"] == [result["lowest_R_frequency"]]*3
    assert form["unit_radius_potential_coefficient"] == result["lowest_R_frequency"]**2
    assert result["other_curl"]["level"] == 2
    assert not saved["CURRENT_C2_NORMALIZED_PHOTON_PROPAGATOR_DERIVED"]
    assert not result["physical_photon_pole_derived"]
    assert result["sourceless_enclosed_charge"] != result["charged_leg_structural_charge"]


def test_hopf_and_ordinary_weights_from_archived_spin_matrices():
    for n in range(7):
        basis = coexact_curl_basis(n)
        left = 2*(np.kron(spin_one_matrices()[2], np.eye(n+1))
                  +np.kron(np.eye(3), spin_matrices(n)[2]))
        for sign, m in ((1, n+2), (-1, n)):
            if m < 2:
                continue
            rep = surface.representation(m, sign)
            eigen = basis["coexact_eigenvalues"]
            block = basis["coexact_basis"][:, np.abs(eigen-sign*m) < 1e-10]
            p = np.linalg.eigvalsh(block.conj().T@left@block)
            q = np.linalg.eigvalsh(2*spin_matrices(n)[2])
            np.testing.assert_allclose(p, np.arange(-rep["twice_left"], rep["twice_left"]+1, 2),
                                       atol=1e-12)
            alpha = ((p[:, None]+q[None, :])/2).ravel()
            assert len(alpha) == rep["dimension"] == m*m-1
            np.testing.assert_allclose(np.exp(2j*np.pi*alpha), 1, atol=1e-12)
            expected = [k for j in range(1, m) for k in range(-j, j+1)]
            np.testing.assert_allclose(np.sort(alpha), sorted(expected), atol=1e-12)


def test_rotation_floor_at_each_helicity_and_sharp_higher_mode_penalty():
    a, b = Q(-1, 3), Q(1, 4)
    base = [(2, 1, -2, 0, Q(2, 3)), (2, -1, 0, 2, Q(1, 3))]
    shifted = [(3, 1, -3, 1, Q(2, 3)), (3, -1, -1, 3, Q(1, 3))]
    low, high = [surface.inventory(rows, a, b) for rows in (base, shifted)]
    assert low["R_rotating_energy"] == high["R_minimum_at_fixed_actions"]
    assert high["R_rotating_energy"]-low["R_rotating_energy"] == Q(5, 12)
    assert high["R_higher_energy"] == 3*high["R_excess"]
    # A single plane and a Hopf flow use different generators of period 2 pi.
    assert surface.inventory(base, -a, -a)["R_minimum_at_fixed_actions"] == 2-2*abs(a)
    assert surface.inventory([base[0]], a, 0)["R_rotating_energy"] == Q(8, 9)
    with pytest.raises(ValueError):
        surface.inventory(base, 1, 0)
    with pytest.raises(ValueError):
        surface.inventory([(2, 1, 1, 0, 1)])
    with pytest.raises(ValueError):
        surface.inventory([(2, -1, 0, 0, -1)])


def test_circular_flux_with_half_classical_rotation_has_no_spinor_sign():
    # Real generators on the embedded sphere. At the first coordinate pole
    # the oriented tangent frame in (r,alpha,beta) fixes the sign of K3.
    def generator(i, j):
        mat = sp.zeros(4)
        mat[j, i], mat[i, j] = 1, -1
        return mat

    E = generator(0, 2)+generator(1, 3)
    B = -generator(0, 3)+generator(1, 2)
    alpha = generator(0, 1)
    axis = alpha-generator(2, 3)
    for u, v, w in ((E, B, axis), (B, axis, E), (axis, E, B)):
        assert u.T*u == sp.eye(4) and u.T*v+v.T*u == sp.zeros(4)
        assert v*u-u*v == -2*w
    # Mean of x_i x_j over S3 is delta_ij/4.
    result = surface.positive_triplet((1, 0, 0), (0, 1, 0))
    assert result["J_alpha"] == sp.trace(alpha.T*axis)/4 == Q(1, 2)
    assert result["null_deficit"] == 0
    assert surface.representation(2, 1)["ordinary_2pi_sign"] == 1
    for scale in (Q(1, 2), Q(1, 10**20)):
        small = surface.positive_triplet((scale, 0, 0), (0, scale, 0))
        assert small["R_energy"] == scale**2 and small["action"] == scale**2/2


def test_concentration_bound_saturated_at_unequal_curl_actions():
    # B = 2 K+ + K-, E = 0. D is uniform and the normalized density is 1+4D/5.
    f = Q(1, 4)
    inside = f+Q(4, 5)*f*(1-f)
    bound = surface.concentration(f, Q(3, 5))
    assert (inside-f)**2 == bound["squared_deviation_limit"]
    assert bound["any_helicity_upper"] == Q(7, 16)
    assert bound["full_confinement_minimum_excess_fraction"] == Q(3, 16)
    assert surface.concentration(f, -1)["squared_deviation_limit"] == 0
