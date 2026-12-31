# Can one BHSM interaction explain masses, decays and collisions?

[Whole system](BHSM_SYSTEM.md) · [Reproduce](BHSM_CONTINUE.md#continue-with-the-weak-interaction) · [Calculation](../scripts/bhsm_weak.py) · [Results](../artifacts/systems/weak.json) · [Release requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json)

The [follow-up study](BHSM_TRANSITIONS.md) sums the allowed finite levels, checks reverse formation and tests the charged field between the same currents on a frozen parent.

**The same scalar that sets the charged masses can also set the strength of weak exchange in the local tree approximation.** With the saved family weights this gives three leptonic partial widths and three related scattering cross sections in dimensionless units. The closed surface in the saved example lacks the energy for those stationary decays. A physical lifetime needs an account of the environment, the outgoing states and their energies.

This study starts from revision `748f1dd9`. It uses the existing family assignments and geometric histories. It adds no fit to mass, decay or collision data. The family weights inherit the historical charge anchor. The official release uses AE2. The later intrinsic AE3.1 lepton sector is tested separately. There is no authorized transfer of a coefficient or state between them.

## Start from the outcomes

A muon can be tested in two ways in this calculation. In the first it supplies enough energy for an electron and two neutral particles. In the second a neutrino hits an electron and produces a muon and another neutrino. Interchanging incoming and outgoing particles connects the two calculations. It also gives a way to check normalization without choosing an energy unit.

| Question | What follows with the stated inputs | Where the deduction ends |
|---|---|---|
| Is a different weak strength needed for each family? | [One doublet](weak_matching.md) gives the same coefficient $2/v^2$ for all 144 ordered pairs of the 12 retained weak currents, assuming common attachment. | Extra modes and external-state normalization can change the coefficients. |
| What does the common strength buy? | [Three decay and three collision calculations](weak_rates.md) give a tau partial-width ratio of **0.972008575** for the muon channel over the electron channel. The corresponding cross sections agree at equal $s/M_\tau^2$. | Conditional flat-space contact results. None is a total lifetime. |
| Would agreement in all six prove one strength? | [A counterexample](weak_rates.md#what-six-matches-would-leave-undetermined) preserves all six while changing the three self-couplings by 25%. | The self-couplings or equivalent action information are needed. |
| Can the saved geometry support those decays? | [First resonances](weak_levels.md) require parent mass times radius above 4.24. The moving reference stays below 1.511 throughout. Its finite-time transition coefficient can still be nonzero. | This concerns the lowest free states in one test background. No conclusion about all BHSM environments follows. |
| Does the same weak current change quark families? | [Four joint traces](weak_mixing.md) determine the nine transition probabilities for three simple spectra with unitary family transport. The saved operators are exactly aligned. | The retained shapes give zero off-diagonal strength. The physical left-handed states and the sign of any CP violation remain open. |
| What happens if the geometry also responds? | In the [separate AE2 action calculation](stationary_action.md), including the second response of the local lapse and shift reverses the sign of the fourth velocity derivative at **371 of 371** saved states. | A sampled local derivative does not supply the weak vertex. The history, seams and matter attachment must be derived. |

## Follow the common scalar forward

In the [intrinsic action](../theory/ae31_c2_intrinsic_m4_lepton_action.md), $M_i=vY_i/\sqrt2$. In the local doublet calculation the static inverse charged propagator is $v^2/4$ in unscaled connection variables. With the generator and current conventions of the [matching derivation](weak_matching.md),
$$
 C=\frac{2}{v^2},\qquad c_F=\frac{C}{2\sqrt2},\qquad
 C M_i^2=Y_i^2 .
$$
Consequently a change of $v$ alone cannot change a mass ratio or the predicted ratio of leptonic partial widths in this approximation. With one authorized dimensional map $G_F=c_F/\Lambda^2$, the same cancellation would give $G_F M_{i,\mathrm{dim}}^2=Y_i^2/(2\sqrt2)$. No dimensional calibration was performed. This identity assumes the common scalar and unit residues, a justified local limit and no other exchange contributions.

The sphere exposes an additional test. At fixed mass ratio the first resonance depends on $vR$, which is unchanged by converting units. Relative to the [reference preparation](shared_higgs.md), $vR$ would have to grow by factors of roughly 2.83 for the tau to electron channel and 47.08 for muon to electron. The stored history is a short response experiment. Neither treating its duration as a lifetime nor assigning a new calibration to a single channel would provide the missing physics.

## Work backward to the action

There are two distinct eliminations. The weak calculation eliminates a positive static charged block coupled to the currents. The AE2 calculation eliminates stationary geometric variables with both positive and negative curvature. In both cases changing a retained field affects the solution of the eliminated equations. The sign change in the [local record](../artifacts/systems/stationary_action.json) shows the cost of keeping only the first response. Counting that correction again as exchange of independent propagating modes would duplicate it.

The next shared calculation is the **charged two-point response between normalized currents on one background**. Begin with the saved [charged source](../artifacts/action_extension/BHSM_AE31_C2_COEXACT_SU2L_CHARGED_CURRENT.json), retain the scalar and constraint variations, and project the charged kernel onto both equal and unequal family pairs. Establish the operator and its clock before taking a limit. The [finite transverse shape](../theory/ae3_c2_coexact_gauge_form_shape.md) has a nonzero spatial term even at zero frequency. Its inverse cannot simply be assigned the flat zero-momentum coefficient. Use the [photon symbol distinction](../theory/ae3_c2_photon_symbol_audit.md) when deciding which derivative to take. A charged massive propagator requires its own calculation.

Test that response first against the self-coupling identities and relative family traces. Then use its frequency dependence to decide whether the finite states approach a continuum with the same decay and collision normalization. Any comparison to the release action requires the corresponding map of fields, domains, constraints and clocks.

## Reconcile the whole release

The [machine-readable study](../artifacts/systems/weak.json) checks all 18 requirements against the systems milestone and records the original promotion condition for each. Ten have a related calculation here. This is a statement of scope. **All 18 physical requirements remain open.**

| Release scope | Evidence added or still required |
|---|---|
| Action expansion, quadratic spectrum, cubic and quartic vertices | Two local directions through fourth order with stationary auxiliary response. The history expansion and physical modes are missing. |
| Component attachment, gauge vertices, masses and mixing, shared scale | Checked generators, scalar and current normalizations, family reconstruction and their failure tests. A common physical attachment and frozen coefficient remain open. |
| Stability and decay, collisions, benchmark suite | Three paired tests and finite-volume thresholds. External states, complete channels and physical error bounds remain open. |
| Background, external-state normalization, loops, known-particle coverage, magnetic moments, new spectral states, frozen predictions and release reconciliation | No new claim in these eight rows. No continuation campaign, release promotion or change to earlier predictions. |

The [prior pressure and charge study](BHSM_CLOSURE.md) remains available as a separate test of the electromagnetic environment. The present calculation uses no assumed electron recovery mechanism.
