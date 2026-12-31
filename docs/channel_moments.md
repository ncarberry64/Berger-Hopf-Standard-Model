# Recovering the missing response of the occupied state

[Charged channels](BHSM_CHARGED_CHANNELS.md) · [Two occupations](channel_covariance.md) · [Calculation](../src/bhsm/systems/channel_moments.py) · [Tests](../tests/test_systems_charged_channels.py)

**The pressure and the two instantaneous scalar sources do not determine the response.** There is a sufficient set of data in the existing three-family model. It uses two matrix moments of the occupied state and the rate of the second of those moments. Even if only scalar readings are available, their next derivatives recover the leading difference in a specified class of preparations.

## Reconstruct the initial disturbance at any cut

Assume a common prescribed history, no family-changing terms and three distinct retained weights $t_i$. In the notation of the [covariance comparison](channel_covariance.md) put $B=X\otimes I$, $H_i=H_0+x t_iB$, $H_0=I\otimes V+Z\otimes D$ with $x=x_\tau>0$. Work on the finite charged block. Write $P_j=\sum_i t_i^j N_i$ for the moments of the occupation matrices, or their differences on the same background. The unforced equations give

$$
 \dot P_j=-i[H_0,P_j]-ix[B,P_{j+1}].
$$

A scalar impulse rotates each occupation. Its derivative with respect to unit effective area is $K_i=-i[B,N_i]$. Its first three matrix moments $C_j=\sum_i t_i^j K_i$ satisfy

$$
 C_0=-i[B,P_0],\qquad C_1=-i[B,P_1],\qquad
 C_2=(\dot P_1+i[H_0,P_1])/x .
$$

For $\{i,j,k\}$ the three distinct families, the quadratic that vanishes at $t_j,t_k$ isolates the remaining response,

$$
 K_i=\frac{C_2-(t_j+t_k)C_1+t_jt_k C_0}{(t_i-t_j)(t_i-t_k)}.
$$

Thus two occupations with the same full $P_0,P_1,\dot P_1$ have the same initial scalar kicks, even if other parts of the occupations differ. The three-weight power matrix has condition number 70.50 in these coordinates. A noisy estimate of the matrices could be amplified. Taking only traces of $P_j$ would discard the required information.

For fixed propagation $U_i(d)$ and $v_i=(1,t_i)^T$, the retarded response at *any* positive delay is now

$$
 \Pi^R(d)=\sum_i v_iv_i^T\,\mathrm{Tr}\!\left(BU_i(d)K_i U_i(d)^\dagger\right).
$$

This solves the occupation dependence of that prescribed-history response given the matrix data. If the fields react, the same $K_i$ initialize the variations, but the additional commutator $-i[\delta H_i,N_i]$ needs the unperturbed occupation as well. The [moving calculation](channel_impulse.md) retains those induced changes for its specified classical pair. The physical reference sea remains unselected.

## What two scalar readings alone can reveal

Compare preparations with $\Delta P_0=\Delta P_1=0$ at the cut. Use $s_j=\mathrm{Tr}(B\Delta P_j)$, $j=0,1$, for differences of the unforced sources. Expand the retarded contrast as $\Delta\Pi^R(d)=A d+C d^2+O(d^3)$. In auxiliary, intrinsic order the only possible nonzero entries through this order are

$$
 A_{11}=\frac{s_1''}{x},\qquad
 C_{01}=C_{10}=\frac{s_0'''}{2x},\qquad
 C_{11}=\frac{s_1'''}{4x}+\frac{t_e+t_\mu+t_\tau}{2}C_{01}.
$$

All rates are right derivatives at the cut. For this formula $x$ is constant and $V,D$ may vary smoothly in time. To verify it, write $\langle O\rangle_j=\mathrm{Tr}(O\Delta P_j)$ and $W=\dot D+i[V,D]$. Suppress tensor products between row and spatial matrices. The Heisenberg derivatives of $B$ are $-2YD$ and $-4XD^2+4xt_iZD-2YW$. In the third derivative the terms carrying $t_i$ are $8xt_i ZW+8x^2t_i^2YD$. All common terms vanish against $\Delta P_0$ and $\Delta P_1$. The cubic polynomial of the three weights gives $\Delta P_3=(\sum t_i)\Delta P_2$ at this cut. Consequently

$$
 s_1''=4x\langle ZD\rangle_2,\quad s_0'''=8x^2\langle YD\rangle_2,\quad
 s_1'''=8x\langle ZW\rangle_2+8x^2\langle YD\rangle_3.
$$

Inserting the first two operator derivatives into the retarded commutator gives the stated identities. The calculation keeps $[V,D]$ and uses no assumption of a stationary slice.

For the [pure occupation example](channel_covariance.md) on the saved electron geometry at trip 1154, the unforced source differences vanish through the second derivative. Their third derivatives are **28.28340004** and **29.99091873**. The first gives the mixed quadratic response **9.42780001**, also found by a direct commutator calculation. The unknown common field rate drops out in this example. An independent test uses noncommuting time-dependent fields with a nonzero derivative contribution. None of these scalar rates were observed in a physical vacuum or inferred from a mass value.
