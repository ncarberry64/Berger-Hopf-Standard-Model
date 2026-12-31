# What happens when the shared scalar carries the neutral charge?

[Recovery](BHSM_RECOVERY.md) · [Scalar equations](shared_higgs.md) · [Neutral fields](coupled.md) · [Axial zeros](induction_node.md) · [Calculation](../src/bhsm/systems/recovery_scalar.py) · [Tests](../tests/test_systems_recovery_scalar.py)

**The same signed fermions drive two competing effects.** Their mass source pulls the real scalar component down. If the scalar alone compensates their integrated neutral charge, the required rotation increases its modulus at the saved launch. The rotation also moves the initial weights that lead to loss of rank, earlier in the time expansion than the mass increase does. The result depends on who carries the charge.

## Use the same state and units

Keep the [antipodal deficits](parent_antipode.md) and [disturbed initial weights](induction_winding.md). Use a round turning slice, conformal time $\tau$ with $d t_{\rm proper}=R\,d\tau$, and energies multiplied by $R_0$ at launch. Let $t=\mathrm{tr}(T)/2$ be the spatial coordinate and use the normalized sphere average. Write $p=(1+s)/2$ for $-1<s<1$, $k_j=3/2,5/2$, $E_j=\sqrt{k_j^2+\mu^2}$ and $\mu=m_e^0R_0>0$. With the same two positive free rest eigenvectors define

$$
 x=p k_1/E_1+(1-p)k_2/E_2,\qquad
 z=p\mu/E_1+(1-p)\mu/E_2,\qquad
 d=2\sqrt{p(1-p)}\,\alpha_1^\dagger\alpha_2 .
$$

Write $\Sigma$ for the local signed spin sum multiplied by the volume. Reversing a two-component rest spinor reverses its Pauli components and preserves its norm. Evaluating the deficits at the opposite point also reverses the interference. The spin trace therefore gives
$$
 \rho=\Sigma_I=4dt,\quad \Sigma_X=-4x,\quad \Sigma_Y=0,\quad \Sigma_Z=4z .
$$
Here $\rho$ counts signed occupations, with electric charge $-\rho$. The chiral axes of the scalar calculation map to $(Z,-Y,X)$ in this rest basis.

Use $H^0=v_0(a+i b)/\sqrt2$, $a+i b=A e^{i\theta}$, initially $A=1$, $A'=0$, $\theta=0$. In temporal gauge the spatial potentials initially vanish. The dimensionless inertia on this slice is
$$
 W=W_H/R_0=2\pi^2(v_0R_0)^2=4\pi^2\mu^2/Y_e^2 .
$$
The [saved Yukawa](../artifacts/systems/baseline.json) and electron control give $W=869930.623$. This is a scale identification within the retained model. The potential strength $k R_0^2=\lambda_H(v_0R_0)^2$ multiplies $A^2-1$ and drops out of the launch acceleration. No profile or stiffness from a different normal domain is used.

## Solve both Gauss conditions

Let $P=aP_b-bP_a=W A^2\theta'$ at launch. With the [scalar charge convention](shared_higgs.md) the two densities are
$$
 q_3=(\Sigma_X-\rho)/4+P/2,\qquad
 q_Y=-(3\rho+\Sigma_X)/4-P/2 .
$$
The closed sphere requires zero mean for each. In the absence of other neutral carriers the **mean** of $P$ is $2x$. Choosing it uniform gives $q_3=-\rho/4$, $q_Y=-3\rho/4$. Both are first harmonics. Solve the two longitudinal equations independently, with zero free transverse data. The electric projection agrees with the common field. Under the [structural kinetic weights](round_stress.md) $6,10$, the total longitudinal energy is
$$
 U_L=\left(\frac{(1/4)^2}{3/8}+\frac{(3/4)^2}{5/8}\right)U_E
 =\frac{16}{15}U_E,\qquad U_E=\frac{2d^2}{3(32\pi^2)} .
$$
The same factor multiplies the electric stress and quadrupole. The uniform scalar contributes $K=P^2/(2W)$ with zero initial spatial gradient and vanishing potential. The integrated energy and pressure trace in launch units are
$$
 \mathcal E=4[p E_1+(1-p)E_2]+U_L+K,\qquad
 \mathcal P=\mathcal E-4\mu z+2K .
$$
At equal weights these are $8.002254093$ and $8.002258267$. Initial momentum remains zero and the energy is even. These are contributions to the constraint source. Geometry and any further matter must satisfy the remaining equations.

A **pure common field** with those kinetic weights would instead require $q_3=-3\rho/8$, hence $P(t)=2x-dt$. Even with the same initial scalar value this introduces an energy moment
$$
 \left\langle t P^2/(2W)\right\rangle=-xd/(2W)
$$
since $\langle t^2\rangle=1/4$. Its value at equal weights is $-5.74758\,10^{-7}$. The other retained energies have zero first moment. This violates the [linearized turning-slice condition](parent_dipole.md) without an additional compensating source. Neither uniformity nor the kinetic ratio is a selection law for the physical environment.

## Separate mass from rotation

In the uniform comparison the conformal mass operator is $\mu(R/R_0)(aZ-bY)$. The two scalar forces at launch are $-\mu\Sigma_Z$ and $+\mu\Sigma_Y$. The radius and the initial amplitude are at rest. Thus
$$
 \beta=\theta'=2x/W,\qquad a''=-4\mu z/W,\quad b''=0,\qquad
 A''=\beta^2-4\mu z/W .
$$
For $R/R_0=1+r_2\tau^2+\cdots$ the coefficient of $\tau^2$ in the mass magnitude is $\mu_2=\mu(r_2+A''/2)$. On the saved radius control $r_2=\epsilon\pi^2$. At equal weights $\beta=2.29903\,10^{-6}$, $a''=-4.87664\,10^{-13}$, $A''=4.79789\,10^{-12}$ and the scalar part of $\mu_2$ is $1.06978\,10^{-15}$. Differentiating in $s$ gives a negative derivative of $A''$ since $x$ decreases and $z$ increases.

At fixed fermion source the outward sign requires $|P|>2\sqrt{\mu z W}$, about $0.60750$ at the center. For $P=2x$ this is $W<x^2/(\mu z)$, about $9.43\,10^6$. Setting $P=0$ would require another carrier. Changing the fermion source itself changes both thresholds. Holding the geometry fixed, the explicit spinor work $\mu(a'\Sigma_Z-b'\Sigma_Y)$ cancels the work of the two source forces. The integrated mass torque gives $\Sigma_X'=-2\mu(a\Sigma_Y+b\Sigma_Z)$ after dropping spatial divergences, and $P'=\mu(a\Sigma_Y+b\Sigma_Z)$ cancels half this rate. The radial potential has zero torque. Gauge work and spatial fluxes must be retained separately in an evolution.

## Follow the rest blocks through the change of basis

Use the [axial zero calculation](induction_node.md) with $j=0$ at the lower edge and $j=1$ at the upper edge. The label $s$ refers to the initial preparation. Assume a smooth axially symmetric continuation on the round background. On the moving ray from $T=-I$ both longitudinal electric gradients vanish at the initial point. The radius rate vanishes too. The only linear Hamiltonian change there in temporal gauge is $-\mu\beta Y\tau$. The state therefore gains $i\mu\beta Y\tau^2/2$ acting on its initial value, through second order. The scalar modulus first enters the Hamiltonian at order two.

Define $g_\ell=\alpha_{\ell,1-j}/\alpha_{\ell,j}$ for the two levels. Let $r$ be the cancelling first-level component at the zero. The combined other component is $r(g_1-g_2)$ and the derivative of the closing component in $s$ is $r/(1-s^2)$. The temporal basis gives a shift $c_{\rm temp}\tau^2$ in the initial critical weight. To track the instantaneous mass basis where $A>0$, use $U=\exp(-i\theta X/2)$ so $UZU^\dagger=Z\cos\theta-Y\sin\theta$. The aligned state is $U^\dagger\psi$, with Hamiltonian $U^\dagger H U-\theta'X/2$.

After removal of the common free phase the closing component divided by $r$ is $1-e^{i\delta\tau}$ before corrections, where $\delta$ is the added angular speed. The rotation contributes $i\beta\tau(g_1-g_2 e^{i\delta\tau})/2$. Its imaginary part fixes $\delta=\beta(g_1-g_2)/2$. The extra real term at order two is $\delta^2/2+\beta\delta g_2/2$. Hence
$$
 c_{\rm temp}=-(1-s^2)(-1)^j\mu\delta,\qquad
 c_{\rm aligned}=c_{\rm temp}-(1-s^2)\beta\delta(g_1+g_2)/4 .
$$

| Initial critical weight | Temporal quadratic shift | Aligned quadratic shift | Isolated amplitude contribution at fourth order |
|---|---:|---:|---:|
| Lower, block A | $-6.09434\,10^{-14}$ | $-6.07864\,10^{-14}$ | $+1.78297\,10^{-16}$ |
| Upper, block B | $-6.09724\,10^{-14}$ | $-6.11297\,10^{-14}$ | $-1.78296\,10^{-16}$ |

The last column reuses the saved radius derivative multiplied by $A''/(2\pi^2)$. It isolates the quadratic change in mass magnitude. Rotation, the extra longitudinal field and higher derivatives require their own fourth-order terms. The temporal rest decomposition depends on the neutral gauge choice. The aligned calculation accounts for the rotating mass direction.

For this smooth round comparison the two aligned axial zeros move closer by $3.43\,10^{-16}\tau^2$ to leading order. The upper critical preparation enters the original linked interval for sufficiently short positive times. This local statement concerns different initial weights at different times. It gives no time of loss at equal weights, no recovery past a zero and no proof of stability on a responding metric.
