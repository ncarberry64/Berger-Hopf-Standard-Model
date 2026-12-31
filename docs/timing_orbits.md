# What happens to the timing of individual paths?

[Timing study](BHSM_TIMING.md) · [Original optical response](coupled_rays.md) · [Calculation](../src/bhsm/systems/timing_orbits.py) · [Tests](../tests/test_systems_timing_orbits.py)

**Different paths change timing at first order. The mean changes at second order.** We follow the rays in the saved growing deformation of the parent. In this particular field both optical rotation rates move toward zero in magnitude, widening their separation from the imposed pattern frequencies. That statement concerns the paths. Computing the reaction on the excitation and the motion of the pattern itself is a separate calculation.

## Canonical angles on the stationary reference

Use the [orbital square](coupled_rays.md#compute-the-common-response), $p=X+Y$, $r=X-Y$, with $X=p_\phi/P$ and $Y=p_\psi/P$. Set

$$
 \begin{aligned}
 a&=\tfrac12\sqrt{(1+p)(1+r)}, & b&=\tfrac12\sqrt{(1-p)(1-r)},\\
 c&=\tfrac12\sqrt{(1+p)(1-r)}, & d&=\tfrac12\sqrt{(1-p)(1+r)}.
 \end{aligned}
$$

A point and its unit tangent on the reference three-sphere are $z$ and $\partial_\tau z$, with
$$
 z_1=e^{i\alpha}(a e^{i\tau}+b e^{-i\tau}),\qquad
 z_2=e^{i\beta}(c e^{i\tau}-d e^{-i\tau}).
$$
The canonical one-form $P\operatorname{Re}(\partial_\tau z^\dagger\,dz)$ equals $P\,d\tau+PX\,d\alpha+PY\,d\beta$. The unwanted terms vanish because $ab=cd$. Use these coordinates for a moving ray by matching its instantaneous position and canonical covector to a reference great circle. They are regular on the open orbit square. The second angular sector in its native chart uses $r\mapsto-r$, $\tau\mapsto\tau-\pi/2$, $\alpha\mapsto\beta+\pi/2$.

Write the exact positive optical Hamiltonian as $P W$. Since $W$ is homogeneous of degree zero in the covector, the two near-resonant phase rates are
$$
 \begin{aligned}
 \dot\alpha-\dot\tau&=D_\phi W=[(1+p)\partial_p+(1+r)\partial_r-1]W,\\
 \dot\beta+\dot\tau&=D_\psi W=[(1-p)\partial_p-(1+r)\partial_r+1]W .
 \end{aligned}
$$
The two phases belong to the circular components of $z_1,z_2$ with amplitudes $b,c$. The reference rates are $-1,+1$. The corresponding pattern frequencies are $-1.000276684,+1.000276684$.

## Mean rotation and variation across paths

Let $\epsilon$ be the instantaneous magnitude of the dominant charged coefficient on **each** axis in the saved mode. Choose that coefficient real and positive on the first axis and take the conjugated exchange on the other. Relative longitude is immaterial to a full angle average. Insert the saved lapse $h$, tensor $Q$ and shift $B$ with real conjugates into the [optical Hamiltonian](coupled_rays.md#what-the-paths-experience). Its expansion is
$$
 \begin{aligned}
 W&=(1+\epsilon h)\sqrt{v^T\exp(-\epsilon Q)v}-\epsilon B\cdot v
   =1+\epsilon V+\epsilon^2 U+O(\epsilon^3),\\
 V&=h-\tfrac12 Q(v,v)-B\cdot v,\\
 U&=\tfrac14 |Qv|^2-\tfrac18 Q(v,v)^2-\tfrac12 h Q(v,v).
 \end{aligned}
$$
This includes the nonlinear dependence on the supplied geometry. Any new second-order lapse, shift or strain from the responding parent must enter separately. The conformal scale cancels.

For each positive longitude $j$ let $V_{jk}$ multiply $e^{ik\tau}$ after removal of the longitude phase. The [brightness perturbation](coupled_rays.md#compute-the-common-response) of that component is
$$
 I_{1,jk}=\frac{kZ-I_j}{\omega_j-k}V_{jk},\quad
 Z=4I+XI_X+YI_Y,\quad (I_\phi,I_\psi)=(I_X,I_Y).
$$
Here $\omega_j$ includes the positive growth rate. All first-order terms have zero angular mean. Average $D_i W$ over canonical phase volume weighted by optical brightness and the squared circular amplitude $w_i=b^2,c^2$. The unperturbed rate is constant, so changes in the normalization due to second-order brightness cancel exactly. With $[\,]$ the normalized square integral and an overbar the angle average on $U$, the second-order coefficient is
$$
 \frac{[w_i(I D_i\overline U+2\operatorname{Re}\sum_{jk} I_{1,jk}^* D_i V_{jk})]}{[w_i I]} .
$$
Different longitudes are orthogonal in this mean, even when their temporal frequencies are close. The first-order variance coefficient is $2[w_i I\sum |D_i V_{jk}|^2]/[w_i I]$. To average the rate over the next reference circuit along each path, multiply each first-order rate by $(e^s-1)/s$, $s=2\pi i(k-\omega_j)$, before computing the variance. The reference rates are constant, so the first path correction to the sampling point enters only at the following order.

## A second measure tied to the resonant coupling

The orbital projection itself has a phase. Let $A=V_{i,k_i}$ for $k_i=-1,+1$ respectively. Follow the phase of $A e^{i(\alpha-\tau)}$ or $A e^{i(\beta+\tau)}$ with power weight $|A|^2$. The new term in the numerator follows from $\dot p=p W_\tau-W_\alpha-W_\beta$ and $\dot r=r W_\tau-W_\alpha+W_\beta$. In the product with $I_{1,jk}^*$ replace $w_i D_i V_{jk}$ by
$$
 |A|^2 D_i V_{jk}
 +i V_{jk}\left[(kp-1)\operatorname{Im}(A^*A_p)
 +(kr-s_j)\operatorname{Im}(A^*A_r)\right],
 \qquad s_\phi=1,\ s_\psi=-1.
$$
The second-order action velocity from $U$ averages to zero because each term contains an angular derivative. This form avoids division at zeros of the coupling.

## Results for the supplied pattern

| Quantity | First direction | Second direction |
|---|---:|---:|
| Direct geometry contribution to circular rate, per $\epsilon^2$ | −0.00000003750 | +0.00000003750 |
| Brightness redistribution contribution, per $\epsilon^2$ | +0.00000778511 | −0.00000778511 |
| Combined circular rate correction, per $\epsilon^2$ | +0.00000774762 | −0.00000774762 |
| Resonant projection rate correction, per $\epsilon^2$ | +0.00705361 | −0.00705361 |
| Instantaneous rms spread of circular rates, per $\epsilon$ | 0.00252328 | 0.00252328 |
| Rms spread of circuit-averaged circular rates, per initial $\epsilon$ | 0.00102915 | 0.00102915 |

For the first direction the shift from its own deformation is approximately $+6.015\times10^{-6}$ per squared amplitude, with another $+1.733\times10^{-6}$ from the second. Most of the mean comes from the changed population of paths. The resonant projection selects a different part of that population and responds strongly to the changing orbit labels. The two magnitudes cannot be substituted for a collective eigenfrequency shift. They measure phase rotation of different functions of each instantaneous optical state.

For the calculation, remove the factor $a$ for $k=1\bmod4$ and $b$ for $k=-1\bmod4$ in the native chart before differentiating. The remaining coefficient is polynomial in $p,r$. This follows from the [finite harmonics](coupled_sky.md) and $|z_1|^2=a^2+b^2+2ab\cos(2\tau)$, since each step of two in frequency adds one factor of $ab$. Differentiating on 36 and 44 Gauss nodes per variable changes the reported mean coefficients by less than $10^{-13}$. Independent checks use the full matrix exponential, direct differentiation of the canonical coordinates and finite differences of the orbital coefficients. The angular torques $-2\sum_k[\operatorname{Im}(I_{1,jk} V_{jk}^*)]$ are approximately $\pm0.00225537$ per squared amplitude. They recover twice the growth rate times each signed path angular form from the coupled equations to within $10^{-13}$. Their cancellation leaves open the question of joint stabilization.
