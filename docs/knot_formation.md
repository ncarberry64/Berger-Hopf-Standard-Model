# Can a differential in the parent flow form a knot?

[Main study](BHSM_KNOT_RESPONSE.md) · [Parent response](parent_support.md) · [Calculation](../src/bhsm/systems/knot_formation.py) · [Independent checks](../tests/test_systems_knot_formation.py)

Norman places the flow before the knot. The geometry blocks, diverts and combines parts of the continuing flow at the surface. The scientific question is whether these changes can make an initially unlinked direction become linked without removing electric contact.

**A passage is possible in the existing spatial spinor modes.** At a cancellation point the direction of one component becomes undefined while the full density stays positive. The calculation below works backward from that transition and then forward through it. It identifies a possible history near the event. It does not derive the incoming amplitudes from an actual obstacle.

## What ordinary diversion cannot do

Advection by a smooth invertible flow simply composes a continuous direction field with a family of maps starting at the identity. This preserves its Hopf integer on a closed three-sphere. Deforming streamlines or narrowing a passage is not sufficient. Some possibilities are coherent cancellation where a direction ceases to exist, exchange of organization across an open boundary, or a singular change in the map. Electric charge obeys its own conservation equation throughout.

The [saved obstacle](obstacle_flow.md) sends one third through and two thirds around in the quarter-conductance example. Both senses of circulation and zero circulation are compatible with those numbers. [The earlier fold calculation](BHSM_LONGITUDINAL_THREADING_COEXACT_ROTATION_GATE_V14_86.md) also separates a gradient from a rotational mode. We cannot treat flux fractions as complex amplitudes. A physical scattering calculation has to supply the relative phase, orientation and spinor overlaps.

## The two spatial paths already present

Use spatial angle $\chi$, direction $\hat r$, $c=\cos\chi$, $s=\sin\chi$, volume $V=2\pi^2R^3$ and $\tau=t_{\rm proper}/R$. The [previously checked spatial modes](bubble_transport.md) are the columns of $U_\pm=\cos(\chi/2)I\pm i\boldsymbol\sigma\cdot\hat r\sin(\chi/2)$ with dimensionless Dirac eigenvalues $\pm k$, $k=3/2$. Use the smooth plus frame to compare directions. The relative matrix

$$
 W=U_+^\dagger U_-=cI-i\boldsymbol\sigma\cdot\hat r\,s
$$

is a smooth map of degree $-1$ with the orientation of the [saved compact lift](knot_lift.md). This is a geometric difference between the two available paths. It does not mean that an occupied direction already has a nonzero winding.

Let $\xi=(1,0)^T$. In the plus frame the upper column $a\xi-dW\xi$ never vanishes for $|a|\ne|d|$. For $|a|>|d|$, shrink the second term to zero to get degree 0. For $|a|<|d|$, shrink the first to get degree $-1$. At equality a zero is possible since $W\xi$ covers the unit three-sphere exactly once. For a unit column $z$, the real spin direction $z^\dagger\boldsymbol\sigma z$ is a Hopf projection. The degree of the column multiplies the linking integer of this projection.

A change of spatial spin frame can shift both column degrees. We use their **difference**, with the lower column nonsingular. Indeed the unique $SU(2)$ completion of a unit column transforms by the same left multiplication on both columns. In their relative product this multiplication cancels. Smooth common electric rephasing has no winding on $S^3$ and cannot change the integer. The statement uses the chosen local rest decomposition. It is not a new invariant under arbitrary changes of observers or an electric charge assignment.

## A crossing with charge still present

Specify data at the event in the original frame,

$$
 u=A(U_+-U_-)\xi/\sqrt V,\qquad
 w=i b U_+\xi/\sqrt V,\qquad 2A^2+b^2=1,\quad A>0,\quad b\ne0.
$$

The norm follows from the vanishing average of $c$. At the north pole the upper column is zero but the full density equals $b^2/V$. Elsewhere the upper column is nonzero. In the plus frame and local coordinates $X=\chi\hat r$, the three spatial derivatives of $\sqrt V u$ are the columns $iA\sigma_j\xi$. The lower-to-upper Dirac term at the event is $-i(RD)w$, giving real component $k b\xi/\sqrt V$. The mass and electric potential multiply $u$ and hence drop out **at this point**. The field need not vanish. We take the spatial vector potential regular and zero at the node in the specified data, as at the pole of the regular axial control. A change of gauge transforms the spinor derivative too.

Using real coordinates $(\Re u_1,\Im u_1,\Re u_2,\Im u_2)$ on the rescaled column, its Jacobian in $(\tau,X_1,X_2,X_3)$ has determinant $k b A^3$. Components of the time derivative tangent to the span of $i\sigma_j\xi$ leave this determinant unchanged. Additional transverse terms from the actual moving geometry must be tested. The simple zero persists under sufficiently small smooth perturbations that keep opposite sides of the crossing distinct.

For $b<0$ the north-pole real component goes from positive to negative. An equivalent local deformation is $A(I-W)\xi+kb\tau\,\xi$. Outside a small ball the unchanged column stays away from zero, and the invertible linear term controls the zero inside. The deformation therefore gives the same degree jump for any smooth solution with this first derivative. The lower column stays nonzero for a short interval by compactness. Before the event both degrees are zero in the plus frame. Immediately afterward the upper degree is $-1$. Reversing $b$ reverses the passage. For the unit test $A=2/3,\ b=-1/3$ the determinant is $-4/27$ in these units and the center density is $1/(9V)$. Neither amplitude was inferred from the obstacle fluxes.

Subtract a spatially uniform, orthogonal reference leg $(U_+\xi_\perp,0)/\sqrt V$ of the same charge at the event. It has zero spatial current there. The charge, radial current and enclosed flux from these data are

$$
 \rho=-2qA^2 c/V,\qquad j_{\hat r}=2qAb s/V,\qquad
 Q(\chi)=-4q A^2\sin^3\chi/(3\pi).
$$

**Correction after `77bd7987`.** The earlier checkpoint counted twice this cap charge. The [current record](../artifacts/systems/knot_response.json) corrects both time directions. The shell volume is $4\pi R^3\sin^2\chi\,d\chi$. The corrected northern charge at the event is $Q_N/q=-16/(27\pi)$. Use the [new continuity check](flow_winding.md) for this quantity. The local density, radial current and crossing determinant are unchanged.

Thus the electric field $E=Q/(4\pi Z R^2\sin^2\chi)$ remains coupled and is regular at the poles. The density rate on the fixed round chart is $V\partial_\tau\rho/q=-4kAb c$, which cancels the spatial divergence $6Ab c$. The total signed charge is zero. No charged particle is created from an uncharged spin direction. The contact has transported charge and acquired a different relative pattern.

## What this does and does not select

The crossing derivative is independent of the three masses for these data. The [family response](joint_caps.md) can subsequently distinguish them. A new winding in an occupied component is possible because the parent already provides spatial modes with different geometric organization. We still need an actual surface history that mixes those modes to the required cancellation, suppresses subsequent undoing and preserves the linked direction in its evolving environment. The [loaded mode calculation](bubble_correction.md) already shows leakage outside the two-mode subspace. The finite-time free propagation in the tests verifies the local signs only. No charged evolution is claimed to stay in that subspace.
