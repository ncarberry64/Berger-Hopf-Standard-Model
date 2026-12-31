# Which part of the charged response depends on the occupation?

[Two charged channels](BHSM_CHARGED_CHANNELS.md) · [Calculation](../src/bhsm/systems/channel_covariance.py) · [Independent checks](../tests/test_systems_channel_covariance.py)

**Two pure occupations can give the same instantaneous scalar sources and pressure, yet respond differently to an applied scalar field.** In this comparison even the first rates of both scalar sources and of the summed column density agree. The difference appears at second order in elapsed time in the mixed response. It uses only the family weights and the electron's moving geometry at trip 1154.

## What is fixed?

Use the [moving row equation](encapsulation_rows.md) on a common external history. Write $X,Y,Z$ for the Pauli matrices on the two rows, $V,D$ for the equal and opposite spatial fields, and $t_f=Y_f/Y_\tau$ for the internal tree weights. Let $x_f=x_\tau t_f$. At the cut,

$$
 H_f=I\otimes V+Z\otimes D+x_f X\otimes I,\qquad
 B=X\otimes I,\qquad v_f=(1,t_f)^T .
$$

The two probes are the real parts of the [auxiliary and intrinsic charged-lepton vertices](../theory/ae31_c2_lepton_composite_mixing_structure.md), in that order. The intrinsic probe is divided by the common tau Yukawa. Both have the identity spatial profile in the retained trial space. This tests the local channel algebra with a homogeneous probe. It leaves open which profiles the physical coexact gauge kernel permits, how the composite propagates and which state supports the actual motion.

Read the electron's [saved state](../artifacts/systems/encapsulation_history.json) once. Reconstruct $H_e$ from the incoming angular moments, layer velocity, magnetic field, Gauss density and strain at the cut. Use the [original free spatial frame](../src/bhsm/systems/exchange_levels.py). Let $L=P_{+6.5}-P_{-7.5}$ use the nearest opposite-sign columns of the first spatial block. Those are spatial labels shared across the families. Their trace difference is $\mathrm{Tr}(DL)=13.98715471309$ in optical units.

## A pair of occupations that hides from the mean sources

Let $e=t_e$, $m=t_\mu$ and $t=(e,m,1)$. Define

$$
 r=(1-m,e-1,m-e),\qquad
 \sum_f r_f=\sum_f t_f r_f=0,\qquad
 A=\sum_f t_f^2r_f=(m-e)(1-e)(1-m)>0.
$$

For each family and each spatial column of sign $s=\pm1$ in $L$, take the two occupations

$$
 N_{f,s}^{\pm}=\tfrac12[I+s(\sqrt{1-r_f^2}Z\pm r_fY)] .
$$

Each is a Hermitian rank-one projection. The remaining columns have identical data in the two comparisons. The [Cauchy covariance convention](../theory/ae31_c2_state_observable_audit.md) uses $C=I-N$. On including the conjugate charge sector take $\mathrm{diag}(C,I-\bar C)$. This preserves charge grading, purity and the self-dual CAR relation. Count the complex charged block once. With the smooth-mode hypotheses of the [finite-rank state construction](../theory/ae31_c2_fixed_history_state_nonuniqueness.md), changes on these columns leave the short-distance singularity unchanged.

The difference is $\Delta N_f=r_fY\otimes L$. Every row-diagonal probe agrees initially for each family. This includes the matter sources for the angular and stress operators in the retained motion. The $X$-mass contribution to energy also agrees. Define $S_j=\sum_f t_f^j\Delta N_f$. Then $S_0=S_1=0$. The common linear evolution $\dot N_f=-i[H_f,N_f]$ gives

$$
 \dot S_0=0,\qquad \dot S_1=2x_\tau A Z\otimes L.
$$

Consequently every family-summed one-body probe common to the three families has the same first rate. Both scalar source rates agree as well, since the second expression vanishes against $X$ and $Y$. The two occupations agree **with each other** on these data. We have not shown either gives the absolute sources of the stored electron, solves its incoming history or stays self-consistent under further evolution.

## A separated retarded measurement

For a quadratic fermion evolution the commutator of two number-conserving bilinears is the bilinear of the one-body commutator. Use $B_f(d)=U_f(d)^\dagger B U_f(d)$, with $U_f(0)=I$. For positive optical delay $d$ the difference of the retarded scalar responses is

$$
 \Delta\Pi^R(d)=-i\sum_f v_fv_f^T\,
 \mathrm{Tr}\!\left(\Delta N_f[B_f(d),B]\right).
$$

This finite response difference needs no subtraction of an absolute loop. At the cut,

$$
 B_f'=-2Y\otimes D,\qquad
 B_f''=-4X\otimes D^2+4x_fZ\otimes D
       -2Y\otimes(\dot D+i[V,D]).
$$

Only the $Z$ term in the second derivative survives both the commutator with $B$ and contraction with $\Delta N_f$. This holds for noncommuting fields and arbitrary common $\dot D$. Using $\sum t_f^3 r_f=(1+e+m)A$ yields

$$
 \Delta\Pi^R(d)=8 x_\tau\,\mathrm{Tr}(DL) A
 \begin{pmatrix}0&1\\1&1+e+m\end{pmatrix}d^2+O(d^3).
$$

At the inherited $x_\tau\simeq1.5$ the coefficient in these coordinates is

$$
 \begin{pmatrix}
 0 & 9.4278000128\\
 9.4278000128 & 9.9969729113
 \end{pmatrix}.
$$

Direct matrix commutators reproduce the formula within $10^{-10}$ in the retained basis. An independent test evolves the two states on a smaller constant noncommuting example. The mixed entry is nonzero. A negative determinant here concerns a difference between states and places no positivity requirement on either absolute response.

The comparison tests a retarded scalar bilinear on a prescribed background. It gives no local density at a point, no renormalized frequency residue, no proof of different physical pole masses and no physical state selection. The [finite kinetic calculation](../theory/ae31_c2_composite_lorentzian_kinetic_pole.md) requires its own external-frequency derivative. To use the contrast for mass one must also identify the allowed spatial probes, impose the occupied and empty parent constraints and include the response of their fields.

## Does adjustment of the fields erase this difference?

**The same quadratic contrast survives a class of self-consistent field responses.** This extends the prescribed-history argument locally. Allow a common row-diagonal $H_0=I\otimes V+Z\otimes D$ and a scalar exchange $(a+b t_f)B$ with $a=0,\ b=x_\tau$ at the unperturbed cut. Let the fields depend smoothly on the row-diagonal blocks of $P_0=\sum N_f$, the two scalar sources $s_j=\mathrm{Tr}(B P_j)$, and common dynamical parent data. Here $P_j=\sum t_f^j N_f$. Permit algebraic feedback and smooth time evolution of parent variables with those same inputs and the same incoming past. The pulse changes only the charged columns directly. This assumes regular right derivatives, no independent family-specific field and no coupling to additional occupation data or their rates.

Write $\Delta$ for the difference of the two preparations and $\delta$ for the response to an impulse in channel $j=0,1$. At the cut,
$$
 \Delta P_n=A_nY\otimes L,\quad A_n=\sum_f t_f^n r_f,\quad
 \Delta\delta P_n=-i[B,\Delta P_{n+j}]=2 A_{n+j} Z\otimes L .
$$
In particular $A_0=A_1=0$. Both preparations agree on the field inputs and on their impulse variations, so the field values and variations agree. They also agree on the rates of the inputs and their impulse variations. To see this, put $U=i[H_0,B]=-2Y\otimes D$. Then $\dot s_n=\mathrm{Tr}(U P_n)$ for $n=0,1$. The differences in these rates and their variations vanish since $\Delta P_n=0$ and $\Delta\delta P_n$ is row-diagonal. Also $\Delta\dot P_0=0$ and $\Delta\delta\dot P_0=-ib[B,\Delta\delta P_1]$ has zero diagonal blocks. Thus $\dot H_0$ and $\delta\dot H_0$ agree at the cut.

Differentiate the measured sources once more,

$$
 \ddot s_n=\mathrm{Tr}\left((C+aJ)P_n+bJ P_{n+1}\right),\qquad
 C=\dot U+i[H_0,U],\qquad J=i[B,U]=4Z\otimes D .
$$

$C$ is row-off-diagonal and $J$ is row-diagonal. In the difference of the variations, $\delta C$ multiplies $\Delta P_n=0$, and every variation of a diagonal coefficient multiplying $\Delta P_{n+1}$ has zero trace against that off-diagonal difference. $C$ has zero trace against the diagonal $\Delta\delta P_n$. Only one contribution survives,

$$
 \frac12\Delta\delta\ddot s_n
 =\frac{b}{2}\mathrm{Tr}(J\Delta\delta P_{n+1})
 =8x_\tau\,\mathrm{Tr}(DL)\, A_{n+1+j}.
$$

This is exactly the quadratic coefficient found above, now with the fields responding to the occupations. A common empty subtraction cancels from the contrast. Later coefficients need the actual feedback equations.

An [independent evolution test](../tests/test_systems_channel_covariance.py) uses three spatial columns, noncommuting matrices, a diagonal response to the occupied load and a scalar response in both channels. The third column is common to both preparations so the field itself changes at the pulse. Evolving both occupations and their first variations changes each signal relative to prescribed propagation, yet recovers this same leading contrast in all four entries. Its example coefficients test the identity only. To apply the numerical value 9.4278000128 to a fully responding parent one must still realize the specified $D$ at the cut. Neither constructed state has been shown to prepare that physical parent.
