# What transfers from particle charges to matter?

The [matter module](../src/bhsm/systems/matter.py) carries the structural electric generator into composite charge counts. The other quantities cross that boundary only after more information is supplied. For example, neutral matter can carry current, and two systems with the same constituents can have different energy after radiation escapes. Those distinctions matter for a proposed gravitational source.

All examples below are conditional consistency checks on the regular spacetime side. They use exact fractions, no observed masses and no fitted coefficients. The charge ratios use the admitted chiral representations and the Higgs normalization. The examples of energy and stress use illustrative units with \(c=1\).

## Particles, atoms and molecules

The [hypercharge derivation](../src/hypercharge.py) and [local electromagnetic identity](../theory/ae31_c2_local_em_ward_identity.md) give \(Q=T_3+Y\). Reverse the signs of the all-left-handed conjugate singlets when forming physical right-handed charges. With a common positive charge unit, take net valence counts \(uud\) and \(udd\), with neutral additional pairs. Additivity of the generator then gives

\[
Q_p=2Q_u+Q_d=1,\qquad Q_n=Q_u+2Q_d=0,
\qquad Q_{\rm material}=Z-N_e .
\]

Here \(Z\) counts protons and \(N_e\) counts electrons. The formula holds through regrouping into atoms and molecules when all charged species are counted. A positive rescaling of every charge rescales the last expression. Hydrogen and its neutral dimer have zero net charge. Singly ionized helium has one positive unit. The test rejects an all-zero charge assignment.

Electron capture respects \(Q_p+Q_e=Q_n+Q_{\nu_e}\). The [capture selection rule](../theory/ae31_c2_r2_electron_capture_selection_rule.md) identifies the additional hadronic matrix elements, electronic state and outgoing neutrino trace required for a physical amplitude. A balance of charges supplies neither the reaction energy nor its rate.

The integrated convective current in one frame is \(\sum_a Q_a v_a\). A positive and a negative stream with one unit each give zero net charge at any velocities. Their current is zero when the velocities coincide and \(2v\) for opposite velocities \(v,-v\). The inventory therefore cannot determine a conducting material's current. Bonding, polarization, magnetic response and stellar transport require actual states and dynamics.

## Binding, radiation and heat

Use [matched relative energy](../theory/ae3_family_mass_ontology_recovery_audit.md) only when the same clock, parent reference, boundary ensemble and constraints define both states. The module requires a common frame token for adding charge and four-momentum. The token records a declaration. Establishing that the physical states admit this identification remains an input.

Consider an initially resting system of energy \(M\) that emits one photon and leaves a remnant of invariant mass \(M-D\), where \(0<D<M\). Four-momentum balance gives

\[
(M-E_\gamma)^2-E_\gamma^2=(M-D)^2,\qquad E_\gamma=D-D^2/(2M).
\]

For \(M=10,D=1\), the photon carries \(19/20\) and the remnant has energy \(181/20\), including recoil. Omitting the outgoing momentum leaves a nonzero balance even if the energy sums match. If a calorimeter inside the complete system absorbs the photon, that four-momentum stays in the total. Counting the photon again as energy lost from the system double counts the transfer. This kinematic example assumes the transition and its defect. A molecular calculation must still establish the channel, binding energies and thermalization.

## Inertia and the source of gravity

In a stationary local inertial description let \(E=\int T^{00}d^3x\) and \(\Sigma_{ij}=\int T^{ij}d^3x\) for a symmetric total stress tensor. An active infinitesimal boost of the rest system gives

\[
\left.\frac{\partial P_i}{\partial v_j}\right|_{0}=E\delta_{ij}+\Sigma_{ij}.
\]

The energy term and stress term follow by boosting each index of \(T^{0i}\). For a time-independent distribution the change of simultaneity does not alter the fields, and volume contraction starts at second order. For a stationary conserved source,
\(\partial_k(x^jT^{ki})=T^{ji}\).
A vanishing outer surface moment therefore forces \(\Sigma=0\) for the **complete** localized source. A supported subsystem can have nonzero boundary stress. For example, radiation of energy three contributes four units per axis to the boost derivative. A wall of energy five with compensating integrated stress contributes four more. The total is eight per axis. Zero trace alone would still permit directional differences.

This cancellation constrains only the zero spatial wave number. For a smooth compact scalar profile \(\chi\), the stress perturbation
\((\partial_i\partial_j-\delta_{ij}\nabla^2)\chi\)
has zero divergence and zero spatial integral. Its Fourier component is
\((|k|^2\delta_{ij}-k_i k_j)\hat\chi\), with trace \(2|k|^2\hat\chi\). At nonzero wave number it can supply a pressure direction independent of the density in a conservation test. A matter model must still produce that stress. The [gravity calculation](systems_gravity.md) uses a weak spherical exterior with its own pressure assumptions. A conserved stress identity alone cannot supply its metric normalization, source radius or stellar equilibrium.

## A local exchange cannot establish a global cycle

For a homogeneous comoving cell use the energy balance
\[
\Delta U+\int p\,dV-F_{\rm in}=0,
\]
where \(F_{\rm in}\) counts remaining signed transfers exactly once. The two-component control changes energies from \(8,3\) to \(5,4\), with one unit of expansion work per component. The required transfers are \(-2,+2\). Their sum vanishes even though both local transfers are nonzero.

More generally, the incidence matrix of internal exchanges has zero column sums. Summing the component equations loses every internal transfer. A whole-surface energy balance alone therefore cannot select local return histories or demonstrate the disappearance of a core–surface differential. The [author's amendment](BHSM_NORMAN_CORE_SURFACE_AMENDMENT_20261022.md) leaves a spacetime-to-core compatibility map to be derived. The [global release proposal](museum/norman_cosmic_enclosure_cycle.md) needs that map and a physical evolution law. The cell calculation assigns no clock, volume, energy density or transfer rate to the abstract core.

## Reproduction

Run `python -B -m pytest -p no:cacheprovider -q tests/test_systems_matter.py` at the repository root. The [tests](../tests/test_systems_matter.py) use the repository hypercharges and include wrong-sign, mismatched-frame, missing-momentum, repeated-energy and omitted-pressure controls.
