# Minimal shared motion and the cost of changing partners

[Seed minimum](BHSM_SEED_MINIMUM.md) · [Earlier pulse and pressure test](seed_response.md) · [Overlap calculation](../src/bhsm/systems/seed_pulse.py) · [Orientation checks](../src/bhsm/systems/seed_orientation.py)

## Can pressure select a simpler orientation?

Keep the [saved scalar slots](seed_labels.md). Let $r$ denote the index counted down from the highest left weight, so $m=k/2-r$. Suppose $r=A k+B j$ is an affine rule on every slot. The intercept is forced to zero by the shared origin. Integer values at $(3,0),(3,1)$ force $3A,B$ integral. The charged lepton $(5,2)$ then forces $5A$ integral. With $0\le r\le k$ at $(3,0),(6,3)$ the only choices are $0,j,2j$ and their mirrors $k-r$.

Use $t=|z_1|^2$ as in the earlier comparison. Put $d=|r-j|$, $z=|k-r-j|$, $s=\min(r,j,k-r,k-j)$. The unit-mean intensity of a single magnetic component is
$$
 p=(k+1)\frac{s!(s+d+z)!}{(s+d)!(s+z)!}
 (1-t)^d t^z [P_s^{(d,z)}(2t-1)]^2 .
$$
Reflection of the index reflects $t$. The arbitrary common positive weight can also be reflected. It therefore suffices to treat three choices. Normalize its integral to one and write $R_i=\int p_i\,d\mu$.

* For $r=j$, reuse the [stored strange and down exclusion](../artifacts/systems/seed_patterns.json).
* For $r=0$, $7p_\mu^2=30(1-t)p_e$. Cauchy's inequality gives $R_\mu^2/R_e\le30/7$. The saved bare rule requires $\exp[(22+7a^2)/(4\pi)]>30/7$ for every positive stretch $a$.
* For $r=2j$, the polynomial $p_{E2}+p_{U1}+p_{D1}+p_{D2}-1$ is positive at zero and has zero roots on the closed interval by exact root counting. Yet the old upper bounds on the four bare ratios sum to just 0.413887.

This rules out every such single-component affine assignment with one positive local multiplier. A superposition can evade the argument. In fact one normalized smooth weight $M t^{M-1}$ with uniform phases makes the overlap for $r=j$ tend to $k+1$ and that for $r=j+1$ tend to zero as $M$ grows. The phase average kills their cross term. With independent angles, two-component superpositions interpolate any finite list of target ratios strictly between zero and one for sufficiently large $M$. Those angles would encode the answers. This illustrates the need to derive the orientations independently.

## Five components of one time-dependent response

Use the diagonal Wigner orientation shown on the [particle map](BHSM_SEED_PATTERNS.md). The old calculation projected a direct charged exchange between two rows. Here a real field acts **within** each row over time. A tone means one $(\ell,|p|)$ with equal coefficients on opposite signs. A zero weight is counted once. Let $P_s$ project onto the three orthonormal modes $\sqrt{k+1}D^{k/2}_{q/2,q/2}$ in row $s$. Define the finite comparison
$$
 f=\sum_{(\ell,p)}D^{\ell/2}_{p/2,p/2},\qquad
 B_s=P_s f P_s,\quad V_s(\theta)=\exp(i\theta B_s),\quad
 M_{ud}=V_u V_d^\dagger .
$$
The sum runs over the signed terms of the chosen tones. The coefficients are one in the unnormalized basis. The pulse parameter $\theta$ is dimensionless. Initial family coordinates identify equal slot numbers in each pair of rows. In particular this tests one choice of relative labeling. Neither an observed flavor order nor a physical pulse time is used.

**Lower bound.** To connect a row under repeated applications, its origin must couple to one nonconstant slot. Orthogonality forces the exact $(k,|q|)$ of that slot. The eight possibilities are distinct across the four rows. With only four tones the neutral row still lacks its internal $|p|=2$ transition and its second origin link. At least five are necessary. This count requires every row to connect on its own.

**Attainment.** The neutral row needs either another origin tone or its $|p|=2$ link. An extra neutral origin would leave the charged-lepton and up rows disconnected. Both also need $|p|=2$. The common degree is 4 or 6 by the triangle inequalities. The down row then needs $(8,4)$ for both links. The remaining three rows each have two choices of origin. The exact Clebsch–Gordan products confirm all $2^4=16$ supports work. Take the lexicographically first sorted set
$$
 (3,1),\ (4,2),\ (5,1),\ (6,6),\ (8,4) .
$$
Projection uses the [previous product formula](seed_labels.md) and the normalization factor $\sqrt{(k_{\rm in}+1)/(k_{\rm out}+1)}$. All listed off-diagonal coefficients are positive square roots of the following values. Others vanish, apart from transposes.

| Row | $B_{01}^2$ | $B_{02}^2$ | $B_{12}^2$ |
|---|---:|---:|---:|
| N | 0 | 1/4 | 4/25 |
| E | 1/6 | 0 | 20/147 |
| U | 1/7 | 0 | 28/275 |
| D | 0 | 1/9 | 28561/762300 |

For either pair write $\Delta=B_u-B_d$. All three distinct off-diagonal entries of $\Delta$ are nonzero. Hence $M=I+i\theta\Delta+O(\theta^2)$ is dense for every sufficiently small positive $\theta$. Each $M$ is exactly unitary. The rephasing-invariant quartet obeys
$$
 \operatorname{Im}(M_{01}M_{12}\overline{M_{02}M_{11}})
 =\theta^3\Delta_{01}\Delta_{12}\Delta_{02}+O(\theta^4).
$$
The cubic coefficients are $169/6930-2\sqrt{11}/165$ and $-\sqrt6/30+\sqrt{10}/42$ for UD and NE. Both are nonzero. This breaks the alignment seen in the [saved weak control](weak_mixing.md) in the finite comparison. A physical CP claim would also require the appropriate nondegenerate states, conjugation law and production and detection currents. Projection before evolution is an assumption. Multiplication by $f$ alone leaks out of the triplets.

## What must the parent supply?

Suppose the kinetic operators on either side of a charged interaction are still the bare dimensionless Berger operators $L_s=\operatorname{diag}[k(k+2)+xq^2]$ with $x=a^2-1>-1$. Their required difference across a unitary exchange is
$$
 R_{ud}=L_u M_{ud}-M_{ud}L_d,\qquad
 \|R_{ud}\|_F^2=\sum_{ij}|M_{ij}|^2(\lambda_{ui}-\lambda_{dj})^2.
$$
A change of labels alone could intertwine the operators only if $R=0$. For a moving exchange between solutions of $i\dot\psi_s=(L_s+V_s^{\rm env})\psi_s$ in common normalized time, differentiation instead requires
$$
 i\dot M - V_u^{\rm env}M + M V_d^{\rm env}=R_{ud}.
$$
This is a necessary condition for that intertwining model. At a general scattering vertex energy and momentum can also flow into the exchanged field. A gauge vertex need not intertwine the free kinetic operators.

Minimize the squared residual over **all** unitary maps, allowing much more freedom than the five tones. Squared moduli are doubly stochastic. Matching the sorted eigenvalues minimizes the linear cost on doubly stochastic matrices by the rearrangement inequality, and a permutation is attainable. Only the two excited N entries switch order at zero. For one copy of each doublet the sum of minima is
$$
 \begin{cases}
 3728x^2+4864x+9056 & -1<x<0,\\
 3600x^2+3840x+9056 & x\ge0 .
 \end{cases}
$$
Its minimum is $1740384/233$ at $x=-152/233$. A dense map has a strictly larger residual. This is a dimensionless squared operator difference in the chosen units. It cannot be read as a physical energy cost or a mass discrepancy. It specifies what the additional dynamics must account for if these modes are retained. The [local construction](seed_local.md) preserves norms but does not supply that dynamics.

## Can the parent use the same adjustment everywhere?

Define $F=i\dot M M^\dagger-L_u+ML_dM^\dagger$. For a differentiable unitary path $F$ is Hermitian. In this comparison the environment must supply
$$
 V_u^{\rm env}-M V_d^{\rm env} M^\dagger=F .
$$
The unique least squared Frobenius norm pair at that instant is
$$
 V_u^{\rm env}=F/2,\qquad V_d^{\rm env}=-M^\dagger F M/2 .
$$
Every other solution adds $Z$ to the first and $M^\dagger ZM$ to the second, increasing the sum of squared norms by $2\|Z\|_F^2$. This is a target for an independently calculated response. A minimum of this matrix norm need not minimize a physical energy.

The five-component path has constant determinant because the generators have zero trace. Its time derivative therefore contributes zero to the trace. The required upper-minus-lower differences of **mean** shifts are
$$
 \overline V_U-\overline V_D=-(40+84x)/3,\qquad
 \overline V_N-\overline V_E=104/3 .
$$
The two requirements differ by $-48-28x$, with magnitude greater than 20 for all $x>-1$. A universal shift of the weak partners fails. An offset depending only on color cancels within each pair. The least additional distinction for these means is a mixed term. For $C=1$ on quarks and 0 on leptons and $T_3=\pm1/2$ on the two weak positions,
$$
 [104/3-(48+28x)C]T_3
$$
satisfies both trace conditions. This uses the earlier color and weak labels. The coefficients solve the inverse problem in the specified dimensionless units. A freely time-varying relative determinant phase or changing the energy origins independently would move this trace requirement. It is not an invariant measurement of a new force.

Even if independent scalar shifts are granted, the static residual left after subtracting each pair's best mean is bounded away from zero. Subtract $[(40+84x)^2+104^2]/3$ from the previous squared minimum. The two branches become $1376x^2+2624x+14752/3$ below zero and $1248x^2+1600x+14752/3$ above. The sharp minimum is $472960/129$ at $x=-41/43$. At the start of the constructed pulse $M=I$ and the derivative is off-diagonal, so it cannot cancel the initial diagonal mismatch either. A family-dependent effect or a change to the model is still needed. The static bound makes no assertion for a general time-dependent derivative.
