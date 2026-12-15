"""Cross-sector replay. No calculation here selects a physical state from observations."""

import json
from fractions import Fraction as F
from math import isclose, pi
from pathlib import Path

import numpy as np

from anomalies import anomaly_residuals
from hypercharge import derive_hypercharges, yukawa_invariance_residuals
from bhsm.interface import (
    ae3_c2_hopf_semigroup_transport as fiber,
    ae31_c2_capture_neutrino_propagation_gate as capture,
    ae31_c2_color_singlet_residual_response_bridge as color,
    ae31_c2_intrinsic_m4_lepton_action as lepton,
    ae31_c2_lepton_composite_mixing_structure as scalar,
    ae31_c2_local_em_ward_identity as em,
    ae31_c2_neutral_seed_identification_bridge as seed,
    ae31_c2_neutral_semigroup_response_transport as neutral,
    ae31_c2_r2_electron_capture_selection_rule as selection,
    ae4_c2_stratified_event_flux_assembly as event,
    ae4_current_c2_physical_enclosure_state_integration as enclosure,
    ae4_stratified_dirac_zeta_induced_owner as owner,
)
from bhsm.interface.ae4_mixed_event_response import (
    canonical_noether_flux_balance_mixed_jet,
    solve_retarded_event_kkt_mixed_jet,
)
from bhsm.interface.ae4_mixed_terminal_hs import substitute_mixed_terminal_hs_jets
from . import charged, cycle, gravity, matter, phase_bounds


def require(ok, message):
    if not ok:
        raise ValueError(message)


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_float=str)


def event_control(root):
    """Exercise both directions of a six-sector event on a synthetic finite domain."""
    path = root / "artifacts/action_extension/BHSM_AE4_CURRENT_C2_TERMINAL_HS_JET_TRANSPORT.json"
    data = _read(path)
    require(data["validation_passed"], "unvalidated terminal coefficients")
    stored = data["negative_axis_terminal_HS_jet_transport_rows"]
    require(set(stored) == {"chirality_minus", "chirality_plus"}, "both chiralities")
    examples = {}
    for channel, rows in stored.items():
        require(set(rows) == {"zero_reference_load", "broad_AE2_child_load_upper_reference"},
                "incomplete terminal reference")
        for name, row in rows.items():
            require(row["segment_count"] == 1222, "incompatible finite core")
            # Fixed base load. Two unit changes of the same scalar profile recover M_HH.
            result = substitute_mixed_terminal_hs_jets(
                row, hs_coordinate_jet=(1, 1, 0), terminal_load_jet=(0, 0, 0)
            )
            b = F(row["second_local_coefficient_b_decimal"])
            actual = F(result["D_uv_Weyl_birth_decimal"])
            require(abs(actual - b) <= max(1, abs(b)) * F(1, 10**50), "mixed derivative")
            examples[channel + "/" + name] = result["D_uv_Weyl_birth_decimal"]

    # This separate exact-sized example tests signs, constraints and return terms.
    # No conversion from the saved scalar probes to physical blocks is assumed.
    n = len(event.SECTOR_ORDER)
    parts = {k: ([[2 + i]], [[1]], [[3 + i]]) for i, k in enumerate(event.SECTOR_ORDER)}
    base = event.assemble_stratified_direct_sum(parts)
    eye = np.eye(n)
    cross = np.diag(np.ones(n - 1), 1)
    cross = cross + cross.T
    one = np.ones((1, n))
    cols = np.arange(n, dtype=float)
    out = solve_retarded_event_kkt_mixed_jet(
        parent_jet=(base["parent_block"], eye, cross, eye),
        coupling_jet=(base["parent_child_coupling"], 1j*eye, cross, eye),
        child_retarded_jet=(base["child_retarded_block"], cross, eye, eye),
        response_jet=(one, one / 4, 1j * one, one / 8),
        source_jet=(cols, cols / 2, 1j * cols, cols / 8),
        response_target_jet=tuple(np.array([x]) for x in (1, 0, 0, 0)),
    )
    flux = canonical_noether_flux_balance_mixed_jet(
        trace_jet=out["parent_trace_jet"], event_traction_jets=out["event_traction_jets"],
        generator=1j*np.diag(cols + 1),
    )
    all_rows = [out[key + "_residual_norms"] for key in (
        "event_balance", "child_equation", "response_constraint"
    )] + [flux["canonical_noether_flux_residual_jet"]]
    require(all(len(row) == 4 and all(abs(x) < 1e-11 for x in row) for row in all_rows),
            "parent, child, constraint or flux imbalance")
    require(np.linalg.norm(out["future_child_state_jet"][-1]) > 1e-6, "missing child response")
    return dict(status="software control", sector_order=list(event.SECTOR_ORDER),
                orders=list(out["jet_labels"]), four_balances_below_1e_minus_11=True,
                fixed_load_reference_second_derivatives=examples,
                physical_terminal_load=None, physical_event_blocks=None)


def matter_chain():
    """Use one electric generator from the admitted chiral ledger to neutral matter."""
    Y = derive_hypercharges()
    anomaly = anomaly_residuals(Y)
    require(not any(anomaly.values()) and not any(yukawa_invariance_residuals(Y).values()),
            "charge and anomaly mismatch")
    half = F(1, 2)
    u, d, e, nu = Y["Q"] + half, Y["Q"] - half, Y["L"] - half, Y["L"] + half
    require((u, d, e) == (-Y["u_c"], -Y["d_c"], -Y["e_c"]), "chiral sign")
    ward = em.charged_lepton_qem_ledger()
    require(ward["physical_right_component"]["Q_em"] == ward["left_component"]["Q_em"] == e,
            "current mismatch")
    material = matter.bridge(u, d, e, nu)
    require(material["capture_residual"] == material["hydrogen"] == "0", "charge balance")
    common, local = color.baryon_response([1, 1, 1]), color.baryon_response([1, 0, 0])
    require(common["linear_color_charge_zero"] and not common["transition_channel_nonzero"]
            and local["linear_color_charge_zero"] and local["transition_channel_nonzero"]
            and isclose(local["exact_value"], 4 / 3), "singlet response")
    return dict(status="conditional", hypercharge={k: str(v) for k, v in Y.items()},
                anomaly_residuals={k: str(v) for k, v in anomaly.items()},
                baryon_transition_control={"uniform": "0", "one_constituent": "4/3"},
                material=material)


def capture_chain():
    source = capture.electron_capture_family_source()
    require(source["family_basis"] == ["nu_e", "nu_mu", "nu_tau"]
            and source["source_vector"] == [1, 0, 0], "weak source")
    harmonics = selection.normalized_s3_rank2_witness()
    require(harmonics["diagonal_Gaunt_000_to_2"] == 0
            and harmonics["rank0_to_rank2_mixing_allowed"], "capture selection")
    propagation = capture.family_central_propagation(source["source_vector"], pi / 3)
    modes = seed.mode_coordinate_identification()
    projector = neutral.charged_neutral_common_projector_test()
    require(modes["slotwise_identification_exact"] and modes["mode_costs_recovered"],
            "neutral mode conversion")
    require(not propagation["flavor_change"] and not projector["canonical_PMNS_nontrivial"],
            "a common phase or aligned basis cannot supply mixing")
    return dict(status="conditional", created=source["family_basis"][0],
                current_modes=modes["current_neutral_modes"],
                historical_modes=modes["mapped_historical_modes"],
                central_phase_changes_flavor=False, quadrupole_mixing_allowed=True,
                capture_rate=None, physical_flavor_transport=None)


def family_chain():
    source = fiber.frozen_internal_semigroup_attachment()
    carrier = enclosure.transport_composition_contract()
    require(source["all_attachment_commutators_zero"] and not source["measured_mass_used"]
            and not carrier["new_particle_label_introduced"], "family transport changed")
    sectors = source["sectors"]
    require(set(sectors) == {"charged_lepton", "up", "down"}, "sector list")
    for row in sectors.values():
        require(row["roles"] == ["heavy", "middle", "light"] and len(row["modes"]) == 3
                and row["frozen_role_order_recovered"], "family role order")
    raw = lepton.charged_lepton_yukawa_operator()
    require(not raw["measured_lepton_mass_used"] and raw["family_noncentral"], "Y inputs")
    Y = raw["eigenvalues_heavy_middle_light"]
    jet = scalar.shared_charged_lepton_vertex_jet()
    require(np.array_equal(np.asarray(jet["intrinsic_vertex_matrix"])[:3, 3:], np.diag(Y)),
            "scalar vertex must use the same family operator")
    shape = str(source["frozen_internal_Berger_shape"])
    local = phase_bounds.local(shape, sectors["charged_lepton"]["modes"])
    require(all(isclose(float(local[s].lo), y/Y[0], rel_tol=1e-13)
                for s, y in zip(("mu_tau", "e_tau"), Y[1:])), "family calculation drift")
    # Pass identical, platform-stable significant digits to the conditional kernel control.
    values = [format(y, ".12g") for y in Y]
    response = charged.response(values)
    require(response["physical_poles"] is None and response["physical_F2"] is None,
            "a finite-time kernel cannot set the physical readout")
    return dict(status="conditional", shape=shape, historical_charge_anchor=True,
                modes={k: v["modes"] for k, v in sectors.items()},
                tree_ratios={k: local[k].decimal(25) for k in ("mu_tau", "e_tau", "k")},
                kernel_Y_12_significant_digits=values, kernel=response), local["k"]


def comparison_only(root, k):
    """The only mass-reference read occurs downstream of the entire model calculation."""
    rows = _read(root / "theory/bhsm_prediction_ledger.json")
    reference = []
    for role in ("middle", "light"):
        row, = [x for x in rows if x["id"] == "mass_ratio.charged_leptons." + role]
        require(row["status"] == "SCREEN" and row["metadata"]["scale"] == "on-shell",
                "changed comparison convention")
        reference.append(row["reference"])
    metrics, gaps = phase_bounds.comparison(k, *reference)
    return dict(status="comparison only", reference_mu_tau_e_tau=reference,
                assumptions="common complex affine mass, canonical kinetic terms, fixed shape",
                metrics={n: v.decimal(24) for n, v in metrics.items()},
                violated_triangles={n: v.decimal(24) for n, v in gaps.items()})


def replay(root: Path):
    action = owner.microscopic_owner_contract()
    require(action["predecessor_action_version"] == lepton.ACTION_VERSION,
            "action lineage changed")
    family, k = family_chain()
    parts = dict(action=action["action_version"], domain=action["owner_status"],
                 event=event_control(root), family=family, matter=matter_chain(),
                 capture=capture_chain(), cycle=cycle.controls(), gravity=gravity.response())
    parts["charged_comparison"] = comparison_only(root, k)
    return parts
