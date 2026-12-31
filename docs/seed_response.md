# Can the same environment hold every seed?

[Pattern map](BHSM_SEED_PATTERNS.md) · [Internal labels](seed_labels.md) · [Exact checks](../src/bhsm/systems/seed_patterns.py) · [Saved family slots](../artifacts/BHSM_aether_hybrid_flavor_spectrum_v15_54.json)

## Recover the fields behind the image

Use the fixed normalized Haar measure on the three-sphere and one magnetic orientation of each archived Berger scalar. Write $|z_1|^2+|z_2|^2=1$, $z_1=\sqrt t e^{i\phi}$ and $q=k-2j\ge0$. Then $t$ is uniform on $[0,1]$. The diagonal Wigner matrix element in this convention and its normalized intensity are

$$
 f_{kj}=D^{k/2}_{q/2,q/2}=z_1^q P_j^{(0,q)}(2t-1),
 \qquad p_{kj}(t)=(k+1)|f_{kj}|^2 .
$$

The disk displays $\operatorname{Re} f$ on the $z_1$ plane. The omitted phase of $z_2$ drops out. Jacobi orthogonality gives $\int_0^1p\,dt=1$. The builder integrates each polynomial exactly. The left magnetic index is a choice. The archived $(k,j)$ fix only the right weight in this calculation. A common Berger stretch preserves the normalized volume measure.

## A local pressure test

Suppose the same nonnegative local response $w$ multiplies the same left and right mode, and the resulting **diagonal** overlaps are read as the family mass ratios. Normalize by the $(0,0)$ response, assumed finite and positive. Then $R_i=\int p_i\,d\mu$, where $\mu$ is the probability measure induced by $w$. All angular dependence of $w$ is allowed. An average of positive weights over time with the modes held fixed is still such a measure. Sector multipliers cancel in the ratios. This is one specific translation from pressure to response.

For electron, strange and down in this orientation the exact polynomials are

$$
 p_{E2}=10t^3(84t^3-168t^2+105t-20)^2,\quad
 p_{D1}=7(20t^3-30t^2+12t-1)^2,\quad
 p_{D2}=9t^4(28t^2-42t+15)^2 .
$$

At every point on the interval,
$$
 p_{E2}+p_{D1}>3/5,\qquad p_{D1}+p_{D2}>3/25 .
$$
Each difference is positive at zero and has zero real roots on the closed interval by exact polynomial root counts. The [independent test](../tests/test_systems_seed_patterns.py) expands the displayed polynomials in the Bernstein basis and subdivides by exact midpoint averages until every coefficient is positive. Both inequalities persist after integration.

Compare with the historical scalar screen $R_i=\exp[-(K_i+(a^2-1)q_i^2)/(4\pi)]$, $K_i=k_i(k_i+2)$, $a>0$. The corresponding lower bounds for the exponents' numerators are 90, 48 and 64. Consequently
$$
 R_{E2}+R_{D1}<0.023,\qquad R_{D1}+R_{D2}<0.029 .
$$
The script uses $4\pi<88/7$ and the first 24 positive series terms of the exponential in the denominator, rounding the upper bounds outward. Of all 15 pairs among the six charged-sector excitations the pair-sum check excludes E1 with D1, E2 with D1, and D1 with D2. An unexcluded pair need not be realizable.

**Even allowing the down sector its own pressure weight fails in this orientation.** This finding concerns the saved hierarchy and a particular multiplication rule. It does not rule out environmental pressure. Different left and right modes, matrix elements with signs, basis rotation and evolution during contact all change the argument. For example choosing the extreme left index $k/2$ gives squared profiles proportional to $t^{k-j}(1-t)^j$. Both down excitations then vanish at $t=0$. The previous uniform lower bound disappears. This demonstrates precisely why a dynamical selection of orientation matters.

## The three-sector pulse test

The saved exponential suggests a distinct mathematical possibility. Let a normalized linear response propagate in the same diagonal basis with instantaneous generator $g(s)[K+(a(s)^2-1)q^2]$ in forward time, $g\ge0$. Its end factor is
$$
 X_i=\exp[-K_i A-q_i^2 B],\qquad
 A=\int g\,ds,\qquad B=\int g(a^2-1)\,ds .
$$
Integration can include both parts of a return cycle. This is the commuting spectral evolution corresponding to the old exponential. Its time scale and generator would have to follow from the parent. Setting $A=1/(4\pi)$ and $B=(a^2-1)A$ for constant stretch recovers that screen by construction.

There is a check even without either parameter. The saved middle slots give
$$
 (35,1)=\tfrac{101}{144}(48,0)+\tfrac{1}{36}(48,36)+\tfrac{13}{48}(0,0).
$$
Thus in every return $X_{E1}=X_{D1}^{101/144}X_{U1}^{1/36}$. For a **common positive average over cycles** with $R_i=\langle X_i\rangle$, Hölder's inequality, including the constant factor, gives
$$
 \boxed{R_\mu\le R_s^{101/144} R_c^{1/36}} .
$$
These quantities are the charged-lepton, down-type and up-type factors relative to tau, bottom and top respectively. They refer to a common bare comparison. There is no use of measured masses. The exponents are positive and the missing weight multiplies the constant one. Equality requires both factors to be constant almost surely. The coefficient matrix has determinant 1728, so **both integrated strengths must repeat**. The motion within a cycle and the cycle duration can vary. Under equality, recover $A=-\log R_s/48$ and $B=\log(R_s/R_c)/36$. A result above the bound rejects the common averaging model. A result below it would exclude the exact single exponential while permitting fluctuations. These implications assume positive finite factors, the stated diagonal dynamics and the same sampling of complete cycles. A rotating basis or a different observable requires another test.

A fixed pair of integrals leaves the family eigenvectors aligned if they started aligned. The [weak mixing calculation](weak_mixing.md) still needs a source of relative rotation. The [saved spectral trial](BHSM_AETHER_HYBRID_FLAVOR_SPECTRUM_V15_54.md) illustrates this limitation. Neither integral measures the minimum spacetime enveloped by a seed. Norman's [support ratio](BHSM_SUPPORT_PULSE.md) would separately require $m_i C_j=m_j C_i$ for independently derived minimum supports $m$ and available cycle supports $C$ at a common scale. No coupling or mass is inferred by naming a pulse.
