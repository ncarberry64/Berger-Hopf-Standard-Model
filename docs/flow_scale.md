# Can the same spacetime differential hold the electric footprint and the winding?

[Study](BHSM_FLOW_SUPPORT.md) · [Calculation](../src/bhsm/systems/flow_scale.py) · [Checks](../tests/test_systems_flow_scale.py) · [Numerical record](../artifacts/systems/flow_support.json)

**The spatial change in rotation can hold a finite pair of charge widths and favor a direction. The same calculation lets the winding move out toward the dilute edge.** The distinction persists when the electric contact is never opened and the total angular label of the occupied state stays fixed.

## Specify the comparison

Continue the slow three-dimensional [electric contact](electric_contact.md#three-spatial-directions-on-the-electromagnetic-surface). Work on the local spatial chart of the electromagnetic surface. Keep the normal gap zero. The charge $q$ and a compensating reference deficit $-q$ have densities $n_R(r)=R/[\pi^2(R^2+r^2)^2]$ and $n_L(r)$ at a common center. They feel opposite forces from the same scalar potential. Their total signed charge is zero. Here the compensator is mobile. Use a spin-balanced hole with the positive slow dispersion cost of removing a negative-energy packet of the same mass, zero mean spin texture and no mean orbital current. This is a choice of responding reference. A held positive-energy deficit would require a different energy ledger.

Use the [previous compact lift](knot_lift.md#separate-the-two-lifts) on the occupied leg. Set $x=r/R$, $\mu=\hat r\cdot\hat s$ for the constant unit polarization $\hat s$ of $\xi$, and write

$$
 \psi=\sqrt{n_R}\,e^{ig(x)\mu}
   [\cos f(x)+i\boldsymbol\sigma\cdot\hat r\sin f(x)]\xi,\qquad
 p(x)=\frac{4x^2}{\pi(1+x^2)^2}.
$$

Here $p\,dx$ is normalized radial probability. First take $f=2\arctan(x/c)$, $c>0$. Later release the entire radial function with $f(0)=0$ and $f(\infty)=w\pi$, $w=1$ or $0$. Either choice preserves the density. The phase is single-valued and has zero winding. The sign of the spatial lift can also be reversed by changing both $f$ and $g$ to their negatives.

Use the [earlier weak angular constraint](hopf_bending.md) for an independent aligned parent momentum with the same density family at scale $D$. Write $y=r/D$ and

$$
 \omega=\Omega h(y),\quad \Omega=2GS_p/D^3,\quad
 h(y)=\frac{2}{\pi y^3}\left(\arctan y-\frac y{1+y^2}\right),\quad
 h_1=yh'(y)=\frac4{\pi(1+y^2)^2}-3h(y).
$$

Only a localized rotation relative to the exterior is retained. A constant rotation of the whole system is removed. $S_p>0$ defines the axis $\hat z$ in this test. This uses an existing measurable component of continuous surface flow. It neither identifies all of spacetime flow with rotation nor derives the source of that rotation.

Hold lapse, spatial metric and mass fixed. Keep the first shift term of the metric, the slow kinetic term and the single electrostatic energy. Omit magnetic response, scalar relaxation, parent self-energy and recoil here. The [held magnetic seed](flow_torque.md) is a separate comparison. The local chart has to be large compared with every width used. The small $mR$ of the saved compact electron calculation would violate the slow approximation. The numerical scale below comes from the earlier **slow control** only.

## Solve the phase before testing the size

Writing $z=\psi/\sqrt{n_R}$, the canonical momentum per particle is $a=\operatorname{Im}z^\dagger\nabla z$. The radial component times $R$ is $(f'+g')\mu$. In the polar direction about $\hat s$ it is $-(\sin(2f)/2+g)\sqrt{1-\mu^2}/x$. The remaining component circulates about that axis. The spin curl has zero divergence. Transport of a radial density by the axial shift is also divergence free. Consequently the static continuity condition for the retained current is

$$
 (p(f'+g'))'=\frac p{x^2}(\sin 2f+2g).
$$

The same equation minimizes the kinetic coefficient
$$
 T=\frac12+\int_0^\infty p\left[
 f'^2+\frac{2\sin^2 f}{x^2}+
 \frac{g'^2+2g^2/x^2+2f'g'+2g\sin(2f)/x^2}{3}
 \right]dx .
$$

The positive quadratic norm $\int p(g'^2+2g^2/x^2)$ controls the linear terms by Cauchy–Schwarz. The unique minimizing phase in its completion solves the weak equation. The single angular harmonic suffices because the source is proportional to $\mu$ and the radial weight separates angular harmonics. The constant phase is immaterial. This handles charge conservation at the indicated order. It leaves the spin and amplitude equations to be tested.

The computation uses $t=2\arctan x$, $p\,dx=(1-\cos t)dt/\pi$ and $B_j=\sin t\,P_j(\cos t)$ with Legendre polynomials $P_j$. For the initial lift the unrelaxed value is $1/2+12c/(1+c)^3$. Subtract $b^TM^{-1}b/3$ with $M_{ij}=\int p(B_i'B_j'+2B_iB_j/x^2)$ and $b_i=-\int p(f'B_i'+B_i\sin(2f)/x^2)$. If $\mathcal R$ is the left side of the phase equation minus its right side, divided by $p$, the remaining excess in $T$ is bounded by $\int p x^2\mathcal R^2/6$. This follows by testing the residual against the phase error. The recorded integral is a numerical estimate. It drops from $4.67\,10^{-5}$ to $5.89\,10^{-6}$ on going from 32 to 64 functions on the restricted branch.

## Where the holding force and orientation enter

The slow symmetric momentum density is $\mathbf g=n_R a+\nabla\times(n_R\mathbf s)/4$ with $\mathbf s=z^\dagger\boldsymbol\sigma z$. In the $d\phi-\omega\,dt$ convention the shift energy is $+\int\omega(\mathbf r\times\mathbf g)_z\,d^3r$. Move the derivative in the spin curl onto the velocity,

$$
 \nabla\times(\omega\hat z\times\mathbf r)=
 2\omega\hat z+r\omega'(\hat z-\hat r_z\hat r).
$$

The lift commutes with simultaneous spin and spatial rotation. The angular mean of orbital plus spin angular momentum on each shell is $\eta/2$ with $\eta=\hat z\cdot\hat s$. The common phase adds zero to this mean. Also $\langle s_z-\hat r_zs_r\rangle=2\eta\cos(2f)/3$ by the angular average of $\hat r_i\hat r_j$. Thus in units of $1/(mD^2)$, with $u=R/D$, $v=L/D$, $H=mD^2\Omega$, $C=(q^2/Z)mD/(2\pi^2)$,

$$
 \begin{aligned}
 J&=\int p(x)\left[\frac{h(ux)}2+\frac{h_1(ux)}6\cos(2f)\right]dx,\\
 K&=\frac{T}{2u^2}+\frac1{4v^2},\qquad
 U=C\frac{(u-v)^2}{4uv(u+v)},\\
 \mathcal E&=K+U+\eta HJ .
 \end{aligned}
$$

The tests independently differentiate the Cartesian spinor and the polarization density at an oblique tilt. This checks the factor $1/4$ in momentum, which differs from the coefficient in the charge current.

Since $h=(4/\pi)\int_0^1 t^2(1+y^2t^2)^{-2}\,dt$, $-3h<h_1<0$ away from the center. Hence $0<J<\int p h$. For $H>0$ the tilt minimum is $\eta=-1$, with curvature $HJ$ and free azimuth. This is an energy preference relative to the exterior. Reaching it from another angle requires exchange of angular momentum. In this orientation the occupied state is an eigenstate of total axial angular momentum with eigenvalue $-1/2$ throughout the radial variations. A purely rigid coordinate rotation has no width force.

## Work backward from a balanced footprint

The deficit responds to the electric field. Stationarity gives
$$
 Cv\left[\left(\frac{v}{u+v}\right)^2-\frac14\right]=\frac12.
$$
There is a unique $v>u$, since the left side increases there from zero to infinity. At simultaneous radial balance the pressure work for a common fractional widening obeys
$$
 \boxed{\quad 2K+U=-H\,\partial_{\log u}J .\quad}
$$
The derivative on the right holds the dimensionless texture fixed. The outward side comes from both kinetic energies and the common electric field. The inward side measures how the state samples a changing rotation. This is generalized work, not pressure divided by a spatial area. The relative electric slip curvature in units of $D$ is $2C/[3(u+v)^3]$. The calculation does not free the common center or include all displacements relative to the parent.

One necessary check comes from $y^2h(y)=F(y)/y\le1/\pi$ since $F'=4y^2/[\pi(1+y^2)^2]\le1/\pi$. Then $u^2J\le1/\pi$ using $\int p/x^2=1$. As $T\ge1/2$, $H>\pi/4$ is necessary for negative energy relative to spreading both widths indefinitely. The sharper numerical crossing below belongs to one stationary branch.

Take $q^2/Z=1/16$ and choose $mD=842.207035$, the archived slow electron trial's $mR$, as a common ruler. Neither choice is a measured electron radius. Solve the three log derivatives in $u,v,c$ with the phase relaxed. At the crossing solve $\mathcal E=0$ for $H$ as well. The second row uses the round dimensionless control $H=16$. It implies $|\omega r|\le H/(\pi mD)<0.0061$ since $F(y)\le y^2/\pi$ follows from $F'(y)\le2y/\pi$. No claim is made that the physical parent supplies this strength.

| $H$ | $u$ | $v$ | $c$ | $\mathcal E$ | $2K+U$ | $HJ$ | Smallest log-width and texture curvature |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 11.8121 | 2.3910 | 3.0252 | 1.9744 | 0 | 0.28975 | 0.14830 | 0.01479 |
| 16 | 1.3383 | 1.9221 | 2.5619 | −0.09411 | 0.76881 | 0.49206 | 0.08255 |

These are numerical minima within the stated variations. At $H=16$ the electrical energy is $0.02709$ and the relative electrical slip curvature is $0.05129$. The positive width curvature includes readjustment of the phase. Common translation, amplitude shape, angular recoil and many internal directions remain outside this Hessian.

## Release the shape of the knot

Allowing $f\mapsto f+\delta\sin f\cos f$ leaves both endpoints and the signed charge fixed. At the second row the derivative is **$-0.05372$**. The restricted minimum has a downhill internal direction. More generally, the Euler equation for $f$, after subtracting the phase equation, is
$$
 -\frac{(p f')'}p+\frac{\sin 2f+g(\cos 2f-1)}{x^2}
       +\frac{Hu^2}2 h_1(ux)\sin 2f=0 .
$$
For the original $f=2\arctan(x/c)$ the first two terms give $4c/x^3+o(x^{-3})$. Indeed the phase forcing divided by $p$ is $-4cx(2c^2+x^2-1)/[(c^2+x^2)^2(1+x^2)]$. At infinity the phase equation has homogeneous powers $(3\pm\sqrt{17})/2$ and an $O(1/x)$ particular tail. The growing power has infinite phase energy. The last term is only $O(x^{-4})$. **No finite strength of this parent profile can make the original lift stationary.** Maintaining that tail by shear alone would require $Hu^2h_1(ux)\sim2/x^2$, of the opposite sign and a slower decay.

For a forward check vary $f=f_0+\sum_{j=0}^{n-1}a_jB_j$ with $f_0$ the restricted lift or zero. Minimize over these coefficients and $\log u$ with the phase and $v$ relaxed. The unlinked start uses $a_0=1$ to allow internal rotation. The linked start uses zero coefficients. The first radius where $f=\pi/2$ locates the reversal of the equatorial spin. These are local numerical searches with 64 phase functions and 384 quadrature nodes, without a claim of global optimization.

| Free radial functions | Linked $R/D$ | Linked $L/D$ | First reversal divided by $R$ | Linked minus unlinked energy |
|---:|---:|---:|---:|---:|
| 4 | 1.4749 | 2.0677 | 3.61 | 0.00280 |
| 8 | 1.4425 | 2.0333 | 6.14 | 0.000771 |
| 16 | 1.4342 | 2.0245 | 11.61 | 0.000157 |
| 32 | 1.4328 | 2.0230 | 23.93 | 0.0000296 |
| 64 | 1.4326 | 2.0228 | 51.03 | 0.00000635 |

**There is an exact reason the two energy floors coincide on this infinite chart.** At fixed $u,v$ take any finite-energy radial trial. Add $\pi S(x/X)$ to $f$, where $S$ is smooth, zero up to 1 and one from 2 onward. This adds one unit of degree. Outside the annulus the spinor is unchanged or multiplied by a constant sign. The charge, phase, contact and axial angular label remain the same. In the annulus $p=O(X^{-2})$, and the extra derivative is $O(X^{-1})$. Its squared gradient cost and the change in the bounded angular potential of $T$ are $O(X^{-3})$. Mixed terms vanish by Cauchy–Schwarz and finite phase and texture energy. The shift change is $O(X^{-4})$. Minimizing the phase again can only lower the trial energy. Reversing the insertion gives the opposite inequality between infima. The same proof applies to any fixed finite radial degree.

This does not give a continuous change of integer through nonsingular states, a lifetime, or absence of local barriers. In a finite parent the annulus eventually leaves the local chart. How that edge is joined to the rest of the surface is a physical question. The [compact evolution](flow_winding.md) tests a different route through actual zeros of a rest column.

## Return the reaction to the parent

Hold the angular source $S_p$ fixed and release the common length. In units frozen at the reference $D$, the change $(R,L,D)\mapsto e^a(R,L,D)$ has
$$
 E(a)=K e^{-2a}+Ue^{-a}-B e^{-3a},\qquad B=HJ .
$$
If these are the only terms, $E'=0$ implies $3B=2K+U$, whence $E''=-2(K+U)<0$. Thus a freely rescaled source of fixed angular momentum fails even if internal shape is held. More generally an extra parent energy depending only on $a$ must have derivative $2K+U-3B$. With $\mathcal H$ the positive restricted Hessian and $b=\nabla(K+2U)$ in the three log coordinates, its curvature must exceed
$$
 9B-4K-U+b^T\mathcal H^{-1} b .
$$
This follows by minimizing the quadratic form over the three internal shifts, using $\nabla B=\nabla(K+U)$ at the stationary branch. At $H=16$ the required derivative is $-0.70738$ and the curvature floor is $4.00082$. These conditional requirements do not cure the omitted shape direction.

For the [saved normal spread](parent_support.md), the projected angular ruler is $r_*=R_p/\langle\sec x_{\rm cap}\rangle$. A **fixed angular footprint** $D=\ell r_*$ changes by $\partial_\epsilon\log D=-\langle\sin^2 x_{\rm cap}\rangle_\beta=-0.1064396564$. At the restricted stationary point the first-order changes of $u,v,c$ drop out. Thus the contribution of the local energy to the broadening derivative under that identification would be $-0.0752933$ in the local energy unit. A changing angular footprint adds $\partial_\epsilon\log\ell$, and a changing angular source adds its own work. Transferring this number to the compact problem would require the same state, scale and stress ledger. The [normal derivative](flow_normal.md) and [pole test](flow_pressure.md) keep their own units.

The calculation identifies the response required from the rest of the geometry. It does not supply a free source of power. An isolated parent must receive the opposite forces and torques. Any losses must be balanced by flux relative to the moving contact.
