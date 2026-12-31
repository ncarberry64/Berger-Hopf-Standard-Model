# How the launch metric moves the two axial zeros

[Recovery](BHSM_RECOVERY.md) · [Round calculation](induction_node.md) · [Scalar constraint](induction_phase.md) · [Calculation](../src/bhsm/systems/recovery_metric.py) · [Tests](../tests/test_systems_recovery_metric.py)

**The initial scalar correction moves the two critical preparations apart at order $\gamma\tau^2$.** The lower axial zero moves toward smaller initial weights and the upper one toward larger weights. The common change of scale accounts for most of this effect. The spatial quadrupole acts in the same direction. The change of angular speed cancels in local proper distance. All three statements concern the motion of zeros in a family of preparations.

## Which geometry and which data?

Use the turning slice of the [linearized Einstein comparison](induction_phase.md), unit lapse, zero shift, $R_0$ as the reference length and $\tau$ in units of $R_0$ along proper time. Round conformal time agrees to first order here. The initial metric is $R_0^2 e^{2\psi}g$ with $g$ the unit round metric. Only its first variation in $\gamma=\kappa R_0/V$ is fixed by this calculation. Set the extrinsic curvature to zero, include no extra scalar sources and allow the mean radius to respond.

For initial weight $s$, write $E_i=\sqrt{k_i^2+\mu^2}$, $k_1=3/2$, $k_2=5/2$, $\mu=mR_0$, $\omega=E_2-E_1$. Let $b$ be the overlap of the two positive rest spinors and $\lambda=1/(32\pi^2)$. The [weighted launch](induction_winding.md) has matter energy $S_s=2[(1+s)E_1+(1-s)E_2]$ and electric coefficient $c=\lambda(4b)^2(1-s^2)/18$. The charge-reversed antipodal deficits cancel matter interference in the energy. The total momentum vanishes. For $t=\operatorname{tr}(T)/2$, $Q=t^2-1/4$ and $\Delta Q=-8Q$, the Hamiltonian constraint gives
$$
 (-4\Delta-12)\psi=2\gamma(S_s+3c/4-cQ),\qquad
 \psi=-\gamma(M+CQ),\quad M=(S_s+3c/4)/6,\quad C=c/10 .
$$
Set the free first harmonic to zero. The sources here are evaluated at $\gamma=0$ because their feedback into this constraint starts one order later.

Hold the launch spinor **half-densities** fixed, including the original rest amplitudes. Equivalently the physical spinors in the conformally related frame acquire the factor $e^{-3\psi/2}$, preserving the inner products and rank. Charge per coordinate volume is unchanged. With no free radiation and zero initial vector potential, Gauss' equation has the exact radial solution up to a constant
$$
 -\operatorname{div}_g(e^\psi\nabla_g\Phi)=4\lambda b\sqrt{1-s^2}\,t,\qquad
 \frac{d\Phi}{dt}=\frac{4\lambda b\sqrt{1-s^2}}{3}e^{-\psi}.
$$
Indeed $\Delta t=-3t$. The electric field vanishes at both poles. In temporal gauge the initial vector potential derivative therefore contributes nothing to the second time derivative of the spinor at the zero. The field energy still enters $M,C$.

## Full spatial operator at the pole

Use the [same frame and rest blocks](induction_node.md). The three-dimensional conformal identity $D_{e^{2\psi}g}=e^{-2\psi}D_g e^\psi$ followed by the volume identification gives
$$
 H=XP+\mu Z,\qquad
 P=e^{-\psi/2}D_g e^{-\psi/2}=aD_g-\frac{i}{2}\sigma\cdot\nabla a,\qquad a=e^{-\psi}.
$$
The half-density removes the normal volume rate in a nonrotating frame. The spatial metric rate vanishes at launch, so $\dot H=0$ at the pole in this gauge. Metric acceleration, including the [invariant shear](induction_shear.md), is unnecessary at this order. On the axis $T=e^{i\theta\sigma_3}$ the occupied matrices remain diagonal by axial symmetry. At $\theta=\pi$ set
$$
 A_*=M+3C/4,\qquad a=e^{\gamma A_*},\qquad
 a_2=\partial_\theta^2 a=-2\gamma a C.
$$
Here $\nabla a=0$. For either round eigenspinor $D_g F=-k F$, the full spatial square at the pole is $P^2 F=(a^2 k^2-a\Delta a/2)F$. The Hessian contraction is common to both modes and cancels in the vanishing entry. The mixed time and angle derivative retains a separate Hessian term.

Write $r_0=\sqrt{(1+s)/2}\,\alpha_1$, $r_1=-\sqrt{(1-s)/2}\,\alpha_2$. At each original endpoint choose the cancelling row $j$ with $r_{0j}=-r_{1j}=r\ne0$ and $Z_{jj}=z$ equal to $+1$ for block A or $-1$ for block B. The rest eigenvalue equation gives
$$
 G_j=\frac{[X(r_0+r_1)]_j}{r}
 =\frac{E_2-z\mu}{k_2}-\frac{E_1-z\mu}{k_1}.
$$
For the spin-up entry $f$ without removing a free phase, evaluate at launch
$$
 \frac{(f_s,f_\theta,f_{\theta\theta})}{r}
 =\left(\frac{1}{1-s^2},-i,1\right),\qquad
 \frac{(f_\tau,f_{\tau\tau},f_{\tau\theta})}{r}
 =\left(ia\omega,4a^2,-aE_2-(1-a)z\mu-\frac{a_2G_j}{2}\right).
$$
The $a_2$ term comes from differentiating the gradient in $P$. Keeping only a local rescaling of the round eigenvalues would lose it. The independent tests apply the conjugated Dirac operator twice with all three frame derivatives.

## Motion and comparison with the saved round term

Since $f_s$ and $f_\theta$ span the complex plane over the reals, the [implicit zero](induction_node.md) continues locally for smooth symmetric evolution. Differentiating $f=0$ gives $s'=0$, $\theta'=a\omega$, $\theta''=0$ and
$$
 \frac{s''}{2}=(1-s^2)a\omega\left[(1-a)z\mu+\frac{a_2G_j}{2}\right],
 \qquad
 q_j=\left.\partial_\gamma\frac{s''}{2}\right|_0
 =-(1-s^2)\omega(A_* z\mu+C G_j).
$$
The other spin entry travels in the opposite angular direction by symmetry. The initial speed measured with the corrected proper length is $e^\psi|\theta'|=\omega$. This speed describes a rank defect, with no inference about energy transport. The change in $s$ is a change of the **initial label** whose evolution reaches the defect. Repreparing the rest amplitudes in a changed spectrum would change the comparison.

| Axial preparation | Mean contribution to $q_j$ | Quadrupole contribution | Total $q_j$ |
|---|---:|---:|---:|
| Lower A | −0.00059474785 | −0.00000012759 | −0.00059487544 |
| Upper B | +0.00059473017 | +0.00000012761 | +0.00059485778 |

The sign follows because $\sqrt{1+x^2}-zx$ decreases with $x>0$ for $z=1$ and increases for $z=-1$, while $\mu/k_2<\mu/k_1$. Even if a separate homogeneous counterterm compensated the mean source, setting $M=0$ would leave the indicated quadrupole contribution under the same data identification.

One can compare orders without extrapolating a lifetime. In a smooth two-parameter continuation with this initial metric and the [saved round control](induction_node.md) at $\gamma=0$, take $\gamma=K\tau^2$. The leading displacement is then $(c_j^{\rm round}+K q_j)\tau^4+o(\tau^4)$. Converting round conformal to proper time preserves this coefficient. For $K\ge0$ the upper displacement stays positive. The lower switches from positive to negative at $K\simeq5.9140$ on the static control and $5.9236$ at the largest saved radius amplitude. At equality higher orders matter. This comparison assumes the initial rank data and vanishing first weight derivative persist along the chosen family. It neither fixes a physical coupling nor rules out other zeros. Coupled evolution of the parent and the stability of the central preparation remain open.
