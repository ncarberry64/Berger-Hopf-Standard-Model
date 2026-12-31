# Does selecting particle and vacancy energies protect the knot?

[Binding study](BHSM_BINDING.md) · [Earlier pressure history](relaxation_motion.md) · [Depth signs](localization_energy.md) · [Angular calculation](../src/bhsm/systems/binding_spectrum.py) · [Checks](../tests/test_systems_binding_spectrum.py)

**The energy sign restriction makes concentration more expensive while still allowing the two distributions to spread.** A new pair selected on opposite energy branches can enclose over 95% of a charge unit between the old cuts. Within the same branches it can lower its energy continuously all the way to a spatially uniform pair. Each column retains its norm and its initial total axial angular reading.

## Which signs are tested?

Freeze the depth law, width, strain and common field at the [pressure-balanced launch](relaxation_pressure.md). In the [angular basis](localization_motion.md) use the instantaneous spatial operator in $rH$ units

$$
 H=T D+\mu M,\qquad
 D=k+2a(\sigma_1 J_1+\sigma_2 J_2)+2b\sigma_3J_3+A\sigma_1.
$$

Here $T=Z\otimes I$, $M=X\otimes I$, and $D$ acts on spin and right angular weight. The spectator index is untouched. In this note $a,b$ are the two principal speeds. They are 1.005413 and 0.986816. The spin connection $k=1.498998$, common potential $A=0.055570$ and mass $\mu=0.000446$ use the existing normalization. Use positive $H$ for the addition and negative $H$ for the subtracted column. The latter's energy counts positively. The sign convention excludes the frame rotation, neutral terms, electrostatic potential and angular shift. The electric and shift costs enter separately. No new radiation is present at launch.

This is a test on a common moving depth profile frozen for the variation. The independent normal operator and its endpoint conditions in the earlier depth study are different. No assertion is made that a time-dependent field preserves the spectral subspaces, or that this choice is the physical reference.

## A bound for every angular degree

In degree zero the unsigned energy is at least $k-|A|$. At degree one the singlet and triplets before the common field have $D$ eigenvalues $k-2a-b$, $k+2a-b$ and $k+b$ twice. The singlet's expectation of $\sigma_1$ vanishes. By the variational principle the negative eigenvalue stays at most $k-2a-b$ on adding the common field. All three others stay at least $k+b-|A|$ since $a\ge b$. The magnitude of $H$ on a $D$ eigenvalue $d$ is $\sqrt{d^2+\mu^2}$.

For $n\ge2$ start from $3/2+2\sigma\cdot J$, whose least magnitude is $n+1/2$. The perturbation norm is at most $|k-3/2|+|A|+n(2|a-1|+|b-1|)$. Therefore two low subspaces of each sign, from degree zero and the degree-one singlet, have common lower bound $g=1.443428$ while everything else costs at least $h=2.395406$. These figures are rounded down. The tests use the unrounded expressions.

Each unit vector of the **unperturbed low subspace of one sign** has exactly uniform density. Constant columns have one $T$ orientation. The degree-one singlet has the other. Its active spin and right weight form a maximally entangled pair, so contraction with the normalized fundamental matrix preserves the norm of any spectator combination at each point. The two $T$ orientations have zero pointwise interference.

The perturbed singlet's triplet projection has norm at most $|A|/[2(a+b)-|A|]$ by the projected eigenvalue equation and the triplet gap. The mass mixes the two $T$ orientations through an angle with sine at most $|\mu|/(2g)$. Degree orthogonality lets us compare every low state to the unperturbed low subspace using the same sine bound
$$
 \epsilon=\frac{|A|}{2(a+b)-|A|}+\frac{|\mu|}{2g}=0.0142984\ldots .
$$
Let $p_+,p_-$ be the squared projections above the two low subspaces. Each column is within angle $\arcsin\sqrt{p_\pm}+\arcsin\epsilon$ of a uniform-density vector. For any region, the angle $\arcsin\sqrt{\Pr(\mathrm{region})}$ changes by at most the state angle. This follows from Cauchy applied inside and outside the region. The uniform vectors give identical probabilities. The region may include different depth ranges at different angles because the common normalized depth factor preserves all the overlaps.

For $s=p_++p_-\le1$, the sum of the two angles $\arcsin\sqrt{p_\pm}$ is largest at equal probabilities. On $0\le p\le s/2$, $p(1-p)\le(s-p)(1-s+p)$, so the sum increases up to $s/2$. The contrast $q$ between the probabilities and the spatial energy $E$ therefore obey
$$
 q\le\sin\!\left(\min\!\left(\pi/2,2\arcsin\sqrt{s/2}+2\arcsin\epsilon\right)\right),
 \qquad E\ge 2g+(h-g)s .
$$
When $s>1$ the energy bound already exceeds the thresholds used below.

For all the old cuts between $\pi/3$ and $\pi/2$ to enclose at least $-q$ in magnitude with negative sign, the added column must have probability at least $q$ inside the smaller cut and the missing column at least $q$ outside the larger. The two uniform probabilities are $m_+=1/3-\sqrt3/(4\pi)$ and $m_-=1/2$. Thus $p_\pm\ge\sin^2[(\arcsin\sqrt q-\arcsin\sqrt{m_\pm}-\arcsin\epsilon)_+]$.

The comparison gives the new states all of the original spatial expectation 3.003979, initial electric and shift costs 0.014649 and 0.102679, plus 0.000404 from the saved disturbance. The common wave storage, pressure and material preparation stay fixed. Even forgiving the replacement's positive field costs, this permits 3.121711 and limits **every region to 67.90%**. Reaching 90% requires at least 3.39954 anywhere or 3.53423 across the old collar. Additional binding or work across the collar would have to supply a difference of at least 0.41252. These are conditional bounds on this reference at this instant. The old high-contrast packet was allowed to mix energy signs.

## An explicit continuous path with the required signs

Project each saved angular launch column onto its assigned sign and normalize. For degree cutoff six the squared norms retained before normalization are 0.704478 and 0.787050. Restore each original axial mean $\langle J_3-m+S_3/2\rangle$ separately on the constant and nonconstant parts. In the constant part use the two eigenvectors of compressed $S_3/2$ with squared amplitudes fixed by the desired mean, preserving the projected phases. In the other part weight spectator rows by $\exp(zm)$ and renormalize to the preadjustment norm. The scalar root for $z$ sets the same mean. Both operations stay within the chosen energy signs.

Multiply each nonconstant part by $t$ and normalize the two columns separately. At $t=1$ they are concentrated. At $t=0$ only constants remain. Opposite spectral signs guarantee orthogonality. Degree orthogonality preserves the two axial means throughout, including the required opposite wave inventory. The parameter $t$ labels distinct trial states. No motion backwards in physical time is used.

| Maximum degree | Minimum contrast guaranteed over collar at $t=1$ | Spatial energy | Gauss energy | Shift energy | Total |
|---:|---:|---:|---:|---:|---:|
| 4 | 0.9406 | 5.85593 | 0.01067 | 0.10473 | 5.97132 |
| 6 | 0.9521 | 5.90634 | 0.01123 | 0.11781 | 6.03539 |
| 8 | 0.9543 | 5.92869 | 0.01112 | 0.11375 | 6.05355 |

The lower contrast uses added probability inside 60° minus removed probability inside 90°, by integrating the diagonal characters of each density. The energy includes the same projected Gauss inverse and six axial shift tests as the pressure run. At $t=0$ the energy is 3.00398 to the displayed precision. The path with cutoff six drops by about 3.0314. Its concentrated beginning is outside the previous energy budget.

There is also a continuous monotonicity check. Let $d_i$ be the squared constant norm of each prepared column. Write $D=\prod_i[d_i+(1-d_i)t^2]$. Spatial readings and sources are quadratic over the respective norm factors. The field energies are quadratic in the combined sources. Thus $E=P(t)/D^2$ with $\deg P\le8$. The linear term vanishes since different degrees are orthogonal for $H$ and the electric and shift sources vanish at uniformity. Reconstruct $P$ at nine cosine nodes and check independent points. All Bernstein coefficients of $(P'D-2PD')/t$ on $[0,1]$ are positive, the smallest exceeding 0.0027 in each trial. Hence energy rises with concentration throughout this family at numerical precision. The computations use floating point without interval certification.

## Pressure must also change

Differentiating spatial, electric and frame costs at fixed columns and canonical fields gives the change from the previous launch in the two energy gradients. At cutoff six these are **+0.33755 in width and −1.48257 in shear**. The force changes with opposite sign. A pressure that acts only through the common label cannot directly oppose the shear variation at fixed volume. One would have to recompute the environment for the sign-selected states. That response must also explain what keeps the child from broadening. The comparison respects the axial inventory and spectral labels. Any extra requirement coupling intrinsic knot geometry to the angular density needs its own test.
