# The first mean torque coupling both angular directions

[Result](BHSM_TWO_AXES.md) · [Reflected fields](axis_reflection.md) · [Mixed harmonics](mixed_bends.md) · [Integrated equations](axes_balance.md) · [Code](../src/bhsm/systems/axes_return.py) · [Combined record](../artifacts/systems/two_axes.json)

## Six freely phased waves

Start from the same occupied winding-five branch as [the angular exchange study](BHSM_MOMENTUM_EXCHANGE.md). Keep both $e^{i\phi}$ and $e^{i\psi}$ with independent complex coefficients $a_i,b_i$. A first-circle mode has frequency $z_i$, its reflected partner $-\bar z_i$. The sign of a real carrier changes under the reflection and both growth rates are positive. A reflected primary is a basis choice. Its launch amplitude remains free.

The latitude windows include both entire angle circles. The averaged endpoint of a cap is determined by its proper-volume share on that slice. A mixed quadratic field has key $(1,\pm1)$ or its negative. It cannot contribute linearly to the angular integral, including the displacement of a cap boundary. An odd number of primaries also cannot give the zero spatial key. Hence at quadratic order the two responses share one background and add after exchanging the region labels. No mixed-mode torque has been discarded at this order.

Use $K$ with the electromagnetic potential removed and the moving-edge balance of [the charged calculation](charged_exchange.md). In the stationary senses of each region let $S$ swap upper and lower entries and leave the three whole squared contrasts unchanged. If $M$ is the first-axis matrix of changes of means, the combined reading is

$$
a^\dagger M a + S\left[(\bar b)^\dagger M\bar b\right].
$$

Here amplitudes are expressed in units of the three reference magnitudes divided by 16, with those units included in $M$. For coefficient $C_{ij}$ of $a_i^* a_j$, multiply by $(\exp d-1)^2/d$ with $d=-2\pi i(z_j-\bar z_i)/\bar N_0$ for stationary mean lapse $\bar N_0$. This is the exact interval integration at this order. The [time series](../scripts/bhsm_two_axes_figure.py) uses the corresponding exponentials. The independent quadrature test uses the original angular archive and checks these changes and the lengths of the intervals when both rotations increase. Rate zeros are bracketed on 1024 and 4096 subdivisions. Closely spaced extra crossings cannot be ruled out solely from sampling.

For each desired positive form $H$ set $s_i=H_{ii}^{-1/2}$. The [comparison](../scripts/bhsm_two_axes.py) checks the lower bound

$$
\min_i\left[0.99 H_{ii}-1.01\sum_{j\ne i}(|\Re H_{ij}|+|\Im H_{ij}|)s_j/s_i\right]>0.
$$

This is a diagonal similarity followed by the eigenvalue disk bound. A [separate test](../tests/test_systems_axes_return.py) recomputes each scaled inequality using exact fractions on the stored decimal matrix entries. The unscaled sufficient test was inconclusive for several wider windows. Scaling leaves the eigenvalues unchanged. The margin includes a 1% component variation on each final Hermitian form. This is a numerical sensitivity check on the retained matrices. It does not bound the error of the field truncation.

Write $D$ for the change of the two oriented $K$ means together and $G$ for the frame term. The tested forms are $-D$, $-G$, $0.9G-D$, the loss of combined signed current, and the increases in the volume-normalized squared contrasts of charge, electromagnetic fields and shear. At both primary orders and both widths all seven have positive margins. Since each summed quantity is unchanged by $S$, this settles its quadratic sign for every nonzero mixture of the six amplitudes. Moving either time window forward multiplies each initial amplitude by its own nonzero exponential. This preserves definiteness of the quadratic forms as a congruence transformation, without implying that the expansion remains ordered indefinitely.

## Positive passing distribution

The [optical check](../scripts/bhsm_axes_brightness.py) reconstructs the linear brightness and each angular pair through degree two. Include both direct transport and transport induced by the new geometry before taking absolute values. The incident frequency signs, reversed orbits and opposite angular keys use the same [axis map](axis_reflection.md). Sum the absolute contributions at each orbit node, counting the conjugate once more only for a distinct image. Each product receives its maximum exponential growth over the two intervals, evaluated at optical time $4\pi/\bar N_0$. The correction of the normal clock first changes the linear optical contribution at cubic order.

For stationary brightness $I_0$ and absolute envelopes $L$ for first degree, $Q$ for same-axis degree two and $C$ for the two mixed sets, a lower bound for the retained brightness ratio is

$$
1-\max_{\rm nodes}\frac{s L+s^2(Q+C)}{I_0}.
$$

The scale $s$ multiplies all reference/16 amplitude limits. The [stored results](../artifacts/systems/axes_brightness.json) apply for all smaller magnitudes and all phases.

| Primary order | Optical nodes | Reference/16 | Reference/32 | Reference/64 |
|---|---:|---:|---:|---:|
| 16 | 180,000 | 0.89536 | 0.95458 | 0.97901 |
| 24 | 399,776 | 0.89008 | 0.95211 | 0.97782 |

The table rounds the computed bounds to five decimal places. A positive result on the nodes cannot certify the full continuum or a later, larger disturbance. No renormalization or clipping of the brightness enters the calculation.

## Computing the mixed fourth degree

The first mean correction connecting the two planes has one positive and one negative index from each. For one family on both axes the only such monomial is $|a_i|^2|b_i|^2$. This restricted comparison retains *all* terms of the mean through degree four for that family. A general six-amplitude history also has cross-family beats $a_i^* a_j b_k^* b_l$ that are outside this part of the calculation.

1. Retain both induced means and the two [mixed sector solutions](mixed_bends.md) including matter sidebands, Maxwell, lapse, scale, strain and shift. Carry both signs of every angular and temporal label. The Hamiltonian transport now differentiates and inverts with the actual pair of wave numbers of each subproduct.
2. Drive the first-circle response to $A B\bar B$ from the four partitions with two or more blocks. Recover the longitudinal electromagnetic field and check the remaining dipole equation. Use the [reflection](axis_reflection.md) for $B A\bar A$. With the near $-1$ disturbance the cross coefficient in the dominant charged amplitude’s logarithmic growth is $+0.00189656$ at both orders, reproducing [the earlier result](BHSM_MOVING_SUPPORT.md). This checks the cubic drive independently of the new regional measurement.
3. For $A\bar A B\bar B$, include all 14 nonempty proper subproducts in the optical transport and all 14 nontrivial partitions in the local action. Recompute the source before solving the common fourth-order mean. The unknown mean responds through the original linear optical kernel. Add its induced brightness to the direct drive when testing the whole angular balance and optical inventory. The perturbations decay into the past. No extra incoming wave is added.
4. Integrate the charged rotation, crossing, sweep, frame and Lorentz terms on both moving cuts. Measure the current independently and remove the common volume change from each contrast. Only true $(0,0)$ angular coefficients enter the common volume and clock. In particular $(1,-1)$ is a spatial disturbance even though its two indices sum to zero.
5. Use the same normal clock for all sectors. The fourth-degree primitive has the quadratic lapse multiplying the other axis’s quadratic signal and the opposite upper-limit correction. An additive clock constant cancels from the difference of means. Keep the self coefficients from the verified fourth-order archive. Add the exchanged self term on the other circle.

[Solver](../scripts/bhsm_axes_return.py) · [16, near +1](../artifacts/systems/axes_return_16_1.json) · [16, near −3](../artifacts/systems/axes_return_16_2.json) · [16, near −1](../artifacts/systems/axes_return_16_3.json) · [24, near +1](../artifacts/systems/axes_return_24_1.json) · [24, near −3](../artifacts/systems/axes_return_24_2.json) · [24, near −1](../artifacts/systems/axes_return_24_3.json)

## Unequal magnitudes and later intervals

For one matched family let $x,y$ be the two squared initial amplitudes relative to their respective reference/16 values. An oriented row has the form $A x+B y+C x^2+(S C)y^2+E xy$. For a pair sum or a whole contrast, $S$ acts trivially. Orient each tested change as a loss of rotation or current, or as an increase in a squared contrast. For $0\le x,y\le1$,

$$
\frac{\Delta}{x+y}\ge\min(A,B)+\min(C,0)+\tfrac12\min(E,0),\quad x+y>0.
$$

This follows from $x^2+y^2\le x+y$ and $2xy\le x+y$. All five margins are positive at both widths, both orders and each family. The 194 later comparisons repeat this test on differences of the proper-time primitives evaluated from the same origin. Their initial bound is reference/64, so quadratic and fourth-degree coefficients scale by $1/16$ and $1/256$. The table of minima in the combined record indexes comparisons beginning at 1. These checks do not model repeated reinitialization or establish stability of the finite nonlinear system.

## Error checks

The [integrated constraints](axes_balance.md) are measured separately. For the mixed fourth-degree coefficient, the greatest absolute excluded mean row over both orders and all families after multiplication by the two squared reference/16 strengths is $1.87\times10^{-15}$ or less at launch. The corresponding maximum absolute whole angular discrepancy is under $1.15\times10^{-15}$ and the number discrepancy under $1.97\times10^{-16}$. These residuals apply to the mixed coefficient alone and have no interpretation as an error bar on the total physical motion.

Before amplitude weighting, the largest excluded fourth-degree mean row for the near $-3$ family is 0.01882 at primary order 16 and 0.01839 at 24. That discrepancy barely improves. The raw near $-3$ cubic dipole residual falls from 0.0681 to $6.03\times10^{-5}$ under refinement. Its charged growth correction changes sign. The wider-window mixed rotation term also changes sign. The weighted loss of the narrow pair survives both projections. The near $+1$ and near $-1$ losses are considerably more consistent across orders. No claim of continuum convergence follows from two resolutions.

[Reproduce and continue](BHSM_CONTINUE.md#continue-with-two-active-angular-directions)
