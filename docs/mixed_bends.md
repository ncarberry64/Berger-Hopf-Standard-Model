# Two independently phased triplets on one surface

[Joint result](BHSM_TWO_AXES.md) · [Previous angular balance](BHSM_MOMENTUM_EXCHANGE.md) · [Field equations](deformation_solve.md) · [Source code](../src/bhsm/systems/mixed_bends.py) · [Solved coefficients](../artifacts/systems/mixed_bends.json)

**Both angular waves drive new geometry together.** At leading order the mean square of the shear in the new mixed angular harmonics increases between successive equal intervals of mean normal proper time. This holds for every relative phase and amplitude ratio in the calculated coefficient matrices with both axes excited. It concerns the shear isolated in two spatial harmonics. The [return calculation](axes_return.md) follows their feedback into the charged rotations for three matched families.

## Which products couple the axes?

The three complex amplitudes $A_i$ multiply the positive $\phi$ harmonic at frequencies $z_i$ near $+1,-3,-1$ in the [three-mode convention](triad_response.md). The positive $\psi$ harmonic has its own three amplitudes $B_j$, with frequencies $-\bar z_j$ and the [reflected fields](axis_reflection.md). Both use the same stationary occupied surface. A negative angular image conjugates the physical coefficient and reverses the real part of the frequency. The angles and complex frequencies add in products.

| Angular indices | Amplitude | Optical frequency |
|---|---|---|
| $(1,1)$ | $A_i B_j$ | $z_i-\bar z_j$ |
| $(1,-1)$ | $A_i\bar B_j$ | $z_i+z_j$ |

Solve all nine combinations in each row, retaining both orderings in the optical stress and advection. Fields include scale, lapse, transverse shift, shear, electromagnetic potential and displacement, both signed spinor columns and their bra components. Include the canonical response of the passing distribution induced by the new geometry. Use the retarded solution, with no separately supplied homogeneous fields at second order.

The [numerical record](../artifacts/systems/mixed_bends.json) stores each solution in its physical Jacobi basis, before multiplying by the launch amplitudes. The two primary orders 16 and 24 use respective field orders 24 and 30, spin orders 30 and 38 and optical grids $50^2\times72$ and $62^2\times104$. The $(3,3)$ mode pair on opposite axes reproduces the earlier [single-frequency two-axis calculation](deformation_solve.md). Its shear coefficient norms are $6.38005\times10^{-5}$ and $1.89579\times10^{-5}$ for sum and difference at both resolutions.

A cap defined by its share of instantaneous proper volume still spans both angles. Its integrated response linear in either mixed harmonic vanishes by angular integration. A degree-three product of first harmonics cannot have both angular indices zero. The first contribution of these mixed waves to a cap mean is therefore degree four. The two individual quadratic angular responses also act through the common moving mean.

## A phase test for mixed shear

Project the strain $Q$ onto just the two mixed angular harmonics and their real images. Its leading term is quadratic in the independent amplitudes. The leading square is fourth degree, so the unperturbed proper-volume and clock weights suffice for this isolated quantity. Use the normalized radial weights $W_y=w_y S_y^3/\sum_y w_y S_y^3$, with background scale $S$ and quadrature weights $w$. Write $P=2\pi/\sum_y W_y S_y$ for the corresponding optical interval. For one angular key let $X_p$ be its nine strain profiles, indexed by $p=(i,j)$, and $\lambda_p=-iZ_p$. Define

$$
 d_{pq}=(\bar\lambda_p+\lambda_q)P,\qquad
 M_{pq}=2\langle X_p,X_q\rangle_W\,\frac{\exp(d_{pq})-1}{d_{pq}},\qquad
 H_{pq}=M_{pq}(\exp(d_{pq})-1).
$$

The radial inner product sums all frame components. Both real images account for the factor two. $M$ gives the first interval mean and $H$ gives the next mean minus the first. For $p_{ij}=A_iB_j$ and $q_{ij}=A_i\bar B_j$ the combined change is

$$
 p^\dagger H_+p+q^\dagger H_-q=p^\dagger C p,\qquad
 C_{ij,kl}=(H_+)_{ij,kl}+(H_-)_{il,kj}.
$$

This exchange of the two $\psi$ indices is essential. Treating both forms as acting independently on arbitrary nine-vectors gives an indefinite result. The physical amplitudes are common to both forms.

The code takes the Hermitian part, seeks positive integer weights $w_i$ and checks each scaled row margin $C_{ii}-\sum_{j\ne i}|C_{ij}|w_j/w_i$ with rational arithmetic on the computed binary entries. It rounds each nominal off-diagonal modulus upward to a multiple of $2^{-100}$ and allows independent 1% relative perturbations of the real and imaginary parts in each of the two matrices before combining. In the first attempt, inverse-square-root diagonal scaling with a componentwise sum bound on the modulus failed to certify order 24. We tightened the modulus calculation and chose the integer weights to balance the row margins. The matrices and launch remained unchanged. The smallest margins exceed $1.54\times10^{-10}$ and $3.35\times10^{-11}$ at orders 16 and 24 respectively. By diagonal similarity and the eigenvalue disk bound this makes the combined change strictly positive on every nonzero tensor product. Either triplet absent gives zero. The calculation bounds the sign of this term in the expansion. It places no bound on the full solution’s higher degrees.

Use $A_i$ at one sixteenth of the reference magnitudes with phases $(0.4,-0.7,1)$. Use $B_j$ at $(0.5,1,0.75)$ times those magnitudes with phases $(0.8,0.2,-0.6)$. These are illustrative initial data.

| Primary order | First mean of mixed shear squared | Second minus first | Fractional increase |
|---|---:|---:|---:|
| 16 | $3.95597\times10^{-15}$ | $2.10453\times10^{-17}$ | 0.5320% |
| 24 | $3.58637\times10^{-15}$ | $1.94188\times10^{-17}$ | 0.5415% |

These changes are small. The mixed square omits the changes of the mean, the doubles, the first-order fields against the cubic response and the weight corrections to the lower-degree terms in the full shear. It cannot substitute for a work or torque balance.

## Charge and electromagnetic response at the trial magnitudes

For the mixed Fourier component of the signed charge density, divide the signed densitized spinor bilinear by the perturbed proper volume. For the electromagnetic field, apply $\exp(Q/2)/s^2$ to the displacement and magnetic flux. Keep each product of first-order fields in those second-order coefficients as in the [proper-frame calculation](../src/bhsm/systems/fourth_contrast.py). The uniform volume normalization at this degree multiplies a stationary field with zero angular indices, so it has no mixed projection.

| Primary order | First mixed charge density square | Change | First mixed field square | Change |
|---|---:|---:|---:|---:|
| 16 | $1.32204\times10^{-7}$ | $7.22001\times10^{-10}$ | $2.76033\times10^{-13}$ | $1.50924\times10^{-15}$ |
| 24 | $1.30407\times10^{-7}$ | $7.13984\times10^{-10}$ | $2.74316\times10^{-13}$ | $1.50116\times10^{-15}$ |

Both squares increase by about 0.55% in this example. To test changing all six phases at the same magnitudes, sum the diagonals of $H_+$ and $H_-$ weighted by $|A_iB_j|^2$ and subtract the sum of the absolute real and imaginary parts of every off-diagonal entry times the two corresponding magnitudes. The [tests](../tests/test_systems_mixed_bends.py) verify the positive margins with rational arithmetic. The corresponding combined matrices for these two quantities are indefinite on arbitrary nine-vectors. Their signs for all possible amplitude ratios have not been determined.

## Independent momentum checks and limitations

The solved field row residuals are below $1.8\times10^{-11}$ and the spinor residuals below $2.3\times10^{-16}$ per unit product amplitude. Check each omitted rigid rotation separately. Also test six longitudinal gradients outside the transverse shift solve. The stored gradient rows are geometry, Maxwell, signed matter, driven paths and induced paths, in that order. Their sum tests the momentum constraint.

| Primary order | Largest rigid residual | Largest gradient residual | Largest gradient residual with only indices 1 and 3 |
|---|---:|---:|---:|
| 16 | $7.89\times10^{-8}$ | $4.47\times10^{-3}$ | $1.09\times10^{-8}$ |
| 24 | $7.97\times10^{-9}$ | $4.42\times10^{-6}$ | $3.06\times10^{-12}$ |

The last column uses only indices 1 and 3. Swapping the mode labels and reflecting the solved mixed fields reproduces the other solution to within $3\times10^{-9}$ for the tested geometric and electromagnetic entries and $5\times10^{-8}$ for spinor rows, relative to the larger of one and the maximum input component magnitude. The worst gradient residual at each order comes from $(i,j)=(2,2)$. At order 16 the sum-sector residual reaches 3.48% of the largest individual gradient term. At order 24 this ratio drops to 0.0179%. The sum-sector shear norm of that pair changes from 0.0214 to 0.000989, so the near $-3$ interaction is sensitive to resolution. The 1% coefficient test above is a robustness check on each computed matrix and does not bound this discretization change.

Weighting by the trial magnitudes and summing absolute residuals over the nine products gives at most $3.04\times10^{-11}$ at order 16 and $1.48\times10^{-14}$ at order 24 per positive angular key at launch, for arbitrary phases. These are launch gradient residuals. They are distinct from a long-time bound and from an uncertainty on the shear or torque.

## Reproduction

Run in the research checkout. The driver recomputes the mixed fields from the archived incoming modes, checks the stored coefficients and prints the weighted margins and trial measurements.

~~~powershell
$env:PYTHONPATH="src;."
$env:OMP_NUM_THREADS="1"
$env:OPENBLAS_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
python -B scripts/bhsm_mixed_bends.py --check
python -B -m pytest -q --noconftest -p no:cacheprovider tests/test_systems_mixed_bends.py
~~~
