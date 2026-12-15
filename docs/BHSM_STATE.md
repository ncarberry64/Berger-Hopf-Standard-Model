# What a particle carries through a changing environment

[System overview](BHSM_SYSTEM.md) · [Previous result](BHSM_ENVIRONMENT.md) · [Saved calculation](../artifacts/systems/state_response.json) · [How to continue](BHSM_CONTINUE.md)

**The preparation of a particle matters.** A particle formed at the beginning of a changing environment can carry a different current from one newly prepared at the end. In the calculation below the two changes even have opposite signs. That distinction is invisible to one of the saved gauge readings.

Starting from `09d10312`, we followed two existing variations of the same history into the charged-lepton equation. We evolved one normalized state, used it to compute the electric current and the matter contribution to gravity, and then worked backward from those sources to the state. The comparison uses a particle and a hole in a specified reference occupation. **This supplies a conditional source on the saved geometry.** The physical preparation, interacting fields and gravitational solution of BHSM are still open.

## The physical interpretation used here

Follow formation in the local environment and continuous evolution thereafter. The particle can change the shared background that sets its mass. Account for a partner or reference deficit, the surrounding field or enclosure, and exchange through a moving boundary together. These are the intended physical requirements. The implementations below use specific test preparations and report what remains unspecified.

**The first feedback calculation is now available.** In the [shared background study](shared_higgs.md) one finite change in occupation affects the scalar field seen by all three charged families. A common fractional mass shift cancels from their mass ratios, but the three currents respond differently. The [small-occupation proof](radial_bounds.md) bounds the change of the radial field and its return to a recipient under explicit short-history conditions. The finite test also includes angular charge balance.

**The balances have to hold locally as well as globally.** The [enclosure calculation](enclosure_balance.md) tracks each region and both faces of the moving boundary separately. It detects energy stored at the boundary even in an example whose overall balance passes. A field can carry momentum and energy. A neutral electromagnetic field cannot itself supply an opposite electric charge.

## What each step contributes

| Step | What we can now calculate | Assumption to test next |
|---|---|---|
| [Shared history](carrier_response.md) | The radius response on each of 371 nodes for two unit variations of the archived 72 parameters. | The saved affine calculation describes first variations. Its nonlinear transfer remains unproved. |
| [Particle](slice_bounds.md) | The causal evolution of the lowest charged mode, including the changes from both its preparation and the intervening geometry. | A positive-energy initial mode and a fixed homogeneous mass are specified for the test. |
| [Electromagnetic current](slice_current.md) | The normalized occupation drives the retained spatial gauge mode. The current slope reveals a component of the state absent from the energy. | The photon normalization and the interacting magnetic vertex still need independent derivations. |
| [Gravitational source](slice_stress.md) | The same occupation gives energy, pressure, momentum flow and the work exchanged when the mass changes. | The complete source requires the responding fields, supports and boundary terms in the same preparation. |
| [Inverse check](paired_source.md) | For a resolved pure pair, current, its proper-time slope, energy and spatial stress recover the state, mass and radius in the supplied units. | If the occupation is mixed, a current curvature and control of the mass rate can distinguish it. |

The fixed-mass comparison below isolates preparation and propagation. Its sign bounds apply on that branch. The finite responding-background study checks the signs separately.

## What was reused

The earlier study found a unit variation that leaves both the duration row and the gauge boundary derivative zero on the printed records while changing the difference of the two chiral boundary readings. Call it **hidden**. The **visible** comparison follows the gauge derivative after removing the duration direction. The [extraction](../scripts/bhsm_slice_path.py) reconstructs these two specific directions from the earlier full rows and verifies the input hashes. It uses the saved [proper-time pullback](../scripts/materialize_ae4_current_c2_affine72_gauge_calderon_first_jet.py) to project the existing radius derivatives. It runs no trajectory, endpoint search or Weyl calculation.

The resulting [small path record](../artifacts/systems/slice_path.json) stores $u=\tau/T$, $\log R$ and both directional variations $r=\delta\log R$ at fixed $u$. The proper-duration projection is below $10^{-16}$ in absolute value for each reconstructed unit direction. We isolate the radius term holding $T$ fixed. The numerical pullback uses the stored arc, lapse and moving first hit. The arc coordinate is not proper time.

| Radius change | Initial interior node 1 | Final interior node 369 |
|---|---:|---:|
| Hidden | $-0.000012272505$ | $+0.000036920231$ |
| Visible | $-0.14532918$ | $-0.14530453$ |

The hidden response changes sign between nodes 88 and 89, near $u=1/4$. **A zero change of the boundary reading leaves room for a changing geometry.** We use that geometry directly. The chiral boundary difference has no assumed conversion into a particle energy, a left/right polarization or a magnetic moment.

## Put the same particle on both paths

The [intrinsic action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) and [charged slice calculation](systems_charged.md) supply the canonical local operator. The [existing enclosure transport](../theory/ae4_current_c2_physical_enclosure_state_integration.md) preserves the family label. We retain one positive spatial harmonic $p=3/(2R)$ and its spin doublet, and select one spin direction for a polarized comparison. The choice of spatial sign identifies the retained positive curl sector. It is distinct from the two chiral boundary labels.

Use proper time, absorb the slice volume factor into the spinor, and keep the inner product fixed. For each charged family $m=Y_f v/\sqrt2$ on a homogeneous real background. In the free block, with fixed $m>0$ and no applied fields,

$$
i\partial_\tau\psi=h\psi,\qquad h=mX+pZ,\qquad
P_i=\frac12\left(1+\frac{h_i}{\sqrt{m^2+p_i^2}}\right).
$$

The [propagator](../src/bhsm/systems/spin_transport.py) uses 368 interior steps. On each interval use the mean endpoint log radius to set $p_j$ and $\Delta\tau_j=T\Delta u_j$. For $\omega_j=\sqrt{m^2+p_j^2}$,

$$
U_j=\cos(\omega_j\Delta\tau_j)\,1
-i\,\frac{\sin(\omega_j\Delta\tau_j)}{\omega_j}\,h_j,
\qquad U=U_{368}\cdots U_1.
$$

This computes the retarded mode kernel $-i\Theta(t-s)U(t,s)$ in the rescaled first-order time equation. The product is unitary. Differentiate each factor, including $\omega_j$, and carry the state by

$$
P_f=U P_i U^\dagger,\qquad
\delta P_f=U\delta P_i U^\dagger+(\delta U)P_iU^\dagger+U P_i\delta U^\dagger.
$$

The first term comes from preparation. The last two survive when we hold the input spinor fixed. The complementary occupation $1-P_i$ is advanced by the very same operator. This is a finite, causal initial-value calculation. No vacuum or final spectral boundary condition is inferred from the stopped path. In particular, the existence results on the [different finite cover](../theory/ae31_c2_chiral_green_domain.md) supply no numerical data here.

## What changes sign

Write $z=\mathrm{Tr}(P_f Z)$, $\alpha=m/\omega_i$ and $\beta=p_i/\omega_i$. The [bounds](slice_bounds.md) cover **every** $0<m/p_i\le1000$ in this test. This wide range is a mathematical check, with no mass-unit calibration inferred. The table gives signs of the derivative of $z$. In structural charge units the pair's integrated current coefficient is $-2z$.

| Preparation or readout | Hidden | Visible |
|---|---:|---:|
| Hold the input spinor fixed and vary only the propagation | − | + |
| Prepare the initial positive state in each history and carry it forward | + | + |
| Replace it with the final positive state | − | + |
| Change of integrated energy and spatial stress of the carried pair | − | + |

On the hidden direction the initial preparation contribution dominates the propagation contribution. The carried response $\delta z/(\beta\alpha^2)$ lies between $9.398\times10^{-6}$ and $15.147\times10^{-6}$ even allowing the log radius and its variation to progress at different monotone rates between successive samples. A fresh final preparation gives approximately $-36.92\times10^{-6}$. The sign comparison concerns the **integrated coefficient** along a specified spin field. The local current density includes the changing volume. It does not inherit this reversal automatically.

For an independent forward check we used the saved $Y_f/Y_\tau$ ratios for all three families with the **dimensionless test choice** $m_\tau/p_i=1$ at the reference point. Each mass stays fixed under the variation. For the heavy slot the hidden direction gives $\delta z=4.3390\times10^{-6}$, of which the propagation term alone is $-2.8859\times10^{-13}$. The fresh final value is $-1.3053\times10^{-5}$. These examples illustrate the preparation dependence. The signs above follow from bounds independent of this scale choice.

## What the electromagnetic and gravitational equations receive

A closed slice requires charge accounting. In the [matched comparison](paired_source.md), add the selected occupation and remove its orthogonal complement on the same spatial spinor. Both total charge change and momentum density change vanish pointwise. The circulating current and the diagonal energy and pressure differences add. Write $x,y,z$ for the transported Pauli expectations, $V=2\pi^2R^3$ and $K$ for the unit spin field. In the proper frame,

$$
V\Delta\mathbf J=-2zK,\qquad
V\Delta T^{00}=E=2(mx+pz),\qquad
V\Delta T^{ij}=\Pi\delta^{ij}/3,\quad\Pi=2pz .
$$

The field $K$ has curl $2K/R$, exactly the spatial sector of the saved gauge calculation. The source coefficients satisfy $\Pi=-p j$ for $j=-2z$. Their derivatives must agree as well. The work identity $\dot E+(\dot R/R)\Pi=2\dot m x$ states exactly which energy exchange a varying mass would require. A curvature of spacetime or a received magnetic signal requires solving for the coupled fields.

The earlier [finite covariance comparison](slice_stress.md) supplies a further independent check. Its initial energy and second derivative of spatial stress, in their respective normalized units, equal the negatives of the three saved scalar coefficients. That comparison sums both spatial signs and the full spin multiplicity. It is separate from the polarized occupation swap here.

## What the inverse found

The [inverse](paired_source.md) first recovers $p=-\Pi/j$. The current slope gives $\dot j=-4my$, and the energy difference gives $E-\Pi=2mx$. When a pure pair is resolved these determine the missing mass and the entire two-component occupation. The same calculation recovers changes of radius, mass and state. The implementation checks recovery exactly after rounding a single complex spinor coordinate and its derivative to 32 significant digits. This preserves purity and tangency. The displayed summaries have 15 significant digits and should not be used as exact input to an ill-conditioned inverse.

There is a concrete limit. In a control with fractional occupations, assuming purity would return a squared mass of $75/7$ instead of $100$. Adding current curvature with known mass rate recovers $100$ and identifies the reduced occupation. A current slope can resolve a phase that a mass reading misses. Resolving the phase alone does not prove the state is pure.

## What BHSM must supply next

The [coupled follow-up](BHSM_COUPLED.md) tests items 2 and 3 together under explicit field and gravity assumptions. The physical source and boundary laws below remain open.

1. Derive which occupied state and reference the formation and enclosure dynamics prepare, and how their spin and phase change with the environment. The [available class of states](../theory/ae31_c2_fermion_hadamard_state_class.md) allows more than one choice. The sign test gives a way to distinguish them.
2. Use the responding background and the simultaneous inventories to calculate the spatial gauge and Higgs response with the actual enclosure motion. Retain both the supporting field and the deficit in the reference. Check the local balances, normalized charge and transverse vertex.
3. Supply the remaining stress and field equations and check their combined conservation before inferring a gravitational field. A localized enclosure requires its own surface terms. A mode covering the closed round slice cannot silently become a confined object.

The physical charged pole, anomalous moment, globally selected state and self-consistent metric remain open. No historical forecast, held-out observation or [formal release requirement](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) changed.
