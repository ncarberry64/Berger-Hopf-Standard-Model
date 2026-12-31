# What reaches a charged state when a disturbance moves into depth?

[Summary](BHSM_PARENT_RETURN.md) · [Field basis](return_radial.md) · [Calculation](../src/bhsm/systems/return_contact.py) · [Tests](../tests/test_systems_return_contact.py) · [Record](../artifacts/systems/parent_return.json)

**There are two different measurements.** One is the energy that crosses a cut in the parent. The other is the change in the field sampled by the charged state. A large transfer across the cut can coexist with a small improvement at the state.

## Extend the prepared state without adding a second photon

Take the [two reflected caps](electron_stability.md) and their even projection. Hold the support, material and clock fixed. The excitation stays in one handed angular sector and has a fixed [probability through depth](volume_source.md). Angular localization is open. The projected Gauss constraints concern the retained charges. No local normal fermion equation or independent depth-dependent Gauss constraint is inferred.

Use the [previous charged matrices](mixed_induction.md) $M,T,Q_i,S_i$ and relative occupation $\Delta$, the difference of two orthogonal projectors. Write $\langle A\rangle=\mathrm{Tr}(\Delta A)$, $\ell=\langle T\rangle/2$. Use the [radial modes](return_radial.md) $e_n$, angular time $\tau=t_{\rm proper}/r$, parent radius $\zeta r$, normalized energy $rE$ and $d_n=\lambda_n/\zeta^2$. Let $y_n,z_n$ be three-vectors for the common connection and independent neutral difference, respectively. The time derivatives in inertial axes are $v_n,w_n$. Their projected potentials are $a=\sum g_n y_n$, $b=\sum h_n z_n$, with
$$
 g_n=\frac{\langle f,e_n\rangle_p}{\sqrt{(64\pi^2/3)r\zeta^2}},\qquad
 h_n=\frac{\langle f,e_n\rangle_p}{\sqrt{5\pi^2 r\zeta^2}}.
$$
These coefficients follow by completing the square on $8\pi^2,40\pi^2/3$ in the two radial energies. The original weak and hypercharge projections are $a+5b/8,a-3b/8$. The [neutral generator](redistribution_neutral.md) in the present chiral basis is $I/8+T/4$ and the spatial insertion is $D=Q/8+S/4$. The electric charge vanishes in the relative state. The two other source components $\pm\langle T\rangle/4$ are cancelled by scalar phase momentum $-\ell$ in the reduced [Gauss equation](coupled.md).

Let $s>0$ be the scalar modulus, $I_s=2\pi^2(rv_0)^2$, $k=(rv_0)^2/8$. Read $v_0$ from the saved coupled calculation, $r$ from the saved path and $\mu=mr$ from the prepared orbit. Eliminate the common scalar phase and retain its energy. The reduced Hamiltonian is
$$
 \begin{aligned}
 H_f&=\mu sM+\tfrac32T+a\cdot Q-b\cdot D,\\
 {\cal H}&=\langle H_f\rangle+\frac{\ell^2}{2I_s s^2}
 +I_s\left[\frac{s'^2}2+\frac{k}4(s^2-1)^2+\frac{s^2}8 |b|^2\right]\\
 &\quad+\tfrac12\sum_n\left[|v_n|^2+|w_n|^2+d_n(|y_n|^2+|z_n|^2)\right].
 \end{aligned}
$$
The projected squared difference in the scalar energy follows the existing projection convention. Averaging the local square would change that term. Vary once at fixed canonical data to obtain
$$
 \begin{aligned}
 i\Delta'&=[H_f+\ell T/(2I_s s^2),\Delta],\\
 y_n''+d_n y_n&=g_n J,\quad J=-\langle Q\rangle,\\
 z_n''+d_n z_n&=h_n J_d,\quad J_d=\langle D\rangle-I_s s^2 b/4,\\
 s''&=\ell^2/(I_s^2s^3)-ks(s^2-1)-s|b|^2/4-\mu\langle M\rangle/I_s .
 \end{aligned}
$$
These equations conserve $\mathcal H$ and the generator $\mathcal L=\langle S\rangle/2+\sum(y_n\times v_n+z_n\times w_n)$. The second check is integrated. It cannot establish local momentum balance at each depth.

## Solve for the undisturbed reference first

The [earlier frequency](mixed_induction.md) lies below the first radial pole. Reusing it here gives the wrong current sign. Seek uniform rotation with generator $R u=\hat z\times u$ and frequency $\Omega$. The launch is real with fields in the $xz$ plane. Use the extreme projector difference of $H_f+\ell T/(2I_s s^2)-\Omega S_3/2$. Put $D_{ni}=d_n-\Omega^2$ for transverse axes and $D_{nz}=d_n$. Then
$$
 y_{ni}=g_nJ_i/D_{ni},\qquad
 z_{ni}=\frac{h_n\langle D_i\rangle}{D_{ni}(1+I_s s^2\chi_i/4)},\qquad
 \chi_i=\sum_n h_n^2/D_{ni}.
$$
Solve the two projections of each potential, the equation for $\ell$, $s''=0$ and $\mathcal L_z=0$. The [common-field root](return_radial.md) seeds this calculation. Check the entire rotating equation and the remaining components of $\mathcal L$ independently. Use $10^{15}(s-1)$ as a coordinate so the tiny restoring shift survives numerical rounding in the potential derivative.

With 32 modes per direction, $\Omega=2.10330449389$, $a_x=0.06077646465$, $b_x=6.63217\,10^{-8}$, $b_z=-2.29381456\,10^{-6}$, $s-1\simeq-2.72\,10^{-17}$. The projected neutral charge before the scalar contribution is 0.499999978. The two connections and scalar participate even though their correction to the frequency is small. This is a numerical relative equilibrium in the finite representation. The pole and gravitational conditions remain separate.

## A localized impulse with the same excess energy

Use each of the two saved excess energies $E_*=0.00039589208,0.00040389329$ as a budget in the same intrinsic clock. Here the disturbance is a **different preparation**. Keep the state, scalar and positions fixed. Change only $v$ by
$$
 \delta v=\pm\sqrt{2E_*}\frac{Ky}{\|Ky\|},\qquad
 K_{ij}=\int_0^{\pi/2}p(x)e_i(x)e_j(x)\cos^{32}x\,dx .
$$
The power 32 is a declared smooth test profile concentrated near the median. It has tails. It was not inferred from an electron radius. Symmetry of $K$ gives $\sum y_n\times(Ky)_n=0$ and $v\cdot Ky=0$ on the orbit, so each kick adds exactly $E_*$ and no angular generator. The inner cut at $x_c=\pi/8$ contains 99.9178% of the initial increment. The occupied state still reads the full projection.

In the following retain both normalized fields $U=\sum e_n y_n,\sum e_n z_n$ separately and sum their quadratic contributions. For each let $V=\partial_\tau U$, $G=\partial_xU/\zeta$ and $B=2U/(\zeta\cos x)$. The radial energy density, integrated pressure density and outward power at a cut are
$$
 e=\tfrac p2(|V|^2+|G|^2+|B|^2),\qquad
 P_x=\tfrac p2(|V|^2+|G|^2-|B|^2),\qquad
 \Phi=-p V\cdot G/\zeta .
$$
Multiplying the wave equation by $V$ gives $\partial_\tau e+\partial_x\Phi=p V\cdot S_{\rm field}$ with $S_{\rm field}=\sum e_ng_n J$ or $\sum e_nh_n J_d$ in the projected space. The two halves are already included in the normalization. On a subinterval the projection leaves a residual. Check the flux against changes of the inner energy and integrated source work. The measured discrepancy in the paired histories stays below $4\,10^{-7} E_*$ at sampled times. The numerical front does not certify a continuum signal speed.

Take the mean of opposite kicks **after** evaluating energies, fluxes and stresses. This removes terms odd in the launch and retains nonlinear even response. One signed kick can release stored energy or draw on the prepared field. At $\tau=1.250257$ the two individual cumulative transfers for the smaller energy are about $-1.287$ and $+2.846$ times $E_*$. Their mean is $+0.77937$. A positive squared difference of field histories alone would omit their interference. At that same time the mean integrated source work in the inner region is $+0.0000277 E_*$ and the field energy change is $-0.77934 E_*$. At $\tau=3.125643$ the mean net export is down to $0.07359 E_*$. These are transport measurements in a closed model.

## An angular pressure identity

Test an integrated trace-free deformation of the angular axes at fixed radial weights, with the same source projection. Up to isotropic terms the gauge stress is $\int p(GG^T-BB^T-VV^T)dx$. Add $-a_{(i}J_{j)}-b_{(i}J_{d,j)}$ once. The scalar gradient is included through $J_d$. For the matrix
$$
 C=\sum_n\operatorname{sym}(y_n v_n^T+z_n w_n^T)
$$
the mode equations give the identity
$$
 \boxed{\quad P^{\rm TF}=\left[-2\sum_{\rm fields}\int p BB^T\,dx-C'\right]^{\rm TF}.\quad}
$$
Indeed the projected source terms in $C'$ cancel the explicit interaction in the stress, and the radial quadratic form is the sum of the gradient and angular magnetic forms. Use inertial derivatives. The axial gap $\mathcal A(P)=P_{zz}-(P_{xx}+P_{yy})/2$ is unchanged by rotations in the plane. The code integrates both sides independently.

On a periodic history the derivative averages to zero. To remove the mean gap through these fields alone, one third of the integrated squared angular magnetic field must lie along the rotation axis on average. Radial redistribution within a fixed transverse plane cannot do this. The equivalent statement for all axes is isotropy of the averaged magnetic second moment. This concerns the tested projection only. A parent can also bend, carry compensating material stress or exchange momentum with other sectors.

### How much of the parent must already participate?

On the prepared orbit write $M_i=\sum\int p B_i^2 dx$ and $G=M_x+M_y-2M_z=2.01479818$. With no additional material or geometric stress, keep the transverse magnetic second moment fixed and ask what increased axial field energy would be required for a balanced periodic orbit. Solving $M_x+M_y=2(M_z+\delta M_z)$ gives
$$
 \delta E_{B,z}=\delta M_z/2=G/4=0.50369955 .
$$
This is over 1,200 times the larger impulse. It measures the **difference in stored magnetic energy** under that restriction. It would have to come from the original configuration or its surroundings if the disturbance were the only new input. Redirecting a pre-existing field can instead reduce the transverse contribution. The estimate gives neither a universal energy threshold nor a power demand per turn. It cannot be applied to a parent whose geometry takes the load independently.

## Continuous estimates for the two round trips

All estimates below concern the finite, checked 32-mode system with the specified data. The constants allow roundoff in the stationary solve. They are analytic bounds conditional on those numerical inequalities, without interval certification of the continuum orbit.

Compare a kick to the independently solved rotating reference. Write $D_*=\|\delta\Delta\|_1$ for trace norm and use the positive difference norm
$$
 L^2=\sum_n(|\delta v_n|^2+|\delta w_n|^2+d_n|\delta y_n|^2+d_n|\delta z_n|^2)
 + I_s[(\delta s')^2+2k(\delta s)^2+|\delta b|^2/4].
$$
This norm is separate from the conserved energy difference. Here $\|g\|<.09,\|h\|<.186,\sqrt{d_1}>2.09$, $869000<I_s<870000$, $5500<k<5510$. While $L\le.044$, one has $|\delta a|\le.09L/2.09$, $|\delta b|\le2L/\sqrt{I_s}$, $|\delta s|\le L/\sqrt{2k I_s}$ and $|b|<.0001$.

Unitary variation gives $D_*'\le4\|\delta H_{\rm spin}\|$ in the upper derivative sense. The unit-direction norms of $Q,D$ are 1 and $3/8$, and $|\delta\ell|\le D_*/2$. Thus
$$
 D_*'\le .18L+.001D_*,\qquad L'\le .12D_*+.001L .
$$
For the second inequality, cancellation of the free oscillators leaves a current coefficient at most $\sqrt{.09^2+(.186\cdot3/8)^2}<.114$ and a scalar state coefficient bounded by $\mu/\sqrt{I_s}+2/I_s^{3/2}$. The linear neutral restoring force cancels against the $|\delta b|^2$ term. Its remaining coefficient on $L$ is at most
$$
 \frac{.186 I_s}{4}\left(\frac{2.001\cdot .0001}{\sqrt{2k I_s}}+\frac{3\cdot10^{-12}\cdot2}{\sqrt{I_s}}\right)<.00009 .
$$
Use $|s-1|<4.6\,10^{-7}$ to bound the derivative of $s(s^2-1)-2(s-1)$ by $2.8\,10^{-6}$. Including the $s|b|^2$ and inverse cubic terms costs less than $.0003L$ in the scalar force norm. These leave slack in both comparisons.

Put $u=\sqrt{.12\cdot.18}$. With $D_*(0)=0$ and $L(0)<.02843$, the comparison gives
$$
 L\le .02845 e^{.001\tau}\cosh(u\tau),\qquad
 D_*\le .02845 e^{.001\tau}(.18/u)\sinh(u\tau).
$$
The launch margin also covers a constant residual below $10^{-9}$ per equation in these norms over the stated interval by variation of constants. Through $2\pi\zeta<6.67$ the bounds give $L<.044,D_*<.041$, closing the estimate. The projected electric strength exceeds .123, $|a|>.058$ and $|J|>.074$.

For an additional pointwise check on $0\le x\le\pi/8$ write each finite basis function as a sum of $\cos((2j+1)x)$. The norms of their evaluation row stay below 11 and the unperturbed transverse position exceeds .915. Check 4097 equally spaced points and add half a step times a derivative bound. For the row use the norm of the odd frequencies times the spectral norm of the coefficient matrix. For the orbit use the absolute sum of its frequency-weighted coefficients. The local normalized electric coefficient then exceeds $2.10(.915)-11(.044)>1.43$ and the potential exceeds $.915-11(.044)/2.09>.68$. Each invariant one-form obeys $U\wedge d_{\rm angular}U=2s_{\rm hand}|U|^2\,{\rm vol}_{\rm unit}$. This preserves the specified electric handedness throughout the inner region. No claim about arbitrary radial resolution, free mixing of handed sectors, a microscopic knot index or a measured spin follows.

### Check the best phase and orientation

An exact return anywhere on the prepared orbit needs $F=a'-\Omega R a=0$. The error plotted is $|F|/|F(0)|$. For a free kick, mode $n$ contributes the initial velocity transported by $\cos(\sqrt{d_n}\tau)I-(\Omega/\sqrt{d_n})\sin(\sqrt{d_n}\tau)R$. Since $\sqrt{d_1}<\Omega<\sqrt{d_2}$, the first planar contribution has length at least $g_1|\delta v_{1,xy}(0)|$ and the tail has length at most $\|g_{>1}\|\|\delta v_{>1}(0)\|$. Denote the difference by $P_0$. The live forcing changes this by at most
$$
 E_J=1.01(.09)^2\int_0^\tau D_*\,dt .
$$
Using the continuous bound, $(P_0-E_J)/|F(0)|$ exceeds .60 through the first round trip and .24 throughout both. The sampled minimum is about .791. Changing phase cannot remove this discrepancy.

Even allowing a tilted axis, the two columns $[\Omega a,a']$ of a circular rotation have equal singular values up to the tiny reference $z$ component. In the planar free comparison the matrix is a scalar times a rotation plus a single row of length at least $P_0$. Its singular values differ by exactly that row length, from the squared norm and positive determinant. The perturbation norm is below .003, compared with the reference scale above .127. Its Frobenius distance from all equal-singular-value matrices is at least $P_0/\sqrt2$. The forced change costs at most $E_J$ by the same oscillator norm. Allow $10^{-9}$ for the small axial terms. The resulting distance still exceeds .40 times the starting error over the first trip and .04 over both.

Finally the unperturbed transverse angular magnetic norm exceeds 1.41 and the axial norm is below .00003. Each can change by at most .044. The reference position and speed norms are below .70 and 1.46. The boundary term in the averaged pressure identity costs at most
$$
 [.70(.044)+(.044/2.09)(1.46+.044)+.70(.02845)]/6.66.
$$
Subtract this from $(1.41-.044)^2-2(.00003+.044)^2$ to get **mean axial excess above 1.84**. The computed averages are about 2.015. Even a substantial outward pulse leaves the baseline directional load.

## Reproduction and limits

Use rotating axes for integration, retaining inertial velocities. DOP853 uses relative tolerance $2\,10^{-10}$, absolute tolerance $10^{-12}$ and 1025 sample times. The test compares 16 modes at twice the output resolution and tighter tolerance with the 32-mode run. The 129 recorded samples of net transfer, pressure and rotation error agree within $5\,10^{-7}$ absolute plus the test’s relative tolerance. Separate tests evolve two spinors in inertial coordinates, differentiate the energy, check the virial off the orbit and compare with the best-axis singular-value bound. The two distances through depth correspond to the fixed metric’s light travel time. This is a conditional transport calculation with no empirical inputs, fitted dissipation or measured recovery time.
