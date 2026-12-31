# Does the passing parent flow restore a disturbed orientation?

[Selection study](BHSM_SELECTION.md) · [Stationary stream inversion](circulation_streams.md) · [Calculation](../src/bhsm/systems/selection_rays.py) · [Tests](../tests/test_systems_selection_rays.py)

**A tilted population can keep its new orientation indefinitely on the stationary optical geometry.** A passing distortion of the relative clock rate does change the pressure and transfer angular momentum. The response remembers the disturbance and recurs. At the frequency of the fourfold charged disturbance the rays can absorb energy very efficiently **if** the metric supplies that perturbation. We have not derived this metric perturbation from the charge.

The only population used below is the earlier positive intensity $F=C-B(L_1,L_2)$ reconstructed once from the `32c92fbb` stationary coefficients. We never solve a new inverse problem for the disturbed flow. Optical energy units, the probability Haar measure $d\nu$ and the unit sky measure $d\Omega/(4\pi)$ are unchanged. The response calculation is for collisionless rays on prescribed geometry. It is separate from varying the scale of the whole parent.

## What an isolated tilt does

Write $X=(z_1,z_2)\in S^3$, $y=|z_1|^2$ and $V$ for a unit tangent. A ray follows $X_\tau=X\cos\tau+V\sin\tau$. The unit-energy angular ratios $L_i=\operatorname{Im}(\bar z_i V_i)$ remain constant. Conformal rescaling of the entire metric, even by a function of space and time, leaves these optical paths and the ratios unchanged. An axially symmetric metric perturbation also conserves the corresponding canonical angular momentum.

Rotate every ray plane by the same real two-by-two rotation mixing $z_1,z_2$ through angle $\vartheta$, including both position and velocity. This rotates the old population as a whole. The rotated labels are still constants of motion. Reflection and separate phase symmetries of the old distribution remove the mixed terms in the integrated momentum. The ray momenta $(-5,+5)$ become $(-5\cos 2\vartheta,+5\cos 2\vartheta)$ and stay there. This is a change of initial data, requiring an angular reaction elsewhere. With a fixed child it generally violates the original metric constraint. It identifies a missing feedback law. Free streaming cannot select the old axis by itself.

## An imposed change the rays can feel

Let $P$ denote the magnitude of canonical spatial momentum in the reference unit sphere. Perturb the relative lapse by multiplying the time interval by $1+h_c(\tau)q_c(X)+h_s(\tau)q_s(X)$ inside the conformal metric. The positive ray Hamiltonian is

$$
 H=P[1+\operatorname{Re}(\bar h q)],\qquad
 h=h_c+i h_s,\qquad q=q_c+i q_s .
$$

Take $|h|\ll1$ and retain increasing optical time. A physical calculation must supply $h$ from the metric response, including the other metric components where needed. Here the perturbation is a probe. For the two-phase test $q=2z_1\bar z_2$. For the fourfold test $q=z_1^4$. Both have zero mean over the unperturbed population.

For a phase-space occupation $f_0(P,L)$ define $F=\int P^3 f_0\,dP$ using the earlier angular normalization. Write $F_i=\partial_{L_i}F$, $Dq=V\cdot\nabla q$ and $K_i=\partial_{\phi_i}$. Under a unit impulse with shape $q$, the first variations of $P$ and $L_i$ are $-P Dq$ and $-K_i q+L_iDq$. Pull back the population by this motion and integrate by parts in $P$. For spectra with vanishing endpoint term $P^4 f_0$ the retarded intensity source is

$$
 S_q=-(4F+L_1F_1+L_2F_2) Dq + F_1K_1q+F_2K_2q .
$$

This formula is complex-linear in the test shape. The real and imaginary parts give the separate impulses. The factor four is fixed by the energy-weighted momentum measure. The distributions of photon energies can differ if they give the same $F$.

At an observation $(X,V)$ after delay $t\ge0$ evaluate this source at $(X\cos t-V\sin t,\ X\sin t+V\cos t)$. This rewrites a forward propagation using the earlier point on each ray. Integrate $\operatorname{Re}[\bar h(\tau-t)S_q]$ over past delays. Integrating the result over the sky with factors $1,V_i,V_iV_j$ gives the changes of optical energy, momentum and stress. There is no pressure refit and no incoming signal from a future event. The tests also push the initially disturbed positions and velocities forward directly.

## Two linked phases

For $q=2z_1\bar z_2$, $K_1 q=iq$, $K_2q=-iq$. The earlier value of $q$ along the ray equals

$$
 \tfrac12(q(X)+q(V))+\tfrac12(q(X)-q(V))\cos 2t-\tfrac12Dq(X)\sin 2t .
$$

Consequently the impulse response contains only a constant and sine and cosine at frequency two, for every local moment. At the equator $y=1/2$ and relative phase zero, the change of normal pressure per unit impulse is

| Input | Constant | $\cos 2t$ | $\sin 2t$ |
|---|---:|---:|---:|
| Cosine quadrature | 0 | 0 | −3030.26336 |
| Sine quadrature | −2.41484 | 2.41484 | 0 |

For a small constant cosine step $\epsilon$ the pressure there falls by $3030.26336\,\epsilon$ at $\pi/2$ and returns at $\pi$, to first order. This is a pressure perturbation about the saved positive background, with no suggestion to apply a unit-amplitude change. Other phases see a rotated mixture of these two responses.

To track transfer, write $Y=\int q\,\delta F$ over positions and directions, and use $\langle G\rangle=\int GF$ for averages with the **unperturbed**, unnormalized intensity. Define

$$
 M=\langle L_1-L_2\rangle,\quad T=4\langle(1-y)L_1-yL_2\rangle,\quad
 \alpha=\tfrac12\langle(Dq_c)^2+|\nabla q_c|^2\rangle .
$$

Then $Y(\tau)=\int_{0}^{\infty}R(t)h(\tau-t)\,dt$ at first order for a switched-on probe, with

$$
 R(t)=-\alpha\sin 2t+i[T-2M+2M\cos 2t].
$$

One derivation pushes a cosine kick forward with $\delta X=q_c V$, $\delta V=-q_c X-\nabla q_c+V Dq_c$, $\delta P/P=-Dq_c$. Vary $P q(X_t)$ and average. The self response is odd in delay by invariance of the unperturbed flow and antisymmetry of the Hamiltonian bracket. Its derivative at zero is $-\langle(Dq_c)^2+|\nabla q_c|^2\rangle$ by integration along an orbit. Rotation of the two phases gives an even cross response. The latter starts at $\langle q_c Dq_s-q_s Dq_c\rangle=T$. At $\pi/2$ it is $T-4M$ since $q_s(X)+q_s(V)$ is constant on the orbit and the two quadratic-form matrices obey $A_s A_c X=(i z_1,-i z_2)$. Here $q_i(X)=X^T A_i X$ in real coordinates. These values determine all three harmonic coefficients.

Using the old momentum and stress moments gives $M=-10$, $T=-2.86308111$ and $\alpha=2504.61854856$. Full integration of the local transport gives the same kernel to the tested precision. For a cosine step,

$$
 Y/\epsilon =-\tfrac{\alpha}{2}(1-\cos 2\tau)
 +i[(T-2M)\tau+M\sin 2\tau] .
$$

The force conjugate to an independently controlled linear lapse is $-\operatorname{Re}Y$. It initially reinforces a positive displacement. That sign is insufficient to infer the restoring force of a live metric, whose own dynamics and couplings must be included. The cross response contains a secular term, so this expansion cannot be continued at fixed nonzero amplitude to arbitrarily long times.

## Work and torque without a new population

Write $R(t)=i\sum_k A_k e^{ikt}$, where $A_0=T-2M$, $A_{\pm2}=M\pm\alpha/2$. Denote the total canonical angular momenta of the rays by $J_i$. The Hamiltonian gives $\dot J_1=\operatorname{Im}(\bar hY)=-\dot J_2$ and total work rate $\dot H_{\rm rays}=\operatorname{Re}(\dot{\bar h}Y)$, to leading nonzero order. The incident field is a prescribed driving source. A dynamical source must carry the opposite change including the interaction.

For a pulse vanishing at both ends put $\hat h_k=\int h(\tau)e^{-ik\tau}d\tau$. Symmetry of the two time orderings in the torque and one integration by parts in the work give the quadratic terms

$$
 \Delta J_1=\tfrac12\sum A_k|\hat h_k|^2,\qquad
 \Delta H_{\rm rays}=\tfrac12\sum k A_k|\hat h_k|^2 .
$$

For $h=\epsilon\sin^2\tau\,e^{i\Omega\tau}$ from $0$ to $\pi$ and zero otherwise, these are the coefficients per $\epsilon^2$.

| $\Omega$ | First angular momentum | Second angular momentum | Energy received by rays |
|---:|---:|---:|---:|
| 0 | 14.9733 | −14.9733 | 1544.9746 |
| 2 | 1537.9231 | −1537.9231 | 3065.2753 |
| −2 | −1552.0262 | 1552.0262 | 3114.6233 |
| 6 | 0 | 0 | 0 |

The rays can take energy for either rotating direction and exchange opposite angular momenta. A pulse with no overlap at $0,\pm2$ does neither at this order. After the drive ends the first-order response repeats every $\pi$ in this even sector. Repeated passage does not imply irreversible loss. A later pulse with the right phase can return energy.

## Probe at the fourfold charged frequency

Now impose $\delta H/P=\operatorname{Re}[\epsilon z_1^4 e^{-i\omega\tau}]$ with real $\epsilon$ and $\omega=\Omega+i\sigma$, $\sigma>0$. Thus $h=\epsilon e^{(\sigma+i\Omega)\tau}$ and the perturbation vanishes in the remote past. This is a different spatial mode. It can change $J_1$ alone because $K_1q=4iq$ and $K_2q=0$.

On each great circle write $z_1(t)=u e^{it}+v e^{-it}$. With $p=L_1+L_2$ and $m=L_1-L_2$,

$$
 |u|^2=(1+p)(1+m)/4,\qquad |v|^2=(1-p)(1-m)/4 .
$$

Before weighting by $F$, $p,m$ are independent uniforms on $[-1,1]$. In fact they project the uniform tangent direction onto $(iz_1,iz_2)$ and $(iz_1,-iz_2)$. Their axes have dot product $2y-1$, itself uniform and independent of the first projection. The remaining azimuth is uniform. Conditional on the first projection, averaging that dot product and azimuth gives the second uniform projection.

The coefficient of $e^{ikt}$ in $z_1(t)^4$ has squared magnitude $W_k=\binom4r^2 |u|^{2r}|v|^{2(4-r)}$ with $r=2+k/2$, $k=-4,-2,0,2,4$. Averaging the local impulse against $q$ over orbital phase removes all unequal frequencies. The real input quadrature contributes a factor of one half. Thus the kernel again has form $i\sum A_k e^{ikt}$ with

$$
 A_k=\tfrac12\int W_k[k(4F+L_1F_1+L_2F_2)-4F_1]\,\frac{dp\,dm}{4}.
$$

The calculation also moves the derivatives onto $W_k$ by integration by parts. The resulting multiplier of $F$ is $[2k+(4-kp)\partial_p+(4-km)\partial_m]W_k$. The endpoint terms vanish because either $W_k=0$ or the corresponding coefficient is zero. Independent tests perturb and advance the sky without using the two-label reduction.

The complex susceptibility is $\chi=\sum_k\chi_k$ with $\chi_k=A_k/(\bar\omega-k)$ and $Y=h\chi$. The torque, optical kinetic power and explicit Hamiltonian work rate per $|h|^2$ are

$$
 \frac{\dot J_1}{|h|^2}=4\operatorname{Im}\chi,\qquad
 \frac{\dot E_{\rm kin}}{|h|^2}=\sum k\operatorname{Im}\chi_k,\qquad
 \frac{\dot H_{\rm rays}}{|h|^2}=\Omega\operatorname{Im}\chi+\sigma\operatorname{Re}\chi .
$$

The last two differ by $2\sigma\operatorname{Re}\chi$, the derivative of the interaction energy divided by $|h|^2$. For $\omega\simeq4.000362586+0.000173040i$ the channel values are

| $k$ | $A_k$ | First torque per $\lvert h\rvert^2$ | Kinetic power per $\lvert h\rvert^2$ |
|---:|---:|---:|---:|
| −4 | −454.740884 | −0.004918 | 0.004918 |
| −2 | −226.744417 | −0.004359 | 0.002180 |
| 0 | −0.656533 | −0.000028 | 0 |
| 2 | 230.953831 | 0.039950 | 0.019975 |
| 4 | 436.192257 | $1.87047\times10^6$ | $1.87047\times10^6$ |

Near the positive fourth harmonic, $\chi\simeq979859+467617i$. The integrated first angular momentum gain from the remote past is about $5.40473\times10^9|h|^2$ because the rate grows as $e^{2\sigma\tau}$. The second angular momentum is conserved. Both signs of the nonzero channel frequencies supply positive kinetic absorption in this example. The net torque is positive. These large coefficients multiply the **squared lapse amplitude**, which has not been determined from the charged disturbance.

For a conservative linearized positivity check, bound $|F_i|$ by $D=2b(e')+b(o)+2b(o')+b(h_B)+b(h_B')$ using the earlier Chebyshev sums, with $h_B$ the shear polynomial of $B$. Write $B_{\max}$ for the signed intensity bound. Since $|u|+|v|\le1$, the absolute Fourier coefficients of $z_1^4$ sum to at most one. The intensity perturbation is bounded by $|h|[16(C+B_{\max})+8D]/\min_k|\bar\omega-k|$. For the displayed frequency $|h|<5.29\times10^{-7}$ suffices to keep the **linearized** population positive. This is neither a nonlinear error estimate nor a proposed physical amplitude.

The parent can react to a genuinely nonconformal metric distortion. A self-consistent conclusion needs the lapse, shift and spatial stress response of the charged mode and the returning force on that same mode. The sign of the forced torque alone does not establish damping, growth or selection in that coupled problem.
