# Mass, pole normalization and magnetism on the same charged state

[Moving response](BHSM_MOVING_RESPONSE.md) · [Two-channel mass test](channel_joint.md) · [Calculation](../src/bhsm/systems/response_poles.py) · [Checks](../tests/test_systems_response_poles.py)

**In the gapped class tested here, the symmetric charge vertex alone would miss over half the electron's conditional local two-loop signal at the archived mass ratios.** This identifies a quantitative test for a calculation of the transverse current. The split into a charge vertex and a remainder depends on the convention below. Only their sum is observable.

## Forward calculation on a normalized pole

Assume an isolated stable spin pair, a common clock, a Lorentz covariant two-tensor readout in the parity-even sector and differentiable real kinetic functions through each pole. The [minimum magnetic readout](../theory/muon_minimum_pauli_readout_20260930.md) requires a controlled soft-transfer limit. In tau mass units write $s=p^2$, $v_i=(1,t_i)^T$ for the auxiliary and normalized intrinsic vertices and $k_{Xi}(s)=v_i^\dagger K_X(s)v_i>0$ for $X=L,R$. Normalize each chirality by its own tau contraction at the tau pole and rescale the chirality-changing term $N_i$ accordingly. Suppress the family index. Put $d=\sqrt{k_L k_R}$ and $m(s)=|N(s)|/d(s)$. At a simple pole of mass $M$,

$$
 S^{-1}(p)=\not p(k_LP_L+k_RP_R)-(NP_R+N^*P_L),\qquad
 M=m(M^2).
$$

Rescale the two chiral fields by constant factors at the pole so that their kinetic values are one and rotate the mass phase so that the mass entry there is $M$. The rescaled functions are $A_X=k_X/k_X(M^2)$ and $B=M N/N(M^2)$. Write $A=A_LP_L+A_RP_R$ and $C=BP_R+B^*P_L$. The derivative of the scalar determinant $s A_L A_R-|B|^2$ at the pole gives the inverse residue

$$
 R=1+h-2M^2\,\mathrm{Re}(N'/N)=1-u,\quad
 h=M^2(k_L'/k_L+k_R'/k_R),\qquad u=2M m'(M^2) .
$$

Require $R>0$. A prime is a derivative with respect to squared momentum at fixed environment, including the induced dynamics in the inverse propagator. A derivative of static pressure with respect to an input mass has different arguments.

Factor out charge. For $q=p'-p$ take the following symmetric representative of the Ward identity, where a bar denotes the average of the two endpoint values and $\Delta$ their divided difference in $s$,

$$
 \Gamma_W^\mu=\gamma^\mu\bar A+(p'+p)^\mu
 \left[\tfrac12(\not p'+\not p)\Delta A-\Delta C\right].
$$

Contraction by $q_\mu$ gives the difference of the rescaled inverse propagators by direct subtraction. Between on-shell spinors each chirality contributes $M/2$ in the averaged slash term. In the parity-even projection the bracket tends to $-m'(M^2)$. Using $(p'+p)^\mu=2M\gamma^\mu-i\sigma^{\mu\nu}q_\nu$ between those spinors yields a charge coefficient $R$ and Pauli coefficient $u$ before the residue. Include all remaining soft transverse contributions in a coefficient $T$ in units of $i\sigma^{\mu\nu}q_\nu/(2M)$. Assume the remainder is regular and has zero soft charge. The same legs then give

$$
 F_1(0)=1,\quad a_W=\frac{u}{1-u},\quad a_\perp=\frac{T}{1-u},\quad a=F_2(0)=a_W+a_\perp.
$$

The Ward identity permits changes of the representative by transverse terms. Such changes move weight between $a_W$ and $a_\perp$. A direct evaluation must use the same convention throughout. A constant mass numerator and nondecreasing kinetic functions give $a_W\le0$. Setting the total anomaly by the input mass correction alone would discard $T$ and also confuse a value with a derivative.

## Bound from the same higher modes

Use the [positive block spectral hypothesis](channel_joint.md#optional-common-spectral-test) with support $\lambda\ge G^2$, $G>1$, nonnegative constant kinetic terms and no additional energy dependence. Project the measures with the same two-channel vector $v_i$ everywhere. Write the contractions again as $dP_L,dP_R,dS$ and put $d\rho_X=dP_X/[k_X(M^2)(\lambda-M^2)]$. Each $\rho_X$ has mass at most one. The odd derivative is $N'=\int \sqrt\lambda\,dS/(\lambda-M^2)^2$. For the real projection along the phase of the pole, positivity gives

$$
 \left|2M^2\mathrm{Re}(N'/N)\right|
 \le \int \frac{M\sqrt\lambda}{\lambda-M^2}(d\rho_L+d\rho_R),\qquad
 h=\int \frac{M^2}{\lambda-M^2}(d\rho_L+d\rho_R).
$$

Indeed the mixed density has magnitude at most the geometric mean of the two diagonal densities with respect to their trace measure. Combine the two kernels *before* bounding them. This gives

$$
 -\frac{2M}{G-M}\le u\le\frac{2M}{G+M},
 \qquad
 \boxed{-\frac{2M}{G+M}\le a_W\le\frac{2M}{G-M}}.
$$

The limits are attainable for one leg by concentrating the whole kinetic weight at $G^2$ and aligning or reversing the mixed phase. Simultaneous saturation on all three families has not been assumed.

## Work backward from the local magnetic calculation

Use [Operation Muon](../artifacts/systems/operation_muon_family_pauli_20261215.json) once. With the archived charge $z=\alpha(0)/\pi$ and universal two-loop term $U_2$, both unequal-mass [local lepton integrals](lepton_response.md) are positive. The conditional local truncation therefore exceeds

$$
 A_* = z/2+z^2 U_2=0.00115963742679217\ldots
$$

for any positive masses. No mass is used to compute this floor. To reach even this floor with $T=0$ would require $M/G\ge A_* /(2+A_*)=0.00057948271847\ldots$. Compare the resulting necessary conditions at the two saved sets of ratios. These bounds relax $G$ down to one for the electron.

| Input used only for the mass-ratio test | Electron $a_W$ ceiling | Electron $a_\perp$ floor | Muon $G$ ceiling if $T_\mu=0$ |
|---|---:|---:|---:|
| Original tree | 0.000594759 | 0.000564878 | 103.670 |
| Archived ratios | 0.000575337 | 0.000584301 | 102.615 |

The archived electron needs a transverse fraction exceeding 50.38% of the local two-loop benchmark in this convention. The benchmark already contains magnetic vertex terms. Adding it to $a_W$ would generally double count contributions. The bound concerns compatibility of the proposed gapped representation with this benchmark. Gapless support, additional energy dependence or a different vertex convention changes the test. Higher orders and other sectors remain outside it.

## What connects the three slopes to the mass correction?

Impose also the affine zero-frequency numerator and the [low kinetic centers](channel_joint.md#how-much-interference-is-necessary) so that $d_e,d_\mu\le 1$ and $d_\tau=1$ at the poles. Write $e=M_e$, $m=M_\mu$, $M_\tau=1$, $w=(t_\mu-t_e)/(1-t_e)$ and $g=w-m-(1-w)e$. The archived comparison gives $g=0.00006103288561\ldots$. The earlier triangle applied to the **zero-frequency** masses now gives

$$
 w|N_\tau(0)|\le |N_\mu(0)|+(1-w)|N_e(0)|.
$$

For each family let $\epsilon=(N(M^2)-N(0))/N(M^2)$. The subtracted spectral kernel is $M^2/[\sqrt\lambda(\lambda-M^2)]$. The magnitude of $\epsilon$ is bounded by the integral of $M/\sqrt\lambda$ against the geometric mean of the $\rho_X$ densities. Cauchy and the unit mass bounds give $|\epsilon|^2\le\min_X M^2 k_X'/k_X\le h/2$. Subtract the same kernel from $M^2$ times its derivative at the pole. The difference divided by the geometric mean density has magnitude at most $M^3/[\sqrt\lambda(\lambda-M^2)]$ after normalization by $|N|$. Consequently

$$
 \left|M^2 N'/N-\epsilon\right|\le Mh/(2G).
$$

For either light mass, $M<G/2$, so $|1-\epsilon|^2\le 1-u-(1/2-M/G)h$ implies $|1-\epsilon|\le 1-u/2$. For the tau, $|1-\epsilon|\ge 1-\mathrm{Re}\,\epsilon\ge1-[u_\tau+(1+1/G)h_\tau]/2$. Substitution gives a shared necessary condition,

$$
 \boxed{2g\le w[u_\tau+(1+1/G)h_\tau]-m u_\mu-(1-w)e u_e},
 \qquad u_i=\frac{a_i-T_i}{1+a_i}.
$$

* If every $a_W$ vanishes, the tau kinetic slope $h_\tau$ must exceed $g/w=0.0010207029\ldots$ for the archived ratios.
* If $h_\tau=0$, positivity forces $u_\tau=0$. Even allowing $u_e$ its most negative limit gives $u_\mu\le -0.00205016$. Hence $a_{W,\mu}\le -0.00204597$ and reaching the local floor requires $a_{\perp,\mu}>0.00320561$.

These alternatives illustrate how the same two-channel mass correction constrains a magnetic calculation. Neither alternative is selected. The numerical intervals use rational arithmetic on saved decimals and exclude physical uncertainties. [Independent checks](../tests/test_systems_response_poles.py) use a spin flip at nonzero transfer, arbitrary complex mixed spectra and both saturation signs. A physical calculation still needs the common occupied state, the pole derivatives, normalized external modes, the returning transverse vertex and the controlled soft limit. Unstable particles and a nonstationary medium require a separate justification of this readout.
