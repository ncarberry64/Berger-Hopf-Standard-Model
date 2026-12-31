# How two sharp ends divide the flow

[Study](BHSM_SPIKES.md) · [Meaning of the geometry](BHSM_LOCAL_GEOMETRY.md) · [Comparison law](obstacle_flow.md) · [Solver](../src/bhsm/systems/spike_flow.py) · [Tests](../tests/test_systems_spike_flow.py)

**The split follows from the openings and the exterior data once a current law is specified.** The same solution gives nearly circular contours of current intensity near sharp ends and a preference for equal spacing when the two obstructions keep their length. It also shows why those results alone cannot stabilize a knot.

![Streamlines through and around the opening and three local intensity contours at the upper inner tip](../artifacts/systems/spike_flow.png)

For $a=1/4$ and $b=5/8$, panel A traces the computed current at equally spaced stream function levels. The integrated fluxes determine the percentages. Panel B enlarges the marked tip and shows three levels of squared current on 720 rays. The [figure script](../scripts/plot_bhsm_spike_flow.py) renders twice and compares the bytes. Run `python scripts/plot_bhsm_spike_flow.py --check` in the same rendering environment to verify the saved image.

## A local comparison on the accessible side

Use the earlier scalar current law $\mathbf j=\nabla\psi$ with zero divergence and a single-valued potential. On a flat, dimensionless strip $|y|<1$ let the blocked paths be two zero-thickness cuts at $x=0$, $a\le |y|\le b$, with $0\le a\le b<1$. No current crosses either cut or the strip walls. A uniform current $(U,0)$ is imposed at both far ends. These are coordinates for accessible paths on the surface. The locations of the cuts are inputs to this test. Assigning them from pure-energy organization is a separate step.

Write $z=x+iy$, $k=\pi/2$, $S=\sinh^2(kz)$, $A=\sin^2(ka)$ and $B=\sin^2(kb)$. For $0<a<b$ the solution is
$$
 w=j_x-i j_y=U\frac{S+C}{\sqrt{S+A}\sqrt{S+B}} .
$$
Take the two principal roots separately, continuing their product across regions where both change sign. On the cuts $w$ is imaginary. At either wall it is real. It tends exponentially to $U$ in both directions. Analyticity gives zero divergence and curl away from the excluded cuts. Near each end the current has at most an inverse square root singularity, so the local quadratic energy is finite.

A circuit around the upper cut samples equal and opposite tangential velocities along the two faces. Reversing the path direction on the second face makes their contributions add. Requiring the period to vanish gives
$$
 0=\int_a^b\frac{C-\sin^2(ky)}
 {\sqrt{(\sin^2(ky)-A)(B-\sin^2(ky))}}\,dy,\qquad
 C=\frac{\int_0^{\pi/2} s\,d\theta/\sqrt{s(1-s)}}
          {\int_0^{\pi/2} d\theta/\sqrt{s(1-s)}},
 \quad s=A+(B-A)\sin^2\theta.
$$
The lower period then vanishes by symmetry. Uniqueness follows by integrating the squared gradient of the difference of two single-valued potentials. The no-flux and far conditions eliminate the boundary terms, with bounded far offsets and decaying gradients. When the cuts join take $C=0$ by regularity at the former middle opening. When $a=b$ the two cuts disappear and $w=U$.

## How much passes through?

At $x=0$ integrate $j_x$ over $|y|<a$ and $b<|y|<1$ separately. Current conservation fixes their sum at $2U$. The solver removes the endpoint roots with $\sin^2(ky)=A\sin^2\theta$ in the middle and $\sin^2(ky)=1-(1-B)\sin^2\theta$ in the outer passage. With $b=5/8$ and $U=1$ we obtain

| Half opening $a$ | Through | Around both ends | Through share | Excess quadratic energy |
|---:|---:|---:|---:|---:|
| 0 | 0 | 2 | 0% | 0.748360 |
| 1/8 | 0.694772 | 1.305228 | 34.74% | 0.225782 |
| 1/4 | 0.862394 | 1.137606 | 43.12% | 0.117756 |
| 3/8 | 1 | 1 | 50% | 0.050403 |
| 1/2 | 1.126238 | 0.873762 | 56.31% | 0.012354 |
| 5/8 | 1.25 | 0.75 | 62.50% | 0 |

The last row only partitions uniform flow at the same two coordinates. Reversing the drive reverses both currents. Increasing Gauss quadrature from 32 to 64 nodes changes the entries by less than $10^{-12}$. This assesses numerical integration at the listed openings, without estimating the physical adequacy of the comparison.

## Local rounding without an average

Near $z=ia$ write $r=|z-ia|$. Taylor expansion of $S+A$ gives
$$
 |\mathbf j|^2=D_a/r+O(1),\qquad
 D_a=\frac{U^2(C-A)^2}{(B-A)k\sin(2ka)},\quad
 D_b=\frac{U^2(B-C)^2}{(B-A)k\sin(2kb)} .
$$
$D_b$ is the corresponding outer coefficient. The leading term has no angular dependence. Thus at a high level $D_a/\rho$ the radius satisfies $r/\rho=1+O(\rho)$ in each direction up to the two faces. These are open arcs terminating on the cut. The direction of the vector continues to depend on angle.

For $a=1/4$, $b=5/8$ the solver locates the level independently on 128 rays. The sampled ranges of $r/\rho$ for $\rho=0.020,0.005,0.00125$ are respectively $[0.8610,1.2036]$, $[0.9607,1.0432]$ and $[0.9898,1.0104]$. These levels measure the squared current. The stress has directional components. A closed spacetime differential would still need its own identification and regular behavior at finite scale. The ideal tip produces an unbounded intensity as $r\to0$.

## What load follows from the same current?

Use the quadratic comparison energy at fixed far flux. Subtract the unobstructed strip before taking its infinite length limit. Integrating by parts gives the current times half the excess potential drop. Evaluating that drop along $y=1$ gives
$$
 E=\lim_{L\to\infty}\frac12\int_{|x|<L}(|\mathbf j|^2-U^2)\,dx\,dy
 =2U^2\int_0^\infty
 \left[\frac{\cosh^2(kx)-C}{\sqrt{(\cosh^2(kx)-A)(\cosh^2(kx)-B)}}-1\right]dx .
$$
For joined cuts this reduces to $-2U^2\log(\cos kb)/k$. At fixed end flux the stationary functional subtracts the imposed boundary work and has value minus the field energy. Under a local displacement $V$ of the cuts this gives $E'=-\int T:\nabla V$, with $T=|\mathbf j|^2 I/2-\mathbf j\otimes\mathbf j$. It has zero divergence off the cuts. When an end advances along the cut the face contributions vanish. On a small circle about that end the outward extension direction $d$ gives $d\cdot T e_r=D/(2r)+O(1)$, using the leading potential $2\sqrt{Dr}\sin(\theta/2)$ up to sign and constant, with angle measured from $d$. Excising the circle changes its normal to $-e_r$. Each extending tip contributes $\pi D$ per unit advance. Hence
$$
 E_a=-2\pi D_a,\qquad E_b=2\pi D_b .
$$
At the quarter opening these derivatives are $-0.6757793$ and $+0.6671239$. Finite differences of the wall integral at step $10^{-5}$ agree within $10^{-8}$. The reaction for a conservative energy convention is $-\partial E$. Identifying this variation with physical pressure would require a mechanical action, units and a specified source of the imposed flux.

## A restoring sign with a precise restriction

Keep each length $\ell=b-a$ fixed and translate the upper cut by $h$ from $a=(1-\ell)/2$, $b=(1+\ell)/2$. Reflect the lower cut with it. The energy derivative is $2\pi(D_b-D_a)$ and vanishes at $h=0$. Let $m=\sin^2(k\ell)$ and use the normalized average with weight $(1-m\sin^2\theta)^{-1/2}$ over $0<\theta<\pi/2$. At the centered point $C=1/2$, $A'=B'=k\sqrt{1-m}$. Differentiating the period formula gives $C'/A'=\langle 1/(1-m\sin^2\theta)\rangle$, by folding the doubled angle in the integral. The integral of the derivative of $\sin\theta\cos\theta/\sqrt{1-m\sin^2\theta}$ vanishes, giving $C'/A'=\langle1-m\sin^2\theta\rangle/(1-m)$. Substitution into the two tip derivatives yields
$$
 E''(0)=\frac{2\pi U^2 m}{1-m}
 \left(2\langle\sin^2\theta\rangle-1\right)>0
$$
for $0<\ell<1$ and $U\ne0$. The strict sign follows because the weight increases with $\sin^2\theta$, whose unweighted mean is $1/2$.

For $\ell=1/4$ the curvature is $0.0213308$. Moving to $h=\pm1/8$ raises the energy from $0.0504035$ to $0.0505916$ while the through shares split to 36.96% and 63.04%. This is a static minimum for one allowed displacement. If length is free, both endpoint derivatives favor shortening each obstruction. The comparison selects neither a finite size nor a sense of circulation. It has no dynamics of the electric contact, no damping law and no proof that a disturbed knot returns.
