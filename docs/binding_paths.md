# Does blocking more of the passing flow cost work?

[Child geometry](BHSM_BINDING.md) · [Earlier sharp ends](spike_flow.md) · [Circulation](spike_period.md) · [Unequal paths](support_routes.md) · [Calculation](../src/bhsm/systems/binding_paths.py) · [Checks](../tests/test_systems_binding_paths.py)

**Blocking more of a maintained current costs work even if the current can redistribute. The number of separate obstructions matters.** With the same total blockage, dividing two equally spaced obstructions into four shorter ones can halve the minimum cost. This gives a reason to ask which changes of the accessible paths the child's intrinsic geometry permits. A positive restoring force on those paths still needs a coupling to the charged state.

## What is held fixed

Use the existing dimensionless comparison on the spacetime side. In the strip $|y|<1$, $n$ segments of $x=0$ exclude flow across $[y_{2i-1},y_{2i}]$, with all endpoints distinct and interior. The incident current is $(U,0)$. Its potential is locally harmonic. Both walls and the blocked portions are impermeable. The current may circulate around each cut. The length $L=\sum_i(y_{2i}-y_{2i-1})$ is the total blocked extent across the flow. No distance, pressure or mechanical spin is assigned to pure energy.

Use one half the integral of the squared current with the empty strip subtracted. At fixed signed fluxes between the blocked portions, the stream function has fixed differences. The [earlier tip variation](spike_skin.md) then counts each advancing end with a positive derivative $\pi D_j$. A single end can be unloaded by an appropriate circulation. The new question concerns the sum when **every blocked interval lengthens by the same increment**, half at each end. Its midpoint remains fixed during this derivative.

## A sharp force for arbitrary openings

Put $k=\pi/2$, $t=-i\sinh(k(x+iy))$, $\theta_j=k y_j$, $t_j=\sin\theta_j$ and $Q(t)=\prod_{j=1}^{2n}(t-t_j)$. As in the [offset calculation](support_routes.md), take the downstream current
$$
 j_x-i j_y=\frac{P(t)}{\prod_j\sqrt{t-t_j}},
 \qquad P(t)=U t^n+\text{terms of degree below }n .
$$
Use principal roots on the downstream side and reflect across $x=0$. The denominator is real on each opening and imaginary on each excluded segment. The $n$ free coefficients set the independent periods. A difference of degree below $n$ giving zero period on every cut has a zero inside each cut by the fixed-sign integral weights there, hence vanishes. The same uniqueness argument applies to specified opening fluxes with their sum fixed.

At each end the squared-current singularity has coefficient
$$
 D_j=\frac{P(t_j)^2}{k\cos\theta_j\,|Q'(t_j)|}.
$$
For a simultaneous increase $d\ell$ of all widths the work derivative is
$$
 \frac{\partial E}{\partial\ell}=\frac{\pi}{2}\sum D_j
 =\sum\frac{P(t_j)^2}{\cos\theta_j\,|Q'(t_j)|}
 \ \ge\ U^2\tan(kL/2).
$$

To prove sharpness, set $\phi_j=\theta_j$ at even indices, $\phi_j=\pi-\theta_j$ at odd indices, numbering from one. Factor the trigonometric polynomial
$$
 \prod_j\sin((\theta-\phi_j)/2)=
 (-1/2)^n\cos(kL/2)
 [P_*(\sin\theta)-\cos\theta\,B(\sin\theta)].
$$
Its degree is $n$. Symmetrizing under $\theta\mapsto\pi-\theta$ gives the polynomial in $\sin\theta$. The antisymmetric part is $\cos\theta$ times a polynomial of degree at most $n-1$. Comparing the highest Fourier coefficients using $\sum\phi_j=n\pi+kL$ gives $P_*$ monic and leading coefficient $\tan(kL/2)$ for $B$. At the endpoints
$$
 P_*(t_j)=\mathrm{sign}(Q'(t_j))\cos\theta_j B(t_j).
$$
For a polynomial $R$ of degree at most $n$, interpolation at the $2n$ roots gives $\sum_j B(t_j)R(t_j)/Q'(t_j)$ equal to the coefficient of $t^{2n-1}$ in $BR$. Consequently $P_*$ is orthogonal to every lower degree in the positive tip weights, and its squared norm is $\tan(kL/2)$. The excess in the bound is exactly the weighted squared norm of $P-U P_*$. There is no choice of the periods that removes this total load for $U\ne0$ and $L>0$.

At the [saved quarter opening](../artifacts/systems/spikes.json), $L=0.75$ and $n=2$. The lower bound is 0.668179 at unit drive. The stored passive solution gives 0.671452. The two opposite senses of unit period give 1.050317 and 1.204872. This is a shape derivative in the comparison law. Neither circulation sign has been identified with electric charge.

## The minimum after redistribution

At fixed $U$, the single-valued potential minimizes the energy over all periods by orthogonality to every additional circulating current. For arbitrary placements and lengths, let $L(s)=\sum_i(\ell_i-s)_+$. Evaluate the passive cost on this family of shapes, keeping all midpoints fixed. Removing $s$ from each width is a comparison of static configurations. No trajectory is evolved backwards.

Integrate the force bound from vanishing cuts to the final lengths. Where a segment first appears, imposing the extra constant-stream condition on it can only increase minimum energy. Since $L(s)\ge(L-ns)_+$,
$$
 E\ \ge\ U^2\int_0^{\max_i\ell_i}\tan(k L(s)/2)\,ds
 \ \ge\ U^2 e_n(L),\qquad
 e_n(L)=-\frac{2}{kn}\log\cos(kL/2).
$$
Divide the strip into $n$ equal cells and center one cut of length $L/n$ in each. Reflecting the centered one-cut solution gives matching currents and potentials across the cell boundaries. Each cell has the [single-cut energy](spike_flow.md) rescaled by $1/n^2$. Summing attains the bound. The result permits reallocation of the flux among every opening.

| Separate blocked intervals at $L=0.75$ | Minimum excess energy at $U=1$ |
|---:|---:|
| 1 | 0.234990 |
| 2 | 0.117495 |
| 4 | 0.058747 |
| 8 | 0.029374 |

Thus a finite upper bound on fragmentation, a minimum separation or a separate cost for creating paths matters. **The blocked fraction alone has no strictly positive lower energy bound when arbitrarily many fragments are allowed.** The zero-thickness approximation may fail before this limit. Even with a fixed count, translation or a change of the charge distribution at unchanged blockage need not pay the cost of extending the cuts.

## What the parent supplies

Three controls have different meanings.

1. **Specified circulation.** The stream values $q_i$ relative to the lower wall are conjugate to periods $\Gamma_i$. Green's identity gives $\partial E/\partial q_i=\Gamma_i$ at fixed total flux. At maintained periods the correct differential is that of $E-\sum_i\Gamma_i q_i$. The terms in $dq_i$ cancel. Thus the instantaneous shape derivative is still the sum of tip loads at the actual current. The global passive minimum above concerns field energy at fixed incident flux.
2. **Specified potential drop.** To change far control, retain a finite baseline cost $R(2U)^2/2$ and subtract the drive work $2UD$, with $D$ conjugate to the total flux. This is the strip excess connected to a baseline $R>0$. The strip alone leaves $R$ unspecified. On the passive lower envelope, $U=D/(2R+e_n)$ and the value after minimizing is $-D^2/(2R+e_n)$. Its derivative in $L$ is $U^2 e_n'$. Its stiffness is $U^2[e_n''-2(e_n')^2/(2R+e_n)]$. At $n=2,L=.75$, positive stiffness at nonzero drive requires $R>0.137751$ to the precision shown. One cannot use stored energy alone at prescribed potential, and identifying this potential with environmental pressure would require a constitutive law.
3. **Always-present pressure.** Take $\Pi$ to mean outward generalized work per unit $L$ on the accessible surface. It would require a normal displacement and area rule to obtain it from the pressure on each side. At fixed $U\ne0$, a constant $\Pi>0$ gives the reduced work $U^2e_n(L)-\Pi L$. Its unique minimizing extent is $(2/k)\arctan(n\Pi/U^2)$. In the two-cut comparison at unit drive the required load is 0.334089 and the stiffness is 0.568025. If pressure itself readjusts, its work derivative must be included as well. These are conditional requirements, without an assigned physical pressure or time law.

## Can this keep the charged child concentrated?

The [previous broadening test](relaxation_spin.md#allow-the-child-itself-to-broaden) lets both angular densities approach their uniform values. Their variable frame and electric cost is $C\lambda^2$ at fixed transverse wave momenta, with $C\simeq0.112355$ in $rH$ for that saved trial. Broadening decreases $\lambda$ from one. It preserves the signed column norms and the supplied rotation representation. There is no existing identification of this change with slit length.

To test a candidate map, suppose a **distinct** route work has a conversion $A>0$ from strip units to $rH$. If already counted in the field action, its response must replace the corresponding terms before using this test. At a centered equal-cell state without opposing load, the exact passive requirement for complete redistribution at fixed $n,U$ is
$$
 \cos(k L(\lambda)/2)\ \le\
 \cos(k L(1)/2)\exp\left[-\frac{kn C(1-\lambda^2)}{2 A U^2}\right] .
$$
The condition prevents the route-adjusted energy from falling along this trial. It does not supply a finite equilibrium.

At an extent already balanced by constant opposing work, the linear stiffness test changes. The first derivative of the net route work vanishes. A smooth change $\Delta L=O(1-\lambda)$ then costs only second order while the angular gain starts at first order. Pressure balance by itself leaves this escape direction open. If instead $\lambda=\cos^2\epsilon$ and the only permitted geometry change has $\Delta L=g\epsilon+o(\epsilon)$, the gain is $2C\epsilon^2$ at leading order. Preventing a quadratic decrease along the fully redistributed branch requires
$$
 A U^2 e_n''(L)g^2\ge 4C.
$$
In the two-cut example this asks for $A U^2g^2\ge0.7912$ in the stated normalization. Neither $A$ nor $g$ is specified by intrinsic twist. A geometry that forces additional departure from optimal spacing or restricts which angular states are admissible could change the test. The derived condition is a constraint on that missing correspondence. No dynamics, irreversible energy transfer or electron size follows from this static comparison.
