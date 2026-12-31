# A wave that carries the saved energy and both angular momenta

[Study](BHSM_RELEASE.md) · [Old pair](circulation_moving.md) · [Wave basis](capture_transition.md) · [Initial field](../src/bhsm/systems/release_packet.py) · [Propagation](../src/bhsm/systems/release_propagation.py)

## Work backward from complete return

As an inverse test take the entire saved neutral optical budget $M=12.99947281307$ and $J_1=-J_2=m=5$. Assume no remaining pattern, recoil, escaping charge, or separate fragment energy. The old vacancy is still a reference state. Identifying it with a physical positron is open. The fixed unit optical slice describes a possible electromagnetic readout. It does not identify that slice with either the seed or the [flat strip](release_front.md).

Use the [same Maxwell normalization](capture_work.md) $\lambda=1/(32\pi^2)$, energy $u=(|E|^2+|B|^2)/(2\lambda)$ and flux $S=E\times B/\lambda$ in normalized Haar measure $dy\,d\phi_1\,d\phi_2/(2\pi)^2$. Write

$$
 s=\sqrt{y(1-y)},\quad e_r=2s\partial_y,\quad
 e_1=y^{-1/2}\partial_{\phi_1},\quad e_2=(1-y)^{-1/2}\partial_{\phi_2},\quad
 q=\sqrt{1-y}\,e_1-\sqrt y\,e_2,\qquad b=e_r\times q=K_3 .
$$

The two moments are the integrals of $\sqrt y\,S_1$ and $\sqrt{1-y}\,S_2$. For any positive field energy, $|S|\le u$. Apply weighted Cauchy to both integrals, then sum. With $\bar y=\int yu/M$ this requires

$$
 \frac{J_1^2}{\bar y}+\frac{J_2^2}{1-\bar y}\le M^2,\quad
 0.18053325\le\bar y\le0.81946675
$$

up to rounding. A field confined very near the first axis $y=1$ cannot carry both moments on its own. This bound does not apply to signed differences of energies.

## Construct a one-sided comparison

Require the wave at launch to be supported in the child half $y\ge1/2$. This additional requirement is tested against a [symmetric return](release_source.md). Put $a=M/m$, $\psi=m(\phi_1-\phi_2)-mcy/2$, $p=2sf$, $d=sp'/m$, $r=cs^2$ and $g=asf$. Choose

$$
 E=N[f\cos\psi\, e_r+(rf\cos\psi-d\sin\psi)q],\qquad
 B=-Ng\cos\psi\, b .
$$

The $y$ derivative of $p\cos\psi$ cancels the $q$ derivative in $\operatorname{div}E$. The Hopf derivative kills $g\cos\psi$. Thus both constraints hold. A potential for $B$ is $A_1=Nsg\sin\psi\,e_r/m$. The angle-averaged flux has components $N^2(-grf,gf,0)/(2\lambda)$ in $(e_r,q,b)$. It goes toward smaller $y$ for $c>0$. The flux at the equator is initially zero. Actual passage takes time.

Set $F=\int f^2dy$, $D=\int d^2dy$, $S_0=\int s^2 f^2dy$, $R=\int s^4 f^2dy$. The field energy is $N^2(F+D+c^2 R+a^2 S_0)/(4\lambda)$ and the first moment is $N^2 a S_0/(2\lambda)$. The second is its negative. The requested totals fix

$$
 c^2=(a^2 S_0-F-D)/R,\qquad N^2=2\lambda M/(a^2 S_0).
$$

### How much energy does localization require?

For this polarization the squared threshold $m^2(F+D)/S_0$ is the Rayleigh quotient of

$$
 \mathcal Lp=-(4s^2p')'+m^2p/s^2
$$

on the half interval, with zero value at the equator and regular behavior at the axis. Direct substitution gives $p_0=(2y-1)s^m$ with eigenvalue $(2m+2)(2m+4)=168$. It is positive inside. Subtracting 168 from the quotient leaves $\int4s^2p_0^2|(p/p_0)'|^2/\int p^2$ by integration by parts. Hence outward flux in this family needs $M>\sqrt{168}=12.9614814$. This restriction is specific to the construction.

For a regular join to zero multiply $p_0$ by $10u^3-15u^4+6u^5$, with $u$ the clipped ratio $(y-1/2)/\epsilon$ between zero and one. Its first two derivatives vanish at the joins. At the axis the regular powers $s^5$ give the allowed angular behavior. The taper width is a test parameter. The first listed value is used throughout.

| Width | Threshold | Outward phase at saved energy |
|---:|---:|---|
| 0.001 | 12.965712 | Yes |
| 0.005 | 12.982616 | Yes |
| 0.010 | 13.003690 | No |
| 0.025 | 13.066313 | No |
| 0.050 | 13.167543 | No |

The first gives $c^2=0.17532137$, $N=59.2530293$, $\bar y=0.70689191$. Quadrature integrated over both angles and the radial coordinate checks the energy and moments. These totals were specified in advance.

## Follow the field after launch

Use the [saved curl modes](capture_transition.md) with $\ell=10+2k$ and $\sigma=-\ell,\ell+2$. For the normalized real radial function $f_k$ the component vector after removing $e^{im(\phi_1-\phi_2)}$ is

$$
 v_\sigma=(im f_k/s,-2s f'_k,\sigma f_k)/\sqrt{2\sigma(\sigma-1)} .
$$

For complex amplitudes whose real parts give the fields, each free pair evolves as $(e\cos\sigma t+b\sin\sigma t,b\cos\sigma t-e\sin\sigma t)$. Its energy is $(|e|^2+|b|^2)/(4\lambda)$. Each frequency is even, so the wave returns exactly at $\pi$ in this optical comparison.

Compute energy in the other half by restricting the modes there. Reflection from $y$ to $1-y$ multiplies each by $(-1)^k\operatorname{diag}(1,-1,1)$. Full-space orthogonality puts the omitted energy at $D_* = M-\sum U_\sigma$. If a retained half has energy $H$, the exact half lies between $(\max(0,\sqrt H-\sqrt{D_*}))^2$ and $(\sqrt H+\sqrt{D_*})^2$. Intersect the estimates from both halves using their fixed total. The following values at $t=\pi/2$ include truncation uncertainty. Numerical quadrature and rounding are checked by refinement, without interval certification.

| Radial orders | Omitted energy | Other half, lower | Other half, upper |
|---:|---:|---:|---:|
| 36 | 0.047948 | 12.58538 | 12.95722 |
| 72 | 0.026781 | 12.64601 | 12.92806 |

An independent 96-order test also exceeds 97% at the lower end. Thus a wave with the requested totals can actually move across the parent. It returns on this fixed closed geometry. No permanent escape, two-photon count, physical energy scale or annihilation rate is inferred. The [current test](release_source.md) checks which sources could launch it.
