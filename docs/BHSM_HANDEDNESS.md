# What handedness means for the electron in BHSM

[Whole system](BHSM_SYSTEM.md) · [Charge at the two ends](differential_link.md) · [Selection and recovery](BHSM_SELECTION.md)

**Norman P. Carberry’s clarification.** A stable electromagnetic excitation has no inherent left or right version of its geometry. The electron and positron share the same underlying geometry. Their surrounding spacetime differentials have opposite handedness, which manifests as opposite electric charge. A brief reversal of the surrounding electric field’s twist leaves the charge unchanged unless the underlying charge relation changes. Norman describes flavor in the neutrino and quark sectors as a threefold handedness. These are physical proposals in BHSM. The preceding computations did not derive them.

**Follow-up.** The [opposite charge study](BHSM_LOOP_CHARGE.md) tests the phase relation and derives a separate continuous bound for the finite radial dynamics. It also tests two new launches with no initial local electric field.

## One loop, two ways through

Imagine a loop in water. The water can pass through the opening from either side. The loop has no preferred entry side. We perceive direction by following the water relative to the loop. In Norman’s analogy the same pure-energy geometry admits both arrangements of the surrounding spacetime differential.

Reversing the passage while keeping the reference fixed changes the physical flow. Walking around to look from the other side only changes our description. The charge assigned to the same particle must survive the second operation.

One way to test the distinction is to count passages through the **same local opening**, with its motion subtracted. If $F_+$ and $F_-$ are the two nonnegative rates, $F_+-F_-$ detects a directional imbalance while $F_++F_-$ counts total passage. At equal normal speeds the two streams contribute to pressure with the same sign. To compare directions without making the sign depend on which side we call positive, one can compare the imbalance to a second signed reading tied to the parent. Reversing both coordinate labels leaves their product unchanged. This is a candidate test. BHSM still has to identify the physical reference and the relevant paths.

The [saved parent flow](circulation_streams.md) illustrates why the choice of opening matters. About 355.03 model energy units pass each way through the middle cut per optical time. Net energy transfer there is zero and normal pressure is positive. The child half still has a signed charge. The entire middle cut therefore cannot identify charge by net energy throughput. A local path through the child could be different. The maps have yet to establish that correspondence.

## What distinguishes the two states

Write $G$ for the same pure-energy geometry and $\mathcal D_\pm$ for the two oppositely handed arrangements of spacetime around it. With $e>0$, the proposed identification is

$$
 (G,\mathcal D_-)\longmapsto Q=-e,\qquad
 (G,\mathcal D_+)\longmapsto Q=+e .
$$

The signs follow the electric charge convention. No assignment of clockwise motion to a particle has been made. Looking at a loop from the other side changes how circulation appears. It cannot turn an electron into a positron. An actual change of a local charge from $-e$ to $+e$ would require compensating transfer of $2e$ elsewhere in a closed parent. The displayed relation labels the states. Deriving the distinguishing property of $\mathcal D$ before measuring $Q$ remains open.

## Which quantity changes sign?

A seed may have structure, an axis or an intrinsic electric twist without its shape selecting a left hand over a right hand. Do not give stable electromagnetic geometry an independent handedness label. Keep the following readings separate.

| Reading | What the existing work says |
|---|---|
| Electric charge | The adopted electric generator gives opposite signs at the two ends of a charged transition. |
| Angular momentum | The surrounding spacetime differential carries it. Opposite charge assignments can have the same response to a full turn. |
| Winding of the charged wave | A phase can wind five times in the chosen spin frame even as the charge spreads. The integer is a preparation label. |
| Handedness of the surrounding field | The signed quantity $E\cdot\operatorname{curl} E$ measures a property of the electric field at a given time. It can reverse during a disturbance. |

The [transition calculation](differential_link.md) already gives a way to **represent** the sign distinction. For a transition $X=uv^\dagger$, write $a,b$ for inclusion of its added and removed endpoints in one enclosure. The electric transformation is $X\mapsto e^{i(b-a)\alpha}X$. In units of the positive elementary charge, the local reading is $b-a$. Exchanging the ends reverses the sign. Either single end acquires the same minus sign under the spinor representation of a full turn. The entire transition is neutral. This calculation assumes the generator and its unit. It does not establish that a reference vacancy is a physical positron.

## A test using the saved motion

At two times in the [same disturbed trajectory](selection_radial.md), the field’s handedness is of opposite sign throughout the represented region. Convert the stored positive child contrast to the adopted negative electron sign. The resulting charge is for one half of the geometry and need not equal an isolated elementary unit.

| Optical time | Sign of $E\cdot\operatorname{curl}E$ | Enclosed charge in positive charge units |
|---|---|---:|
| $\pi/4$ | Positive | −0.968417 |
| $23\pi/64$ | Negative | −0.972433 |

The [saved comparison](../artifacts/systems/selection.json) therefore separates charge sign from this particular field measurement. There is a second check directly from the equations. Reversing the electromagnetic source and both fields changes the flux through a fixed outward boundary to its negative, but $(-E)\cdot\operatorname{curl}(-E)=E\cdot\operatorname{curl}E$. A spatial reflection of the complete configuration changes the sign of this field measurement while preserving the charge integral on the reflected region. These operations have distinct effects. Neither identifies a handed shape for the seed.

The previous [limit on continuous electric contact](selection_twist.md) applies to its specified field pattern. It cannot be used to require a fixed sign of that field measurement for electron persistence. The separate angular growth, energy and charge calculations at `597cfcc8` retain their original assumptions and values.

## Could the charge sign have changed between samples?

The [sign check](../scripts/bhsm_handedness.py) reads the existing histories without evolving the particle again. Let $f,g$ be the two unit occupation densities on the optical chart, $\rho=f-g$, and $C=\int_{y>1/2}\rho$ the recorded contrast. The charge of this half is $-eC$. Define the signed dipole $D=\int(y-1/2)\rho$. Bounding $y$ separately on both halves gives

$$
 D=\int y(f-g)\le\tfrac12+\tfrac12 C .
$$

The conserved currents have speed at most one and $|\nabla y|=2\sqrt{y(1-y)}\le1$. Thus $|\dot D|\le2$ in optical time. The distance to the nearest saved sample is at most $\pi/128$. The smallest saved dipole is 0.69947. If the worst absolute error in those dipole samples is $\epsilon$, then throughout the cycle

$$
 C\ge 2(0.69947-\pi/64-\epsilon)-1.
$$

An error below 0.15 would suffice to exclude any reversal of this half-volume charge. The [recorded threshold](../artifacts/systems/handedness.json) is conditional. The numerical refinement comparison is encouraging but supplies no certified error enclosure. This test concerns net charge inside a region. It cannot derive a microscopic electron or its charge quantum.

## What to derive next

Find a directional observable of the surrounding spacetime differential that distinguishes the two states of the same seed independently of charge. It must survive a temporary reversal of field twist and change sign under exchange of the two charge relations. Check it against signed electric flux through the same moving enclosure, track any charge that actually crosses the boundary and keep the whole parent balanced. Defining handedness by the measured charge alone would relabel the observation without explaining it.

For flavor, the [existing order-three construction](bhsm_triality_generation_scale_architecture_v6_2_0.md) gives three sectors that could serve as mathematical labels. The [family audit](../theory/ae3_family_noncentral_return_provenance_audit.md) leaves their distinct physical responses open. A translation must specify what cycles among the three, how the [neutrino states](bhsm_neutrino_relational_identity_v10_1.md) propagate and how the [quark bases](weak_mixing.md) are read out. Counting three labels does not supply those operations. Keep this proposal separate from the left and right chiral representations in the existing weak interaction calculations.
