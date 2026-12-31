# How passing rays change the speed of an angular face

[Study](BHSM_MOVING_BOUNDARY.md) · [Closed return](boundary_echo.md) · [Calculation](../src/bhsm/systems/boundary_drag.py) · [Tests](../tests/test_systems_boundary_drag.py)

**A moving boundary can select a stable angular rate from the incident flow.** The different parts of the face still need to transfer torque between them. If the scattered population comes back, the torque must be evaluated with that changed population.

## Incidence and reaction

Keep the [stationary optical sky](circulation_streams.md) with intensity $I(u,v)$ and positive energy in each direction. Consider a single meridian $\phi=\Phi(\tau)$ modulo $2\pi$ illuminated on both sides, spanning $0<y<1$. The [two-plane control](boundary_faces.md) counts meridians modulo $\pi$ and follows the outward leg only. Here both radial directions contribute.

Write $\Omega=\dot\Phi$, $r=\sqrt y$, $V=r\Omega$ and $s=v_\phi$ for the local unit direction cosine. Require $|\Omega|<1$. The azimuth about the face normal is $\alpha$, so the two angular labels are $u=rs$ and $v=\sqrt{(1-y)(1-s^2)}\cos\alpha$. Angle brackets mean $ds\,d\alpha/(4\pi)$. The area on a time slice after integrating $\psi$ and dividing by $2\pi^2$ is $dy/(2\pi r)$. An incident patch intercepts a fraction proportional to $|s-V|$. Let a small fraction $\epsilon$ undergo elastic specular reflection in the rest frame of the face, with the rest transmitted. Its value is unspecified. All rates below have this common factor removed.

By the [one-hit law](boundary_faces.md), the reflected ray changes angular momentum and energy by
$$
 \frac{\Delta p_\phi}{E}=-\frac{2r(s-V)}{1-V^2},\qquad
 \Delta p_\psi=0,\qquad \Delta E=\Omega\Delta p_\phi .
$$
Consequently the incident power, torque on the face and outgoing power per $dy$ are
$$
 P_{\rm in}=\frac{\langle I|s-V|\rangle}{2\pi r},\qquad
 T=\frac{\langle I(s-V)|s-V|\rangle}{\pi(1-V^2)},\qquad
 P_{\rm out}=P_{\rm in}-\Omega T .
$$
The normal load per unit normalized area is $2\pi T$. The outgoing energy factor $(1-2Vs+V^2)/(1-V^2)$ stays positive. Every ray that gains angular momentum gives the opposite amount to the support. Any other torque on the support belongs in the same ledger.

## A selected rate on a maintained sky

At fixed incident population,
$$
 \partial_\Omega T=-\frac{2r}{\pi}
 \left\langle I\frac{|s-V|(1-Vs)}{(1-V^2)^2}\right\rangle<0 .
$$
Thus $F(\Omega)=\int_0^1 T\,dy$ is strictly decreasing. The bounded positive sky gives opposite divergent signs as $\Omega$ approaches the two light limits. Near $y=1$ an interval of incoming cosines away from grazing gives a nonzero opposing numerator and the denominator $1-y\Omega^2$ produces a logarithm. There is one zero. The angular momentum of the stationary rays about the first plane is $-5$. At rest almost every ray crosses a single meridian once in $2\pi$ and would give it twice the incident angular momentum, yielding $F(0)=-5/\pi$.

| Quantity in optical units | Computed value |
|---|---:|
| Selected angular rate $\Omega_*$ | $-0.00534498578044$ |
| Slope $F'(\Omega_*)$ | $-297.763267$ |
| Incident and outgoing power at that rate | $224.125325$ each |
| Interior zero of local torque | $y\simeq0.71136654$ |
| Angular momentum transported through that location | $+0.92444734$ |
| Power transported through that location | $-0.00494116$ |

The calculation splits the sky integral at $s=V$ and uses $r$ for the spatial quadrature. Increasing the orders in $r,s,\alpha$ from $(36,24,40)$ to $(48,32,56)$ changes the selected speed by less than $10^{-12}$ and the integrated rate, slope and powers there by less than $10^{-9}$. The tests include the isotropic result $T=-IV(1+V^2/3)/[\pi(1-V^2)]$, the stationary angular moment, an independent slope and the upper region of the face.

## What the moving support must do

Let $j(y,\Omega)$ be angular momentum per $dy$ of the material carrying the reaction, $J=\int j\,dy$ and $Q$ the physical angular momentum flux along the face, positive toward increasing $y$. For a rigidly rotating support of fixed shape with both ends free of external torque, conservation gives
$$
 J'(\Omega)\dot\Omega=\epsilon F(\Omega),\qquad
 Q(y)=\int_0^y\left[\epsilon T(z,\Omega)-\partial_\Omega j(z,\Omega)\dot\Omega\right]dz .
$$
Then $Q(0)=Q(1)=0$. With material energy density $e$ satisfying $de=\Omega\,dj$, the corresponding local power balance is $\dot e+\partial_y(\Omega Q)=\epsilon\Omega T$. At the selected rate there is no net work or torque. The flux through the interior in the table is $Q/\epsilon$, and its signed power is $\Omega_* Q/\epsilon$. A rigid shape assumption requires the capacity to transmit these loads. Determining the actual carrier, its inertia, any compensating angular momentum on a closed parent and the strain needed to transmit the load remains open. No mechanical spin is assigned to the seed.

For a regular support with $J'>0$, define the relative energy
$$
 W(\Omega)=\int_{\Omega_*}^{\Omega}(v-\Omega_*)J'(v)\,dv .
$$
Its derivative is $\epsilon(\Omega-\Omega_*)F(\Omega)<0$ off the selected rate when $\epsilon>0$. The linear recovery rate is $\epsilon |F'(\Omega_*)|/J'(\Omega_*)$. This is a speed recovery result for fresh incoming rays. The rate in physical time, the absolute phase and recovery of the whole excitation are separate questions.

## Which rays can return early?

For $\Omega_*<0$ the interval $2V/(1+V^2)<s<V$ gives $V<s'<0$ after reflection, where $s'=[2V-(1+V^2)s]/[1-2Vs+V^2]$. Along the subsequent undeflected path the relative angle starts increasing, yet changes by $(-1-\Omega_*)\pi<0$ over a radial period. At least one additional intersection occurs. This interval alone carries about $4.77\times10^{-6}$ of the incident power.

For a constant speed write $w=|\Omega_*|$. A path with $s'<0$ starting at the face has first complex coordinate in the initial face frame
$$
 z_1(t)=\sqrt y\cos t+(R+i s')\sin t
$$
with $R$ the real part of its outgoing coordinate velocity. An intersection in $(0,\pi)$ requires $|s'|\cot(wt)-\sqrt y\cot t=R$. The left side has at most one extremum because $\sin(wt)/\sin t$ increases strictly there, as follows from monotonicity of $x\cot x$. A positive $s'$ cannot meet the negative-moving meridian in this interval because the imaginary parts have opposite signs. Thus the conditional probability of a further reflection on that leg is at most $2\epsilon$ for the same weak scattering fraction at each encounter. Effects of two reflections are of order $\epsilon^2$ over one such interval. This estimate does not justify keeping a fresh sky indefinitely on a closed parent. The [return test](boundary_echo.md) addresses that distinction.
