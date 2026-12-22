# Does the current require a change in shape?

A circulating electric current can carry no net charge and still produce directional stress. In the comparison below, a single driven electromagnetic mode starting from zero field is incompatible with an exactly round metric if all other stresses remain isotropic. The first visible change of the ratio of the two lengths appears at fourth order in elapsed time.

[Spatial current](slice_current.md) · [Stress from a matched occupation](slice_stress.md) · [Gravity calculation](../src/bhsm/systems/axis_gravity.py) · [Independent curvature tests](../tests/test_systems_axis_gravity.py)

## Which geometry is being tested?

The [archived charged domain](../theory/ae31_c2_chiral_green_domain.md) has round spatial slices. To test the effect of unequal stresses, allow a second spatial scale in a **conditional four-dimensional Einstein comparison**. This comparison requires a local metric equation, a common normalization of the complete conserved source, and compatible initial data. The [stratified action](../theory/ae4_stratified_dirac_zeta_induced_owner.md) leaves the full induced domain and physical scale open. The [action history](BHSM_STRATIFIED_DIRAC_ZETA_MICRO_SOURCE_V14_63.md) distinguishes higher-dimensional Einstein terms from intrinsic matter. It supplies no license to equate their coefficients. The [diagonal internal fiber](BHSM_AETHER_DIAGONAL_FIBER_DIRAC_LIFT_V15_55.md) remains round. Neither spatial length below changes the internal family labels or hierarchy weights.

Use proper time and left or right invariant forms oriented so that $d\omega^3=2\omega^1\wedge\omega^2$ and cyclic permutations. Put

$$
 ds^2=-dt^2+A^2[(\omega^1)^2+(\omega^2)^2]+C^2(\omega^3)^2,\qquad
 V=2\pi^2 A^2 C .
$$

Take $A,C>0$, $h=\dot A/A$, $k=\dot C/C$, $\theta=2h+k$, $q=C^2/A^4$. The unit spatial frame has commutators $[e_1,e_2]=-2C e_3/A^2$, $[e_2,e_3]=-2e_1/C$, $[e_3,e_1]=-2e_2/C$. For structure coefficients $c_{ij}^l$, the spatial connection satisfies $2\Gamma_{ij}^l=c_{ij}^l-c_{jl}^i+c_{li}^j$. Its two independent spatial Ricci entries are

$$
 r_t=4/A^2-2q,\qquad r_l=2q,\qquad {}^{(3)}R=8/A^2-2q .
$$

This also follows from the [Berger scalar formula](BHSM_HOPF_U1_OBSTRUCTION_DIAGONAL_LOCKING_V14_73.md) after converting its coframe normalization by $L_2=A/2$, $L_1=C/2$. The round scalar is $6/A^2$.

## Evolve the geometry and test the constraint separately

Assume the total stress in the proper frame has diagonal entries $(\rho,P_t,P_t,P_l)$ and no current of momentum. Both pressures and the energy density are per physical volume. Mixed components of the Einstein tensor vanish in this geometry, so any residual off-diagonal or momentum source must be addressed separately. A local moving enclosure can violate the required spatial homogeneity even with zero integrated momentum.

For $G_{\mu\nu}+\Lambda g_{\mu\nu}=\kappa T_{\mu\nu}$, the time equation is

$$
 F=h^2+2hk+4/A^2-q-\kappa\rho-\Lambda=0.
$$

The spatial equations alone give the rates used in the calculation,

$$
\begin{aligned}
 2\dot h &= \Lambda-\kappa P_l -3h^2-4/A^2+3q,\\
 \dot k &= \Lambda-\kappa P_t-\dot h-h^2-hk-k^2-q.
\end{aligned}
$$

They imply, for $D=k-h$ and an unaccounted energy input per volume $B$,

$$
 \dot D+\theta D=\kappa(P_l-P_t)-4(q-1/A^2),\qquad
 \dot F+\theta F=-\kappa B,
$$

$$
 B=\dot\rho+2h(\rho+P_t)+k(\rho+P_l).
$$

Thus a constraint violation can arise from omitted energy exchange. For a closed solution $B=0$, initial $F=0$ is preserved. At fixed $A=C$ and $h=k$ the evolution requires $P_l=P_t$ for $\kappa>0$. Averaging the pressure before checking the difference would erase the equation being tested.

The [symbolic test](../tests/test_systems_axis_gravity.py) obtains the four-dimensional Ricci tensor directly from all frame commutators including $[e_0,e_i]=-H_i e_i$. It checks both spatial equations, every mixed component, and constraint transport with an arbitrary energy leak. The dimensionless calculation also tests a density perturbation deliberately off the constraint.

## Why a single field cannot launch on a permanently round solution

For this step assume a single local Maxwell mode with a constant positive kinetic coefficient. Take its covector potential as $a\omega^3$. The unit axial component is $a/C$ and the magnetic component is $2a/A^2$. Its electric and magnetic vectors are parallel. The field contributes pressures $P_t=\rho_{\rm EM}$ and $P_l=-\rho_{\rm EM}$.

Write $J$ for the integrated matter current along the axis in the same field convention. Minimal coupling contributes $-aJ/C$ to the canonical energy at fixed spinor and field coordinates. At round geometry the uncoupled homogeneous spinor stress is isotropic. Differentiating the interaction with respect to $\log C$ gives a further $-aJ/C$ in $V(P_l-P_t)$. This term belongs to the matter stress exactly once.

Set $A=C=R$, $d\eta=dt/R$ and write a prime for $d/d\eta$. Let $N>0$ include the volume of the unit sphere in the Maxwell coefficient. The conformal Lagrangian for the mode has terms $N(a'^2-4a^2)/2+aJ$. Its field equation and proper energy obey

$$
 N(a''+4a)=J,\qquad E_{\rm EM}=\frac{N}{2R}(a'^2+4a^2).
$$

With no other directional stress, the combined difference is

$$
 VR(P_l-P_t)=-aJ-N(a'^2+4a^2)
 =-\frac{N}{2}\left[(a^2)''+16a^2\right].
$$

Round compatibility therefore requires $a^2$ to be a nonnegative harmonic function of conformal time with angular frequency four. Any regular zero of $a$ gives zero initial data for both $a^2$ and its derivative. Uniqueness forces $a=J=0$ throughout that interval. A nonzero compatible profile can hold only on an interval shorter than $\pi/4$ in conformal time for regular endpoint data. Short intervals with nonzero initial fields still require a matter equation capable of supplying the corresponding current.

For $a(0)=a'(0)=0$ and smooth $J(0)=J_0\ne0$ the field initially satisfies $a=J_0\eta^2/(2N)+O(\eta^3)$. Thus

$$
 VR(P_l-P_t)=-\frac{3J_0^2}{2N}\eta^2+O(\eta^3).
$$

In the axisymmetric equations, starting at $A=C=R_i$ with equal expansion rates and otherwise isotropic stresses, this implies

$$
 \log(C/A)=-\frac{\kappa J_0^2}{8N V_i R_i^3}\,t^4+O(t^5).
$$

Here time is measured from launch, and the homogeneous bare matter anisotropy is assumed smooth and zero at equal lengths. The curvature and bare shape-restoring terms enter at higher order. This is an onset test. It explains why a short run can conceal a real stress imbalance when only the final radius is inspected.

The exclusion applies to this single mode with the specified kinetic term and no compensating directional stresses. An enclosure, additional fields, other currents or a different metric law can change the result. The [archived gauge analysis](../theory/ae3_c2_coexact_gauge_form_shape.md) supplies the spatial curl sector and records the unresolved Lorentzian normalization. The field and Einstein coefficients in this comparison remain conditional.
