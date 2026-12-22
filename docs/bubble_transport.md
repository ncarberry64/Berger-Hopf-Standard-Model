# A charge that can circulate or cross the surface

[Bubble study](BHSM_BUBBLE.md) · [Implementation](../src/bhsm/systems/bubble_transport.py) · [Direct checks](../tests/test_systems_bubble_transport.py) · [Changing the shape](bubble_geometry.md)

**At a fixed shape, measuring the separated charge and the current passing through a sphere fixes the magnitude of the circulation in this pair.** Its sign still requires orientation and phase. A fully separated preparation gives up its charge separation even with the center at rest.

## Choose the state and the reference together

Use the [intrinsic spinor action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) and the [signed occupation convention](paired_source.md). Work on the round spatial slice

$$
 d\ell^2=R^2(d\chi^2+u^2 d\Omega^2),\qquad
 c=\cos\chi,\quad u=\sin\chi,\quad V=2\pi^2R^3 .
$$

A constant change from the [chiral frame](slice_current.md) gives $\beta=Z_{\rm P}$ and $\alpha_i=X\otimes\sigma_i$ with Pauli matrices $X,Y,Z_{\rm P}$ on the rest components. Use a radially transported Cartesian spin frame with $\sigma_z\xi=s\xi$, $s=\pm1$, $\xi^\dagger\xi=1$. The lowest two spatial spinors are $(\cos(\chi/2)\pm i\sigma_r\sin(\chi/2))\xi/\sqrt V$. The polar derivative formula in [the geometry calculation](bubble_geometry.md) gives $R D=\pm3/2$ on these spinors for $D=-i\sigma\cdot\nabla$. Take their sum and difference divided by $\sqrt2$ on different rest components,

$$
 N=V^{-1/2}\binom{\sqrt{1+c}\,\xi}{0},\qquad
 S=V^{-1/2}\binom{0}{i\sqrt{1-c}\,\sigma_r\xi}.
$$

They are smooth in regular spin frames at the poles. Each integrates to unit norm. The polar frame alone is singular at the far pole. Both have ordinary azimuthal generator $-i\partial_\phi+\sigma_z/2=s/2$ on the state, since the derivative of $\sigma_r$ cancels the spin commutator. This assumes the spinor representation. A unit occupation and a unit reference deficit in the same orientation have zero **total** angular change.

In the $(N,S)$ basis subtract the orthogonal deficit from the occupied projector. This signed operator is $r=x X+yY+hZ_{\rm P}$ with $x^2+y^2+h^2=1$. In the transport code $h$ is called `d`. A reference able to supply this deficit is assumed. Taking traces of $q$ and $q\alpha_i$ gives

$$
 \rho=\frac{2qh c}{V},\qquad
 j_{\hat r}=-\frac{2qy u}{V},\qquad
 j_{\hat\phi}=\frac{2qs x u\sin\theta}{V},\qquad j_{\hat\theta}=0 .
$$

Measure the charge $Q$ inside $\chi$, outward current $I_r$ across the full sphere and current circulation $\Gamma$ along its equator. For $0<\chi<\pi$,

$$
 \boxed{\left(\frac{3\pi Q}{4q u^3}\right)^2+
 \left(\frac{\pi R I_r}{4q u^3}\right)^2+
 \left(\frac{\pi R^2\Gamma}{2q u^2}\right)^2=1 .}
$$

The signed entries before squaring are $h,-y,sx$. These are normalized amplitudes. They do not divide a single incident beam into three probabilities. This experiment measures net charge transfer, whereas the [earlier partially transmitting ball](obstacle_flow.md) admits a steady inflow on one side and outflow on the other with zero net transfer. Neither test selects the microscopic transmission law of BHSM matter.

## Launch at maximum separation

Use $\tau=t_{\rm proper}/R$, $\mu=mR$, $k=3/2$, $E=\sqrt{k^2+\mu^2}$. The free dimensionless Hamiltonian $H_0=kX+\mu Z_{\rm P}$ gives $r'=-i[H_0,r]$. In components $x'=-2\mu y$, $y'=2(\mu x-kh)$ and $h'=2ky$. Thus $dQ/dt_{\rm proper}=-I_r$ at each fixed cut. For $h(0)=1$,

$$
 x=\frac{\mu k}{E^2}(1-\cos 2E\tau),\qquad
 y=-\frac{k}{E}\sin 2E\tau,\qquad
 h=\frac{\mu^2+k^2\cos 2E\tau}{E^2}.
$$

Initially $h'=0$ and $h''=-9$. For the saved $\mu\simeq0.00044594$, the first zero occurs at $\tau\simeq0.523599$. The exchange is periodic. The aligned stationary state has $h=\mu/E$ and $x=k/E$. Its large circulation coexists with very little charge separation.

## Let the charges make their own fields

Write $Z$ for the Maxwell coefficient. The radial field follows from Gauss's law with $Q=Q_* u^3$, $Q_*=4qh/(3\pi)$. In the zero-mean gauge $\Phi=Q_* c/(4\pi ZR)$. The angular potential is $A_\phi=a u^2\sin^2\theta$. This axial profile has squared dimensionless frequency 4 by [the axial Maxwell equation](compact_twist.md). Using $\langle u^2\sin^2\theta\rangle=1/2$, $I=\pi^2 Z$, $P=I a'$ and $e=q^2/(12 I)$ gives the dimensionless total energy

$$
 {\cal H}=2(\mu h+kx)+e h^2+\frac{P^2}{2I}+2I a^2-qs x a.
$$

The scalar term counts the Gauss energy once. The magnetic term linear in $a$ is the integrated current coupling. Variation of the signed pair gives the two-level Hamiltonian vector $(k-qs a/2,0,\mu+eh)$ and the Bloch derivative is twice its cross product with $(x,y,h)$. The field obeys $I(a''+4a)=qs x$.

For the aligned state $x=\sqrt{1-h^2}$, $y=P=0$ and $a=qs x/(4I)$. Put $b=q^2/(8I)$. Then

$$
 kh/x-(e+b)h=\mu,\qquad 0<h<\mu/(k-e-b).
$$

The derivative of the left side is $k/x^3-e-b>0$ for the saved controls. This proves uniqueness on the positive aligned branch. At $q=-1,Z=16$ the projected state has $h\simeq0.000297553$ and $Q_*/q\simeq0.000126285$.

For the constrained tangent $(-h w,\delta y,x w)$ let $H=k/x-b$. The linear equations are $w'=2H\delta y$, $\delta y'=2(-H+e x^2)w+qs h\,\delta a$, and $\delta a''=-4\delta a-qs h w/I$. The squared frequencies are roots of

$$
 (\nu^2-4)(\nu^2-4H(H-e x^2))+2Hq^2 h^2/I=0 .
$$

They are distinct and positive, approximately 4 and 8.98734. This gives bounded linear motion **inside the projection**. The signed energy need not have a minimum.

## Why the projection cannot establish stability

The field multiplication on the full spinor is $U=v c-qa u\sin\theta\,\alpha_\phi$ with $v=4eh$. For the inclusion $F=(N,S)$, $F^\dagger U F=v Z_{\rm P}/4-qs a X/2$. Integration gives $F^\dagger U^2F=(v^2/4+(qa)^2/2)1$. Subtraction gives

$$
 F^\dagger U(1-FF^\dagger)UF
 =\left(3v^2/16+(qa)^2/4\right)1 .
$$

At the projected stationary state this squared residual is $6.27\times10^{-7}$ for **every** unit combination. Also the projection gives $h'=(3-qs a)y$ while the measured radial current requires $h'=3y$. The resulting local charge discrepancy is $R(\dot Q+I_r)/q=-4qs a y u^3/(3\pi)$. It vanishes for $y=0$, where the spatial residual still matters. The [first stationary correction](bubble_correction.md) restores the two omitted spatial profiles to first order. The [saved equilibrium](electron_stability.md) uses a different current and a different field domain.
