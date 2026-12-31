# Can the same changing geometry bring the charge back?

[Closure](BHSM_CLOSURE.md) · [Pressure deformation](redistribution_geometry.md) · [Calculation](../src/bhsm/systems/closure_motion.py) · [Independent variations](../tests/test_systems_closure_motion.py)

**The motion that reaches the earlier pressure thresholds cannot restore the initial charge dipole through the projected fields tested here.** In the projection with distinct electric and magnetic weights, the dipole ends below 0.606 after starting above 0.999999. This conclusion uses a full unit of conformal time. It does not rely on either occupied block remaining invertible.

## Vary the energy and the two kinetic weights together

Keep the [same finite pushes](BHSM_REDISTRIBUTION.md#feed-the-pressure-deformation-into-the-winding-calculation) in width $a$ and angular taper $q$. Let $c=\cos y$, $t=c^2$, $h=qt$, $R=R_p/R_{p0}$, $\zeta_h=\int P_a e^{-h}/c$ and $\zeta_0$ its launch value. The round angular radius ratio is $r=R\zeta_0/\zeta_h$. Freeze the identity material carrier $\Lambda=1-F^2$ and use the [fiber scaling test](retarded_caps.md) $K_{F5}\propto R_p^5$. Retain a single angular potential constant in depth, no radial potential, and restrict variations to that profile. This is a projected action. Independent depth variations would enforce the [full radial Gauss law](closure_pressure.md) and require other fields. Finite weighted energy does not prove smooth extension of this profile.

For a radial length $R_p$ and an orbit radius $R_p c e^h$, the electric coefficient in proper time is proportional to $K_{F5}R_p^2\Lambda c e^h$. The angular magnetic coefficient is proportional to $K_{F5}\Lambda e^{-h}/c$. Change to the angular conformal clock by dividing the former and multiplying the latter by $R_p/\zeta_h$. Normalize the electric coefficient at launch to the local comparison, keeping the same normalization for both terms. Thus
$$
 M_+(q)=\int\Lambda c e^{qt},\quad M_-(q)=\int\Lambda e^{-qt}/c,\qquad
 z_E=R^6\frac{\zeta_h M_+(q)}{\zeta_0 M_+(0)},\qquad
 z_B=R^6\frac{M_-(q)}{\zeta_h\zeta_0 M_+(0)} .
$$
Both neutral directions share these factors. Their base kinetic coefficients remain 6 and 10. Already at launch $1.16986<z_B/z_E<1.16987$. Normalizing both terms independently to one would change the electromagnetic equation. The launch has zero magnetic field and the original electric displacement.

For coupling $k$ let $T=\|D\|_2^2/(2kz_E)$ and $U=z_B\|B\|_2^2/(2k)$. With $t_\beta,t_+,t_-$ the means of $t$ in the three integrals $\zeta_h,M_+,M_-$,
$$
 \partial_q\log z_E=t_+-t_\beta,\qquad
 \partial_q\log z_B=t_\beta-t_-.
$$
At fixed canonical data, $-r\partial_q[(T+U)/r]=t_+T+t_-U$. Thus the electric and magnetic energies transmit pressure with different depth weights. The same variation in the matter term gives $t_\beta$ times its angular pressure trace in conformal units. Use each field energy once. The effective magnetic current in the unit-coefficient equation is $\operatorname{curl}[(1-z_B)B]/\lambda$ in addition to the polarization rate from $D=z_E E$. When comparing to the actual initial medium, subtract its constant $z_B(0)$ instead of one in the magnetic reference.

## Bound the changes across both strokes

The histories start and end at $a=q=0,R=1$. Allow $-0.2\le a\le0$, $-0.55\le q\le0$, $|R-1|\le1/128$ and total variations at most $0.4,1.10,0.032$ for $a,q,\log R$ respectively. The earlier bound gives $0.57<r<1.033$ and total variation of $\log r$ below 1.175. The angular projection gives $t_\beta>0.893$ and $|\partial_a\log\zeta_h|\le0.107$. By differentiating each mean, $t_+$ increases with $q$ and $t_-$ decreases, with derivatives equal to signed variances. Ball quadrature at the two taper endpoints gives
$$
 0.818<t_+<0.839,\qquad 0.758<t_-<0.790 .
$$
For $M_-$ use $\Lambda/c=2(1+F)[1/\operatorname{sinc}(\pi/2-y)-\sin y]/\pi$ with $\operatorname{sinc}(x)=\sin(x)/x$. It follows that $0.93<z_E<1.17$ by the saved width ratio and $-0.182<\partial_q\log z_E<0$.

In the photon wave use $(E,\sqrt{z_B/z_E}B)$. Curl cancels in its energy derivative. Put
$$
 L=\max\{0,-(\log z_E)',\tfrac12(\log(z_B/z_E))'\},\quad D_*=\exp\int_0^1 L.
$$
The growth from a taper change is at most $0.212\max(q',0)$ by the preceding derivative signs. The width contribution is bounded by $0.107|a'|$ and radial scaling by $6\max(-R'/R,0)$. The one-sided variations are half the total variations for a closed excursion. Thus $D_*<\exp[0.212(0.55)+0.107(0.4)+3(0.032)]<1.30$.

## Control the interacting states

Follow the [neutral and scalar equations](redistribution_neutral.md) with $D=z_E E$ and $H=z_B B$ in both gauge directions. These are homogeneous functions of time, so the angular band estimates and charge continuity remain valid. Use $\sigma=1.01$, $m^2=\kappa Wr^2/4$, $\nu=m/\sqrt{z_E}$ and the same initial charged state as in the [common coefficient test](closure_response.md). The following table also includes the separate approximation retaining the common radial factor alone, and a wider range of common weights for modest radius variations. All times run from zero to one. The last branch assumes $z_E=z_B=z$ starts and ends at one and $D_*\le2$.

| Trial | Depth projection | Radial factor only | Modest radius |
|---|---:|---:|---:|
| Range of $r$ | 0.57–1.033 | 0.57–1.033 | 0.967–1.033 |
| Maximum variation of $\log r$ | 1.175 | 1.2 | 0.08 |
| Range of $z_E$ | 0.93–1.17 | 0.94–1.06 | 0.5–2 |
| Upper $D_*$ | 1.30 | 1.11 | 2 |
| Upper $G=\exp\int|r'/r|$ | 3.25 | 3.33 | 1.088 |
| Bounds $l,\ u$ for $\nu$ | 28, 59 | 29, 59 | 36, 81 |
| Leg error $e$ | 0.05 | 0.05 | 0.10 |
| Neutral potential sum $P$ | 0.0075 | 0.0065 | 0.005 |
| Scalar error $\eta$ | 0.0005 | 0.00037 | 0.000024 |
| Integrated perturbation below | 0.016 | 0.013 | 0.032 |
| Final charge dipole below | **0.606** | **0.593** | **0.673** |
| Final current moment below | **−0.804** | **−0.811** | **−0.766** |

Write $z_0=\min z_E$, $r_0=\min r$, $r_1=\max r$ using the indicated limits. With $\Delta=(20+12e)e$ the photon and neutral currents cost $8+\Delta$ and $1+3\Delta/8$ from the two free first harmonics and their errors. The scalar bound is
$$
 G^2[3P^2(1+3\eta)/4+67\mu_0/(Wr_0)+(9/2)\eta^2(1+\eta)]<\eta .
$$
For the neutral wave use the joint norm of $(E_n,\sqrt{z_B/z_E}B_n,\nu N,\nu\Phi)$. The linear growth is bounded by $L+|r'/r|$. The mass and phase terms beyond the linear cancellations cost at most
$$
 V=3u(2\eta+3\eta^2)+18\eta/(1-3\eta)
$$
times that norm. The first term bounds the modulus error multiplying the vector mass. The second uses the scalar derivative energy and the series for the reciprocal modulus. The remaining phase source has one factor $1/(\nu z_E)$. All three trials have $V<1$. The joint norm is bounded by
$$
 \frac{GD_*}{1-V}\left[0.0045+56(4/W)+
 \frac{\kappa(1+3\Delta/8)}{z_0}+
 \frac{\kappa\mu_0 r_1\,67}{2l z_0(1-3\eta)}\right].
$$
Multiplication by $1.415/l$ improves the trial $P$.

Finally the photon pair starts with norm below 0.0084. Integrating its wave bound twice, the time integral of the perturbation in operator norm on spatial RMS satisfies
$$
 J\le D_*[0.0084/2+\lambda(8+\Delta)/(6z_0)]
 +\mu_0(1-r_0+r_1\eta)+3P/8 .
$$
Here $1-r_0$ uses the table's lower limit. Each row satisfies $(2.5+3e)J_{\rm bound}<e$, using the same estimate for the lifted potential norms. This closes the trial with all spatial frequencies retained. Unitary evolution acting on the actual error gives the sharper RMS leg bound $J$ by applying the perturbation to the free leg. In the [saved moment calculation](cycle_return.md), subtracting the free readouts costs at most $4(J+J^2)$ for the dipole and $4(\sqrt3J+J^2)/3$ for the current. The strict separations in the table follow.

These estimates concern return to the launch distribution in a shared chart. Neither the dipole nor the current proves a winding number. They also do not exclude a decreasing difference from a reference state which itself keeps evolving.
