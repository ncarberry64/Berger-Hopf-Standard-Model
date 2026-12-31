# Can the signed energy select the excitation?

[Study](BHSM_SELF_ORGANIZATION.md) · [Mechanics and constraints](preparation_dynamics.md) · [Angular vertices](directional_flow_equations.md) · [Control](../src/bhsm/systems/organize_cost.py) · [Tests](../tests/test_systems_organize_cost.py)

The optical model has states of both energy signs. Letting it choose the cheapest state would send it toward finer radial structure as the resolution increases. Even at fixed resolution a higher real stationary column admits a variation that lowers the energy. This rules out a particular selection argument. The actual flow may conserve additional data or fail to reach a cheaper state.

## Keep both signs and all conserved angular inventories

Keep a normalized column $c$ and its reflected partner at fixed winding $n$. The test uses $n=5$. Hold the angular budgets fixed at $(-n,n)$ in the two parent sectors, including the first material momentum, and give the second sector the free orbit means of its rigid population. Diagonal tensor means vanish. Use the same linear optical layer with $I=1/48$ and four bulk shapes, now with the **full** charged and Maxwell stress $P(X)$. No stationary template supplies a counterpressure.

Write $X=(\Re c,\Im c,p,w)$ for the charged data, transverse potential and transverse speed. At each $X$, minimizing out the other variables in the [angular and tensor squares](preparation_dynamics.md) gives

$$
 F(X)=H_0(X)+E_{a,\min}(J(X))-\tfrac12 P(X)^T R P(X),
 \qquad R=\gamma D^{-1}>0.
$$

The angular gradient in $J$ is the shift $\sigma$ and its Hessian is $(L_1+L_2)/(2Z)$. The strain is $d=-RP$. The operator acting on the column is the variation of $H_0+\sigma^T J+d^TP$ **holding these coefficients fixed**. Adding those interaction terms again to $F$ would count work twice. This is a constrained energy comparison. It assumes no instantaneous relaxation in the dynamical equations.

## A test at any real stationary branch

At fixed transverse data write $\nabla_{\Re c} F=4H\Re c$ and $\nabla_{\Im c} F=4H\Im c$. The factor four comes from the pair and the real variation. All matrices entering the column moments are real symmetric. Suppose $Hc=E c$ with $c$ real up to phase. For every real unit vector $z$ take

$$
 c(\theta)=c\cos\theta+i z\sin\theta,\qquad t=\sin^2\theta.
$$

The norm is unchanged. All real quadratic moments interpolate linearly in $t$. The longitudinal charge $\rho$ and angular source $J$ do so as well, including their terms at fixed $p$. The stress can also depend quadratically on $\rho$. Consequently

$$
 F(c(\theta))-F(c)=2(z^T H z-E)t+O(t^2).
$$

For each lower eigenvector of this same $H$ the second derivative in $\theta$ is $4(E_{\rm lower}-E)<0$. The entire imaginary lower eigenspace gives negative curvature and is orthogonal to the phase direction. Thus a real branch with $m$ lower levels has at least $m$ negative directions. A simple eigenvalue automatically allows a real column after a global phase change. This argument leaves a degenerate complex branch and the lowest level undecided. A negative energy direction alone proves neither dynamical growth nor capture. The result concerns the full signed variation space. Additional constraints would require their own derivation and tangent test.

The control checks the expansion at a nonstationary real neutral release. Replace $E$ by $c^T H c$ there. Use the lowest **free** vector for $z$ as a reproducible test direction. To check every power define $\delta\rho,\delta B$ by endpoint differences with $B=J/\sqrt{2Z}$ and set

$$
 P(t)=P_0+\alpha t+\beta t^2,\qquad
 \beta_i=\tfrac12\delta\rho^T G_i\delta\rho,\qquad
 Q=\tfrac12\left(\lambda\sum_l\frac{\delta\rho_l^2}{4l(l+1)}
                   +\delta B^T(L_1+L_2)\delta B\right).
$$

Here $G_i$ is the Gauss matrix of the $i$th [stress vertex](../src/bhsm/systems/directional_vertices.py). The three coefficients after the linear one are $Q+d^T\beta-\alpha^TR\alpha/2$, $-\alpha^TR\beta$ and $-\beta^TR\beta/2$ with $d=-RP_0$. The code checks the resulting polynomial against direct changes in the minimized budget. The test direction and the release define no stationary branch.

## A descending sequence with unchanged sky

At radial order $N$, take the lowest normalized free column with $p=w=0$. Set bulk shape, strain sky, layer displacement and relative rate to zero. Keep the rigid angular populations $-6nu/\sqrt Z$ and $6nv/\sqrt Z$, where $u,v$ are the two ray labels. They retain the specified momenta because $\langle u^2\rangle=\langle v^2\rangle=1/6$. The rigid charged generator is $n$ times the identity per column and the pair difference is $2n$. These are admissible trial data for the energy comparison. They need not solve the steady field or boundary equations.

The [free radial matrix](../src/bhsm/systems/circulation_moving.py) has a single unpaired entry $n+3/2$ in its first block. Each remaining two by two block at $k=1,\ldots,N$ has eigenvalues $1/2\pm(2k+n+1)$. Including the mass coupling $\mu$ gives the lowest level $-\sqrt{(2N+n+3/2)^2+\mu^2}$. Since the rigid sky has no nonconstant angular projection, the full trial cost is

$$
 U_N=-2\sqrt{(2N+n+3/2)^2+\mu^2}
     +\frac{\lambda}{2}\sum_{l\ {\rm odd}}\frac{\rho_l^2}{4l(l+1)}
     +\frac{6n^2}{Z}+B^T A B,\qquad A_j=\frac{3}{j(j+2)}.
$$

* The normalized column density integrates to one. The Legendre bound gives $|\rho_l|\le 2\sqrt{2l+1}$, so the electric cost is at most $\tfrac{\lambda}{2}\sum_{l=1}^{2N+n+1}(1/l+1/(l+1))=O(\log N)$.
* Each fixed [angular moment](directional_flow_equations.md#differential-rotation-from-local-angular-momentum) integrates density and spin components against bounded profiles. Both spin components have absolute value at most the density. With $p=0$, the electromagnetic correction vanishes. Thus $B^TAB=O(1)$ at any fixed finite angular degree.

It follows that $U_N\to-\infty$ in this formal extension. Minimizing over omitted trial coordinates can only lower this upper bound on the infimum. At angular degree five the numerical check gives

| Radial order | Free pair | Electric | Angular | Trial total |
|---:|---:|---:|---:|---:|
| 4 | −29.000000 | 0.000086 | 0.029420 | −28.970494 |
| 8 | −45.000000 | 0.000030 | 0.032788 | −44.967182 |
| 12 | −61.000000 | 0.000015 | 0.035789 | −60.964196 |
| 16 | −77.000000 | 0.000009 | 0.037882 | −76.962109 |

The limit uses a correspondingly refined radial quadrature. It makes no joint limit claim when the angular degree grows. High radial gradients may invalidate the optical approximation. The comparison supplies no physical access path from the release to these states.

## Why unrestricted pressure relaxation is also unsafe

At fixed $c,p$ set $w=s e_0$ for the first transverse mode. The angular source has no dependence on $w$. The raw pressure is $P_0+b s^2$ with $b_i=W_{i,00}/\lambda$. In particular the unit degree-zero shear has $W_{i,00}=4\sqrt3\int_0^1 y(1-y)\,dy=2/\sqrt3$. Therefore

$$
 F(s)-F(0)=(1/\lambda-b^TRP_0)s^2-\tfrac12 b^TRb\,s^4 .
$$

At the order-eight neutral release the coefficients are $315.38367339$ and $-16.74841959$ in optical units. Small transverse speeds initially cost positive energy along this path. Extrapolation to unlimited speeds would send the polynomial to minus infinity even at fixed order. The relaxed strain grows as $s^2$, outside the linear metric regime. This second warning concerns the truncation. It supplies no physical instability or evidence that the excitation decays. A selection rule still needs independently justified accessible states and a dynamical test of restoration.
