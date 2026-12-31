# Where the disturbance goes and what it can restore

[Study](BHSM_DIRECTIONAL_FLOW.md) · [Coupled equations](directional_flow_equations.md) · [Flux calculation](../src/bhsm/systems/directional_flux.py) · [Checks](../src/bhsm/systems/directional_audit.py) · [Numerical record](../artifacts/systems/directional_flow.json)

## Follow the energy in two different ways

The work done **on** a sector is a change of its energy integrated over the parent. The work crossing a surface measures transport within the same parent. A disturbance can cross a surface many times without changing its total energy. Keep those budgets separate.

For the original release the ray oscillators start empty and have 0.36160 optical units at the end. Their highest sampled energy is 0.48363. The values in `cases.base.trace.ray_energy`, saved every eighth reporting interval, suffice to see the reversals. Sum the positive consecutive changes and the magnitudes of the negative changes separately. They give about **1.27941 received and 0.91781 returned** to the coupled system. Finer sampling can only increase both sums before rounding. The same calculation for the disturbed circulation gives 0.001365 received and 0.000976 returned. These exchanges include interactions with geometry. They cannot all be assigned to the wave's projection onto the target.

For a spatial test take the fixed region $y>c_b$, with $c_b=3/4$ inside the child half $y>1/2$. The cut is a diagnostic choice. At $1/2$ the reflected system gives equal ray fluxes and zero signed tensor flux by symmetry. The choice of an interior cut makes the local redistribution visible. Neither cut opens the closed parent.

### Waves of directional strain

The kinetic term of the [shape equation](directional_flow_equations.md) pairs with the principal spatial term $-\partial_y(4y(1-y)\partial_y)$ in the radially parallel orthonormal frame. Integration by parts on $[c_b,1]$ gives the outward canonical work rate

$$
 \Phi_T=\left.\frac{4y(1-y)}{\gamma}\,\dot T:\partial_y T\right|_{c_b}.
$$

The sign is positive for a packet moving toward decreasing $y$. A check independent of the time integration uses $H_{ij}=4c_b(1-c_b) T_i:T_j'$ at the cut. Its antisymmetric part satisfies

$$
 H_{ij}-H_{ji}=(\Omega_j^2-\Omega_i^2)\int_{c_b}^1 T_i:T_j\,dy .
$$

Here we integrate the positive and negative parts of the **net** tensor flux. This split cannot count counterpropagating waves separately when they interfere. It measures quadratic work on the chosen reference. It supplies no gauge-independent local gravitational energy.

### Passing rays

Use the same positive frequency matrices $C_k$ and oscillator data $r_k,\dot r_k$ as the coupled evolution. For each pair of angular labels put $b_k=C_k^+a_k$, with $+$ the minimum-norm inverse. On the retained orbit span $C_k b_k=a_k$. With zero incident perturbation the corresponding transported intensity change is

$$
 \delta I=2Z\sum_{k>0} b_k^T
  [ k^2r_k\cos(k\theta)-k\dot r_k\sin(k\theta)] .
$$

Applying $\partial_\tau+\partial_\theta$ gives the negative path derivative of the driven ray Hamiltonian times $Z$. The mean harmonic is absent. The normalization $2k^2\langle Z b_k b_k^T\rangle=\mathrm{Id}$ gives $\int \delta I^2/(2Z)=E_R$ after averaging over labels and phase. The integrand is a **signed** perturbation work density, defined by continuity at $Z=0$. The intensity including the linear response passes a separate positivity check below.

With $v_r$ the radial component of the unit direction on the sky, $\dot y=2\sqrt{y(1-y)}v_r$. At the cut use

$$
 \Phi_{R,\mathrm{out}}=2\sqrt{c_b(1-c_b)}
 \int_{v_r<0}|v_r|\,\frac{\delta I^2}{2Z}\frac{d\Omega}{4\pi}.
$$

Use $v_r>0$ for incoming work. The sign of $\sin(2\theta)$ reverses between the hemispheres. The test compares two sky quadratures and verifies the normalization independently.

| Trial | Ray work out | Ray work in | Tensor work out | Tensor work in |
|---|---:|---:|---:|---:|
| Original release | 2.760433 | 2.808902 | 0.054023 | 0.053298 |
| Disturbed circulation | 0.004054 | 0.004088 | 0.000002548 | 0.000002500 |

Each entry integrates over eight cycles. The ray work through this surface is slightly larger inward. The tensor work is slightly larger outward. There are sources throughout the parent. Neither difference by itself measures the return to the charged state.

A separate check turns off the forcing **only for the free continuation of the final ray data**. All retained frequencies are even integers. After $\pi$ the free disturbance recurs exactly. Over that interval the two crossings integrate to 0.265605 each after the release and 0.00025669 each after the push. With the feedback left on, both the phases and the amplitudes change. The recurrence argument covers the free characteristics alone.

For a check on positivity use $E_R\le A=0.55$. Cauchy–Schwarz gives $|\delta I|^2\le8A Z^2\sum_k k^2 |b_k|^2$. Compare this upper bound with $I^2$ on a 449 by 449 cosine grid. Their difference is polynomial in each angular ratio because the square removes the common square root factor at each frequency. For maximum profile degree $j$ a conservative degree bound is $72+2j$. In cosine coordinates the second derivative in each direction is bounded by the degree squared times the supremum norm. At extrema both first derivatives vanish, also at the endpoints by reflection. Applying the one-dimensional grid estimate in both variables bounds the possible loss by $\eta=( (72+2j)\pi/896)^2$ times the supremum norm. Use the grid maximum absolute value divided by $1-\eta$ to bound that norm. The remaining margin exceeds $10^5$ in the two geometry choices. This floating-point comparison is conditional on the energy cap, checked at the reporting times. It says nothing about positivity for arbitrary nonlinear changes of the parent.

## Why the extra energy cannot simply stay hidden

The stationary charged state and its electromagnetic field have a common phase freedom. Suppose they remain exactly on that orbit over an interval in this model. At the target project the charged rates due to $u,h,\omega,d$ away from the common phase. If those columns are independent, the charged equations require **all** those coefficients to vanish throughout the interval. This is a condition on the stationary matter and field together. Unit wave overlap at an isolated instant would not suffice.

The scale, shift and strain equations then give $c_Rr=C_Vr=C_Tr=0$. The remaining rays would move freely. Distinct sines and cosines are independent on every open interval and every retained $C_k$ has full column rank. Thus $r=\dot r=0$. Within this finite span there is nowhere to keep a nonzero excess while leaving the entire target exactly undisturbed.

The numerical rank check uses the charged coordinates of the equations with both field rows scaled by $1/\sqrt\lambda$. The seven projected columns have smallest singular value 0.000558967 in the base and refined trials. The eleven columns in the wider calculation give the same value to the displayed precision. The premise has numerical support only. Modes outside the span, changes of the equilibrium, or approximate local settling can evade this argument.

For the original launch the excess energy is 0.0216091. To test the case without that excess keep the initial ray and strain data zero and solve the full energy equation by varying the overlap phase. In the [saved launch](loop_charge_cycle.md), $\cos\delta=(1-E_{\rm pair})/12$. The solution here has $E_{\rm pair}=12.9778519573$ for either sign of the sine. Both histories miss the target. Even at equal total energy, reaching the entire equilibrium orbit exactly in finite time from distinct data would contradict local uniqueness of these smooth equations wherever the clock denominator stays nonzero. This leaves asymptotic behavior and other circulating states open.

## Does the motion damp a disturbance?

Remove the common phase rotation of the target and project away the norm and phase directions. Differentiate the constrained equations in that frame by centered differences with steps $10^{-5}$ and $2\times10^{-6}$. The base tangent problem has 182 real coordinates, the charged refinement 230 and the wider geometry 212. In each the absolute real parts of the computed eigenvalues stay below $10^{-7}$ and the positive frequencies agree between difference steps within $10^{-6}$. There is no resolved linear damping or growth in those sectors. This test cannot establish nonlinear stability and excludes the [fourfold sector](selection_joint.md) with the earlier positive growth rate 0.0001577477.

### A warning about adding finer patterns

Before treating every new ray direction as a positive oscillator, test the joint quadratic work at frequency two. For all even clock, diagonal strain and shear profiles through degree $j$ and all nonrigid reflected shifts through that degree, take the linear span of the frequency-two coefficients. The rotation basis can equivalently use $p_+P_l(2y-1)$ for odd $l$ and $p_-P_l(2y-1)$ for even $l$ since constants drop out. Minimize $\langle Z|a|^2\rangle/\langle |a|^2\rangle$ over the span. The common positive factor $2k^2$ is omitted.

| Highest degree | 8 | 10 | 12 | 14 | 16 |
|---|---:|---:|---:|---:|---:|
| Minimum | 861.93 | 433.97 | 157.62 | −29.89 | −162.50 |

At degree 16, removing the clock, rotation or diagonal strain separately restores a positive minimum in each case. Removing shear leaves a negative minimum. The [audit](../src/bhsm/systems/directional_audit.py) uses an orthonormal basis on 48 nodes per angular ratio and 64 phases. An independent generalized eigenvalue calculation with 60 nodes and 80 phases checks the sign, minimum and normalized direction. The direction is in `wider_probe.normalized_example` in the probe order of that code.

This is a work test for **prescribed infinitesimal profiles** of the existing anisotropic population. Its sign allows energy transfer from the background under a suitable imposed combination. It does not show that the constraints generate that combination, that the intensity is negative, or that the release can tap a reservoir of a specified size. No negative direction was put into the forward runs. A next calculation should impose the coupled constraints on that span and test the resulting work before assigning a damping sign.

## Reuse and resolution

The [driver](../scripts/bhsm_directional_flow.py) verifies the hashes of five earlier records and reconstructs the stationary arrays absent from those summaries. The earlier radial histories are read directly. Each new case covers $0\le\tau\le16\pi$ with 512 reporting intervals per cycle. The base run uses charged order 12, transverse order 31, 144 radial nodes, 40 nodes per ray ratio, one shift and four shapes of degrees 0 and 2. The wider case keeps three shifts and six shapes through degree 4. The scalar remains $q_2$ in both.

For the original release and the push, charged order 16, transverse order 39 and 48 ray nodes with relative tolerance $4\times10^{-11}$ replace the base tolerance $10^{-10}$ and cutoffs. Both runs use adaptive DOP853. Sampled differences in $W$, charge, $h,u,\omega,d$ and ray energy stay below $10^{-7}$. Over all seven runs the sampled total energy range and errors in the integrated projection rate, ray work and individual tensor work are below $10^{-7}$. The norm error is below $10^{-8}$ and the clock denominator exceeds 300,000. Geometry refinement still affects the transfer. These checks establish reproducibility in the stated truncations, without a bound on omitted modes or the physical timescale.
