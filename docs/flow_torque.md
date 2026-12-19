# What a sustained differential does to the orientation of an electric knot

[Parent flow study](BHSM_FLOW_SUPPORT.md) · [Exact calculation](../src/bhsm/systems/flow_torque.py) · [Independent checks](../tests/test_systems_flow_torque.py)

**A change of rotation with radius can exert a turning moment even on a pattern with zero total angular momentum.** The inner and outer parts can carry opposite momenta where the parent rotates at different rates. In the held example below the preferred orientation reverses when the surroundings are allowed to exchange mechanical momentum with the magnetic field in a different way. Electric contact remains intact throughout.

This calculation isolates the explicit first variation with the metric. It uses the [held spatial Hopf seed](hopf_bending.md#use-the-actual-earlier-spinor-as-a-second-independent-test) from the [surface flow calculation](../artifacts/systems/surface_flow.json) and the [common electric field](electric_contact.md#three-spatial-directions-on-the-electromagnetic-surface) from the [contact study](../artifacts/systems/knot_response.json). The magnetic field is prescribed. The seed supplies no direct current to sustain it, and the electrostatic Dirac state is unresolved. This is a virtual work test of specified instantaneous data. A source maintaining the seed can contribute its own work.

## Compare orientations in one frame

Use the weak local axisymmetric metric with $d\phi-\omega(r)dt$ around a unit axis $\hat z$. With $n$ the normal observer, $\partial_t=n-\omega\partial_\phi$ at unit lapse. The energy density $T(n,\partial_t)$ contains **plus** $\omega$ times angular momentum density because $T(n,\partial_\phi)$ is its negative. The metric couples to symmetric stress, including field momentum. No extra spin or magnetic force is added.

Specify the independent parent by the [aligned radial momentum control](hopf_bending.md#the-additional-effect-of-the-twist-alone) with width $L$ and angular momentum $S_p\hat z$. Use its existing smooth density $n_L=L/[\pi^2(L^2+r^2)^2]$. Define

$$
 F(t)=\frac2\pi\left(\arctan t-\frac{t}{1+t^2}\right),\quad
 P(t)=\frac{F(t)}{t^3},\quad
 \omega(r)-\omega_\infty=\Omega P(r/L),\qquad \Omega=\frac{2GS_p}{L^3}>0 .
$$

Here $F$ is the enclosed fraction. Differentiation gives $\omega'=-6GJ_p/r^4$ for $J_p=S_p(F-t F'/3)$. We use the linear coefficient at weak parent rotation. The parent profile is held independently of the probe and its compensator. There is no second counting of the knot's own gravitational field. A rigid relabeling adds the same angular velocity to both readings and cancels. An independently driven rotating reservoir would have to be included in the energy balance.

Rotate the spinor and its magnetic seed together to a unit axis $\hat u$ at angle $\theta$ to $\hat z$. This proper rotation preserves density, linking and the shared center. The gap stays zero. On each spherical shell the angular momentum vector rotates with $\hat u$. The first-order energy and virtual torque on these data are

$$
 H_{\rm shift}=\Omega C(R/L)\,\hat z\cdot\hat u,\qquad
 \boldsymbol\tau=\Omega C(R/L)\,\hat z\times\hat u .
$$

Indeed $\delta\hat u=\delta\boldsymbol\beta\times\hat u$ gives $\delta H=-\boldsymbol\tau\cdot\delta\boldsymbol\beta$. The torque has no component about the parent axis. Azimuthal phase is free. A rotation of both axes costs nothing, and a shift that follows the knot axis everywhere cannot use this coupling to pick an absolute direction. At a preferred tilt the tilt curvature is $\Omega |C|$. This does not imply relaxation toward it. For example, if the only angular degree of freedom were a fixed nonzero $J\hat u$ obeying angular momentum balance, this torque would give precession at constant tilt. That reduction is unavailable when the net $J$ vanishes.

## Keep the Maxwell momentum

Let $x=r/R$, $k=R/L$, $d=1+x^2$ and $F_s=F(kx)$, with primes below denoting $x$ derivatives. The centered occupation $qn_R$ and deficit $-qn_L$ have one Gauss flux $Q=q(F(x)-F_s)$. Set $A_\phi=a_0\sin^2\vartheta$ about the knot axis and $A=q a_0=6x^2/d^2$. Use the symmetric matter momentum of the held upper leg, $\Re(\psi^\dagger\boldsymbol\pi\psi)/2$, and the angular momentum of $Z\mathbf E\times\mathbf B$. Their shell coefficients are

$$
 M=\frac{dJ_m}{dx}=\frac{4x^4(x^2-5)}{3\pi d^4},
 \qquad E=-\frac23 Q a_0'=-\frac{8x(1-x^2)}{d^3}\,(F(x)-F_s).
$$

The second term follows by integrating the polar magnetic component against the radial electric field over the sphere. All contributions to that electric field enter once. At equal widths $E=0$, yet its width derivative survives.

Two conditional variations implement the [mechanical and canonical distinction](compact_twist.md#how-the-surface-creates-a-differential-rotation). In each case drop an orientation-independent baseline.

* With the partner's **mechanical** momentum profile fixed, use $C_m(k)=\int_0^\infty P(kx)(M+E)\,dx$.
* With its **canonical** angular profile fixed, the mechanical momentum adjusts. The shell relation $J_c'=J_m'+2Q'a_0/3$ applied to the partner with charge $-q F_s$ adds $D=2F_s'A/3$. Use $C_c(k)=\int_0^\infty P(kx)(M+E+D)\,dx$. This holds the canonical vector fixed in the regular axial gauge. The flux $2\pi a_0$ through the polar hemisphere also fixes the potential used in this split.

At $k=1$ the first choice gives zero integrated angular momentum for the rotating terms, since $\int M=0$. For the second choice,

$$
 M+E+D=\frac{4x^4(x^2+7)}{3\pi d^4}
             -\frac23[(F(x)-F_s)A]' .
$$

The integral is $1/2$ for every width. A closed realization needs the opposite angular momentum elsewhere. Also $P(t)=(4/\pi)\int_0^1 v^2/(1+t^2v^2)^2\,dv$ decreases strictly for $t>0$. For $k\ge1$, $F(x)-F_s\le0$, so integration by parts makes the derivative term's weighted contribution nonnegative. This proves $C_c(k)>0$ throughout that range.

## Width and tilt in the same variation

Set $y=\log(R/L)$ at fixed $L,\Omega$. At equality the exact coefficients are

| Contribution | $\pi C$ | $\pi C_y$ | $\pi C_{yy}$ |
|---|---:|---:|---:|
| Knot matter | $-1/16$ | $1/16$ | $0$ |
| Shared Maxwell field | $0$ | $1/48$ | $67/240$ |
| Partner adjustment | $5/24$ | $-1/48$ | $-13/60$ |
| Mechanical profile fixed | $-1/16$ | $1/12$ | $67/240$ |
| Canonical profile fixed | $7/48$ | $1/16$ | $1/16$ |

For reproducibility, differentiate functions of $kx$ with $t\partial_t$ before setting $t=x$. Differentiation through the integral is permitted locally in $k>0$ by the regular center and decaying tails, also for the two differentiated profiles. Since the charge difference vanishes at equality, only rational moments and moments linear in $F$ remain. Evaluate even powers via $\int_0^\infty x^{2j}d^{-n}dx=B(j+1/2,n-j-1/2)/2$. For odd powers multiplying $F$, expand $x^{2j}=(d-1)^j$ and use $\int F x d^{-n}dx=2\int x^2 d^{-n-1}dx/[\pi(n-1)]$ over the same interval.

The mechanical choice favors parallel axes and supplies inward width force $-\Omega/(12\pi R)$ there. The canonical choice favors opposite axes and supplies outward force $+\Omega/(16\pi R)$. Neither has stationary width at equality. The ordinary radial curvature uses $R^2 C_{RR}=C_{yy}-C_y$ and vanishes for the canonical choice there.

**At least two tilt reversals occur in the mechanical control.** As $k\to0$, $P(kx)\to4/(3\pi)$, the opposite charge spreads beyond the knot, $\int M=0$ and the uncompensated electromagnetic integral tends to the saved $1/2$. Integrable absolute shell bounds give $\pi C_m\to2/3$. At the other end $k^2P(kx)M\to0$ with a bound proportional to $|M|/x^2$. In the field term put $t=kx$. The scaled integrand tends to $8 F(t)^2/t^2$ and is bounded by $8F(t)/t^2$. The [saved radial integral](hopf_bending.md#what-happens-if-the-imposed-magnetic-seed-is-removed) gives $\pi k^2 C_m\to8$. Both limits have positive sign, while $C_m(1)<0$. Continuity gives a sign change on each side. Since $C_{m,y}(1)>0$, the parallel shift energy has a negative minimum at some $0<k<1$.

These limits describe the overlap function. They do not extend the weak metric approximation to arbitrary physical widths. Selecting the partner response, allowing the magnetic source to evolve, and adding the remaining field, pressure and kinetic work are necessary before interpreting any minimum as support of a persistent knot.
