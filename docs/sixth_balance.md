# Sixth-order mean and the return of the local contrast

[Physical interpretation](BHSM_SIXTH_BALANCE.md) · [Moving parent](parent_frame.md) · [Fifth-order fields](fifth_return.md) · [Replay instructions](BHSM_CONTINUE.md#continue-with-sixth-order-balance)

## Which solution is being continued?

Use the winding-five stationary comparison, one active azimuth, the signed charged pair, Maxwell field, metric and neutral collisionless paths from the moving-parent checkpoint. A positive primary label has azimuthal weight one and frequency $z_j$. Its negative partner has weight minus one and frequency $-\bar z_j$. A sorted multiset $p$ contributes the ordinary monomial $a^p e^{-iZ_p t}$ with conjugate amplitudes in the negative slots and $Z_p$ the sum of signed frequencies. All imaginary parts are positive. These particular responses decay toward the past. Independent homogeneous degrees of freedom would change the family. No common phase evolution, scale velocity or return time was chosen to cancel an error.

The sixth-order spatial mean has three labels of each sign. There are ten multisets of three positive labels, hence 100 ordered matrix entries and **55 independent products** after pairing conjugates. The proper subproducts have at most three units of azimuthal weight. Degree-five inputs have weight $\pm1$ only. The fourth-order inputs need the mean and double harmonic. All 60 fifth-order primary fields and both signs of the earlier harmonics enter. The [input check](../scripts/bhsm_sixth_base.py) verifies the saved history and the 253 distinct lower products in the independent half. No model of the uncomputed angular sectors is introduced.

## Three independent tests of balance

[Local forces](../src/bhsm/systems/sixth_local.py) · [Optical transport](../src/bhsm/systems/sixth_optical.py) · [Solved mean](../scripts/bhsm_sixth_mean.py) · [Identity](../src/bhsm/systems/sixth_identity.py)

Expand the local action through degree seven before taking the sixth-order test variation. The two kinetic factors start at first order, so include the inverse lapse through the fifth power. Retain ordered matrix products in the metric exponential, connection and spin Hamiltonian. Use the original signed matter equations and the full electric longitudinal sector. For passing paths expand $L^2=v^T e^{-Q}v$ and $H=(1+h)L-\beta\cdot v-1$. Transport every lower product at its own complex frequency, including both orders of distinct cubic factors. The unknown mean belongs to the linear operator. Inserting a strain variation in all positions of the exponential gives a trace of $-I(1+h)L/2$. All six angular grids agree with this identity to within $2\times10^{-15}$ of peak lapse load.

Let $x,y$ be the solved mean fields and matter amplitudes, $A$ the field operator including linear optics, $S$ the adjoint matter vertex, $F$ the local plus nonlinear optical drive and $c$ the matter drive. Solve the retained components of $Ax+Sy+F=0$ and the full diagonal matter equations. Keep uniform scale dynamical. The constant lapse and two rigid shifts provide the three held-out rows $i$. The two rotations test the combinations of the two angular directions with lever arms $(\sqrt y,\pm\sqrt{1-y})$ in the latitude coordinate. Their half-sum tests the active direction and their half-difference the cyclic one.

Write $V$ for the Gauss rows, $L_e$ for longitudinal electric columns, $P$ for the two population rows, $\Sigma$ for the signed frequency slopes of the matter diagonal. Compute $Q_g=A_{i,L_e}A_{V,L_e}^{-1}$ from the electric columns alone and $D=(S_i-Q_gS_V)P^+$. Check the operator identities on the other columns rather than imposing them. The two independent drive estimates for the omitted residual are

$$
 r_c=F_i-Q_g F_V-DP\Sigma c/Z_p,\qquad
 r_N=F_i-Q_g F_V-D\,n_{\rm cross}.
$$

Here $n_{\rm cross}$ sums the [population products](../src/bhsm/systems/sixth_numbers.py) of positive degree on each side. In the physical sum conjugation interchanges bra and ket degrees $j$ and $6-j$. The saved real contributions respect that exchange. The correction to the initial work-in-progress breakdown preserves the two totals. $r_c$ follows from projecting the matter equation and $r_N$ follows from conserving each population. Restoring the measured operator, stationary-state, source and solver defects recovers the actual residual. This leaves no freedom to prescribe another expansion speed within this particular response.

For each product and row, the scale $s_p$ is the sum of the absolute local, optical, projected Gauss and larger of the two projected population terms. Let $w_p$ be the absolute monomial weight including the conjugate multiplicity. The table uses $\sum w_p |r_p|/\sum w_p s_p$ at the initial strength ratios. This bounds the absolute error at every phase relative to the sum of magnitudes, even when the signed terms nearly cancel. It does not divide by the net energy or momentum. The last column compares the entire optical drive to the matched grid using the ratio of weighted sums of Euclidean norms.

| Nodes per optical action × flight points | Energy | First rigid shift | Second rigid shift | Relative change of optical drive |
|---|---:|---:|---:|---:|
| 21 × 44 | 0.2342 | 0.1831 | 0.1724 | 0.5974 |
| 25 × 52 | 0.02276 | 0.00824 | 0.00752 | 0.4721 |
| 29 × 60 | 0.00976 | 0.00528 | 0.00490 | 0.2477 |
| 37 × 72 | 0.000197 | 0.000105 | 0.0000975 | 0.03463 |
| [50 × 72](../artifacts/systems/sixth_mean50_16.json) | 5.212e−10 | 4.276e−10 | 5.458e−10 | reference |
| [58 × 84](../artifacts/systems/sixth_mean58_16.json) | 9.232e−9 | 4.948e−9 | 4.693e−9 | 0.0004315 |

The linear pencil and all lower fields use the original 50 × 72 convention throughout. The final row refines only the nonlinear transport and optical force at fixed lower fields. On that grid the largest individual $|r_p|/s_p$ is $1.16\times10^{-7}$. This gives a weaker bound for **arbitrary** mixtures with the same absolute-sum convention. At the zero-phase 1/64 launch the signed energy residual goes from $+2.9984\times10^{-21}$ to $-5.3075\times10^{-20}$ on refinement. The optical absolute sums for active and passive rotations on the fine run are $1.410\times10^{-13}$ and $1.522\times10^{-22}$. The optical inventory triangle bound falls from $9.95\times10^{-20}$ to $1.39\times10^{-22}$. The independent inventory and integrated stress tests have different numerical errors.

At that launch on the fine grid the two population mean corrections are $-3.13055\times10^{-13}$ and $-3.28575\times10^{-14}$. Adding interference leaves $2.97\times10^{-22}$ and $1.79\times10^{-22}$. Across the individual products the maximum relative population defect is $1.65\times10^{-8}$. The retained field residual normalized by componentwise sums with a floor of one is below $3.2\times10^{-15}$ on both top grids. The raw single-monomial residuals reach 29623 in field coordinates, 67.0 in Maxwell and 0.042 in matter before weighting. The [separate scale dipole](../artifacts/systems/sixth_dipole_16.json) is odd in the disturbance. Through degree five the magnitudes at launch are $3.35\times10^{-16}$ and $5.63\times10^{-14}$ for the two inherited cases, before adding the conjugate. A fifth-order coefficient reaches $1.88\times10^6$. None of these checks bounds the omitted nonlinear terms.

## Motion of the parent and elapsed time

Use the [moving coframe](../src/bhsm/systems/sixth_contrast.py) with $a_V^3=\langle s^3\rangle/\langle S^3\rangle$, $\rho=s/a_V$, $\bar N=\langle(1+h)s^4\rangle/\langle s^3\rangle$. The angular brackets use normalized reference volume. For proper charge density, the electric and magnetic vector pair, and spatial strain $Q$ respectively define

$$
 C_X(t)=\left\langle \rho^3\,|a_V^{d}X-X_0|^2\right\rangle,\qquad d=3,2,0.
$$

Use normal observers and the symmetric spatial coframe $e^{Q/2}$ for the flux densities. Both sides use the same angular labels as in the parent comparison. These scalar integrals are invariant under common rigid rotations of the disturbance. This does not fix a general spatial gauge. The volume-averaged proper time $d\tau=\bar N\,dt$ labels simultaneous slices. Local normal observers can accumulate different elapsed times. There is no proper-time parameter on a ray.

The squared excess starts at degree two. Consequently its sixth coefficient depends on field shapes only through degree five and the rescaling through degree four. The independent mean constraint check has no adjustable effect on this contrast coefficient. For a fixed clock endpoint $\tau$ let $t_0=\tau/\bar N_0$, $B_j=\int_0^{t_0}\bar N_j\,dt$. To the integral of $\bar N C$ at $t_0$ add the [endpoint correction](../src/bhsm/systems/sixth_proper.py)

$$
 -C_2B_2-C_4B_2-C_2B_4+\dot C_2 B_2^2/(2\bar N_0),
$$

with the fields evaluated at $t_0$. The terms in $\bar N_2 C_2$ from the displaced endpoint cancel. The direct root and quadrature test has an eighth-order remainder on the analytic example. Set $T=2\pi$, denote the first integral divided by $T$ by $A$, and the integral through $2T$ minus twice the first, divided by $T$, by $\Delta$.

## Every amplitude direction and every phase

[Exact bounds](../src/bhsm/systems/sixth_direction.py) · [Stored certificates](../artifacts/systems/sixth_direction_16.json) · [Independent tests](../tests/test_systems_sixth_direction.py)

For each field calculate $A$ and $\Delta-rA$ as sums of three Hermitian forms on products of degrees 1, 2 and 3 in the complex initial amplitudes. Convert the binary real and imaginary entries to rationals **before** combining them. Each diagonal contributes its real value. For an off-diagonal pair use $-2(|\Re M_{ij}|+|\Im M_{ij}|)$ as a lower coefficient of the absolute monomial. For the sensitivity check also subtract the sum of allowed absolute component errors, twice for an off-diagonal pair. Preserve Hermiticity and structural zeros.

Let $a^0$ be the three positive reference amplitudes, about $(0.05985354,0.00092219,0.01074570)$. Write $|a_i|=s a_i^0 x_i$ where $\max_i x_i=1$ and $s>0$. Three closed square faces cover all ratios, including absent modes. On each dyadic rectangle use the lower endpoints for nonnegative monomial coefficients and the upper endpoints for negative ones. Divide by $s^2$. The resulting lower polynomial $b_2+b_4 u+b_6 u^2$ with $u=s^2$ has an exact minimum from endpoints or its interior vertex. An unresolved cell is divided into four. Any unresolved terminal cell fails the check. The archived positive lower fractions and cell counts reproduce by running the driver.

| Range of $s$ | Fields | Strict lower bound for $\Delta/A$ | Relative entry variation allowed |
|---|---|---:|---:|
| $0<s\le1/16$ | All three | 0.0019 | 1% |
| Entire positive half-line of the polynomials | Charge and electromagnetic pair | 0.0010 | 0.1% |

The ratios are between two evaluated truncated polynomials. A quotient expanded anew would be a different object. No bound on the actual coefficient error, higher terms or nonlinear evolution is inferred. The control with only mode two at $s=0.27$ gives shear contributions $+1.1983\times10^{-16}, +3.4046\times10^{-16}, -5.0659\times10^{-16}$ to $\Delta$. Their sum is negative. The older restricted [ratio box](../artifacts/systems/sixth_bounds_16.json) excludes that direction. Removing the fifth-order fields causes that box test to lose its sign guarantee, which is inconclusive by itself.

## Two different resolution checks

1. The [nested radial experiment](../scripts/bhsm_sixth_radial.py) restricts each mean field family separately to 12, 16, 20, 22, 23 and 24 functions in the scalar basis convention. It retains all matter coordinates at order 30, the primary order-16 fields and the matched optical drive. At 23 the norms of the 12 omitted spatial equations sum with amplitude weights to 21.18% of the corresponding full direct field drive. This ratio depends on the basis. The weighted scale and shear coefficient changes to 24 are 3.60% and 3.68%. The sixth-order volume change and optical derivative at launch are $-3.55\times10^{-20}$ and $+2.12\times10^{-20}$ at the 1/64 scale. These small integrated values cannot certify the local shape.
2. The [two full lower histories](../scripts/bhsm_sixth_cutoffs.py) at primary orders 16 and 24 use auxiliary settings $(24,30,50,72)$ and $(30,38,62,104)$. Recompute the proper-time contrasts through fourth degree using their own cubic fields. The quadratic change matrices weighted by the reference amplitudes move by at most 0.00445% in Frobenius norm. The quartic ones move by 1.23%, 1.13%, 1.85% for charge, field and strain. At **both** resolutions the 0.19% weak inequality tolerates subtracting three times the absolute degree-six term sum of the order-16 calculation, separately for $A$ and $\Delta-rA$. The absolute sum uses componentwise real and imaginary magnitudes. This is a conditional error allowance. A full order-24 calculation of the fifth-order fields and sixth-order balances is still needed.

The [summary check](../scripts/bhsm_sixth_summary.py) verifies dependencies and recomputes the angular table. All results refer to the supplied prepared state. The [formation calculation](overlap_budget.md) tests whether other initial data can even reach its integrated profile.
