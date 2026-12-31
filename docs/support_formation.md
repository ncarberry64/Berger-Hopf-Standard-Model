# One angular distribution and a disturbance

[Overview](BHSM_ANGULAR_SUPPORT.md) · [Original contact](return_contact.md) · [Angular cost](axial_shift.md) · [Calculation](../src/bhsm/systems/support_formation.py) · [Checks](../tests/test_systems_support_formation.py)

## What would have to organize around the seed?

Keep the intrinsic twist sector, length $r$, mass parameter and signed doublet spectrum of the saved state. Use proper time divided by $r$ and energy $rH$. In the [earlier convention](axial_tensor.md), $x$ measures signed depth from the middle, $s=\cos x$, $\Lambda=1-[(2x+\sin 2x)/\pi]^2$, $p=\Lambda s$. Brackets integrate both sides against $dx/2$. All the lengths below refer to spacetime.

The signed rotational reading is $-J=\operatorname{Tr}(\Delta S_z)/2$ with $J=0.99833425$ initially. Its sign and factor of two follow from the projected rotation generator. We interpret it as an unresolved contribution to the differential. There is no second mechanical spin for the seed. This interpretation alone makes no change to the equations.

For the two rotating wave profiles $U_i$ with $V_i=\Omega\hat z\times U_i$, write $D=\sum_i U_{i,x\text{ axis}}^2$ in the phase where the transverse amplitudes lie along the first axis. The axial generator per $dx/2$ is

$$
 L_z=-JP+p\Omega D,\qquad \langle P\rangle=1,\qquad
 J=\Omega\langle pD\rangle.
$$

The old return weight $P=15\Lambda^2s^2/(2\pi)$ balances the integral. Exact **local** cancellation would require

$$
 P_*=\frac{pD}{\langle pD\rangle}.
$$

This determines a density given the waves. It does not prove that flows arriving at a seed choose those waves, or even that exact local cancellation is necessary. A regular nonzero angular shift is also a possibility.

## Can everything else stay the same?

Here is a test that allows both wave positions and momenta to change. Keep the old $\zeta=R/r=\langle P/s\rangle$, $J$, zero total generator, weighted angular operator and combined matter and scalar energy. Allow the normalized distribution $P$ to vary. Put $f=1/s$, $m=\Lambda s^5$, $I_\tau=2\pi^2\zeta^2r$ and $B(x)=\int_x^{\pi/2} L_z(u)\,du$. Completing the square in the [shift energy](axial_shift.md) gives

$$
 H_{\rm shift}\ge\alpha\langle fL_z\rangle-\alpha^2 A,\qquad
 A=\frac{I_\tau}{16}\langle m(f')^2\rangle=0.12900905 .
$$

Integration by parts uses $Bf\to0$ at either end. The finite smooth profiles satisfy this condition. The test has finite gradient cost since $m(f')^2=p\sin^2 x$.

Choose numerical witnesses $\alpha=0.08$ and $c=2.1864$ for the inequality. Set $h=c-\alpha f$. Complete the square in $V_i-h\hat z\times U_i$. In the old orthonormal wave basis $e$ the remaining transverse matrix is $\operatorname{diag}(d)-\langle p h^2 ee^T\rangle$. Its smallest eigenvalue is about $0.0004063$ in the 32 and 40 mode tests. Thus $H_{\rm wave}\ge\langle h L_{\rm wave}\rangle$. Adding the two inequalities cancels the unknown weighted wave moment. The increase is bounded below by

$$
 (c-\alpha\zeta)J-\alpha^2 A-H_{\rm wave,old}=0.00087927 .
$$

The larger available disturbance is $0.00040389$. This numerical bound applies only with the stated readings and finite spaces. The witnesses were chosen for the bound and have no interpretation as fitted physical rates.

## Let the pattern set the effective radius

Update every occurrence of the return profile in the projected calculation. For eigenvalues $\lambda_k$ and the two normalizations $C=64\pi^2/3,5\pi^2$ use

$$
 \zeta_*=\langle P_*/s\rangle,\quad
 d_k=\lambda_k/\zeta_*^2,\quad
 g_{C,k}=\frac{\langle P_* e_k/s\rangle}{\zeta_*^2\sqrt{Cr}} .
$$

Starting from the saved rotation, repeat the stationary doublet, scalar, wave and frequency solve with these coefficients until the change in $P_*/p$ has node vector norm below $10^{-12}$. This is an inverse construction. No time-dependent rule for $P$ was imposed by BHSM.

| Projected reading | Original | Shared pattern |
|---|---:|---:|
| $R/r$ | 1.06125118 | 1.08459538 |
| Rotation rate | 2.10330449 | 2.05796401 |
| Energy before angular cost | 5.10330755 | 5.05796689 |

The new stationary angular residual divided by $p$ is below $10^{-10}$ at the 192 half-interval nodes. The change in projected energy leaves about 0.04534 to account for in a complete preparation. The energy of changing the underlying parent has not been computed. The field and occupation axial pressure excess remains 1.97136. At the poles $D\sim D_1s^2$ and $\Lambda\sim8s^3/(3\pi)$. Consequently $\sqrt{P_*}/\Lambda\to1.59408$. This fails the stronger [zero boundary value required of the input](normal_domain.md), even though the angular residual cancels.

## Does it recover?

Freeze the newly formed depth profile. Use both signs of the saved projected $s^{32}U$ velocity impulse at each of the two saved energies. Rescale each impulse to include the angular energy. Evolve the [contact equations](return_contact.md) in the rotating frame, including the variation of the same shift energy in both the doublet and waves. The operator mapping $L/p$ to the square root of twice that energy scales by $\zeta/\zeta_*$. Its squared norm therefore scales inversely with the new inertia. No impulse is repeated.

Use the difference of the singular values of the two-row matrix $[\Omega a,E]$ as the distortion, where $a$ and $E$ are the common projected position and canonical momentum. A circular state gives zero, independent of phase or rigid tilt. Normalize by the launch distortion.

- Over 257 samples spanning $2\pi\zeta_*$, the smallest remaining fraction is 0.999492. The final fractions range from 1.00387 to 1.00613. The projected position and momentum norms stay above 0.058 and 0.120. These are contact checks in the projection only.
- The adaptive integration checks energy, total angular momentum and the signed spectrum. Increasing 32 modes to 40 and 257 samples to 513 changes the smaller positive impulse’s recorded distortion ratios by less than $5\times10^{-8}$ at the common saved times.
- The coefficient of $s^2$ in $L/p$ vanishes initially at equilibrium but becomes nonzero during each disturbed history. Compute it from the odd cosine slopes at the pole and the unchanged layer. Then $L\sim s^6$, $B\sim s^7$ and $B/m\sim1/s$, producing a [logarithmic shift](axial_tensor.md) despite finite energy.

These tests concern a finite projection with a frozen layer. Local regularity, pressure balance and an evolution that rebuilds the profile with the parent remain open.
