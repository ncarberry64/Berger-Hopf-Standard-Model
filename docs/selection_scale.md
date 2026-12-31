# Does the stationary pressure restore the parent’s overall size?

[Selection study](BHSM_SELECTION.md) · [Stationary parent](circulation_streams.md) · [Charged stress](circulation_stress.md) · [Calculation](../src/bhsm/systems/selection_scale.py) · [Checks](../tests/test_systems_selection_scale.py)

**The pressure of the saved population changes in the wrong direction to restore a uniform scale disturbance.** An expanding example accelerates outward, and a contracting example accelerates inward. The gravitational constraints admit both initial displacements under the comparison assumptions. In a linear test the response of other sectors would have to overwhelm a positive volume term to reverse this behavior. A full evolution with changing shape remains open.

Use the earlier optical frame, unit-normalized three-sphere average $\langle\cdot\rangle$, $R$ as length and time unit, and fitted equilibrium profile $S(y)$ with mean one. Keep $\gamma=\lambda/3=0.001055429$, $\ell=\Lambda R^2\simeq1.49999999998385$ and $\mu=m_{\rm particle}R$ fixed. In gravitational equations absorb $2\pi^2R^4$ into physical stresses. Write $E,P_i$ for the total stationary optical energy and principal pressures, including the same [ray population](circulation_streams.md). In this frame the total spatial stress is diagonal. The signed scalar density of the two charged columns is $m$. Thus

$$
 E-\sum_iP_i=\mu S m,\qquad 6(S-\Delta S)-4\ell S^3=\gamma\mu m.
$$

These are the fixed-mass comparison and the previously inferred gravity parameters. No new parent distribution or cosmological term is chosen after the disturbance.

## What moves on the initial slice

Displace the spatial metric to $s^2 d\Omega_3^2$. Keep the occupation on the same canonical phase space, the Maxwell potential and electric displacement, and the two volume-normalized spinors as initial data. The orthonormal energy of a massless ray scales as $1/s$ at fixed spatial covector and the phase volume supplies another $s^{-3}$. The direction and optical moments at launch are unchanged. Maxwell stress has the same dilution. The rescaled Dirac Hamiltonian changes by $\mu(s-S)M$ in the conformal clock. In the symmetric stress the extra spatial connection terms cancel under symmetrization, and the mass term contributes no momentum because $\{M,\alpha_i\}=0$. Consequently the new physical densities at launch are

$$
 \rho=\frac{E+\mu(s-S)m}{s^4},\qquad p_i=\frac{P_i}{s^4}.
$$

The total momentum remains zero, including the opposite momentum of the same rays. The Gauss constraint is unchanged in canonical variables. Subsequent matter motion is free to change these moments. These formulas prescribe the initial data only.

Take an isotropic extrinsic curvature with uniform normal expansion rate $h$ per spatial direction. This solves the momentum constraint. The Hamiltonian constraint reads

$$
 3s^2-2s\Delta s+|\nabla s|^2+(3h^2-\ell)s^4
   =\gamma[E+\mu(s-S)m].
$$

An arbitrary homogeneous displacement and arbitrary initial speed would generally violate this equation. Linearize its residual at $S,0$. Using the static trace, the derivative in direction $\eta$ is
$$
 4\eta\Delta S-2S\Delta\eta+2\nabla S\cdot\nabla\eta
 =-2\operatorname{div}\left(S^3\nabla(\eta/S^2)\right).
$$
Thus the correct first displacement is $\eta=S^2$. The speed enters only at second order.

Write $s=S+\alpha w$, $w=S^2(1+\alpha u)$ with mean-zero $u$, and $h^2=\alpha^2 H$. Subtract the equilibrium and divide by $\alpha^2$ before numerical evaluation. The result is

$$
 -2\operatorname{div}(S^3\nabla u)+Q+3Hs^4=0,\qquad
 Q=(3-6\ell S^2)w^2-2w\Delta w+|\nabla w|^2
   -4\ell\alpha S w^3-\ell\alpha^2w^4 .
$$

Set $H=-\langle Q\rangle/(3\langle s^4\rangle)$ and invert the nonconstant part in Legendre modes using $-\Delta=4k(k+1)$. The 16-mode calculation gives a residual below $10^{-11}$ on the grid after division. The positive 0.1% example gives the same printed expansion rate with 20 modes. These are numerical checks around the fitted solution. In the uniform radiation limit $S=1,\ell=3/2,\mu=0$, the exact result is $h^2=(1-s^{-2})^2/2$.

## Follow the force without resetting the streams

Choose the branch with velocity directed away from the static size. The opposite sign of velocity is also allowed on either initial slice. For a small freely falling ball of normal observers, the initial acceleration of its linear size divided by its size, with derivatives in proper time, is

$$
 {\cal A}=\ell/3-\gamma(\rho+\sum_i p_i)/6 .
$$

This follows from the timelike focusing equation with zero initial shear and vorticity. The three pressure components matter even though the table shows just the normal one. The table uses the reference-volume average of that physical pressure.

| Scale displacement $\alpha$ | Mean normal pressure | Normal expansion $h$ | Initial acceleration across the slice, rounded |
|---:|---:|---:|---:|
| −0.001 | 475.64072 | −0.00141634 | −0.00200501 |
| −0.00001 | 473.75996 | −0.00001414 | −0.00002000 |
| 0 | 473.74101 | 0 | approximately 0 |
| +0.00001 | 473.72206 | +0.00001414 | +0.00002000 |
| +0.001 | 471.85078 | +0.00141210 | +0.00199501 |

Increasing the scale dilutes the positive energy and pressure while leaving $\ell$ unchanged. Decreasing it strengthens their gravitational attraction. A steady flux and a restoring force are different properties.

## Allow general linear changes of shape

One projection survives the release of conformal symmetry. Use lapse $S$ fixed in space, zero shift, background spatial metric $q=S^2d\Omega_3^2$ and time $\tau$ in this slicing. Set $b_i=\delta q_{\hat i\hat i}/2$ in its orthonormal principal frame, $d=\sum b_i=\delta\log\sqrt{\det q}$ and $X=\langle S^2 d\rangle$. Off-diagonal and spatially varying changes are allowed. At first order the expansion perturbation is $d'/S$.

Let $\theta$ be the normal expansion scalar and $p$ the sum of the three physical pressures. The linearized normal focusing equation and Hamiltonian constraint on a static background give
$$
 \delta\theta'=\delta(\Delta_q S)-\tfrac12 S\,\delta{\cal R}_3+
 \tfrac12\gamma S\,\delta(\rho-p),\qquad
 \delta{\cal R}_3=2\gamma\delta\rho .
$$

Integrate in $dV_q=S^3d\nu$. The first integral becomes $-\int d\,\Delta_q S\,dV_q$. Two integrations by parts in $\int S\delta{\cal R}_3$ give the contraction of $\delta q$ with
$\nabla^2 S-q\Delta_q S-S\,{\rm Ric}_3$.
The terms containing $\Delta_q S$ cancel. By the static spatial Einstein equation,
$$
 S\,{\rm Ric}_3-\nabla^2 S
 =S\big[\ell q+\gamma(P_{\rm physical}+\tfrac12(\rho-p)q)\big].
$$

Null streams and Maxwell fields are trace free for any direction distribution. The fixed-mass Dirac trace is the canonical signed scalar density divided by the physical volume. Hence $\delta(\rho-p)=\mu\delta m/S^3-(\rho-p)d$, canceling the explicit trace term. The exact linear projection in this slicing becomes

$$
 X''=\left\langle S^2\sum_i \left(\ell S^2+\frac{\gamma P_i}{S^2}\right)b_i\right\rangle
      +\frac{\gamma\mu}{2}\langle S\,\delta m\rangle .
$$

This is a relation on solutions of the linearized equations. It never imposes isotropic pressure on the perturbation. In particular for $\delta s=S^2$, $b_i=S$ and $\delta m=0$ at launch, the fitted $X''/X$ is **1.999999999968**. This is an initial force ratio. It is not a measured growth exponent.

Write $D_q=\langle S^2\sum_i |b_i|\rangle$ and $D_\psi=\|\delta\psi_+\|_2+\|\delta\psi_-\|_2$ for the two canonical unit columns. The unit norm of the mass matrix gives $|\langle S\delta m\rangle|\le 2\max S\, D_\psi$. The numerical coefficient bounds for the fitted profile give
$$
 |X''-2X|\ \le\ (1.078\times10^{-10})D_q+(4.707\times10^{-7})D_\psi .
$$

For the metric bound substitute the stationary pressures into the coefficient minus two. With $a_i$ the round Hessian entries of $S$ it becomes
$2\ell S^2-3+2(\Delta S-a_i)/S+(4{\bf1}_{i=r}-1)|\nabla S|^2/S^2$.
Recover the nonconstant polynomial coefficients from $\Delta S$. For an orthonormal shifted Legendre mode $k$, its value is bounded by $\sqrt{2k+1}$ and its derivative by $k(k+1)\sqrt{2k+1}$. Also $|\Delta S-a_i|\le|\Delta S|+2|S_y|$. These bounds cover the fitted polynomials between nodes. There is no interval certificate for the equilibrium calculation.

A first reversal of an initially expanding positive $X$ needs $X''\le0$ somewhere before the turn. This would require at least one of the two response norms to exceed roughly **4.24 million times $|X|$** in these normalizations. The same comparison holds with signs reversed for contraction. This is an obstruction for perturbations that remain comparable to the scale displacement. There is no bound here on the subsequent ratios, on additional sectors with nonzero trace or on nonlinear terms.

## Why a scalar-only evolution would be misleading

For a history restricted to $s^2(-d\tau^2+d\Omega_3^2)$ the trace alone implies
$$
 \bar s''=-\bar s+\tfrac23\ell\langle s^3\rangle
          +\gamma\mu\langle m\rangle/6
 \ \ge\ -\bar s+\tfrac23\ell\bar s^3-\gamma\mu/3 .
$$
This uses positivity, convexity and $|\langle m\rangle|\le2$. For $\bar s>1+7.845\times10^{-8}$ the lower bound is positive. An expanding solution restricted to this form could not turn there.

However, the difference of the two angular Einstein equations in that metric is $-4s\,\partial_y s=\gamma(P_1-P_2)$ in optical units. Time derivatives enter isotropically. Under our perturbation the optical pressures are unchanged at launch, whereas the geometric side changes by $-12\alpha S^2\partial_y S+O(\alpha^2)$. The background trace varies with position, so $S$ is not constant. This is a first-order obstruction for an exact nonconstant equilibrium. The sampled coefficient is about $7.0\times10^{-11}$, evaluated as a difference of geometry terms before subtraction from any fitted stress. It would be inappropriate to infer such a small mismatch from the absolute residual of the earlier numerical source alone.

These constraint data therefore require more general metric evolution. The scalar trace inequality cannot be promoted to a full instability proof. The initial pressure response and the general linear projection are the tests to carry into a coupled recovery calculation.
