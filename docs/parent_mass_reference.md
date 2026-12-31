# What the earlier BHSM mass work contributes

[Moving parent](BHSM_PARENT_ENERGY.md) · [Common energy correction](parent_energy_correction.md) · [Checks on the saved numbers](../tests/test_systems_parent_mass_reference.py)

**The earlier mass work already distinguishes the electron and muon in the same environment.** The question left by the moving parent is how the surroundings change each internal mode's rest energy. The earlier work supplies a specific way to test that difference.

**Follow-up.** The [later projection audit](bhsm_eta_projection_no_overfit.md) downgraded the 8/9 argument. The [moving surface study](BHSM_ENCAPSULATION_RESPONSE.md) keeps the original and historical inputs separate, recalculates the responding states and checks both internal directions.

## Which mass is being compared?

The [relative energy definition](../theory/ae3_family_mass_ontology_recovery_audit.md) assigns mass to the whole resting configuration. Subtract the parent without the excitation from the occupied parent under the same external conditions and clock. The result must agree with the energy of the persistent state on the corresponding branch. The changing energy at trip 1152 does not establish that equality.

The [intrinsic charged-lepton action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) already gives conditional local tree masses of **0.522914, 105.666826 and 1758.930615 MeV** for the electron, muon and tau. It uses a common energy calibration, the retained geometry and the historical charge anchor. No measured charged-lepton mass enters that calculation. Dividing by its own tau mass reproduces the [Operation Muon inputs](../artifacts/systems/operation_muon_family_pauli_20261215.json) to the precision of the saved numbers. The close muon value in MeV and the error in the muon-to-electron ratio can therefore coexist.

The [stationary moving layer](parent_stationary_energy.md) uses those ratios to vary $m_f R$ while keeping the spatial branch fixed. Its angular numbers $(5,-5)$ label the pair's motion. The internal labels $(k,j)$ distinguish the families. Both charged leptons carry the same electric charge.

## One law can give different fractional changes

The [historical calculation](BHSM_COMPLETION_GAP_CLOSURE_V2.md) tested a factor $Z_f=\exp[-\eta N_f]$ multiplying each tree mass. With $q_H=k-2j$ and $N_f=q_H^2+j^2$, the electron, muon and tau have costs 18, 5 and 0. The proposed $\eta=8\alpha/(9\pi)$ uses the [archived convention](../theory/charged_lepton_partial_derivation_consolidated.md). The dynamics still have to justify the active channels, their normalization and the [equal weighting of the two internal directions](bhsm_charged_hessian_fork_audit.md).

The table reads the [saved comparison](BHSM_COMPLETION_GAP_CLOSURE_V2.json) against the separate Operation Muon reference. Each error is calculated relative to the reference for that column. The candidate keeps its original electromagnetic calibration.

| Calculation | Electron / tau | Muon / tau | Muon / electron |
|---|---:|---:|---:|
| Local tree | 0.000297291065 (+3.3749%) | 0.060074470933 (+1.0274%) | 202.072911 (−2.2708%) |
| Historical $8/9$ candidate | 0.000286445005 (−0.3965%) | 0.059457473905 (−0.0102%) | 207.570294 (+0.3879%) |
| Archived comparison | 0.000287585375 | 0.059463534268 | 206.768283 |

There is a test independent of the strength. Write $t_f$ for the tree ratio to tau and $p_f$ for the reference ratio. For any nonzero common $\eta$ the two logarithmic reductions must be in the ratio $18/5=3.6$. The saved values give

$$
\frac{\log(t_e/p_e)}{\log(t_\mu/p_\mu)}=3.2471934.
$$

Changing the strength alone cannot fix both ratios at this geometry. The [independent pole check](../theory/ae31_charged_lepton_pole_dressing_invariant.md) gives $Z_e Z_\tau^8/Z_\mu^9=\exp(27\eta)=1.057330851$ for the candidate, compared with 1.060566899. Here $Z_f$ is an effective mass factor. The kinetic normalization must be calculated separately.

## Can the saved moving parent supply the remainder?

The **62.946** in the [previous test](parent_energy_correction.md) compares the absolute reductions required **starting from the tree ratios**. Starting instead from the archived candidate $s_f=t_f Z_f/Z_\tau$, both ratios now need to increase. The required additions $p_f-s_f$ are $1.1403704\times10^{-6}$ for the electron and $6.0603631\times10^{-6}$ for the muon. Their muon-to-electron ratio is **5.31438**.

As a diagnostic, hold the [saved stationary energies](../artifacts/systems/parent_energy.json) $\Delta_f$ fixed. A common signed addition followed by tau normalization would give

$$
\widehat p_f-s_f=\frac{b}{a+b\Delta_\tau}(\Delta_f-s_f\Delta_\tau),\qquad a+b\Delta_\tau>0.
$$

The resulting ratio of changes is **0.93935** using the total excess and **0.94028** using only the environmental contribution including coupling. Neither can give 5.31438 for any common strength. This checks whether the saved numbers can be combined directly. Their underlying states were solved at the tree inputs. It leaves open how a change in the internal state would alter the parent itself.

The next calculation should keep both internal directions in the [normalized charged response](lepton_response.md) while the parent adjusts. Compute the occupied and empty states from the same action and check both mass ratios afterward. Count each interaction once. The historical factor remains a comparison until its origin in that response is established.
