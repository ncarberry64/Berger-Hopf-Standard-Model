# What the differential must do after the field changes

[Overview](BHSM_RENEWAL.md) · [Stationary pattern](renewal_profile.md) · [Material reaction](return_material.md) · [Calculation](../src/bhsm/systems/renewal_launch.py) · [Tests](../tests/test_systems_renewal_profile.py)

## A transport law before any time stepping

Use the stationary pattern's coordinates and $h=h_x=h_y$ for the common transverse scale. Let $L=p\sum_i(U_i\times V_i)_z$ and $J=\int L$. In the axial sector the wave equations imply

$$
 \dot L=B'+T,\quad B=\frac{p}{h^2\zeta^2}\sum_i(U_i\times U_i')_z,\quad
 T=\sum_i\frac{P(U_i\times j_i)_z}{s h\zeta^2\sqrt{C_i r}} .
$$

Here $C_i=64\pi^2/3,5\pi^2$. The [same two currents](return_contact.md) are $j_Q=-\langle Q\rangle$ and $j_d=\langle Q/8+S/4\rangle-I_s(1+\sigma)^2 b_d/4$ with scalar departure $\sigma$ and projected difference potential $b_d$. The radial angular flux is $-B$. The magnetic potential and electric terms give zero axial torque because the two transverse factors coincide. The endpoint flux vanishes.

If $L=JP$ is to hold throughout, integrate from the middle and differentiate the normalized material distribution. Its label speed must obey

$$
 -\frac{\dot F}{F'}=-\frac{B+\int_0^x(T-P\int T)}{JP}.
$$

The subtraction allows the projected current to exchange angular momentum with the return. These are necessary identities for a continuously cancelling profile. A trajectory with a temporary angular shift is a different test. For the launch comparisons keep the radial geometry and mean strain fixed, start the material at rest, and subtract the same reference force at the same material position. Assume positive local material inertia with no additional cross inertia. This isolates the incremental force even if the baseline itself needs support.

## First try both signs of the old velocity shape

Write $A_i$ for the transverse launch amplitudes on the first axis, with $\dot U_{\perp}=i\Omega A_i$ in the complex transverse plane. Apply $\delta V_Q=gU_Q/h^2$ in all three components, with $g=\pm g_0s^{32}$ and $g_0$ set by the old disturbance energy. The impulse adds no local angular generator. The power change $-p\,\delta V_Q\cdot U_Q'/\zeta^2$ at $x=\pi/8$ is $\pm0.00148559$ at the larger budget.

The angular density initially has **no first or second derivative change**. The parallel impulse changes the amplitude first. For the comparison with the stationary wave operator, $\delta\dot B=0$ and $\delta\ddot B=-2\Omega p A_Q^2 g'/(h^2\zeta^2)$. The source torque also changes. The projected potential rate gives $\delta\ddot\Delta=-i[\delta\dot a\cdot Q,\Delta]$. Include both currents from this matrix and the term $2\Omega g A_Q j_{Q,x}$ in the common torque. Then

$$
 -\frac{\delta F^{(3)}}{F'}=
 \frac{-\delta\ddot B+\int_x^{\pi/2}(\delta\ddot T-P\int\delta\ddot T)}{JP}.
$$

Its $P$-weighted root mean square is 0.26369 in the larger trial. The two signs reverse this rate. It describes the motion required if the lower-order material change vanishes. The pressure test already fails at lower order.

## Why a velocity change alone fails

At fixed canonical momentum the label force uses the magnetic minus electric quadratic density. The parallel kick has no interference with the original velocity. From the [normalized material variation](depth_force.md) both signs give the same moment

$$
 \Delta D=-\int F^2s\sum_j h_j^2(\delta V_{Q,j})^2\,dx=-1.29718\,10^{-5}
$$

at the larger budget. The leading extra gradient $4\cot(2f) F'\Delta D$ is of order $\rho^{k/2}$ at a tip. In the [join kinetic comparison](cycle_material.md), $X$ is of order $\rho^{k-2}$, the volume weight is $\rho^{k+4}$ and inertia density is of order $\rho^{4k-2}$. Static $X^4$ has integrable density of order $\rho^{5k-4}$. The squared inertia norm of acceleration would contain $\int\rho^{2-3k}d\rho$, which diverges. A finite global perturbation energy does not remove this local incompatibility.

## Correct the incident field at the same energy

Before either velocity sign multiply the common field by $b(x)=1+\epsilon s^n$ and its canonical momentum by $1/b$. Add the parallel kick along the original $U_Q$. This preserves the entire vector angular density pointwise. Keep the other wave, scalar and doublet fixed at launch. The six positive even powers from 2 through 64 test increasingly narrow adjustments.

Let $\Delta M$ and $\Delta E$ be the changes of $\sum[(U_j'/h_j)^2+(2h_jU_j/s)^2]/\zeta^2$ and $\sum h_j^2 V_j^2$. Set $W=(b-1)(U_Q/h)\cdot j_Q/(s\zeta^2\sqrt{C_Qr})$ using componentwise division here. At each $\epsilon$ determine the velocity amplitude from $\int p(\Delta M+\Delta E)/2-\int PW=E_*$. Vary the material at fixed physical parent geometry, fixed clock and fixed canonical data. The common coupling has the same fixed physical inverse-length scale throughout this variation. The change of the energy derivative with respect to $F$ is

$$
 H_F=-Fs(\Delta M-\Delta E)+G(F)W' .
$$

The normalization moment $\Delta D=-\int F H_F$ vanishes when

$$
 \int F^2s(\Delta M-\Delta E)+\frac{15}{8}\int F'\Lambda(1-5F^2)W=0.
$$

Solve this scalar equation on $0\le\epsilon\le10^{-3}$ and require a positive remaining kinetic budget. The resulting correction is an inverse preparation, not a spontaneous selection. For $n=2$ the larger budget gives $\epsilon=0.0000075892534$ and squeeze cost $1.88214\,10^{-10}$. At zero leading moment the pressure gradient at each depth is

$$
 \Delta h_f=4\cot(2f)F'\int_x^{\pi/2} H_F .
$$

The interaction contributes $-G W-\int_x^{\pi/2}G'W$ to that tail. A separate numerical variation of the normalized angle at fixed canonical momentum checks the sign and magnitude. Now $\Delta M=O(\rho^{2k+n-2})$ near a tip and the remaining induced acceleration is bounded in the retained material comparison. Smoothness of the background is still open.

## Why interior pressure and angular transport disagree

The squeeze changes the phase speed to $\Omega/b^2$, so
$\delta\dot B=-2\Omega p A_Q^2 b'/(b h^2\zeta^2)$.
The change of the state rate is $\delta\dot\Delta=-i[\delta a\cdot Q,\Delta]$. In $\delta\dot T$ the two numerator changes are $A_Q[\Omega j_{Q,x}(b-1/b)+b\,\delta\dot j_{Q,y}]$ and $A_d\delta\dot j_{d,y}$. At this order the parallel velocity sign drops out. Recover the material acceleration from

$$
 \delta\ddot F=\frac{\delta\dot B-\int_x^{\pi/2}(\delta\dot T-P\int\delta\dot T)}{JG},\qquad
 \delta\ddot f=\frac{\tan(2f)}4
 \left[\frac{(\delta\ddot F)'}{F'}-\left.\frac{(\delta\ddot F)'}{F'}\right|_{x=0}\right].
$$

At $x=\pi/8$ the broad trial requires $\delta\ddot f=-9.466\,10^{-6}$ and the available force $-\Delta h_f$ is $+1.985\,10^{-5}$. These have different units. **Only the signs are compared.** A positive local inertia cannot relate them. All six powers at both energies give opposite signs at this cut. Refining the radial and shear modes preserves them. A second test differentiates the unreduced wave flux and integrates the source from the middle.

This rules out these launches staying in instantaneous angular cancellation under the assumed passive material response. It does not rule out recovery after a transient mismatch. A radial flow of momentum, a change of lapse or shift, an independent normal state, or further work done by the parent would have to enter the same conservation laws. Neither the delayed response nor its energy recipient has been derived.
