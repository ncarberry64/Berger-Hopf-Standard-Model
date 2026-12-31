# A moving skin and a stable outline

[Equilibrium study](BHSM_EQUILIBRIUM.md) · [Measurement](../src/bhsm/systems/equilibrium_surface.py) · [Tests](../tests/test_systems_equilibrium.py) · [Results](../artifacts/systems/equilibrium.json)

**Seed + local spacetime + hypersphere surface dynamics = particle.** Norman P. Carberry uses the skin of flowing water to explain the distinction between a pattern and the portions of material occupying it. In BHSM the seed is pure-energy geometry. The spacetime around and between its features continually changes. The particle is the sustained organization of the three contributions. The sphere in this proposal describes the settled envelope at the observation scale. The seed can have gaps, spikes or a loop.

This interpretation assigns continual pressure to forward time on the hypersphere. Treat that as a proposed physical origin. A direction of time alone gives neither the magnitude of a stress nor its change with displacement. We can test the consequences for a regular surface while leaving that conversion explicit.

## What stays steady as the averaging interval grows?

Use every window of $w$ successive whole trips in [the finer reconstruction](equilibrium_memory.md), including every possible starting trip. Write $X_w(n)$ for its mean vector. Compare it with the next disjoint mean, allowing the pair to start anywhere. Quantify the largest change as

$$
 C_X(w)=\max_n \frac{\|X_w(n+w)-X_w(n)\|}{\|\bar X_{\rm run}\|}.
$$

The denominator is the magnitude of the mean over the entire segment, common to every width. First average vectors, then take their lengths. $F$ is the surrounding angular differential with uniform rotation removed. $a$ is the vector of four directional strains. The imbalance column is the worst relative directional force residual over **all** the windows, including the ones with no disjoint successor.

| Trips per window | Pairs compared | Largest change in $F$ | Largest change in $a$ | Largest imbalance | Range of mean charge contrast |
|---:|---:|---:|---:|---:|---:|
| 1 | 287 | 99.79% | 0.214% | 0.214% | 0.85194–0.86350 |
| 6 | 277 | 13.85% | 0.367% | 0.200% | 0.85304–0.86292 |
| 36 | 217 | 1.26% | 0.846% | 0.157% | 0.85508–0.86257 |
| 72 | 145 | 1.87% | 0.905% | 0.080% | 0.85645–0.86224 |
| 144 | 1 | 0.41% | 0.871% | 0.030% | 0.85837–0.86149 |

Over trips 433–864 the worst consecutive 36-trip changes were 2.07% for the differential and 3.51% for strain. The corresponding values over the untouched continuation from 864 are 1.24% and 0.84%. The scale effect survives the restart comparison. A slow change in strain remains visible. Longer windows can increase some of the changes and supply fewer independent comparisons. The last line compares only two halves. These are measurements in time. Spatial smoothing needs a separate size and shape test.

The [integrated pressure equation](recurrence_pressure.md#mean-force-balance-including-the-passing-rays) gives the reason for part of this effect. With $H=wT$, $D=\operatorname{diag}(44/5,8,1688/35,48)$ and $P$ the projected load,

$$
 D[a]_H+\sqrt{\gamma}[P]_H
 =-\Delta(\dot a+\langle Lh\rangle)/H.
$$

Here $Lh$ accounts for momentum in the passing rays. Divide the left side's norm by $\|\sqrt\gamma[P]_H\|$ for the table. Bounded endpoints give a uniform $O(1/H)$ absolute residual even when the pressure varies. The full 288-trip relative residual is 0.00819%. A small residual alone cannot demonstrate stability. Both the loading and the responding shape could drift together.

## Where the uniform pressure enters

Each of the [four retained tensors](directional_flow_equations.md) has zero trace, including the degree-zero diagonal tensor. The largest numerical trace is $2.23\times10^{-16}$ or smaller. Consequently a pressure $p_t I$ has zero **direct** contraction with each. The prescribed isotropic background already affects their stiffness, contributing $0.8$ to their squared frequencies. Its existence does not establish how forward time would generate or maintain its pressure. The time-averaged degree-two strains have 5.15% of the four-component amplitude. These are projections of the parent deformation. They cannot be read as the local envelope's radius or its deviation from a sphere.

A constant uniform pressure outside a closed skin does work $-p_t\,dV$ on it. Over a cycle returning to the same volume its net work is zero. If it acts equally on both sides, its contribution to the pressure jump vanishes. A persistent confining load can therefore be present without supplying the work lost to mixing. Replenishment from a moving parent would require tracking the correlated changes of stress and motion, or another measured influx. Use both sides of the [local boundary](spike_skin.md) and keep their exchange separate from the parent inventory.

## A spatial test on the hypersphere

Extend the earlier [planar shape calculation](spike_skin.md#what-a-closed-differential-would-require) to a regular two-dimensional skin in a three-dimensional spatial slice. This is a conditional comparison using the [interface area term](../theory/bhsm_covariant_bubble_interface_mechanics.md) on the spacetime side. It requires an effective constant positive tension $\sigma$ and a locally homogeneous hypersphere of curvature radius $L$ held fixed during the displacement. A resolved material skin needs its own stress response. Counting the same stress again as tension would duplicate support.

For geodesic radius $r$ put $s=L\sin(r/L)$. Then $A=4\pi s^2$ and $V'=A$. Let $U(V)$ denote the energy of the organized interior after allowing the specified local adjustments. The outward pressure is $p_i=-U'(V)$. For constant exterior pressure the work potential is

$$
 W=\sigma A+U(V)+p_t V,\qquad
 W'/A=2\sigma s'/s-(p_i-p_t).
$$

This gives two distinct tests at a proposed equilibrium. For a reversible, quasistatic response with positive inertia they are

$$
 \boxed{p_i-p_t=\frac{2\sigma}{L}\cot(r/L)},\qquad
 \boxed{-\partial_r(p_i-p_t)>\frac{2\sigma}{s^2}} .
$$

The second follows by differentiating the first expression for $W'/A$ at its zero, using $(s'/s)'=-1/s^2$. The value of the pressure sets balance. The **response** to compression determines whether the radius tends back toward balance. A constant pressure difference alone fails this radial test. A conserved volume would exclude this disturbance, but a constantly exchanging skin needs a reason to keep its volume. The [parent scale test](selection_scale.md) addresses another radius.

For a small normal displacement $u$ on the unit direction sphere, the area element is $s(r+u)^2\sqrt{1+|\nabla u|^2/s(r+u)^2}\,d\Omega$. Expand it and $V$ to second order at balance to obtain

$$
 \delta^2 W=\sigma\int (|\nabla u|^2-2u^2)\,d\Omega
       + U''(V)s^4\left(\int u\,d\Omega\right)^2 .
$$

The first directional harmonic moves the center. For harmonics of degree $\ell\ge2$, a small imposed net load $f_{\ell m}$ produces the linear static response

$$
 u_{\ell m}=\frac{s^2 f_{\ell m}}{\sigma(\ell-1)(\ell+2)} .
$$

At equal forcing the degree-eight displacement is only $4/70$ of the degree-two displacement. Fine irregularities can coexist with a much smoother outline. **An exact sphere requires the nonspherical loads to cancel at the surface**, including any anisotropic reaction, and tangential traction to balance. The comparison predicts suppression of fine detail with no chosen numerical tension. It does not supply the required pressure law.

For a moving hypersphere or delayed reaction, keep the full time-dependent force and check the response to perturbations, including phase lags and the work of the moving geometry. A positive static stiffness alone permits oscillation or dynamic instability. The next physical test is to derive the outward response from what the seed redirects and retains during expansion and compression, with the incoming pressure measured on the same local skin. This scalar equation is absent from the four directional observations.
