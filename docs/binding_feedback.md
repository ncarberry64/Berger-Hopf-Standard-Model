# Can an electric disturbance dislodge the supported state?

[Binding study](BHSM_BINDING.md) · [Reference contact](binding_contact.md) · [Calculation](../src/bhsm/systems/binding_feedback.py) · [Independent checks](../tests/test_systems_binding_contact.py)

**At least 0.91703 of one charge unit remains between the two return tubes through one prescribed pressure cycle.** This estimate lets the charged state leave its reference ray and includes its induced electromagnetic fields. It keeps the metric, return distribution and holding current prescribed. The reference already fails the current and gravity tests. This is a finite-time bound for a supported mathematical example.

## Release the state

Use the phase-rotated optical equation of [the contact calculation](binding_contact.md), so the reference spinor is the constant $\chi$. Add an incident wave

$$
 A_w=\lambda(\cos(2\tau)K_1+\sin(2\tau)K_2),\qquad E_w=-\dot A_w.
$$

This explicit test amplitude uses the saved coupling. It has no calibration to an observed field. The mode has curl $+2$, zero divergence and $\ddot A_w+\operatorname{curl}^2A_w=0$. It supplies a transversely turning electric perturbation to the longitudinal reference. It does not derive the child's intrinsic twist or guarantee the earlier pointwise flow pattern.

Let $\psi=\chi+u$ start at $\chi$. Write $L=-\Delta$ on components in the optical invariant frame. In Coulomb gauge the changed potentials are $V_*+\phi$ and $A_*+A_w+a$, with

$$
 \phi=\lambda L^{-1}(\psi^\dagger\psi-1),\qquad
 a=\lambda\int_0^\tau\frac{\sin((\tau-s)\operatorname{curl})}{\operatorname{curl}}
 \Pi_\perp(\psi^\dagger\boldsymbol\alpha\psi)(s)\,ds .
$$

Here $\Pi_\perp$ excludes gradients. The zero mean in the scalar inverse follows from conserved norm. The induced wave and its velocity start at zero. These are the induced fields of the evolving particle in addition to the prescribed support. Charge continuity supplies the longitudinal Ampere equation. The incident wave and response are included in the Dirac equation throughout.

## Bounds without an angular cutoff

Normalize all integrals by Haar measure, define $\|f\|_{H^s}=\|(1+L)^{s/2}f\|_2$ and put $D=\|u\|_2$, $Y=\|u\|_{H^2}$. At degree $n$ the eigenvalue of $1+L$ is $d^2=(n+1)^2$ with multiplicity $d^2$. Homogeneity makes the sum of squared orthonormal basis values at each point equal to that multiplicity. Thus for $C=(\sum_{d\ge1}d^{-2})^{1/2}=\pi/\sqrt6$,

$$
 \|f\|_\infty\le C\|f\|_{H^2},\qquad \|f\|_4\le\sqrt C\|f\|_{H^1}.
$$

For the second inequality, $(1+L)^{-1}$ is convolution with a kernel of $L^2$ norm $C$, mapping $L^{4/3}$ to $L^4$ with norm at most $C$. Pair with the input and use duality for the square root. The invariant derivatives commute with $L$, so the same estimates apply componentwise to the gradient. The product rule for $1+L$ gives

$$
 \|fg\|_{H^2}\le4C\|f\|_{H^2}\|g\|_{H^2}.
$$

Use $(1+L)f$ times $g$, $f$ times $Lg$, and twice the product of gradients in $L^4$. These estimates also hold for the real vector current by polarization of its real bilinear form, since $\|\alpha\cdot v\|=|v|$ for real $v$. The changes of density and current each have bounds

$$
 L^2:\ (2+CY)D,\qquad H^1:\ 2(1+CY)Y,\qquad H^2:\ 2Y+4CY^2 .
$$

In $H^1$ use the first derivative product rule and in the linear terms use the constant reference directly. The [invariant curl decomposition](relaxation_transverse.md) commutes with $L$. On the transverse subspace the eigenvalues are $n+2$ and, when $n\ge2$, $-n$. Thus $|\operatorname{curl}|\ge2$, $d/|\operatorname{curl}|\le3/2$ and $|\operatorname{curl}|\le2d^2$ mode by mode.

## Forward comparison

Start five nonnegative variables at zero. Use $Y,D$ also for their upper comparisons and integrate

$$
 \begin{aligned}
 h'&=2\lambda(1+CY)Y,& f'&=\lambda(2+CY)D,& j'&=\lambda(2Y+4CY^2),\\
 D'&=\lambda+f'/3+f/2,\\
 Y'&=2(CH+G)Y+\lambda+
 (1+4CY)\left[\tfrac43\lambda(2+CY)Y+\tfrac32 h\right].
 \end{aligned}
$$

Indeed $\|a\|_{H^2}\le3h/2$, $\|a\|_2\le f/2$, $\|\dot a\|_{H^2}\le j$. Since the first nonzero $L$ eigenvalue is 3, $\|\phi\|_2\le f'/3$, $\|\phi\|_{H^2}\le4\lambda(2+CY)Y/3$, and $\|\nabla\phi\|_{H^2}\le\sqrt{4/3}\,h'$. The Hermitian generator acting on $u$ drops out of the norm derivative in $L^2$. In $H^2$ the free and spatially constant terms commute with $L$, including the incident wave. The commutator with $\mu N(M-I)$ costs at most $2(CH+G)Y$ using $\|\nabla u\|_2\le Y/2$, with

$$
 H=\mu\|\Delta N\|_2\le\lambda\left(1+\tfrac12\sqrt{20/(7(a_0/8))}\right)<0.046,\qquad
 G=\mu\|\nabla N\|_\infty\le\frac{\lambda(1/2-3a_0/4)}{\sqrt{K(3a_0/4)}}<0.00499 .
$$

Here $a_0=1/32$ is the outer tube coordinate. The first bound uses $\int_0^1(S')^2=10/7$, two collars each of width at least $a_0/8$, and $|y-1/2|\le1/2$. Treat the two induced potentials multiplying $\chi+u$ as sources in $H^2$. These estimates also justify local existence by iteration of the free Dirac and Maxwell integral equations in $C_\tau H^2$. Products and the scalar inverse are locally Lipschitz there. The bounded comparisons permit continuation across the interval.

The [integer calculation](../src/bhsm/systems/binding_feedback.py) rounds positive products and step lengths up in units of $10^{-12}$, using $C<1.283$, $\lambda<0.003167$ and the bounds above. On each of 4,096 steps up to $6.284>2\pi$, bound the full step first by its initial upper value plus the step length times the rate at a fixed enclosing box. The trial value stays strictly inside the box. Monotonicity then permits the tighter rate at that trial value for the endpoint. The order of the saved columns is $Y,h,D,f,j$. The final bounds give $Y<0.03390$, $D<0.020461$, $j<0.000591$. Output decimals are summaries. The interval argument uses the integer values before display rounding.

## What the estimates protect

* **Regional charge.** The integrated density change is zero. On any fixed region the change has magnitude at most half the full $L^1$ difference, at most $D$ by Cauchy–Schwarz and unit norms. The reference has 0.9375 inside, the compensator stays outside, and $0.9375-D>0.91703$ throughout.
* **Axial expectation.** The point-fixing generator is $J_3-m+S_3/2$ with spectator weight $m$. Its difference from the reference eigenvalue has block norm at most $n+1$. Cross terms vanish and the expectation changes by at most $DY<0.000694$. This is the particle contribution in a supplied representation. Total angular balance of the supports is untested.
* **Electric contact.** Projection on $E_w/|E_w|$ stays above $2\lambda-G-C(\sqrt{4/3}\,h'+j)>0.000252$. For the integrated curl pairing, gradients are orthogonal to curls. With $\|\operatorname{curl}\dot a\|_2\le2j$ one obtains $\int E\cdot\operatorname{curl}E\,d\nu\ge2(2\lambda)^2-4(2\lambda)j-2j^2>0.0000645$. This tells us the net handedness. It does not fix the direction or local curl at every point.

The pressure and work history in the reference calculation concerns the unperturbed fields. The charge bound here uses the same prescribed geometry with a disturbed field. Neither history demonstrates attraction after a disturbance, dissipation or unlimited persistence.
