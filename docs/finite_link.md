# Keeping the winding with the charge on a finite moving surface

[Study](BHSM_FINITE_SURFACE.md) · [Calculation](../src/bhsm/systems/finite_link.py) · [Checks](../tests/test_systems_finite_link.py)

**A moving enclosure can retain both charge and winding even with current crossing its surface.** One round example satisfies both local continuity and all Maxwell equations. The Dirac equation immediately changes its internal directions. This distinguishes having the right transport from deriving a pattern that maintains itself.

## Which winding crosses a moving boundary?

Use the [two rest columns](knot_formation.md) in a specified local rest frame. For a unit column $v$ let $U(v)$ be its unique $SU(2)$ completion with first column $v$. With normalized upper and lower columns $u,w$, define $T=U(w)^\dagger U(u)$. This cancels any common local spin rotation. It requires both columns to be nonzero. Changing the physical rest frame by a boost can mix the columns.

A common electromagnetic phase acts by $T\mapsto h^{-1}Th$ with $h=\exp(\tau\alpha)$ and $\tau=i\sigma_z$. Write $a=qA$ for the common connection including its temporal part, $a\mapsto a+d\alpha$. The integer of $T$ is gauge independent, but the bare winding integrated over a *part* of the surface need not be. One local gauge-invariant representative uses
$$
 \Theta=T^{-1}(dT+[\tau a,T]),\qquad F=\tau\,da,\qquad
 {\cal W}=\frac1{24\pi^2}\operatorname{tr}
 [\Theta^3-3\Theta\wedge(F+T^{-1}FT)] .
$$
Powers use exterior products. All factors transform by conjugation. For $\theta=T^{-1}dT$ and $k=\operatorname{tr}[(\tau+T^{-1}\tau T)\theta]$, differentiation gives $dk=\operatorname{tr}[(T^{-1}\tau T-\tau)\theta^2]$. Expansion therefore gives
$$
 {\cal W}=\frac{\operatorname{tr}(\theta^3)}{24\pi^2}
          -\frac{d(a\wedge k)}{8\pi^2}.
$$
The first term is pullback of normalized group volume, hence closed. The second changes only a boundary contribution on the spatial three-sphere with a global potential. This defines an enclosure diagnostic. Other invariant exact forms could change its local partition. No new term is added to the action.

For a moving region $D(t)$ and boundary velocity $v$, Stokes' theorem gives
$$
 \frac{d}{dt}\int_{D(t)}{\cal W}
  =\int_{\partial D(t)}\iota_{\partial_t+v}{\cal W}.
$$
Use the rest frame with proper time at the cut, two orthonormal tangent directions and boundary generator $b=\partial_t+v$. Let $K$ bound the spatial operator norm of $\Theta$ with $|i\boldsymbol\sigma\cdot y|=|y|$. Let $P=|\Theta(b)|$, $B$ bound the spatial magnitude of $da$, $B_n$ its magnitude on the tangent plane, and $E_\parallel$ the tangential norm of $\iota_b da$. In these conventions
$$
 |{\cal W}_{\rm space}|\le\frac{K^3+KB}{2\pi^2},\qquad
 |(\iota_b{\cal W})_{\rm cut}|\le
 \frac{P(K^2+B_n)+K E_\parallel}{2\pi^2}.
$$
Indeed the cubic trace gives a determinant. The field term contracts a unit-ball vector from $(\tau+T^{-1}\tau T)/2$ with the columns of $\Theta$. These bounds apply on a smooth deformed metric as well. The second gives a sufficient retention test by integrating over swept area and time. Exact cancellation may occur even when this upper bound is positive.

A region carrying signed winding $w_D$ needs volume at least $2\pi^2|w_D|/(K^3+KB)$. For a unit link on a round three-sphere this requires $(RK)^3+(RK)(R^2B)\ge1$, sharp for the unit group map at $B=0$. If the complement of a charge enclosure has volume $V_o$, that enclosure must carry at least $1-V_o(K^3+KB)/(2\pi^2)$ in absolute value when the right side is positive. A positive lower bound on charge probability per volume in the complement converts a probability tail into such a volume bound. Finiteness alone gives no such gradient or probability control.

## A charge pattern that moves with the winding

Use the intrinsic [round spatial chart](bubble_transport.md), with metric $R(\eta)^2[-d\eta^2+d\chi^2+\sin^2\chi\,d\Omega^2]$ and arbitrary positive smooth radius. This comparison uses conformal time $\eta$ on the reconstructed spacetime. Put $c=\cos\chi$, $s=\sin\chi$, $z=s\cos\theta$, $V=2\pi^2R^3$, and rotate two embedding coordinates,
$$
 c'=c\cos\lambda+z\sin\lambda,\qquad
 z'=z\cos\lambda-c\sin\lambda,\qquad
 \chi'=\arccos c',\qquad\phi'=\phi-\lambda .
$$
Here primes label moving coordinates. Use the corrected [launch dipole](flow_winding.md#where-local-conservation-fails) $C=-8/9$ at $\lambda=0$, but change the rest columns as a test of persistence. Choose any $0<d<1-|C|$ with $|3d/C|<1$, and set $\dot\lambda=3d/C$ in conformal time. The illustrative half-ceiling $d=1/18$ gives $-3/16$. This is a transport control, not a fitted angular frequency.

Write $U_\pm=\cos(\chi/2)I\pm i\sigma_r\sin(\chi/2)$ in the polar spin frame. The smooth Killing spinors extend in a regular frame at each pole. Use one occupied leg and subtract one reference leg, both of charge $q$, with $\sigma_z\xi_\pm=\pm\xi_\pm$,
$$
 \Psi=\frac1{\sqrt V}\binom{A U_-\xi_+}{B e^{-i\lambda} U_+\xi_+},
 \qquad\Psi_{\rm ref}=\frac1{\sqrt V}\binom{U_-\xi_-}{0},
 \qquad A^2+B^2=1+C c',\quad 2AB=d,\quad A>B>0 .
$$
The symbols $A,B$ here are real amplitudes. The legs have unit norm and are pointwise orthogonal. The reference supplies the deficit. Only the occupied leg is used for winding. The charge and physical spatial current measured by the normal observers are
$$
 \rho=\frac{qC c'}{V},\qquad \mathbf j=\frac{qd}{V}\nabla_1 z',
$$
where $\nabla_1$ uses the unit sphere. Directly, $\xi_+^\dagger U_+\boldsymbol\sigma U_+\xi_+=\nabla_1 z-i\nabla_1 c$. Thus a constant real cross amplitude would produce a gradient current, which is incompatible with a static dipole. Instead $\partial_\eta(C c')=3d z'$ cancels $d\Delta_1 z'=-3d z'$ exactly. All scale factors cancel in $\partial_\eta(R^3\rho)+\operatorname{div}_1(R^3\mathbf j)=0$. This is the local test that failed in the earlier projection.

Keep both legs at zero normal gap. With $g=q^2/(\pi^2Z)$ take
$$
 a=-\frac{gC c'}6\,d\eta,\qquad q R^2\mathbf E=-\frac{gC}6\nabla_1 c',\qquad \mathbf B=0 .
$$
Gauss's law follows from $\Delta_1 c'=-3c'$. Ampère's law $-Z\partial_\eta(R^2\mathbf E)=R^3\mathbf j$ holds pointwise, and the field is a gradient with no free transverse wave. This uses one physical field. Conformal scaling is exact for this four-dimensional Maxwell comparison.

The relative map $T=e^{i\lambda\sigma_z}U_+^\dagger U_-$ is precisely $c'I-i\boldsymbol\sigma\cdot\hat r'\sin\chi'$ in the moving coordinates. Consequently the cubic winding is negative uniform volume there. Also $k=4(c'dz'-z'dc')$, so $d(a\wedge k)$ has only the $d\eta\wedge dc'\wedge dz'$ component. It contributes tangential transport and has zero pullback to a cut of constant $\chi'$. Thus every moving latitude has
$$
 \int_{D}{\cal W}=-f,\quad
 Q_D/q=\frac{2C\sin^3\chi'}{3\pi},\quad
 P_{{\rm occ},D}=f+Q_D/q,\qquad
 f=\frac{\chi'-\sin\chi'\cos\chi'}{\pi}.
$$
The moving hemisphere retains winding $-1/2$, signed charge $-16q/(27\pi)$, and occupied probability $0.3113719193$. Local charge can pass through the moving face while its integrated relative flux vanishes. The total signed charge is zero. The pattern is distributed over the sphere. It is not a localized particle solution.

## Which pressure and motion are still required?

The field energy times $R$ is $g C^2/48$ by $\langle \sin^2\chi'\rangle=3/4$. The outward spatial **momentum flux** at the cut is the negative radial tension
$$
 T^{nn}_{\rm EM}=-Z E^2/2=-\frac{g C^2\sin^2\chi'}{72\pi^2 R^4}.
$$
A normal boost by the speed of the cut leaves this component unchanged because $T^{00}=-T^{nn}$ and $T^{0n}=0$. Motion of the face alone cannot remove the tension. For zero total radial traction the other stresses would need the opposite amount. For a continuous field across an internal face, only the jump in traction accelerates the face. This is a local spatial test, distinct from the higher-dimensional material pole condition. The occupied and subtracted axial labels give $1/2-(-1/2)=1$ with zero field angular momentum. A closed parent must also carry $-1$ in these units.

There is an independent **pointwise obstruction to freezing this spin pattern**. At $\chi=\theta=\pi/2$ the directions $U_-\xi_+$ and $U_+\xi_+$ are orthogonal. Remove the volume factor, use the conformal Dirac equation and project the upper residual onto the lower direction and the lower residual onto the upper direction, omitting the scalar phases of the basis. Time derivatives, scalar potential and mass are parallel to each original direction. Spatial derivatives of the amplitudes lie in the radial and polar directions there. Both $\sigma_r$ and $\sigma_\theta$ exchange the two directions up to phases, so these derivatives disappear after projection. The eigenvalues $R D U_\pm=\pm(3/2) U_\pm$ leave transverse terms
$$
 \left(\tfrac32 B e^{-i\lambda},-\tfrac32 A\right),\qquad
 \|\text{transverse terms}\|=\tfrac32 .
$$
At this ring $A^2+B^2=1$. The omitted rate per proper time is $3/(2R)$. Homogeneous expansion cannot cancel it. This rules out this rigid transport under the specified Dirac and Maxwell dynamics. A deforming link, additional field components or different parent transport require their own evolution.

## Why compactness alone cannot pin the link

The [flat control](flow_scale.md#release-the-shape-of-the-knot) moved a reversal to ever larger radii. On the finite three-sphere compress a degree of magnitude one into angular radius $\delta$ instead. With $f=\min(\pi\chi/\delta,\pi)$ take $T=\cos f-i\sigma_r\sin f$. This is a globally defined relative map with degree $-1$. A smooth version can round the corner in a shell of width $o(\delta)$, preserving the endpoints. The cap volume fraction $v$ and mean bare squared derivative on the unit sphere are
$$
 v=(\delta-\sin\delta\cos\delta)/\pi,\qquad
 \langle |dT|^2\rangle=(\pi/\delta)^2 v+2\delta/\pi=O(\delta).
$$
This follows by integrating $f'^2+2\sin^2 f/\sin^2\chi$. The peak stretch grows as $\pi/\delta$. A constant left factor makes the map the identity outside. Multiplying a smooth trial's relative map by this insertion can be realized by rotating its upper column at fixed norm, preserving the charge density. It need not preserve the full current or solve the equations. On a smooth finite deformation with bounded metric distortion, bounded fields and bounded shear, the extra quadratic gradient integral is still $O(\delta)$, linear derivative costs are $O(\delta^2)$ and bounded local terms change by $O(\delta^3)$. This is a spatial energy comparison only. A slow Pauli approximation fails at sufficiently large gradients. Neither the deformation nor these bounds supply a physical cutoff, a change of degree without a node, or a dynamical lifetime.
