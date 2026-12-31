# Two angular directions with a responding charged source

[Study](BHSM_OPPOSING_CURRENT.md) · [Source](opposing_origin.md) · [First-plane sign](opposing_sign.md) · [Previous return equations](recirc_loop.md) · [Pair](../src/bhsm/systems/opposing_pair.py) · [History](../src/bhsm/systems/opposing_motion.py) · [Tests](../tests/test_systems_opposing_current.py)

## Which current does the returning population oppose?

Use the [reflected charged pair](circulation_moving.md) at $n=5$, the unit optical reference and the [angular and electromagnetic Hamiltonian](directional_flow_equations.md). A normalized charged column $c=x+iy$ and its partner have rigid momenta $+5,-5$. These labels are inputs. Write $X=(x,y,P,V)$ for the independent variables, with $P$ the transverse Maxwell amplitudes and $V$ their rates. The scalar potential is always the Gauss solution. The earlier [angular vertex](opposing_origin.md) gives paired moments $J_j(X)$ of **momentum density**, including the electromagnetic field. The electric source in Maxwell's equation is a different current. Zero initial electric current need not give $J_j=0$.

Normalize as in [the closed calculation](recirc_loop.md). Put $Z=6/\gamma$, $B=J/\sqrt{2Z}$, $A_j=3/[j(j+2)]$, $j=1,\ldots,N$. Use $k_j=\sqrt{2(j+1)}uP_j^{(0,1)}(2y_{\rm pos}-1)$ in the first direction. In the second use the same formula with $y_{\rm pos}$ replaced by $1-y_{\rm pos}$ and $u$ by $v$. The paired source is then $(B,-B)$. The previous opposing input $p$ in $\langle kh\rangle-p$ is **$-B(X)$** on the first plane. The saved angular sky supplies the opposite moment at the original stationary reference. Subtracting the stationary charged source again would cancel it twice.

Write $h_1,h_2$ for the two normalized parts of the perturbed intensity, each odd in its own angular momentum and even in the other. In the isotropic linear transport they are orthogonal. A reflection on the first meridian changes $u$ but leaves $v$ intact. Thus only $h_1$ mixes there. For $h_2$ any periodic free cut can be used, here the mirrored one for ease of integration. With independent copies of the same age coordinates,
$$
 w_1=A(\langle kh_1\rangle+B),\quad
 w_2=A(\langle kh_2\rangle-B),\qquad
 \sigma=\frac{w_1-w_2}{\sqrt{2Z}},\qquad
 D=\frac{d^T(w_1+w_2)}{\sqrt Z}.
$$
Here $d$ is the [saved first-plane weight](recirc_loop.md#normalize-the-linear-comparison). The **difference** of the shifts acts on the paired column, while the **sum** determines this odd current reading. For equal transparent propagation from mirrored initial data $w_1=-w_2$ for all time. The resulting $D$ is zero even with a changing $J$.

## Reciprocal equations

For $i=1,2$, write $\ell_i=h_i+k^T w_i$, $\partial_t h_i=-\partial_a\ell_i$. At $a=T=2\pi$ a minus subscript denotes the arriving trace, a plus the next departure at $a=0$. The first cut uses the [old impulse law](recirc_loop.md#follow-one-return), $q=1-2\epsilon$, support speed $s$ and scaled inertia $I$,
$$
 \ell_{1+}=q\ell_{1-}+(1-q)us,\qquad
 I\dot s=(1-q)\int u(\ell_{1-}-us)d\nu/T,\qquad \ell_{2+}=\ell_{2-}.
$$
The support plus first flow conserves $\sqrt Z(\langle uh_1\rangle+Is)=-5$. The other flow conserves $+5$. Combined with the charged labels these give zero in each plane. The second flow also conserves the mean of $h_2$ on **each** orbit, by integrating its equation over age.

Use the real symmetric matrices $H_b,V_k,P_l$ of [the radial problem](../src/bhsm/systems/selection_radial.py). Define $\rho_k=2c^\dagger V_k c$, $j_l=-c^\dagger P_l c$, $g_k=4k(k+1)$ on the odd scalar rows and $\nu_l^2=4(l+1)^2$ on the transverse rows. With $\lambda=1/(32\pi^2)$,
$$
 H_0=2c^\dagger H_b c-2P^Tj+
  \frac\lambda2\sum_k\rho_k^2/g_k+
  (V^TV+\sum_l \nu_l^2P_l^2)/\lambda .
$$
Factor the [earlier Rotation vertex](../src/bhsm/systems/directional_vertices.py) as $J_j=2c^\dagger T_j c+\rho^TC_jP$. Here $T_j$ includes the symmetrized stress derivative. $C_j$ is the integral of the Gauss derivative against the derivative of the angular profile and the transverse basis, with the sign from integration by parts in [the direct source calculation](opposing_origin.md). For $C=\sum_j\sigma_j C_j$ the canonical evolution at instantaneous $\sigma$ is
$$
\begin{aligned}
 i\dot c &=
 \left[H_b+\sum_l P_l^{\rm amp} P_l+
 \sum_k(\lambda\rho_k/g_k+(CP)_k)V_k+\sum_j\sigma_j T_j\right]c,\\
 \dot P&=V,\qquad
 \dot V=-\nu^2 P+\lambda(j-C^T\rho/2).
\end{aligned}
$$
Here $P_l^{\rm amp}$ is the component of the vector $P$, distinct from the matrix $P_l$. A common phase can be removed. The transverse drive includes the same coupling as the scalar part. The tests compare every component of these equations to independent derivatives of $H_0$ and $J$. This is the projection of the two angular forces onto the reflected charged manifold. An unconstrained pair with one asymmetric face might leave that manifold.

## What must be supplied and what can be exchanged

Keep the support and both passing components in the [quadratic cost](recirc_loop.md#if-the-opposing-current-is-allowed-to-move),
$$
 \mathcal H=H_0+\frac12 Is^2+
 \frac12\sum_{i=1}^2\left[\langle h_i^2\rangle+w_i^TA^{-1}w_i\right].
$$
The angular constraint contributes its square once. Varying with respect to $X$ gives $dH_0+\sigma^T dJ$ at fixed passing data. Antisymmetry of the charged Hamiltonian bracket yields
$$
 \dot H_0=-\sigma^T\dot J,\qquad
 \dot{\mathcal H}=-\frac{1-q^2}{2T}\int(\ell_{1-}-us)^2 d\nu .
$$
Thus the work of changing the opposing source has a reciprocal contribution in the charged sector. The remaining loss is the reduction of variation when the transmitted and reflected intensities mix. This balance is exact for the chosen equations. It combines the normalized charged Hamiltonian with a quadratic perturbation cost for the passing sector. It does not compute heat, radiated physical energy or the energy of the complete spacetime. The normalized pair feeds back on linearized optical transport. No uniform expansion of the full nonlinear parent is asserted.

## Solve the stationary problem without fixing the opposing current

At fixed $X$, fixed total angular momentum and fixed second-plane orbit means, the quadratic part has a unique constrained minimum. Varying $h_1$ and $s$ gives $\ell_1=us$ and $s=-5/[\sqrt Z(I+1/6)]$. Varying $h_2$ at each fixed orbit mean gives $h_2=\bar h_2-(k-\bar k)^T w_2$. Thus
$$
 w_1=L B,\qquad w_2=-M(B+b),\qquad
 L=(A^{-1}+\mathbf 1/3)^{-1},\qquad
 M=(A^{-1}+\mathbf 1/3-\langle\bar k\bar k^T\rangle)^{-1},
$$
where $b=-\langle k\bar h_2\rangle$. No $J_*$ appears. Iteration starts with the earlier bare positive $n=5$ column and zero vector potential. At each step recompute $J$, both shifts, the operator and the Maxwell drive. Select the eigenvalue closest to the original bare energy and set $P$ to the drive divided by $\nu^2$. The seven iterations in each reported case meet a column and vector change tolerance $2\times10^{-13}$. Substitution in the joint equations after removing the common phase gives residual below $10^{-10}$. This is numerical existence evidence for those truncations. It provides no global uniqueness claim.

To see the difference between $L$ and $M$, write $p=u+v$, $m=u-v$. On the free optical chart these are independently uniform on $[-1,1]$. The radial coordinate is $2y_{\rm pos}-1=pm+\sqrt{(1-p^2)(1-m^2)}\cos 2a$ up to an initial phase. The orbit average of $P_l(2y_{\rm pos}-1)$ is $P_l(p)P_l(m)$ by the Legendre addition formula. Expand
$$
 P_j^{(0,1)}(z)=\sum_{l=0}^j\frac{(-1)^{j-l}(2l+1)}{j+1}P_l(z).
$$
Multiplication by $u=(p+m)/2$ and the three-term recurrence cancel the interior terms, leaving
$$
 \bar k_j=\sqrt{(j+1)/2}\,[P_{j+1}(p)P_j(m)+P_j(p)P_{j+1}(m)] .
$$
Orthogonality gives $\langle\bar k_i\bar k_j\rangle=\delta_{ij}\beta_j$, $\beta_j=(j+1)/[(2j+1)(2j+3)]$. With only rigid motion in the incident sky $b=0$, each contribution to $D$ relative to its first-plane value has factor $1-M_j/L_j$. These are exactly $-1/9,-1/34,-1/83$ for the three measured rows. The transparent direction can outweigh the first one. In the inherited comparison $\bar h_2$ is the negative of the original normalized first-plane sky in mirrored labels. That inventory was reconstructed for the earlier stationary pair. Its successful reuse is a consistency test, not an independent selection law.

For rigid preparation the analogue of the [sign polynomial](opposing_sign.md) is $F=-(2295y^3-1800y^2-9060y+6022)/63495$. In a locally charge-balanced column the Gauss field vanishes. With $t=y(1-y)$ the symmetric part of the density coefficient is $(3285t-3479)/12699$ and the squared spin coefficient is $t(612765t^2+738651t+148225)/4233^2$. The density coefficient plus the spin norm is maximal at $t=1/4$ and is below $-0.1373$. Thus a locally balanced source held fixed would give $ZD<0$ in this two-plane steady filter. The bare circulating column gives $ZD=60749/177786>0$. The actual transient $D$ has memory and need not follow the instantaneous filter.

## Why the neutral release cannot reach this solution in the trial

Use the exact integrated contrast loss $\mathcal L(t)=\mathcal H(0)-\mathcal H(t)$. The stationary solution minimizes the ray and support cost **for that particular charged state**, with the same conserved second-plane means and angular budgets as the launch. If $\mathcal L(t)>\mathcal H(0)-\mathcal H_*$, the decreasing total is already below the minimum compatible with that charged state. The minimum depends continuously on $X$. Even a trajectory with residual passing waves cannot thereafter approach that full charged state up to phase. This does not exclude a different state, a transient match of one current component or renewed supply from excluded sectors.

For the real locally balanced release the initial excess is $0.007229$ and the accumulated loss by $T$ is $0.018230$. The inequality is mathematical. Its evaluation here is numerical. The contrast loss is internal to the projected description. It cannot be identified with a measured loss of particle mass.

There is also a structural obstruction to attraction from **all** nearby data in the unrestricted signed spectrum. Keep the sky, support and transverse data fixed at equilibrium. Write $c(t)=\sqrt{1-t}\,c_*+i\sqrt t\,c_-$ for $0\le t\le1$, now using $t$ as an admixture fraction. Take real $c_-$ from a negative eigenvalue of the same stationary matter operator. All real symmetric quadratic moments vary affinely in $t$. With $\Delta$ for the change between the two pure columns,
$$
 \mathcal H(t)-\mathcal H(0)=2(E_--E_*)t+
 t^2\left[\frac\lambda2\sum_k(\Delta\rho_k)^2/g_k+
             \frac{\Delta J^T A\Delta J}{2Z}\right].
$$
The first term is strictly negative. Arbitrarily nearby normalized states with the same angular labels therefore start below the target minimum. The previous fixed-source contraction does not extend to every charged perturbation. A physically justified restriction of the spectrum could change this test. No states were silently discarded.

## Numerical reproduction and scope

The [history solver](../src/bhsm/systems/opposing_motion.py) reuses the Gram integrals and exact age harmonics from [the returning-flow calculation](recirc_loop.md#reversal-sign-protection-and-numerical-checks). It advances the first-plane delayed history and the free second-plane moment equation $\dot M_2=-R(M_2+GB_{\rm age}w_2)$, where $B_{\rm age}$ is the earlier table of harmonic coefficients. The angular inventory, pair norm, integrated work $-\int \sigma^T dJ$ and combined balance are checked separately. The sky cost is integrated by its transport equation including both boundary fluxes. Neither the earlier prescribed-speed torque nor a second set of ray oscillators is added.

Histories use 384 intervals per return with a quintic interpolant and adaptive integration. The neutral release uses angular degree nine and radial order 12. Comparing to degree seven and order 10 with 192 intervals changes the sampled differential by less than $2\times10^{-7}$ and the integrated mixing cost by less than $10^{-5}$. Other histories use degree seven and order 10. Steady readings agree with the higher orders to $10^{-8}$. The norm, combined balance and individual angular inventories are checked within $10^{-8}$, $10^{-7}$ and $10^{-9}$ respectively. These checks are numerical, without interval certification.

The optical geometry responds through its differential rotation, support recoil and passing population. Scalar deformation, directional strains, nonaxisymmetric gravity, independent charged columns and the material origin of the scattering law remain outside this test. The interpretation as an electron and the electric contact of a physical seed still require those links.
