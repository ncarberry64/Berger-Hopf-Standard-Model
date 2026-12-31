# Energy geometry and the spacetime differential

[Whole system](BHSM_SYSTEM.md) · [Earlier recovery study](BHSM_NONROUND.md) · [Continue](BHSM_CONTINUE.md#continue-with-local-geometry-and-flow) · [Checks](../tests/test_systems_local_geometry.py) · [Results](../artifacts/systems/local_geometry.json)

> Spacetime is the suit energy wears on the hypersphere surface
>
> — Norman P. Carberry, clarification after `dc1a2260`

## What the author means

**[Clarification on the skin](BHSM_FLOW_RECALL.md).** The seed belongs to the core fields. Only the hypersphere has a skin, which is spacetime itself. The local differential is a change in that same skin. All pressure, travel times and distances below refer to the spacetime side.

Norman P. Carberry’s [snowflake analogy](BHSM_ANGULAR_SUPPORT.md) after `2e49e00d` separates the seed from the pattern that forms around it. The seed represents the core geometry. The surrounding water crystals represent organized spacetime. **The excitation has intrinsic electric twist. Angular momentum belongs to the spacetime differential.** A measured pattern can depend on both the geometry and the incident flow.

In BHSM the underlying geometry is **pure energy with no spacetime of its own**. Both the parent and the particle knot can have spikes and gaps, at their respective scales. A loop in two dimensions is also possible. The hypersphere surface is where spacetime participates. Its continuing flow is forced around the energy geometry and through it wherever the geometry allows. A path entering a gap may pass through or turn back. Different paths can do both at once.

**What appears rounded is the surrounding spacetime differential.** In Norman's account this is how the flow organizes locally. The appearance does not require a distant observer to blur the spikes. A smooth outline alone cannot tell us which routes exist underneath it. Flow through a gap means that the arrangement admits a path for spacetime. The energy itself still has no spacetime interior.

**[Electric twist](BHSM_MIXED_FLOW.md)** belongs to the geometry of the excitation in Norman’s clarification. A surrounding flow may help form and sustain the excitation. A field representation of the twist requires a separate correspondence on the spacetime side.

This combines the [Aether clarification](BHSM_AUTHOR_AETHER_SCALE_CLARIFICATION_20260908.md), [core and surface distinction](BHSM_NORMAN_CORE_SURFACE_AMENDMENT_20261022.md), [knot and spacing](BHSM_KNOT_SPACING.md), [continuing induction](BHSM_INDUCTION.md) and [electric contact](BHSM_KNOT_RESPONSE.md). A gap in the energy arrangement need not break electric contact between the knot and the responding surface. A loop is an allowed example. Its presence alone does not select the electron or settle the minimum dimension of a persistent excitation.

The terms “spikes”, “gaps” and “loop” describe organization and possible paths. The calculations below put coordinates, measurable widths, time, speed and pressure on the **spacetime side**. The author has supplied the physical interpretation. The mathematical rule taking the energy arrangement to accessible spacetime paths and their local response remains open. This clarification does not assign a metric to the abstract core, equate the parent with the electron, or make either one a solid object embedded in a prior spacetime.

## What the earlier equations measured

In the [saved chart](nonround_history.md#coordinate-and-clock-conventions), $A,B,C,N,\beta$ depend only on time and the radial coordinate $\chi$. The two scale factors $A,B$ can move oppositely. After the [diagonal quotient](BHSM_AETHER_DIAGONAL_SP1_M4_ATTACHMENT_V15_50.md), every regular shell still has angular metric
$$
 h=r^2 d\Omega_3^2,\qquad r=AB/\sqrt{A^2+B^2}.
$$
At fixed time and $\chi$, the scalar curvature is $6/r^2$ everywhere on that shell. No number of additional radial terms will distinguish one tip from a nearby opening. The calculation also assumes one continuous shared contact. “Round” and “nonround” in the old files name **restrictions on the spacetime calculation**. Their field modes, clocks and work remain useful conditional comparisons. Neither reconstructs the pure-energy geometry.

In particular, the earlier 87.7% referred to an integral over the last quarter of $\chi$ in one test. It provides no fraction of flow going through gaps. The 24-fold change in available time with radial order concerns those constrained equations. It supplies no lifetime for the underlying pattern.

## What a radial total can hide

As a diagnostic, keep the [saved field](nonround_field.md) radial coefficients fixed. Use the unit three-sphere only as the earlier **test domain**. For $x\in S^3$, set $p=x_1^2+x_2^2$, $F=2p-1$. In coordinates $(\sqrt p\,e^{i\theta},\sqrt{1-p}\,e^{i\phi})$ the area element is proportional to $dp\,d\theta\,d\phi$, so $F$ is uniform on $[-1,1]$. Choose the same test region $F>0$ in both cases. Two unit-mean-square degree-one profiles are
$$
 Y_+=\sqrt2(x_1+i x_2),\qquad Y_-=\sqrt2(x_3+i x_4).
$$
They satisfy $|Y_\pm|^2=1\pm F$ and $|\nabla Y_\pm|^2=3\mp F$ by projection onto the tangent space. Let $E$ be the saved normal bulk field energy and $V$ its radial electric term, the integral of $NC|P|^2/(kr^3)$ in the complex normalization of the [solver](nonround_dynamics.md). This term multiplies $|Y|^2$. The other terms multiply $|\nabla Y|^2/3$. Thus the angular distribution with mean $E$ is
$$
 e_\pm=E\pm F\left[V-(E-V)/3\right].
$$
Integrating over $F>0$ gives shares $1/2\pm[V-(E-V)/3]/(4E)$. At the delayed tau endpoint of order 12, $E=3.773802$ and $V=0.085423$. The **same radial total** permits 42.42% or 57.58% in that region under these two test assignments. An equal incoherent mixture gives 50%. The [comparison](../scripts/bhsm_local_geometry.py) reads the initial and terminal states at orders 12, 13 and 14 without integrating the trajectories again.

The fixed region is an angular test, not an identified gap. These are alternative assignments to the field quadratic form. The [spin sum](passage_modes.md#normalize-the-two-vertices) can remove the directional difference. The calculation neither assigns those fractions to an actual particle nor selects a spin state. It shows why radial totals alone cannot determine a local load.

## What a gap can carry

A separate planar check uses the [stream function idea](obstacle_flow.md). Draw a passage on the accessible side with two facing tips. Take $0\le s,u\le1$, width $w=1/2+|s-1/2|$ and $y=w(s)(u-1/2)$. These dimensionless comparison coordinates describe the passage only. They assign no size, distance or material law to pure energy.

For a route control $0\le a\le1$ put
$$
 \psi=4u(1-u)[1-(1-a)s^2],\qquad
 (j_s,j_y)=(\partial_y\psi,-\partial_s\psi)
$$
with derivatives taken in $(s,y)$. This flow has zero divergence, is tangent to both sides, and has continuous normal flux across the section at the tips. Use one-sided derivatives there. All cases have the **same inlet velocity profile**, with unit inward flux in the lower half and unit outward flux in the upper half.

A streamline entering at level $0<\psi<1$ can reach the far end when $\psi<a$. For $\psi>a$ it reaches $u=1/2$ where the longitudinal velocity vanishes and it turns back. The separating level carries zero measure. Stream function differences count the incoming flux.

| Chosen control | Passes through | Turns back | Net at inlet |
|---|---:|---:|---:|
| 0 | 0 | 1 | 0 |
| 1/2 | 1/2 | 1/2 | 0 |
| 1 | 1 | 0 | 0 |

The through case has a counterstream from the far end. This is a continuity check with different downstream conditions. The control specifies the routing by construction. BHSM still has to derive the allowed paths and select the flow. No measured coefficient, universal split or physical spacetime current is inferred.

## Where to continue

The [next study](BHSM_SPIKES.md) derives a conditional route split, tests the local rounding and stress at sharp ends, and checks the electric current against a saved history with winding preserved.

1. Record which regions of the surrounding surface can connect around a feature, pass through an opening, or lead back to the same side. Keep parent and knot arrangements separate. The [offset sheets](graphene_registry.md) offer a precedent for how alignment matters.
2. Derive the surface conditions from the energy arrangement and the continuing parent flow. Compare cases with the same exterior data and different connections. Track directional crossing, return, diversion, circulation, and the force exerted at electric contact. Use a moving cut if the contact moves.
3. Ask whether the resulting flow forms the local differential and restores it after disturbance. Measure its contour before averaging. Test the knot's charge, winding, stress and energy on that same history. Keep the [previous clock and work checks](BHSM_NONROUND.md) as controls.

The proposed local rounding is still to be derived. The checks here establish what the earlier projection loses and what a total flux fails to distinguish.
