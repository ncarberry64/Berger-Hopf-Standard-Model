# Can a charged disturbance organize the flow without an incoming signal?

[Evolving parent](BHSM_EVOLVING_FLOW.md) · [Stationary marker](equilibrium_marker.md) · [Transverse motion](formation_shear.md) · [Calculation](../src/bhsm/systems/formation_phase.py) · [Tests](../tests/test_systems_formation_phase.py)

**Use the [corrected preparation](coupled_shift.md#correct-the-phase-launch) for new work.** The normal momentum one-form requires $S^3$ in place of the outer $S^2$ below. The [coupled calculation](coupled_response.md#constraint-and-launch) applies the correction. This page records the earlier scalar comparison.

**A change in the phase of the charged pair can start the surrounding paths moving differently.** On the smooth comparison, the paths receive no initial perturbation. Charge density, current and electromagnetic fields are also unchanged at launch. Momentum and pressure change immediately. A disturbance develops in the flow as the geometry responds. One circuit later, a length measured at the charge boundary has nearly recovered while much of the flow disturbance remains.

This is the formation of a *disturbance* around the existing [smooth balance](circulation_streams.md). It does not assume the [archived starting populations can produce that balance](formation_inventory.md). The smooth comparison has no independent material edge. Its zero of signed charge is a marker, whose physical identification with the boundary of an electron remains open.

## Prepare only what the constraints allow

Use $y=\cos^2 x$, angles $\phi,\psi$, background spatial factor $S(y)$ and the [two signed columns](circulation_moving.md). Write $f_1=f(y)$ and $f_2=f(1-y)$ for their positive density magnitudes. The two contributions to charge carry opposite signs. Their contributions to the first angular current have the same sign convention, $j_1(y)$ and $j_2(1-y)$. Let $F_a=f_a/S^2$.

Multiply each charged column by $\exp(i\epsilon\alpha_a)$, with positive Fourier term $\alpha_a=-iH_a(y)\exp(i\phi)$ and with its complex conjugate added. This changes the relative phase at fixed canonical electromagnetic data. A simultaneous gauge transformation of the vector potential would describe a different initial prescription. Every bilinear without a derivative is unchanged. Gauss's law therefore needs no change to the electric field.

In the [symmetric stress](circulation_stress.md) the phase gradient adds to the mechanical derivative. It changes the energy density by the current contracted with that gradient. The two halves of the momentum variation give the same contribution since $\{\alpha^i_{\rm Dirac},\alpha^j_{\rm Dirac}\}=2g^{ij}$. The optical momentum one-form changes by $f_1\,d\alpha_1-f_2\,d\alpha_2$. The energy change has positive harmonic

$$
 \delta E=j_1(y)H_1+j_2(1-y)H_2 .
$$

For zero shift and initially isotropic extrinsic curvature, the momentum constraint in optical units is $2S^2 d(\delta\dot S/S^2)=\gamma\delta J$. Consequently $\delta J/S^2$ must be a gradient. Its curl vanishes exactly when $F_1' H_1=F_2' H_2$. Choose

$$
 H_1=F_2'g,\qquad H_2=F_1'g,\qquad
 i\delta\dot S=\tfrac{\gamma}{2}(f_1H_1-f_2H_2).
$$

This also satisfies the radial momentum equation, which would be missed by checking only the angular integral. Use the first three regular radial functions $g=\sqrt y\,p_2(y)$ with polynomial degree at most two. This is the smallest such polynomial space with room for the two independent dipole constraints below. The initial profile is specified before computing any growth rates. The overall perturbation size is arbitrary and infinitesimal. Set the norm of the two columns' four harmonic components to one when quoting coefficients.

## Evolve the constrained scalar system

Keep the two charged columns, the Maxwell field, the unaltered passing population, and the lapse and scale of the [marker calculation](equilibrium_marker.md). Reuse its normalized symmetric matrices $\mathcal H,\mathcal G$ and its measured stationary charge derivative. Keep the degree-one lapse. Fix the degree-one spatial variation to zero. In the remaining dynamical variables $x$ the time form $G$ satisfies $G^2=1$. Write $h$ for the normalized lapse vector. With $C$ the lapse rows acting on the dynamical variables, set $A=G\mathcal H_{xx}$ and $B=GC^T$. Then

$$
 i\dot x=Ax+Bh,\qquad Cx=0,\qquad CB=0 .
$$

The last identity is checked numerically. Differentiate the constraint twice. This gives $CAx=0$ and

$$
 h=-(CAB)^{-1}CA^2 x,\qquad i\dot x=[A-B(CAB)^{-1}CA^2]x .
$$

For $N$ scale profiles above degree one the two constraints have $2N+2$ rows. The initial scale and its speed supply $2N$ unknowns. Project off their columns to obtain the two compatibility equations on $g$. The two lower coefficients are then fixed by the highest one. In the unit harmonic basis of degrees 1, 3 and 5 the normalized weights are $(1.74175716,0.98531553,1.96095823)$. Check the energy and the scale speed against the independent formulas above.

The release starts with zero transverse electromagnetic and path perturbations. Along every path the causal solution of the [optical transport equation](selection_rays.md#an-imposed-change-the-rays-can-feel) follows from the lapse history. Equivalently, for the [signed path variables](selection_joint.md#let-the-rays-respond-rather-than-reassigning-their-weights),

$$
 r_k(t)=-i\int_0^t e^{-ik(t-s)}\Sigma_k C_k h_{\rm physical}(s)\,ds .
$$

These variables act back on the lapse constraint. No angular pulse, absorption or timing is supplied. Diagonalize the generator on the null space of the stacked $C,CA$ and compare its propagation with a matrix exponential. For the conjugate direction on the opposed axis use exchange of the columns and reversal of passage. The normalization concerns one positive Fourier coefficient.

## An apparent return and a slowly growing component

The fractional circumference at the charge zero is $d=u(1/2)/S(1/2)+\delta\rho(1/2)/\rho_0'(1/2)$ in the fixed time convention. The nonconstant scale is part of the solution. The parent volume has zero first variation for this angular harmonic. The table gives norms or absolute values, per unit release, from 129 samples over $0\le t\le2\pi$. The path density norm uses the resolved orthonormal spatial coefficients in unweighted optical energy units.

| Quantity | Sampled maximum | At $2\pi$ |
|---|---:|---:|
| Circumference change | 0.115191 | 0.00030374 |
| Signed density change | 1.875115 | 0.00331091 |
| Transverse vector potential | 0.00006654 | 0.000000805 |
| Path density change | 1.797885 | 1.401099 |
| Spatial scale change | 0.00006710 | 0.00001732 |
| Relative lapse change | 0.00013424 | 0.00004081 |

A first-order charge integral over either complete half still vanishes. The small endpoint change of circumference alone is inconclusive. In particular a bound state could continue to oscillate.

The [previous growing frequency](equilibrium_marker.md#growth-and-balance) need not be excited by an arbitrary release. To check this directly, let $v$ be its full column including the lapse, and $x_0$ the full release. The matrices are real symmetric in the frequency convention, so the coefficient in $d$ is

$$
 d(v)\,\frac{v^T\mathcal G x_0}{v^T\mathcal G v}.
$$

Use a transpose, since the two factors pair the same complex frequency. An independent decomposition in the allowed subspace gives the same coefficient within $2\times10^{-16}$. Its magnitude is $3.96898\times10^{-7}$, small and nonzero. The rate is $0.000180996$ per optical time. In these projections no other growing frequency exceeds $10^{-8}$ and the sum of the other absolute circumference coefficients is about 0.368. The existence of this projection precludes linear recovery of this release in the scalar calculation. It gives no lifetime for a physical excitation.

The two resolutions use (12, 19, 45, 44) and (14, 22, 50, 48) for non-dipole metric profiles, spin, Maxwell and path integration. The endpoint circumference changes by less than $2\times10^{-12}$ between them. Both the signed quadratic energy and angular form drift by less than $10^{-12}$ over the sampled circuit. As a separate check of the [formation bound](formation_inventory.md#a-separate-directional-test-for-the-smooth-case), unrounded stationary fields give $\int y^{3/2}T^{0\hat\phi}_{\rm charged+field}\,dy=4.64211486088$.

**The charged phase also sources a transverse distortion.** The initial energy and momentum constraints permit these data, but the later scalar evolution cannot meet all the spatial gravity equations. The [first shear calculation](formation_shear.md) derives the missing response and returns its leading force to the charge. A full recovery test must evolve all of them on the same geometry.
