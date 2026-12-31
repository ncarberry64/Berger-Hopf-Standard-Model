# The electromagnetic phase and energy when contact changes

[Overview](BHSM_CAPTURE.md) · [Fine-structure conventions](mixed_conventions.md) · [Earlier wave equation](circulation_wave.md) · [Calculation](../src/bhsm/systems/capture_phase.py) · [Independent checks](../tests/test_systems_capture.py)

## Read the coupling around a loop

For a source coupling $g$ and a positive Maxwell kinetic coefficient $K$, canonical normalization gives $e^2=g^2/K$. The optical comparison uses a charge-weighted potential with stiffness $Z=K/g^2=16$. Therefore

$$
 \alpha_{\rm opt}=\frac1{4\pi Z},\qquad
 \lambda=\frac1{2\pi^2 Z}=\frac{2\alpha_{\rm opt}}{\pi}.
$$

The $2\pi^2$ is the volume of the unit optical slice before normalization. The [symbolic interface law](capture_collision.md) uses $\alpha_{\rm FSC}$ as an input to geometric stiffness. The optical identification would require $K/g^2=1/(4\pi\alpha_{\rm FSC})$ on the same physical projection with its scale specified. The earlier electroweak screen $\alpha^{-1}=13\pi^2$ would instead require $Z=13\pi/4$ at its matching scale. The [manuscript audit](mixed_conventions.md) rules out changing the kinetic normalization while silently keeping an incompatible source. No numerical value for $\alpha_{\rm FSC}$ or fitted running coefficient was used.

Use the unit Hopf tangent $K_3=\partial_{\phi_1}+\partial_{\phi_2}$ with period $2\pi$. In the adopted number convention let $J_H=\langle J,K_3\rangle$ and let $\Phi$ be the mean of the **unwrapped** loop integrals $\oint A$ over the normalized family of fibers. The common period gives $\Phi=2\pi\langle A,K_3\rangle$. Smooth gauge changes have zero integral on every closed loop here. The projection onto curl $+2$ yields

$$
 \ddot\Phi+4\Phi=4\alpha_{\rm opt}J_H,\qquad
 \Phi_*=\alpha_{\rm opt}J_{H*},\qquad
 U_H=\frac{\dot\Phi^2+4\Phi^2}{16\pi\alpha_{\rm opt}},\qquad
 \dot U_H=\dot\Phi J_H/(2\pi).
$$

Thus $\Phi_*=0.009947183872$ radians at $J_{H*}=1.99999998562$. The stationary mode contains 0.001583143472 optical energy units. Reversing the electric source at fixed coordinates reverses the phase while preserving this work. The relation holds for the specified field and reference geometry. An arbitrary instantaneous ratio $\Phi/J_H$ in a transient does not measure the coupling.

## Separate field relaxation from loss of the seed

As a control keep the stationary spatial sources $\rho_*,J_*$ and multiply their strengths by a real monotone fraction $p(t)$ from zero to one or from one to zero. Charge continuity needs the additional spatial current $\dot p\,\nabla\Psi$ with $-\Delta\Psi=\rho_*$. Indeed $\partial_t(p\rho_*)+\operatorname{div}(pJ_*+\dot p\nabla\Psi)=0$. This prescribed transport may require other carriers. It is not an evolution equation for the seed.

The old stationary solution supplies all transverse projections $J_j$ and frequencies $\omega_j=2(j+1)$. For each real normalized mode,

$$
 \ddot a_j+\omega_j^2 a_j=\lambda p(t)J_j,\qquad
 a_{j*}=\lambda J_j/\omega_j^2,\qquad U_{Bj}=\lambda J_j^2/(2\omega_j^2).
$$

Start at the appropriate stationary field with zero transverse velocity. Write $w=|\dot p|$, $\int_0^T w\,dt=1$. Integrating the forced oscillator by parts gives

$$
 R_j=\int_0^T w(t)e^{i\omega_j(T-t)}dt,\qquad
 U_{\rm residual}=\sum_j U_{Bj}|R_j|^2 .
$$

During assembly the final potential is $a_{j*}(1-\Re R_j)$, during removal it is $a_{j*}\Re R_j$. The residual about the new static field is identical. With $U_*=U_E+U_B$ the **instantaneous** work into the fields on assembly is $U_*+U_{\rm residual}-2\sum U_{Bj}\Re R_j$. Averaging over the free oscillations drops the last term. During removal the field gives $U_*-U_{\rm residual}$ back to the sources. The longitudinal Coulomb energy follows $p^2 U_E$. The tests integrate both directions directly and check the work including interference.

A monotone change lasting less than $\pi/2$ cannot give $R_0=0$. All contributing phasors then lie within an open semicircle. The lower bound on $|R_0|$ is $\cos T$ there. At $T=\pi/2$ cancellation would require equal point masses at the endpoints. This is a limit on leaving no free wave at that frequency, not a minimum lifetime.

| Forward change | Work into fields on assembly | Remaining wave after removal | Work returned to sources on removal |
|---|---:|---:|---:|
| Smooth over $\pi/4$ | 0.00245613 | 0.00156450 | 0.00141169 |
| Uniform over $\pi$ | 0.00297619 | 0 | 0.00297619 |
| Smooth over $\pi$ | 0.00495512 | 0.00039579 | 0.00258040 |
| Smooth over $2\pi$ | 0.00297619 | 0 | 0.00297619 |

Smooth here uses $w=(1-\cos(2\pi t/T))/T$. Its one-period case leaves just $U_{B0}/4$. The two-period case has no matching positive even harmonic. These durations are diagnostic controls. No physical timing was fitted.

Because $|R_j|\le1$, at most $U_B=0.00175173983$ remains as transverse waves from fading this current in this way. This is 0.0134755% of the stationary pair energy. Even this work is still on the closed optical parent. [Outgoing passage](directional_flow_return.md) and permanent escape differ. A collision may change the shape, reverse the current or open entirely different channels. Releasing the excitation itself requires the [occupation and energy balance](capture_transition.md) and a continuation across the [loss of contact](capture_collision.md). The fixed-shape control cannot supply them.
