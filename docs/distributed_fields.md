# Evolution with a distributed source

[Interpretation](BHSM_DISTRIBUTION.md) · [Code](../src/bhsm/systems/distributed_fields.py) · [Independent Hamiltonian test](../tests/test_systems_distributed_variation.py) · [Record](../artifacts/systems/distribution.json)

## Same state, new field equations

Keep the saved intrinsic formation, proper interval and family inputs. Use the [inverse](volume_source.md) to reconstruct the parent radius for each mode profile. The [earlier calculation](retarded_caps.md) loaded two empty caps at their common face. Here the reduced state couples to $q_i=\langle u_i/c\rangle/\langle1/c\rangle$ at unit lapse. The resulting field equation in conformal time is

$$
 \partial_\eta(Z_i\partial_\eta u_i)-\partial_x(Z_i\partial_x u_i)+Z_i L_g u_i
   =-R D_i\,\frac{P(x)/c(x)}{\langle1/c\rangle}.
$$

In this equation $\eta$ is conformal time. The material angle remains at its identity profile. The source acts at all depths at formation. The two sides are identical by assumption. Their common value and zero normal derivative at the median give no jump, and the field gains energy by volume work. A single one-sided restriction would require a different matching problem.

Use $f=\cos^2 x$, $\Lambda=1-4\sigma^2$, $L_g=4e^{8sf/3}/f$ and the combined kinetic weight $Z_i=4\pi^2 z_i R K_{F5}\Lambda\cos x\,e^{-4sf/3}$ with $z_i=2,10/3$. Keep the previous comparison law $K_{F5}=(R/R_{\rm initial})^5$. The material shape, shift and dimensional normalizations are controls. The calculation includes responses to the projected field and two lengths. It does not integrate all parent metric components or the normal spinor and material equations.

## Regular finite trial spaces

Expand $u_i=\sum_{j=1}^m a_{ij} f^j$ with $m=1,3,6,9$. These functions vanish quadratically or faster at the poles. Their first derivative vanishes at the median. With $b_j=f^j$ the proper-time mass, stiffness and readout are

$$
 M_{jl}=R\int Z_i b_j b_l\,dx,\quad
 K_{jl}=R^{-1}\int Z_i(b_j'b_l'+L_g b_j b_l)\,dx,\quad
 \beta_j=\frac{\langle b_j/c\rangle}{\langle1/c\rangle}.
$$

Each direction obeys $\dot a_i=M^{-1}\pi_i,\ \dot\pi_i=-K a_i-\beta D_i$. The field energy is $T+U=\sum_i(\pi_i^T M^{-1}\pi_i+a_i^T K a_i)/2$. Matter sees $q_i=\beta^T a_i$. It evolves continuously with the previous [shared scalar and Bloch equations](coupled.md). The force supplied to each amplitude and the field in the matter equation are adjoint readings. Using the median amplitude in the matter equation would spoil the work identity.

Write $r=(A_*^2 C_*)^{1/3}$, $s_*=\log(C_*/A_*)$, $R=r\,\gamma(s)$ for the observable mean radius, shape and reconstructed parent radius. The two moment functions give $\gamma=(G_0(4s/3)G_0(-2s/3)^2)^{1/3}$. For the projected Einstein comparison, take the derivatives with respect to the observable lengths. Holding the canonical modes fixed, the extra pressure trace and difference beyond intrinsic matter are

$$
 \Pi_g=7T-5U,\qquad
 \Delta_g=-\frac{3}{2s_*'(s)}
 \left[\left.\partial_s(T+U)\right|_R-\Pi_g\partial_s\log\gamma
                +\sum_i D_i\beta'(s)^T a_i\right].
$$

The last term accounts for the change in where matter reads the field. It is nonzero in the finite calculation. Supply the combined energy and directional densities to the [two spatial equations](axis_gravity.md) with the earlier dimensionless $\kappa=8$ and zero cosmological term. The total energy work rate is $-2hP_t-kP_l$. Exchange to the field is $-\sum_i D_i\beta^T\dot a_i$. The field also receives geometric work, including coefficient variation. The local tube and its exterior share the intrinsic matter work and volume exchange by their instantaneous fractions, with opposite sweeps. There is no additional transfer across the parent median.

## What changes with depth resolution

| Regular functions per direction | Bare wall energy | Transported wall energy | Oriented material energy |
|---:|---:|---:|---:|
| 1 | $1.37232\times10^{-9}$ | $2.91304\times10^{-9}$ | $2.75718\times10^{-9}$ |
| 3 | $2.31052\times10^{-9}$ | $3.02836\times10^{-9}$ | $2.77769\times10^{-9}$ |
| 6 | $3.53741\times10^{-9}$ | $3.03253\times10^{-9}$ | $2.77769\times10^{-9}$ |
| 9 | $4.74164\times10^{-9}$ | $3.03307\times10^{-9}$ | $2.77769\times10^{-9}$ |

These are endpoint field energies, including both sides, over the same proper duration in comparison units. The material case with nine functions receives $2.77829922\times10^{-9}$ from matter and $-6.07375565\times10^{-13}$ in field work. Its final log shape is about $-6.42\times10^{-18}$. The tiny shape is a result of these controls. It is not an empirical gravitational estimate.

For the two carrier cases the frozen continuum acceleration has a finite kinetic norm. After removing common factors its square is

$$
 G=\int_0^{\pi/2}\frac{(P\sec x/G_0(0))^2}{\Lambda\cos x}\,dx .
$$

The fraction missed by projection is $1-\beta^T M_0^{-1}\beta/G$, where $M_0$ uses just $\Lambda\cos x$ at formation. Nine functions miss about $9.32\times10^{-5}$ of this squared norm for the [transported wall](carried_wall.md) and $4.41\times10^{-11}$ for the [oriented profile](normal_domain.md). This checks one initial coefficient. It gives no all-time error bound.

For the bare wall the continuum norm diverges. Each finite calculation has field energy of order $t^2$ at launch, whereas the [frozen continuum calculation](wall_measure.md) gives a leading term linear in time. Increasing resolution reveals strong sensitivity. A finite truncation must not be used to infer the bare continuum onset.

## Verification and scope

The calculation uses 46 decimal digits, 48 Gauss nodes and a near-round expansion of the exponential factors through degree seven with the same derivatives. It rejects $|s|\ge10^{-5}$, so the largest exponential argument is below $1.34\times10^{-5}$ in these integrals. The full exponential is used in the independent metric-variation tests. Fourth-order Runge–Kutta with 8 and 16 steps gives maximum absolute changes below $2\times10^{-16}$ across the retained state and passive integrals. Sampled charge, purity, momentum, work, both local balances and the projected gravitational constraint have absolute defects below $5\times10^{-23}$ in the fine calculations.

The fine state in the record is ordered as $r,s,h,k$, 13 scalar and occupation coordinates, weak and hypercharge amplitudes, weak and hypercharge momenta, then the six work integrals in the order total work, field work, matter to field, tube work, sweep, tube to field. [Independent tests](../tests/test_systems_distribution.py) check the inverse and cumulative weights. The [material reaction](material_reaction.md) is evaluated separately as a source for the still unsolved material equations. No normal eigenvalue is silently added to a mass or stress. There is no empirical comparison or physical normalization.
