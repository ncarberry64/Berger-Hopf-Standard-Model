# Where the passing flow goes

[Physical question](BHSM_TWO_CIRCULATIONS.md) · [Measurement code](../src/bhsm/systems/passing_regions.py) · [Results](../artifacts/systems/passing_regions.json) · [Finite evolution](finite_regions.md) · [Independent launch tests](joint_allowance.md)

A region can receive more pressure and lose directed motion at the same time. The first is a second angular moment and the second is a first moment. Their distinction matters for Norman's proposed transfer of a pattern by replacement flow. Here we evaluate the returning sky with the metric, electromagnetic field and both charged columns responding on **one** closed spatial section.

## Normal observers and independent moving boundaries

Use the [same two cuts and time convention](two_cap_charge.md) as for the charged current. For each width the upper and lower boundaries preserve their own fractions of the changing proper volume. No observer is attached to a ray or assigned a different spacetime. The two narrow regions enclose 0.19989472 of the volume together. The bands are what the wider pair adds. They do not overlap the narrow pair. The angular directions compared in the high and low regions are respectively $-\partial_\phi$ and $+\partial_\psi$, normalized with the instantaneous spatial metric. These are the positive directions of the stationary passing flow. The signed charged current uses a different sign convention.

Let $s^2G=s^2 e^Q$ be the spatial metric in the unit reference frame, $a=(V/V_0)^{1/3}$ and $\rho=s/a$. The inherited reference volume $V_0$ equals one to quadrature precision. Let $v$ be a canonical reference direction, $L^2=v^\top G^{-1} v$, and $I$ the transported canonical intensity. The normal observer sees direction $G^{-1/2}v/L$ and intensity $I(L/s)^4$. The angular Jacobian is $L^{-3}$ since $\det G=1$. The component along a normalized positive coordinate tangent is $v_i/(L\sqrt{G_{ii}})$. Consequently the three integrands for the scaled proper moments in the **reference** phase measure are

$$
 e:\ I L/\rho,\qquad m_i:\ I v_i/(\rho\sqrt{G_{ii}}),\qquad
 p_i:\ I v_i^2/(\rho L G_{ii}).
$$

For the high region change the sign of the directed flow. The scaled moments multiply the normal measurements by $a$ before time averaging. Axial momentum has its own lever arm and needs no further factor. Its integrand is $I v_i r_i$ with $r_i=\sqrt y,\sqrt{1-y}$ respectively. Under uniform dilation the changes to $s$ and $a$ cancel. Nothing sets $a$ or its conjugate momentum to zero.

The [ray integration](../scripts/bhsm_passing_regions.py) starts with the original nonuniform sky and the cubic and quartic fields at each primary order. Expand the null Hamiltonian $(1+h)L-\beta\cdot v$ and advect all signed products needed for the spatial mean through degree four. Include the linear response to **every solved output field** at the observable order. Removing that field is appropriate only while forming a drive for a subsequent solve. No new amplitude or frequency is fitted. Only the azimuthal products selected by the complete spatial averages survive.

Project the regular quantities $e,r_i m_i,r_i^2 p_i,J_i$ on shifted Legendre polynomials before integrating over a cap. Divide out the known factors within the cap, far from the pole on which the corresponding tangent vanishes. This avoids selecting or discarding whole rays as a cut moves. For edge shift $\delta=\delta_2+\delta_4$, the moving integral adds

$$
 \sigma\left[X_0\delta+X_2\delta_2+\tfrac12 X_0'\delta_2^2\right],
 \qquad \sigma=-1\ \text{above the cut},\quad +1\ \text{below},
$$

where edge values are evaluated at the original boundary and products are coefficient convolutions. First solve this equation for the volume integral, then use the resulting shifts for each other field. Integrate on the same volume-mean normal clock, including its endpoint corrections. The [report](../scripts/bhsm_passing_report.py) checks 40, 56 and 72 latitude functions.

## A differential change across neighboring regions

Signs below apply to the second mean minus the first for two consecutive normal intervals of length $2\pi$. For every nonzero mixture with each amplitude up to one sixteenth of its reference, no relation is imposed on the three phases. Each sign passed the rational tests on the calculated quartic polynomials with 1% independent variations of the real and imaginary matrix components, for both primary orders and both 56 and 72 latitude functions. Opposite single-mode changes are retained for the mixed rows.

| Region | Energy | Directed flow | Axial pressure | Directed rotation |
|---|---|---|---|---|
| Narrow high | rises | falls | rises | falls |
| Narrow low | rises | rises | rises | mixed |
| Narrow sum | rises | falls | rises | falls |
| Added bands, combined | falls | rises | falls | rises |
| Wider sum | mixed | rises | mixed | rises |

With phases $(0.4,-0.7,1)$ and strengths at the upper limit, the narrow pair's changes in model units are

| Primary order | Ray grid | Energy | Directed flow | Axial pressure | Directed rotation |
|---:|---|---:|---:|---:|---:|
| 16 | $50^2\times72$ | $9.1625\,10^{-7}$ | $-7.1692\,10^{-7}$ | $9.0612\,10^{-7}$ | $-7.4207\,10^{-7}$ |
| 24 | $62^2\times104$ | $9.1869\,10^{-7}$ | $-7.1905\,10^{-7}$ | $9.0870\,10^{-7}$ | $-7.4518\,10^{-7}$ |

At order 24 the wider pair gains $1.6782\,10^{-7}$ of directed flow. Thus its added bands gain $8.8687\,10^{-7}$. These are integrated changes of moments over moving regions. They do not identify particular rays crossing the boundary or measure a net radial force. The much smaller low-side changes are sensitive to discretization in the [direct release](finite_regions.md).

## What the initial overlap could pay for

The occupied branch has $N=\int I^{3/4}=229.84120183$, while both [balanced overlap trials](joint_allowance.md) have $N\ge229.86940123$ throughout the adopted cubic range. The invariant alone separates the complete skies under homogeneous collisionless transport. Even matching only selected moments can fail.

For the two regions occupying combined fraction $F$, use the earlier positive angular test of cost $D$ and apply Hölder separately to their union and its complement. With total scaled energy $E$ and the pair's scaled energy $e$, a necessary condition is

$$
 N\le F^{1/4}(e-D)^{3/4}+(1-F)^{1/4}(E-e)^{3/4}.
$$

It holds at each time and, by concavity, for common time averages. In this test $F$ stays fixed while both boundaries move. Use the absolute coefficient envelopes over the two normal intervals to maximize $E$ and $e$ and minimize $D$ independently. The derivative in $e$ is positive up to the chosen maximum at these conservative values of $E,D$. This relaxes the correlations in favor of formation. The resulting ceiling for the narrow pair is 229.868971. Even the more permissive overlap needs at least 0.00351 extra scaled passing energy beyond the upper envelope. The wider pair needs at least 0.01553. No energy from another system was counted. Both cuts fit the **occupied** sky's own inventory. Hence the cost test constrains the formation histories and does not by itself rule out persistence once occupied.

The restrictions on the initial state, passing distribution and observed profile matter. A different internal transfer or a different organization of the surface could change the comparison. The angular test and the charge continuity calculation are independent. The signs of the polynomials do not bound the uncomputed terms or establish convergence of the finite evolution.
