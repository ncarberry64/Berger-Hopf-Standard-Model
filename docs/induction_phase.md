# What the parent feels when the two spatial levels shift in phase

[Induction](BHSM_INDUCTION.md) · [Earlier metric constraint](parent_antipode.md) · [Calculation](../src/bhsm/systems/induction_phase.py) · [Tests](../tests/test_systems_induction_phase.py)

**Reversing the phase disturbance reverses the initial charge transfer and electric work while leaving the initial metric correction unchanged.** The phase of maximum charge separation is a maximum of the Gauss energy along this path. This rules out a static minimum supplied by that electric term alone. Whether the phase returns during evolution is a separate question.

## Keep the same electric contact and move both spin partners

Use the two positive rest vectors of the [excited preparation](parent_excited.md). Multiply the higher mode of **each** occupied state by $e^{i\delta}$. Take each deficit by the same charge reversal at the antipode as before, so its higher mode acquires $-e^{-i\delta}$ relative to the reversed basis. This is a relative phase of different spatial levels. A common gauge phase on a whole spinor cannot produce the change. Both projectors stay orthogonal, the integrated electric charge stays zero and the contact gap stays zero. These are initial data with no free transverse field on the same round turning slice. A naturally evolving phase shift could also carry electromagnetic memory.

Use normalized spherical measure, volume $V=2\pi^2R^3$, and the conformal time and energy convention of the [matched calculation](BHSM_INDUCTION.md). A prime denotes a conformal derivative. Set
$$
 W=uI+i\boldsymbol\sigma\cdot\mathbf w,\quad t=-w_3,\quad
 T=i\sigma_3W=tI+i\boldsymbol\sigma\cdot\mathbf v,\quad
 \mathbf v=u e_3-e_3\times\mathbf w .
$$
On the unit sphere $e_j W=i\sigma_jW$, hence $\nabla t=-u e_3-e_3\times\mathbf w$, $\nabla\cdot\mathbf v=-t$ and $\nabla t\cdot\mathbf v=1-t^2-2u^2$. Define $Q=t^2-1/4$, $U=u^2-1/4$. Both are quadrupoles with Laplacian eigenvalue $-8$.

Let $S=E_1+E_2$, $b=\alpha_1^\dagger\alpha_2$ and $\omega=4/S$. Subtracting the two rest Hamiltonians gives $\alpha_1^\dagger X\alpha_2=-\omega b$. Taking the spin trace gives $\operatorname{tr}T=2t$ and $\operatorname{tr}(\sigma_i T)=2i v_i$. Thus the signed **number** density and spatial current multiplied by $V$ are
$$
 \rho=4b\cos\delta\,t,\qquad \mathbf j=4\omega b\sin\delta\,\mathbf v .
$$
The integrated moment $d=\langle t\rho\rangle$ has initial values $d=b\cos\delta,\ d'=\omega b\sin\delta,\ d''=-\omega^2 b\cos\delta$. The second derivative is still given by the free commutator since the scalar potential commutes with the current and the spatial potential vanishes at launch. The current is generally not a pure gradient. The transverse part $\mathbf v-\nabla t/3$ can source a magnetic response.

## Two distinct spatial exchanges

Write $\lambda=1/(32\pi^2)$, $c=\lambda(4b)^2/18$, $C=c\cos^2\delta$. The charge-weighted conformal electric field is $\mathbf E=-4\lambda b\cos\delta\,\nabla t/3$. The Gauss energy is $RU_E=3C/4$. Its local energy density in units $1/(RV)$ is $C(1-t^2)$. Electric power into matter per conformal time in these units is
$$
 \mathbf E\cdot\mathbf j
 =6c\omega\cos\delta\sin\delta\left[-\tfrac14+Q+2U\right].
$$
The magnetic field vanishes initially. Consequently the Maxwell energy derivative cancels this power point by point. In particular the $U$ component exchanges energy locally without entering the initial total energy quadrupole. On averaging, the sign of matter power is negative for $0<\delta<\pi/2$ and positive for the opposite disturbance.

The radius-scaled total energy on this family is $2S+3C/4$. Its second **phase** derivative at zero is $-3c/2$, approximately $-0.00422172$. The electric field penalizes further separation as a positive phase approaches zero under free evolution. This is a fixed-metric energy comparison. It supplies no dissipative phase law and omits the energy of any responding parent.

## Total momentum and the initial scalar metric response

The physical matter energy and stress are even under the combined signed sum of the occupied states and their charge-reversed antipodal deficits. In the invariant frame the cross terms between levels are odd and cancel. Within each level the complete spin doublet gives constant stress and zero momentum. In particular the higher mode has $\nabla_j T=i\sum_k(2n_j n_k-3\delta_{jk}/2)\sigma_k T$ with $n=e_3$. The invariant diagonal stress is divergence free. Its trace-free homogeneous component belongs to the [shear test](induction_shear.md). Electric field momentum is initially zero.

Let $e=RV T^{00}$, $\mathbf p=RV\mathbf T^0$ in the proper orthonormal frame. The total energy is initially $e=2S+3C/4-CQ$. The only spatially varying initial total stress is
$$
 \mathcal S=C[(1-t^2)I-2\nabla t\otimes\nabla t]
            =C[(1-3t^2)I-\nabla\nabla Q].
$$
Its divergence is $3C\nabla Q$ by $\nabla\nabla t=-tI$. The round conservation equations therefore give
$$
 \mathbf p'=-3C\nabla Q,\qquad e'_Q=0,\qquad e''_Q=-24C ,
$$
where $e_Q$ denotes the coefficient multiplying $Q$. Indeed $e'=-\nabla\cdot\mathbf p+\mu'\Sigma$ with $\Sigma$ the volume-scaled scalar density. On the turning slice $\mu'=0$ and the antipodal spin sum makes $\Sigma$ constant there. These are local derivatives on the prescribed round background.

For the separate [linearized Einstein comparison](parent_dipole.md) use the earlier normal sign, unit lapse, zero shift, a homogeneous background turning slice and no other scalar quadrupole increment. Put $\gamma=\kappa R/V$. The conformal metric increment $\delta g=2\psi g$ and mixed curvature increment $B^i{}_j=R\,\delta K^i{}_j$ satisfy the two launch constraints with
$$
 B=0,\qquad
 \psi=-\gamma\left[\frac{2S+3C/4}{6}+\frac{C}{10}Q\right] .
$$
This uses exactly the earlier inversion with the displaced field energy. In particular the first change of either coefficient with phase at zero vanishes. The scalar quadrupole of the mixed curvature evolution follows by taking the spatial Einstein equation with $K=-\mathcal L_n g/2$. At zero background curvature of embedding, all terms quadratic in $K$ have zero linear variation. In mixed components the fixed cosmological term has zero variation. The conformal Ricci increment times $R^2$ is $-\nabla\nabla\psi-(\Delta\psi+4\psi)I$. The matter part of the equation is $-\gamma[\mathcal S-(\operatorname{tr}\mathcal S-e)I/2]$ in this sector, with zero trace difference because it is electromagnetic. Keeping only the scalar quadrupole yields
$$
 \boxed{\displaystyle B'_{(2)}
   =\gamma C\left(\frac{11}{10}\nabla\nabla Q+\frac{13}{5}QI\right).}
$$
Its trace is $-\gamma C Q$. Since $\nabla\cdot(\nabla\nabla Q)=-6\nabla Q$, the divergence minus gradient of the trace is $-3\gamma C\nabla Q$. This agrees with the independent rate of the momentum constraint. The metric rate is conditional on the lapse and source choices. The reaction of additional parent material or a change of slicing requires a consistent change of the other equations.

The two opposite disturbances have identical launch constraints and scalar curvature rates. Their local electric work and charge transfer have opposite signs. Inferring a restoring torque from the initial gravity quadrupole alone would discard the distinction. Subsequent motion on the corrected metric remains open.
